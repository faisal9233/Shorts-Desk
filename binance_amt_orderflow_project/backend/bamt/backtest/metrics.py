"""Performance metrics from a list of closed trades and an equity curve."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

MIN_MEANINGFUL_TRADES = 30


def _streaks(pnls: list[float]) -> tuple[int, int]:
    best_w = best_l = cur_w = cur_l = 0
    for p in pnls:
        if p > 0:
            cur_w += 1
            cur_l = 0
        else:
            cur_l += 1
            cur_w = 0
        best_w, best_l = max(best_w, cur_w), max(best_l, cur_l)
    return best_w, best_l


def equity_drawdown(equity: pd.Series) -> tuple[float, float]:
    if equity.empty:
        return 0.0, 0.0
    peak = equity.cummax()
    dd = peak - equity
    dd_pct = (dd / peak.replace(0, np.nan)).fillna(0)
    return float(dd.max()), float(dd_pct.max() * 100)


def daily_returns(curve: pd.DataFrame) -> pd.Series:
    if curve.empty:
        return pd.Series(dtype=float)
    s = curve.set_index(pd.to_datetime(curve["ts"], unit="ms", utc=True))["equity"]
    daily = s.resample("1D").last().dropna()
    return daily.pct_change().dropna()


def compute_metrics(trades: list[dict], curve: pd.DataFrame, initial_equity: float) -> dict:
    pnls = [t["pnl"] for t in trades]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p <= 0]
    gross_profit = float(sum(wins))
    gross_loss = float(-sum(losses))
    n = len(trades)
    rets = daily_returns(curve)
    sharpe = sortino = None
    if len(rets) >= 10 and rets.std(ddof=1) > 0:
        sharpe = float(rets.mean() / rets.std(ddof=1) * math.sqrt(365))
        downside = rets[rets < 0]
        dd_std = math.sqrt((downside ** 2).sum() / len(rets)) if len(downside) else 0.0
        sortino = float(rets.mean() / dd_std * math.sqrt(365)) if dd_std > 0 else None
    max_dd, max_dd_pct = equity_drawdown(curve["equity"]) if not curve.empty else (0.0, 0.0)
    best_w, best_l = _streaks(pnls)
    planned_rr = [t["planned_rr"] for t in trades if t.get("planned_rr")]
    r_mults = [t["r_multiple"] for t in trades if t.get("r_multiple") is not None]
    durations = [(t["exit_ts"] - t["entry_ts"]) / 60000 for t in trades]
    avg_win = float(np.mean(wins)) if wins else 0.0
    avg_loss = float(-np.mean(losses)) if losses else 0.0
    out = {
        "total_trades": n,
        "net_profit": gross_profit - gross_loss,
        "net_profit_pct": (gross_profit - gross_loss) / initial_equity * 100 if initial_equity else None,
        "gross_profit": gross_profit,
        "gross_loss": gross_loss,
        "win_rate": len(wins) / n * 100 if n else None,
        "profit_factor": gross_profit / gross_loss if gross_loss > 0 else (None if gross_profit == 0 else math.inf),
        "max_drawdown": max_dd,
        "max_drawdown_pct": max_dd_pct,
        "sharpe_ratio": sharpe,
        "sortino_ratio": sortino,
        "avg_planned_risk_reward": float(np.mean(planned_rr)) if planned_rr else None,
        "avg_win_loss_ratio": avg_win / avg_loss if avg_loss > 0 else None,
        "avg_r_multiple": float(np.mean(r_mults)) if r_mults else None,
        "avg_trade_duration_min": float(np.mean(durations)) if durations else None,
        "expectancy": float(np.mean(pnls)) if pnls else None,
        "expectancy_r": float(np.mean(r_mults)) if r_mults else None,
        "max_consecutive_wins": best_w,
        "max_consecutive_losses": best_l,
        "total_fees": float(sum(t.get("fees", 0) for t in trades)),
        "total_funding": float(sum(t.get("funding", 0) for t in trades)),
        "trading_days": int(len(rets) + 1) if len(rets) else 0,
    }
    warnings = []
    if n < MIN_MEANINGFUL_TRADES:
        warnings.append(f"Only {n} trades: too few to draw conclusions about profitability "
                        f"(need at least {MIN_MEANINGFUL_TRADES}, ideally hundreds).")
    if sharpe is None:
        warnings.append("Sharpe/Sortino not computed: fewer than 10 daily returns or zero variance.")
    out["warnings"] = warnings
    out["statistically_meaningful"] = n >= MIN_MEANINGFUL_TRADES
    return _json_safe(out)


def _json_safe(d: dict) -> dict:
    for k, v in d.items():
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            d[k] = None if math.isnan(v) else "inf"
    return d
