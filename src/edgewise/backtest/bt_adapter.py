"""Run a YAML strategy through backtesting.py (https://kernc.github.io/backtesting.py/).

Use it for what backtesting.py is great at: the interactive HTML chart and `Backtest.optimize`.
The native engine (engine.py) stays the source of truth for R-multiples, lot sizes and gates.

Notes
- backtesting.py trades whole units; we run with a large notional cash and size as a fraction of
  equity, so % returns are right even for BTC. Lot sizes (IDX) are not enforced here.
- Commission is one rate per side: we use the average of buy/sell fees plus slippage.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import pandas as pd

from edgewise.strategies.spec import StrategySpec, build_signals, target_distance

ROOT = Path(__file__).resolve().parents[3]
NOTIONAL_CASH = 1_000_000_000


def run_backtestingpy(spec: StrategySpec, df: pd.DataFrame, symbol: str, costs, plot: bool = True,
                      optimize: dict[str, Any] | None = None) -> dict[str, Any]:
    try:
        from backtesting import Backtest, Strategy
    except ImportError as e:
        raise RuntimeError("backtesting.py not installed: run `make setup`") from e

    sig = build_signals(spec, df)
    data = pd.DataFrame({"Open": df["open"], "High": df["high"], "Low": df["low"], "Close": df["close"],
                         "Volume": df["volume"], "LongEntry": sig["long_entry"].astype(float),
                         "ShortEntry": sig["short_entry"].astype(float), "StopDist": sig["stop_dist"],
                         "ExitLong": pd.Series(sig["exit_long"], index=df.index).astype(float),
                         "ExitShort": pd.Series(sig["exit_short"], index=df.index).astype(float)})
    data.index = data.index.tz_convert(None) if data.index.tz is not None else data.index
    risk_pct = float(spec.risk.get("risk_per_trade_pct", 1.0)) / 100
    tgt = spec.exit.get("target", {"type": "rr", "value": 2})
    tstop = spec.exit.get("time_stop_bars")

    class YamlStrategy(Strategy):
        def init(self) -> None:
            pass

        def next(self) -> None:
            if self.position and tstop:
                for t in self.trades:
                    if len(self.data) - 1 - t.entry_bar >= int(tstop):
                        t.close()
            if self.position.is_long and self.data.ExitLong[-1] > 0:
                self.position.close()
            if self.position.is_short and self.data.ExitShort[-1] > 0:
                self.position.close()
            if self.position:
                return
            price, dist = float(self.data.Close[-1]), float(self.data.StopDist[-1])
            if not dist or math.isnan(dist) or dist <= 0:
                return
            frac = min(0.99, risk_pct * price / dist)
            tdist = target_distance(tgt, dist, price)
            try:
                if self.data.LongEntry[-1] > 0:
                    self.buy(size=frac, sl=price - dist, tp=price + tdist if tdist != float("inf") else None)
                elif self.data.ShortEntry[-1] > 0:
                    self.sell(size=frac, sl=price + dist, tp=price - tdist if tdist != float("inf") else None)
            except ValueError:
                pass  # gap made SL/TP invalid relative to the fill; skip like a missed trade

    commission = (costs.buy_fee_pct + costs.sell_fee_pct) / 200 + costs.slippage_bps / 10_000  # shortcut: IDX tick slippage (Costs.slip) not modelled in this chart adapter; engine.run is the reference
    bt = Backtest(data, YamlStrategy, cash=NOTIONAL_CASH, commission=commission,
                  exclusive_orders=True)
    stats = bt.run()
    out: dict[str, Any] = {"stats": stats, "html": None}
    if plot:
        html = ROOT / "data" / "results" / f"{spec.slug}-{symbol.replace(':', '-').replace('/', '')}.html"
        html.parent.mkdir(parents=True, exist_ok=True)
        bt.plot(filename=str(html), open_browser=False)
        out["html"] = str(html.relative_to(ROOT))
    return out
