from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.config import settings
from backend.db import get_db, init_db
from backend.models import PaperTrade
from market_data.dexscreener import MarketDataError, normalize_pair, search_pairs
from agents.core import market_quality_agent
from agents.suite import run_agent_suite
from paper_trading.engine import get_or_create_account, open_paper_trade
from backtesting.engine import run_ema_backtest

app = FastAPI(title=settings.app_name, version="0.3.0",
    description="Transparent market research and paper-trading only. No live execution.")
app.add_middleware(CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

@app.on_event("startup")
def startup():
    init_db()

class PaperOrder(BaseModel):
    token_address: str = Field(min_length=3, max_length=128)
    symbol: str = Field(default="UNKNOWN", max_length=32)
    price_usd: float = Field(gt=0)
    size_usd: float = Field(gt=0)

class BacktestRequest(BaseModel):
    candles: list[dict[str, float]] = Field(min_length=1, max_length=10000)
    fast_period: int = Field(default=9, ge=1, le=200)
    slow_period: int = Field(default=21, ge=2, le=500)
    starting_balance: float = Field(default=5.0, gt=0)
    fee_bps: float = Field(default=10.0, ge=0, le=1000)
    slippage_bps: float = Field(default=20.0, ge=0, le=1000)

@app.get("/health")
def health():
    return {"status": "ok", "mode": "paper_trading_only"}

@app.get("/api/scanner/search")
async def scanner_search(q: str = Query(min_length=1, max_length=100)):
    try:
        pairs = await search_pairs(q)
    except MarketDataError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    normalized = [normalize_pair(pair) for pair in pairs]
    return {"source": "DexScreener", "count": len(normalized), "pairs": normalized}

@app.get("/api/agents/market-quality")
async def market_quality(q: str = Query(min_length=1, max_length=100)):
    try:
        pairs = await search_pairs(q)
    except MarketDataError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return [market_quality_agent(normalize_pair(pair)).to_dict() for pair in pairs]

@app.get("/api/agents/suite")
async def agent_suite(q: str = Query(min_length=1, max_length=100)):
    try:
        pairs = await search_pairs(q)
    except MarketDataError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return [{"pair": normalize_pair(pair), "agents": run_agent_suite(normalize_pair(pair))}
            for pair in pairs]

@app.post("/api/backtesting/ema")
def backtest_ema(request: BacktestRequest):
    try:
        return run_ema_backtest(request.candles, request.fast_period, request.slow_period,
            request.starting_balance, fee_bps=request.fee_bps,
            slippage_bps=request.slippage_bps)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@app.get("/api/paper-trading/account")
def paper_account(db: Session = Depends(get_db)):
    account = get_or_create_account(db)
    return {"virtual_balance_usd": account.balance, "mode": "paper_trading_only"}

@app.get("/api/paper-trading/trades")
def paper_trades(db: Session = Depends(get_db)):
    trades = db.query(PaperTrade).order_by(PaperTrade.id.desc()).limit(100).all()
    return [{"id": t.id, "symbol": t.symbol, "side": t.side, "quantity": t.quantity,
        "entry_price": t.entry_price, "fee_paid": t.fee_paid, "status": t.status,
        "created_at": t.created_at.isoformat()} for t in trades]

@app.post("/api/paper-trading/orders", status_code=201)
def paper_order(order: PaperOrder, db: Session = Depends(get_db)):
    try:
        trade = open_paper_trade(db, order.token_address, order.symbol,
            order.price_usd, order.size_usd)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"id": trade.id, "symbol": trade.symbol, "side": trade.side,
        "quantity": trade.quantity, "entry_price": trade.entry_price,
        "fee_paid": trade.fee_paid, "mode": "paper_trading_only"}
