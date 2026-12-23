from typing import Sequence

def ema(values: Sequence[float], period: int) -> list[float]:
    if period <= 0:
        raise ValueError("period must be positive")
    if len(values) < period:
        return []
    alpha = 2 / (period + 1)
    result = [sum(values[:period]) / period]
    for value in values[period:]:
        result.append(alpha * value + (1 - alpha) * result[-1])
    return result

def ema_cross_signal(closes: Sequence[float], fast: int = 9, slow: int = 21) -> str:
    if fast >= slow:
        raise ValueError("fast period must be smaller than slow period")
    fast_line, slow_line = ema(closes, fast), ema(closes, slow)
    if not fast_line or not slow_line:
        return "insufficient_data"
    # Align the EMA tails to the same latest observations.
    n = min(len(fast_line), len(slow_line))
    if fast_line[-1] > slow_line[-1]:
        return "bullish_bias"
    if fast_line[-1] < slow_line[-1]:
        return "bearish_bias"
    return "neutral"
