from typing import Any

def _ema(values: list[float], period: int) -> list[float]:
    alpha=2/(period+1)
    result=[values[0]]
    for value in values[1:]:
        result.append(alpha*value+(1-alpha)*result[-1])
    return result

def run_ema_backtest(candles: list[dict[str, Any]], fast: int=9, slow: int=21,
                     starting_balance: float=5.0, position_fraction: float=0.10,
                     fee_bps: float=10.0, slippage_bps: float=20.0) -> dict[str, Any]:
    if fast<=0 or slow<=fast: raise ValueError("Require 0 < fast < slow.")
    if starting_balance<=0 or not 0<position_fraction<=1: raise ValueError("Invalid balance or position fraction.")
    if fee_bps<0 or slippage_bps<0: raise ValueError("Costs cannot be negative.")
    bars=[]
    for row in candles:
        try:
            o=float(row["open"]); c=float(row["close"])
            if o>0 and c>0: bars.append({"open":o,"close":c})
        except (KeyError,TypeError,ValueError): continue
    if len(bars)<slow+2:
        return {"status":"insufficient_data","trades":[],"equity_curve":[],"metrics":{}}
    closes=[b["close"] for b in bars]
    fline=_ema(closes,fast); sline=_ema(closes,slow)
    cash=starting_balance; quantity=0.0; entry_cost=0.0; entry_price=0.0
    trades=[]; equity=[]
    fee=fee_bps/10000; slip=slippage_bps/10000
    for i,bar in enumerate(bars):
        if i>0 and i<len(bars)-1:
            up=fline[i-1]<=sline[i-1] and fline[i]>sline[i]
            down=fline[i-1]>=sline[i-1] and fline[i]<sline[i]
            fill=bars[i+1]["open"]
            if quantity==0 and up:
                notional=min(cash,starting_balance*position_fraction)
                buy_price=fill*(1+slip)
                cost=notional*(1+fee)
                if cost<=cash and notional>0:
                    quantity=notional/buy_price; cash-=cost
                    entry_cost=cost; entry_price=buy_price
            elif quantity>0 and down:
                sell_price=fill*(1-slip); proceeds=quantity*sell_price*(1-fee)
                pnl=proceeds-entry_cost
                trades.append({"entry_price":entry_price,"exit_price":sell_price,
                    "quantity":quantity,"net_pnl_usd":pnl,"return_pct":pnl/entry_cost*100})
                cash+=proceeds; quantity=0; entry_cost=0; entry_price=0
        equity.append(cash+quantity*bar["close"])
    if quantity>0:
        sell_price=bars[-1]["close"]*(1-slip); proceeds=quantity*sell_price*(1-fee)
        pnl=proceeds-entry_cost
        trades.append({"entry_price":entry_price,"exit_price":sell_price,
            "quantity":quantity,"net_pnl_usd":pnl,"return_pct":pnl/entry_cost*100})
        cash+=proceeds; quantity=0
        equity[-1]=cash
    wins=sum(t["net_pnl_usd"]>0 for t in trades)
    gross_profit=sum(t["net_pnl_usd"] for t in trades if t["net_pnl_usd"]>0)
    gross_loss=abs(sum(t["net_pnl_usd"] for t in trades if t["net_pnl_usd"]<0))
    peak=starting_balance; drawdown=0.0
    for value in equity:
        peak=max(peak,value)
        if peak>0: drawdown=max(drawdown,(peak-value)/peak*100)
    final_balance=cash
    return {"status":"ok","trades":trades,"equity_curve":equity,
        "metrics":{"starting_balance":starting_balance,"final_balance":final_balance,
        "net_pnl":final_balance-starting_balance,
        "return_pct":(final_balance/starting_balance-1)*100,
        "trade_count":len(trades),"win_rate_pct":(wins/len(trades)*100 if trades else 0.0),
        "profit_factor":(gross_profit/gross_loss if gross_loss else None),
        "max_drawdown_pct":drawdown,"fee_bps_per_side":fee_bps,
        "slippage_bps_per_side":slippage_bps}}
