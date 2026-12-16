# Risk engine

`backend/bamt/risk.py` is independent of the strategies. A strategy can only *propose* a trade. The risk engine
approves or rejects it and computes the size. Both live trading and the backtester use it.

## Defaults (conservative) and hard caps

| Setting | Default | Allowed range |
|---|---|---|
| Risk per trade | 0.5% of equity | (0, **2%**] |
| Max leverage | 3x | [1, **10x**]. Never raised automatically. |
| Max open positions | 1 | [1, **5**] |
| Max daily loss | 2% | (0, 20%] → halts entries for the day |
| Max drawdown from peak | 10% | (0, 50%] → halts entries until a **manual reset** |
| Max consecutive losses | 3 | [1, 20] → halts entries until the next day or a manual reset |
| Max trades per day | 6 | |
| Cooldown after a loss | 30 min | |
| Stop-loss required | always | Cannot be disabled |
| Take-profit required | yes | |
| Min reward:risk | 1.2 | |
| Max data staleness | 30 s | |
| Max consecutive API failures | 3 | |
| Volatile-regime size multiplier | 0.5 | ≤ 1. Multipliers can only reduce size. |
| Flatten on emergency stop | yes | |

## Entry checks (all must pass; each one is reported)

`stop_loss_present`, `take_profit_present`, `stop_on_correct_side`, `min_risk_reward`, no existing position in the
symbol (`no_existing_position_in_symbol`: **no pyramiding or averaging down**), `max_open_positions`, `max_trades_per_day`, `max_daily_loss`,
`max_drawdown`, `max_consecutive_losses`, `loss_cooldown`, `market_data_fresh`, `exchange_connection_healthy`,
`regime_tradeable` (not `unclear`), `position_size_valid` (exchange min qty, min notional and step size) and the
leverage required ≤ the max leverage. The emergency stop blocks everything.

## Position sizing

```
risk_amount = equity × risk_pct × regime_multiplier (≤ 1)
qty         = risk_amount / |entry − stop|               rounded DOWN to the lot step
notional    = qty × entry   (capped at equity × max_leverage × max_notional_pct_of_equity/100; also exchange max qty)
```

If the rounded quantity is below the exchange minimum or the minimum notional, the trade is **rejected**. It is
never rounded up.

## What the system never does

* Martingale, or increasing size after losses
* Averaging down or adding to an open position
* Raising leverage automatically
* Removing or widening a stop-loss
* Trading in an `unclear` regime

## Halts and the emergency stop

Halts (daily loss, drawdown, consecutive losses, API failures) block new entries and are recorded in `risk_events`.
Existing positions keep their exchange-side protection. The **emergency stop** (dashboard button,
`POST /api/bot/emergency-stop`, or an automatic trigger on an unknown order status) blocks entries, cancels open
orders and, by default, flattens every position on the configured symbols with reduce-only market orders. It stays
latched until you clear it.
