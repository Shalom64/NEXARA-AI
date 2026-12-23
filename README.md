# NEXARA AI

Open-source meme-coin research and **paper-trading only** platform. No wallet connection, private-key handling, transaction signing, or live execution exists.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/docs`. SQLite is created automatically. The scanner queries the public DexScreener search endpoint on demand. Provider omissions remain null; provider failures return an explicit error. API limits and hosting sleep may prevent continuous operation.

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Optional: set `VITE_API_URL=http://127.0.0.1:8000` in `frontend/.env`. The dashboard includes a provider-backed token-pair scanner and virtual-account balance view. It does not yet include the full multi-page dashboard or charting suite. Set `CORS_ORIGINS` in `.env` when the frontend is served from a different origin.

## Paper trading

The default virtual starting balance is 5 USDT. The `/api/agents/suite` endpoint exposes all twelve agents, and `POST /api/backtesting/ema` runs the EMA backtest against caller-supplied OHLC candles. Read the account at `GET /api/paper-trading/account`, view entries at `GET /api/paper-trading/trades`, and submit a simulated buy at `POST /api/paper-trading/orders`. Fees and adverse slippage are simulated. This MVP does not yet implement closing positions, stop-loss/take-profit execution, or realized-P&L analytics.

## Tests and CI

Run backend unit tests with:

```bash
pytest -q
```

GitHub Actions is configured to run backend tests and build the frontend on pushes and pull requests. A green CI result must be confirmed in the repository's Actions tab; the presence of a workflow file alone is not proof that tests passed.

## Current modules

- `backend/`: FastAPI endpoints, configuration, SQLAlchemy persistence.
- `market_data/`: DexScreener adapter and defensive pair normalization.
- `agents/`: twelve transparent rule-based research agents; unsupported domains explicitly return unavailable scores.
- `strategies/`: EMA calculations and basic EMA bias signal.
- `backtesting/`: long-only EMA historical simulation with fee, slippage, equity curve, win rate, profit factor and drawdown metrics.
- `risk/`: per-trade exposure sizing guardrail.
- `paper_trading/`: virtual buy ledger with simulated fees and slippage.
- `frontend/`: React + TypeScript + Vite scanner dashboard.
- `tests/`: focused unit tests.
- `docs/SAFETY.md`: operating boundaries and safety limitations.

## Docker

Copy `.env.example` to `.env`, then run `docker compose up --build`. SQLite data is stored in the named Docker volume.

## Limitations and roadmap

This is an early MVP, not a production-ready trading system. It does not yet implement the planned 12-agent suite, full strategy lab, historical backtesting, automated monitoring, sentiment analysis, or full portfolio analytics. No sentiment or missing market fields are fabricated. Scores are heuristic indicators, not calibrated probabilities or investment advice. Review provider terms, rate limits, security, database migrations, authentication, and observability before any public multi-user deployment. No profits are guaranteed.
