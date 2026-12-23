import pytest
from backtesting.engine import run_ema_backtest

def test_backtest_requires_valid_periods():
    with pytest.raises(ValueError):
        run_ema_backtest([], fast=21, slow=9)

def test_backtest_returns_insufficient_data_for_short_history():
    result=run_ema_backtest([{"open":1,"close":1.1} for _ in range(5)],fast=2,slow=4)
    assert result["status"]=="insufficient_data"

def test_backtest_reports_cost_assumptions_and_metrics():
    prices=[10,9,8,9,10,11,12,11,10,9,8,9,10,11,12,13,12,11,10,9,8,9,10,11,12]
    bars=[{"open":p,"close":p} for p in prices]
    result=run_ema_backtest(bars,fast=2,slow=4)
    assert result["status"]=="ok"
    assert result["metrics"]["starting_balance"]==5
    assert result["metrics"]["fee_bps_per_side"]==10
    assert "max_drawdown_pct" in result["metrics"]
