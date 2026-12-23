from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any

@dataclass
class AgentResult:
    agent: str
    score: float | None
    evidence: list[str]
    warnings: list[str]
    timestamp: str
    status: str = "ok"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

def market_quality_agent(pair: dict[str, Any]) -> AgentResult:
    evidence, warnings = [], []
    liquidity = pair.get("liquidity_usd")
    volume = pair.get("volume_24h_usd")
    price = pair.get("price_usd")
    if price is not None:
        evidence.append("A USD price was supplied by the market-data provider.")
    else:
        warnings.append("Missing USD price; no directional score produced.")
    if liquidity is None:
        warnings.append("Liquidity is unavailable.")
    elif liquidity < 10_000:
        warnings.append("Low reported liquidity; simulated execution may be unrealistic.")
    else:
        evidence.append("Reported liquidity is at least 10,000 USD.")
    if volume is None:
        warnings.append("24-hour volume is unavailable.")
    elif volume > 0:
        evidence.append("Provider reports non-zero 24-hour volume.")
    score = None if price is None else max(0.0, min(100.0,
        (25 if liquidity is not None and liquidity >= 10_000 else 0) +
        (25 if volume is not None and volume > 0 else 0) +
        (25 if price > 0 else 0) +
        (25 if pair.get("pair_address") else 0)))
    return AgentResult("market_quality", score, evidence, warnings,
        datetime.now(timezone.utc).isoformat())
