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

Optional: set `VITE_API_URL=http://127.0.0.1:8000` in `frontend/.env`. The dashboard includes a provider-backed token-pair scanner, a 12-agent transparent research snapshot, a paper-trade BUY ticket, a virtual balance view, and a paper-trade ledger. It does not yet include charting or historical candle ingestion. Set `CORS_ORIGINS` in `.env` when the frontend is served from a different origin.

## Android APK download

**[Download the latest NEXARA AI APK](https://github.com/Shalom64/NEXARA-AI/releases/download/android-latest/app-debug.apk)**

Android 10+ (API 29), ARMv7 32-bit and ARM64. Download, allow installation from your browser/files app when Android prompts, then install. This is a debug-signed sideload build, not a Play Store release. GitHub Actions updates this release asset after successful Android builds.

## Deploy the backend API

The APK does not contain the Python API server. Deploy it separately:

1. Open the [Render Blueprint deployment](https://render.com/deploy?repo=https://github.com/Shalom64/NEXARA-AI).
2. Sign in to Render, review the service settings, and create the web service.
3. Wait until Render reports the service as live, then copy its HTTPS service URL.
4. Open NEXARA AI → Connection Settings, paste the HTTPS URL, save, and tap Test connection.
5. When the app reports the backend online, use Scan market and Refresh account.

The included blueprint uses Render's free web-service tier and temporary SQLite storage under /tmp. It can sleep and its database can reset after restart or redeploy. It is suitable for trying live API access, **not durable paper-trade records**. For ongoing records, upgrade to persistent storage or managed PostgreSQL and configure DATABASE_URL. The backend must use HTTPS. CORS includes the Android app origin.

For another Docker host, set DATABASE_URL to persistent storage and CORS_ORIGINS=https://appassets.androidplatform.net (plus any web dashboard origins).

## Android APK

The Android project builds a sideloadable debug APK for Android 10+ (minSdk 29). The package includes the React dashboard and supports ARMv7 (32-bit) and ARM64 devices. GitHub Actions builds the APK on changes to the Android or frontend folders and publishes it as the `NEXARA-AI-Android-APK` workflow artifact. Open the repository's Actions tab, select the successful **Build Android APK** run, and download the artifact ZIP. Extract `app-debug.apk` and install it on the phone. Android may ask you to allow installation from that source. This is a debug-signed test build, not a Play Store release.

The APK does not bundle the Python API server. To enable live scanning and the virtual account, deploy this backend to a public HTTPS host with persistent storage, then open **Connection Settings** in the app, enter the backend base URL (for example, `https://your-api-host.example`), save it, and test the connection. Configure `CORS_ORIGINS` to include `https://appassets.androidplatform.net` and any web dashboard origins you use. Configure `DATABASE_URL` for persistent storage on the host; the default SQLite file may be ephemeral on some hosting plans. Do not expose credentials in the frontend or APK. Without a deployed backend, the app shell opens but live scanner and account requests remain unavailable.

## Pump.fun MCP + ChatGPT research

See [Pump.fun MCP + ChatGPT research integration](docs/PUMPFUN_CHATGPT_RESEARCH.md) for the official read-only MCP connection, account eligibility, API-key security, permitted research use, and the separation between Pump.fun social research and independently sourced historical candles. The Pump.fun MCP key is not part of the NEXARA backend, frontend, or APK.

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
- `frontend/`: React + TypeScript + Vite research workspace, market scanner, agent snapshot, and paper portfolio UI.
- `tests/`: focused unit tests.
- `docs/SAFETY.md`: operating boundaries and safety limitations.

## Docker

Copy `.env.example` to `.env`, then run `docker compose up --build`. SQLite data is stored in the named Docker volume.

## Limitations and roadmap

This is an early MVP, not a production-ready trading system. It does not yet implement the planned 12-agent suite, full strategy lab, historical backtesting, automated monitoring, sentiment analysis, or full portfolio analytics. No sentiment or missing market fields are fabricated. Scores are heuristic indicators, not calibrated probabilities or investment advice. Review provider terms, rate limits, security, database migrations, authentication, and observability before any public multi-user deployment. No profits are guaranteed.
