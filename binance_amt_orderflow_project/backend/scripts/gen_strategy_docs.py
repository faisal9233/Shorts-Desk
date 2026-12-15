"""Regenerate docs/STRATEGIES.md from the strategy classes (single source of truth).

Run from backend/:  python scripts/gen_strategy_docs.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bamt.strategies.combiner import REGIME_PRIORITY  # noqa: E402
from bamt.strategies.library import all_strategy_docs  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "docs" / "STRATEGIES.md"

HEADER = """# Strategies

> Generated from the code by `backend/scripts/gen_strategy_docs.py`. Do not edit by hand.

Every strategy is **research only until it is validated** with the backtester on out-of-sample data.
No strategy in this project is claimed to be profitable. Each strategy reads only causal features (bar *t*
and earlier); orders are simulated or sent at the **next** bar.

Common to all strategies (`StrategyParams`):

* **Regime filter**: the strategy only fires in its `allowed_regimes` (defaults listed per strategy). In an
  `unclear` regime nothing trades.
* **Stops**: always set. Placed beyond the structural level plus `stop_atr_buffer x ATR`. Stops cannot be disabled.
* **Targets**: `target_mode = level` (the next AMT level) or `rr` (`rr_target x risk`). The trade is skipped if the
  reward:risk is below `min_rr`.
* **Sizing**: by the independent risk engine (fixed fractional risk per trade, multiplied by the regime risk
  multiplier, which is never above 1).
* **Max hold**: `max_holding_bars`. **Cooldown**: `cooldown_bars` after a trade on the same symbol.
* **Explanation**: every evaluation returns WHY LONG / WHY SHORT / WHY NO TRADE with each condition, its value
  and whether it passed.

"""


def main() -> None:
    parts = [HEADER]
    for d in all_strategy_docs():
        parts.append(f"## {d['name']} (`{d['key']}`)\n\n{d['description']}\n\n")
        parts.append(f"**Default regimes:** {', '.join(d['default_regimes'])}\n\n")
        for title, key in (("Entry", "entry_rules"), ("Exit", "exit_rules"), ("Invalidation", "invalidation_rules")):
            parts.append(f"**{title}**\n\n" + "".join(f"* {r}\n" for r in d[key]) + "\n")
        parts.append("**Parameters (defaults)**\n\n| Parameter | Default |\n|---|---|\n")
        parts.append("".join(f"| `{k}` | `{v}` |\n" for k, v in d["params"].items()) + "\n")
    parts.append("## Combination engine\n\n"
                 "Signals are never blindly combined. For each bar the combiner:\n\n"
                 "1. Returns NO TRADE when the regime is `unclear`.\n"
                 "2. Evaluates every enabled strategy; each applies its own regime filter.\n"
                 "3. Returns NO TRADE when one strategy wants LONG and another wants SHORT on the same bar.\n"
                 "4. Mode `best` (default): ranks signals by the regime's priority list, then confidence, then R:R, "
                 "and takes the first. Mode `consensus`: requires at least `min_agree` (default 2) strategies on "
                 "the same side; the highest-ranked one supplies stop and target.\n\n"
                 "Regime priority used by `best` mode:\n\n")
    for regime, keys in REGIME_PRIORITY.items():
        parts.append(f"* `{regime}`: {', '.join(keys)}\n")
    parts.append("\n## Comparison report\n\nWhen a backtest runs more than one strategy, the result contains "
                 "`strategy_comparison`: each strategy run on its own (same data, costs and risk rules) plus the "
                 "COMBINED row, with total trades, net profit, win rate, profit factor, max drawdown %, Sharpe, "
                 "expectancy and `statistically_meaningful` (false below 30 trades).\n")
    OUT.write_text("".join(parts))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
