from dataclasses import dataclass

@dataclass(frozen=True)
class RiskDecision:
    allowed: bool
    position_usd: float
    reason: str

def assess_position(balance: float, requested_usd: float, max_fraction: float = 0.10,
                    min_trade_usd: float = 0.50) -> RiskDecision:
    if balance <= 0 or requested_usd <= 0:
        return RiskDecision(False, 0.0, "Balance and requested size must be positive.")
    if not 0 < max_fraction <= 1:
        return RiskDecision(False, 0.0, "max_fraction must be in (0, 1].")
    cap = balance * max_fraction
    size = min(requested_usd, cap, balance)
    if size < min_trade_usd:
        return RiskDecision(False, 0.0, "Position is below the configured minimum size.")
    return RiskDecision(True, round(size, 8), "Position is within the per-trade exposure cap.")
