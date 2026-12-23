"""Rule-based agents. Every score is a heuristic quality score, never a probability."""
from datetime import datetime, timezone
from typing import Any
from agents.core import AgentResult, market_quality_agent

def _result(name: str, score: float | None, evidence=None, warnings=None, status="ok"):
    return AgentResult(name, score, evidence or [], warnings or [],
        datetime.now(timezone.utc).isoformat(), status)

def _num(value):
    try:
        n=float(value)
        return n if n >= 0 and n == n else None
    except (TypeError,ValueError):
        return None

def run_agent_suite(pair: dict[str, Any], candles: list[dict[str, Any]] | None = None,
                    portfolio: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    candles = candles or []
    liquidity=_num(pair.get("liquidity_usd")); volume=_num(pair.get("volume_24h_usd"))
    price=_num(pair.get("price_usd"))
    closes=[_num(c.get("close")) for c in candles]
    closes=[v for v in closes if v is not None and v > 0]
    vols=[_num(c.get("volume")) for c in candles]
    vols=[v for v in vols if v is not None]
    returns=[(closes[i]/closes[i-1]-1) for i in range(1,len(closes)) if closes[i-1] > 0]
    positive=sum(r>0 for r in returns); negative=sum(r<0 for r in returns)
    trend = 50.0 if len(closes)<2 else (75.0 if closes[-1]>closes[0] else 25.0)
    momentum = None if not returns else max(0,min(100,50+returns[-1]*1000))
    vol_score = None if len(returns)<2 else max(0,min(100,100-(sum(abs(r) for r in returns)/len(returns))*1000))
    volume_score = None if len(vols)<2 or sum(vols[:-1])<=0 else max(0,min(100,(vols[-1]/(sum(vols[:-1])/len(vols[:-1])))*25))
    liquidity_score = None if liquidity is None else max(0,min(100,liquidity/1000))
    results = [
      _result("market_research",None,[],["No fundamental/project metadata provider is configured.","Token narratives and team claims are not inferred."],"unavailable"),
      _result("trend",trend if len(closes)>=2 else None,["Trend compares first and latest supplied closes."] if len(closes)>=2 else [],["Historical candles not supplied."] if len(closes)<2 else []),
      _result("technical",None if len(closes)<3 else (75.0 if closes[-1]>closes[-2] else 25.0),["Latest close compared with prior close."] if len(closes)>=3 else [],["At least three candles are required."] if len(closes)<3 else []),
      _result("momentum",momentum,["Latest close-to-close return converted to a bounded heuristic score."] if momentum is not None else [],["Historical candles unavailable."] if momentum is None else []),
      _result("volume",volume_score,["Latest candle volume compared with prior-candle average."] if volume_score is not None else [],["Insufficient candle-volume history."] if volume_score is None else []),
      _result("liquidity",liquidity_score,["Reported USD liquidity scaled against a 100,000 USD reference."] if liquidity_score is not None else [],["Provider did not report liquidity."] if liquidity_score is None else []),
      _result("volatility",vol_score,["Volatility proxy uses mean absolute close-to-close return."] if vol_score is not None else [],["At least three valid closes are required."] if vol_score is None else []),
      _result("market_quality",market_quality_agent(pair).score,market_quality_agent(pair).evidence,market_quality_agent(pair).warnings),
      _result("sentiment",None,[],["Sentiment provider is not configured; sentiment is unavailable."],"unavailable"),
      _result("risk",None,[],["Risk sizing requires account equity, exposure and stop-distance inputs; no trade approval is inferred."]),
      _result("strategy_evaluation",None,[],["No strategy backtest results were supplied."]),
      _result("portfolio_monitor",None,[],["Portfolio state was not supplied."] if portfolio is None else ["Portfolio monitoring is informational only; verify positions and risk limits."])
    ]
    return [r.to_dict() for r in results]
