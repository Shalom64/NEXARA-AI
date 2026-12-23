from agents.core import market_quality_agent
from agents.suite import run_agent_suite
from market_data.dexscreener import normalize_pair
from risk.engine import assess_position
from strategies.rules import ema, ema_cross_signal, mean_reversion_signal, rsi, volume_breakout_signal

def test_risk_caps_position_at_ten_percent():
    result = assess_position(5.0, 2.0)
    assert result.allowed and result.position_usd == 0.5

def test_risk_rejects_nonpositive_balance():
    assert not assess_position(0, 1).allowed

def test_ema_returns_empty_for_short_series():
    assert ema([1, 2], 3) == []

def test_ema_cross_has_insufficient_data():
    assert ema_cross_signal([1, 2, 3], 2, 4) == "insufficient_data"

def test_pair_normalizer_marks_missing_fields():
    normalized = normalize_pair({"baseToken": {"symbol": "ABC"}})
    assert normalized["data_quality"] == "incomplete"
    assert normalized["price_usd"] is None

def test_agent_does_not_invent_missing_price():
    result = market_quality_agent({"price_usd": None, "liquidity_usd": None})
    assert result.score is None
    assert any("Missing USD price" in warning for warning in result.warnings)

def test_agent_suite_returns_twelve_named_agents():
    results = run_agent_suite({"price_usd": 1, "liquidity_usd": 12000, "volume_24h_usd": 5000})
    assert len(results) == 12
    assert results[0]["agent"] == "market_research"
    assert results[8]["status"] == "unavailable"
    assert results[8]["score"] is None

def test_agent_suite_marks_missing_candles():
    results = run_agent_suite({"price_usd": None})
    trend = next(x for x in results if x["agent"] == "trend")
    assert trend["score"] is None
    assert trend["warnings"]

def test_rsi_returns_values_for_sufficient_history():
    values = rsi([float(x) for x in range(1, 20)], period=5)
    assert values and values[-1] == 100.0

def test_volume_breakout_requires_volume_and_price_confirmation():
    closes = [float(x) for x in range(1, 22)]
    volumes = [10.0] * 20 + [20.0]
    assert volume_breakout_signal(closes, volumes, lookback=20) == "bullish_breakout"

def test_mean_reversion_identifies_extreme_deviation():
    values = [1.0] * 19 + [10.0]
    assert mean_reversion_signal(values, lookback=20, z_threshold=2.0) == "overbought_watch"

def test_portfolio_exposure_limit_blocks_overexposure():
    result = assess_position(1.0, 0.5, current_exposure_usd=4.5)
    assert not result.allowed
    assert "exposure" in result.reason.lower()

def test_api_registers_scanner_agent_backtest_and_paper_routes():
    from backend.main import app
    paths = {route.path for route in app.routes}
    assert "/api/scanner/search" in paths
    assert "/api/agents/suite" in paths
    assert "/api/backtesting/ema" in paths
    assert "/api/paper-trading/orders" in paths
