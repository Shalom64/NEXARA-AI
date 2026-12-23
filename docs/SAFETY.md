# Safety and operating boundaries

- This application is research and simulation software. It has no wallet integration, private-key storage, transaction signing, or live-order route.
- All orders are virtual. The default starting balance is 5 USDT; fees and adverse slippage are simulated.
- Agent scores are heuristic confidence/quality scores, not calibrated probabilities and not financial advice.
- Provider omissions remain null and are marked incomplete. Provider failures return explicit errors; the app must not synthesize prices, volume, liquidity, or sentiment.
- Public market data can be stale, manipulated, incomplete, or rate-limited. Thin liquidity and token contracts carry substantial risks.
- Never deploy with debug access exposed. Add authentication, rate limiting, migrations, monitoring, and a reviewed threat model before multi-user hosting.
