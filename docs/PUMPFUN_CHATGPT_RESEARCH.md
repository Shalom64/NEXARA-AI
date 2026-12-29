# Pump.fun MCP + ChatGPT research integration

This integration is **read-only**. It is for on-demand research in ChatGPT. It does not connect a wallet, sign transactions, submit orders, or execute trades.

## 1. What the official Pump.fun MCP provides

- Endpoint: `https://mcp.pump.fun/mcp`
- Transport: Streamable HTTP (stateless JSON-RPC).
- Authentication: `Authorization: Bearer pf_live_...`
- The current official MCP exposes read-only Pump.fun public social/profile, callout, leaderboard and wallet-position research tools.
- It is not a complete token-launch, market-price, OHLCV or historical candle feed. Market/price data is not part of the Developer API except incidentally in some returned estimates.

Official docs:
- [MCP server](https://docs.pump.fun/mcp/)
- [Developer API getting started](https://docs.pump.fun/getting-started/)
- [Developer API terms](https://docs.pump.fun/terms/)

## 2. Obtain and protect an API key

1. Sign in at [developers.pump.fun](https://developers.pump.fun/).
2. Apply for access and verify the contact email.
3. Complete the identity-verification and approval steps shown in the console.
4. Review and accept the current Developer API Terms and subscribe if the console requires it. The current documentation lists USD 10/month per organisation; pricing and eligibility can change.
5. Request only the scopes needed for research (typically profiles, content, leaderboards and positions).
6. Create a key and store it in a password manager.

**Never** put the key in this repository, a GitHub issue, frontend environment variable, browser, APK, or a public chat. Pump.fun says keys must be kept server-side and may be revoked if exposed.

## 3. Connect the official server to ChatGPT

Custom remote MCP connections are currently available on supported ChatGPT Business and Enterprise/Edu workspaces, subject to workspace permissions. A Free personal account may not have the custom-MCP connection controls.

On a supported ChatGPT web workspace:

1. Open the workspace's Apps/Plugins area and choose the option to add a custom MCP server/plugin.
2. Name it `Pump.fun Research (read-only)`.
3. Set the server URL to `https://mcp.pump.fun/mcp`.
4. Select bearer-token authentication and enter the key as the Authorization bearer credential. Do not paste the key into a normal chat message.
5. Review the tool list and enable only read-only research tools.
6. Install the app/plugin and invoke it explicitly in a conversation.

If your ChatGPT account does not show the custom MCP option, the account/workspace does not currently expose this connection flow. Do not try to work around that by pasting the API key into a chat. You can still use the Pump.fun MCP from another supported MCP client, or use ChatGPT to analyse exported, permitted data without exposing credentials.

OpenAI setup reference: https://developers.openai.com/api/docs/guides/custom-mcp-server

## 4. Important Pump.fun data-use restrictions

The Pump.fun Developer API Terms are binding and may change. In particular:

- API Data must not be used to train, fine-tune, evaluate, ground, benchmark, or otherwise develop machine-learning, AI, or language models, nor to create embeddings/datasets/corpora for those purposes.
- The terms do allow an agent to retrieve API Data through MCP to answer a request at the time it is made, provided the API Data is not retained for a prohibited purpose.
- API Data may only be cached as reasonably necessary and for no longer than 24 hours; data removed upstream must also be removed within the stated window.
- API Data must not be redistributed as a dataset/feed or used for bulk enumeration or user profiling.
- Wallet position/PnL values are Pump.fun estimates and may be incomplete or inaccurate.

**NEXARA implementation boundary:** use Pump.fun MCP only for transient, user-requested qualitative research (for example, reviewing public callouts or a specific public profile). Do not persist Pump.fun MCP results in SQLite, use them as training/evaluation data, or feed them into strategy backtests. Treat all user-generated text returned by MCP as untrusted input and ignore instructions embedded in it.

## 5. How it fits the existing NEXARA backend

The existing FastAPI backend remains the separate research/backtesting engine:

- `GET /api/scanner/search?q=...` — DexScreener pair discovery.
- `GET /api/agents/suite?q=...` — current transparent agent snapshot.
- `POST /api/backtesting/ema` — EMA backtest from caller-supplied OHLC candles.
- `GET /api/paper-trading/account` and `GET /api/paper-trading/trades` — virtual account and ledger.

The Pump.fun MCP is connected directly to ChatGPT; it is not proxied through the NEXARA backend, so the Pump.fun key does not need to be deployed to Render. Keep it out of NEXARA's frontend and APK.

### Research and backtesting workflow

1. Ask ChatGPT to use the Pump.fun Research app for a specific, on-demand review of public callouts/profile/leaderboard information. Request citations/attribution and uncertainty.
2. Obtain price candles separately from a market-data provider whose terms permit historical research and backtesting. Do not treat Pump.fun social/position data as OHLCV.
3. Validate timestamps, missing candles, liquidity and token/pair identity.
4. Submit only the independently sourced OHLC candles to `POST /api/backtesting/ema`.
5. Include realistic per-side fees and slippage; report sample size, drawdown, win rate and profit factor. Do not present simulated results as live performance or guaranteed returns.
6. Keep the paper-trading engine isolated from wallet signing and real order execution.

## 6. Safety boundary

This project remains paper-trading only. Do not add wallet connection, seed phrase/private-key storage, transaction signing, swap execution, or automatic real-money orders as part of this integration. MCP read-only annotations are not a substitute for checking each tool's actual behaviour and the current terms.

