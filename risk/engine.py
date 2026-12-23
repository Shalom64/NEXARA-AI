from dataclasses import dataclass

@dataclass(frozen=True)
class RiskDecision:
    allowed: bool
    position_usd: float
    reason: str

def assess_position(balance: float, requested_usd: float, max_fraction: float = 0.10,
                    min_trade_usd: float = 0.05, current_exposure_usd: float = 0.0,
                    max_total_exposure_fraction: float = 0.30) -> RiskDecision:
    if balance <= 0 or requested_usd <= 0 or current_exposure_usd < 0:
        return RiskDecision(False, 0.0, "Balance, request and exposure values are invalid.")
    if not 0 < max_fraction <= 1 or not 0 < max_total_exposure_fraction <= 1:
        return RiskDecision(False, 0.0, "Risk fractions must be in (0, 1].")
    equity = balance + current_exposure_usd
    remaining_exposure = equity * max_total_exposure_fraction - current_exposure_usd
    cap = min(balance * max_fraction, remaining_exposure, balance)
    if cap < min_trade_usd:
        return RiskDecision(False, 0.0, "Total portfolio exposure limit or minimum trade size blocks this order.")
    size = min(requested_usd, cap)
    if size < min_trade_usd:
        return RiskDecision(False, 0.0, "Position is below the configured minimum size.")
    return RiskDecision(True, round(size, 8), "Position is within per-trade and total-exposure limits.")
