# NEXARA AI

Open-source meme-coin research and **paper-trading only** platform. No wallet connection, private-key handling, signing, or live execution exists.

## Quick start (backend)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/docs`. SQLite is created automatically. Configure `DATABASE_URL` and `POLL_SECONDS` in `.env` (copy `.env.example`). The scanner uses DexScreener public endpoints; unavailable upstream data is reported as unavailable, never fabricated. API limits and hosting sleep may prevent continuous operation.

## Frontend

```bash
cd frontend && npm install && npm run dev
```

Set `VITE_API_URL=http://127.0.0.1:8000` in `frontend/.env`. The UI is a functional research console; charts and live data appear only when the API supplies real observations.

## Paper trading

Default virtual balance: 5 USDT. Create a paper order through `POST /api/paper-trading/orders`. Fees and slippage are charged in simulation. This application does not place real trades. Treat all scores as heuristic model scores, not probabilities or investment advice.

## Tests

```bash
pytest
```

## Architecture

- `backend/`: FastAPI routes, configuration, persistence, scanner and paper ledger.
- `agents/`: independent explainable rule-based analytical agents.
- `strategies/`: independently testable signal strategies.
- `risk/`: position sizing and portfolio guardrails.
- `backtesting/`: deterministic OHLCV backtest with fees/slippage.
- `market_data/`: DexScreener adapter with strict missing-data handling.
- `frontend/`: React + TypeScript + Tailwind dashboard.
- `docs/`: safety model and API notes.

## Limitations

Sentiment is explicitly unavailable unless a provider is configured; no social sentiment is invented. DexScreener pair endpoints are public and may omit fields. This first release is a tested foundation, not a claim of production certification or profitable strategies. Review rate limits, security, database migrations, observability, and provider terms before public deployment.
