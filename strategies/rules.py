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

def rsi(values: Sequence[float], period: int = 14) -> list[float]:
    if period <= 0:
        raise ValueError("period must be positive")
    if len(values) <= period:
        return []
    changes = [values[i] - values[i-1] for i in range(1, len(values))]
    gains = [max(change, 0.0) for change in changes]
    losses = [max(-change, 0.0) for change in changes]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    result = [100.0 if avg_loss == 0 else 100 - 100/(1 + avg_gain/avg_loss)]
    for i in range(period, len(changes)):
        avg_gain = (avg_gain*(period-1) + gains[i]) / period
        avg_loss = (avg_loss*(period-1) + losses[i]) / period
        result.append(100.0 if avg_loss == 0 else 100 - 100/(1 + avg_gain/avg_loss))
    return result

def volume_breakout_signal(closes: Sequence[float], volumes: Sequence[float],
                           lookback: int = 20, volume_multiple: float = 1.5) -> str:
    if lookback <= 1 or volume_multiple <= 0:
        raise ValueError("lookback must exceed 1 and volume_multiple must be positive")
    if len(closes) <= lookback or len(volumes) <= lookback:
        return "insufficient_data"
    baseline = sum(volumes[-lookback-1:-1]) / lookback
    prior_high = max(closes[-lookback-1:-1])
    if baseline > 0 and volumes[-1] >= baseline*volume_multiple and closes[-1] > prior_high:
        return "bullish_breakout"
    return "no_breakout"

def mean_reversion_signal(values: Sequence[float], lookback: int = 20,
                          z_threshold: float = 2.0) -> str:
    if lookback <= 1 or z_threshold <= 0:
        raise ValueError("invalid mean-reversion parameters")
    if len(values) < lookback:
        return "insufficient_data"
    sample = list(values[-lookback:])
    mean = sum(sample)/lookback
    variance = sum((x-mean)**2 for x in sample)/lookback
    if variance == 0:
        return "neutral"
    z = (sample[-1]-mean)/(variance**0.5)
    if z <= -z_threshold:
        return "oversold_watch"
    if z >= z_threshold:
        return "overbought_watch"
    return "neutral"
