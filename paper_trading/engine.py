from sqlalchemy.orm import Session
from backend.config import settings
from backend.models import PaperAccount, PaperTrade
from risk.engine import assess_position

def get_or_create_account(db: Session) -> PaperAccount:
    account = db.query(PaperAccount).order_by(PaperAccount.id).first()
    if account is None:
        account = PaperAccount(balance=settings.paper_start_balance)
        db.add(account)
        db.commit()
        db.refresh(account)
    return account

def open_paper_trade(db: Session, token_address: str, symbol: str, price: float,
                     requested_usd: float) -> PaperTrade:
    if not token_address.strip() or price <= 0:
        raise ValueError("A token address and positive entry price are required.")
    account = get_or_create_account(db)
    open_trades = db.query(PaperTrade).filter(PaperTrade.status == "OPEN").all()
    current_exposure = sum(t.quantity * t.entry_price for t in open_trades)
    decision = assess_position(account.balance, requested_usd,
        current_exposure_usd=current_exposure)
    if not decision.allowed:
        raise ValueError(decision.reason)
    fee_rate = settings.paper_fee_bps / 10_000
    slippage_rate = settings.paper_slippage_bps / 10_000
    execution_price = price * (1 + slippage_rate)
    fee = decision.position_usd * fee_rate
    total = decision.position_usd + fee
    if total > account.balance:
        raise ValueError("Insufficient virtual balance after simulated fees.")
    trade = PaperTrade(token_address=token_address, symbol=symbol or "UNKNOWN",
        side="BUY", quantity=decision.position_usd / execution_price,
        entry_price=execution_price, fee_paid=fee)
    account.balance -= total
    db.add(trade)
    db.commit()
    db.refresh(trade)
    return trade
