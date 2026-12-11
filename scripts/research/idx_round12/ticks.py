"""IDX round 12 (2026-12-10, the lead's request): the six IDX daily strategies with one IDX tick of slippage a side.

The engine charges a flat 10 bps a side on IDX (`Costs.from_spec`; `slippage_ticks: 1` in config/markets.yaml is not
read). Here each plain trade of collect.py is repriced: the 10 bps on the entry and on the exit are replaced by one
tick of the price band (hunt.idx_tick) at that price. The exit price is rebuilt from the trade's net % (fees in), so
it is an approximation within a few basis points; partial exits are priced at the final exit. Fees unchanged.
Gates (config/risk.yaml) on entries 2018-2026 (the batches' window) and on all years, both cost models.

  .venv/bin/python scripts/research/idx_round12/ticks.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import idx_round6_harness as h6
from collect import OUT, STRATS

from edgewise.backtest import batch, montecarlo
from edgewise.screener.hunt import idx_tick

SLIP = 0.001


def tick_r(t: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    e, s = t["entry"].to_numpy(float), t["stop"].to_numpy(float)
    ex = e * (1 + t["pct"].to_numpy(float) / 100 + 0.004)        # gross exit price: net % plus the two fees
    tick = np.vectorize(idx_tick)
    extra = (tick(e / (1 + SLIP)) - SLIP * e) + (tick(ex) - SLIP * ex)  # per share, both sides
    r = t["r"].to_numpy(float) - extra / (e - s)
    pct = t["pct"].to_numpy(float) - 100 * extra / e
    return r, pct


def gates(t: pd.DataFrame, r: np.ndarray, pct: np.ndarray) -> dict:
    o = np.argsort(t["exit_time"].to_numpy())
    r, pct = r[o], pct[o]
    p = batch.pooled_stats(list(r))
    w, lo = r[r > 0], r[r <= 0]
    e, s = t["entry"].to_numpy(float)[o], t["stop"].to_numpy(float)[o]
    r2 = r - 0.006 * e / (e - s)
    recs = t.iloc[o][["symbol", "entry_time", "exit_time", "entry", "stop"]].assign(pct=pct).to_dict("records")
    d = batch.demo_account(recs, batch.IDX_EQUITY, 100, "idx") or {}
    out = {"n": len(r), "win": p["win_rate_pct"], "be_win": round(100 * -lo.mean() / (w.mean() - lo.mean()), 1),
           "exp": p["expectancy_r"], "pf": p["profit_factor"], "dd": -p["max_drawdown_pct"],
           "exp_2x": round(float(r2.mean()), 3), "mc_dd95": round(montecarlo.monte_carlo(pd.Series(r), 1.0)["dd95_pct"], 1),
           "demo": d.get("return_pct"), "demo_dd": d.get("max_drawdown_pct")}
    out["gates"] = bool(out["n"] >= 100 and (out["pf"] or 0) >= 1.3 and out["exp"] >= 0.15 and out["dd"] <= 25
                        and out["exp_2x"] > 0 and out["mc_dd95"] <= 35)
    return out


def main() -> None:
    t = pd.read_parquet(OUT / "trades.parquet")
    t = t[(t["x"] == "X0") & (t["reason"] != "end_of_data")]
    res = {}
    for s in STRATS:
        for lab, m in (("2018-2026", lambda q: q["entry_time"] >= h6.SPLIT), ("2009-2026", lambda q: q["entry_time"] > 0),
                       # the live scan lists only stocks trading Rp 1 bn a day (scan.IDX_MIN_VALUE): what can reach the bot
                       ("2018-2026 >= Rp 1 bn", lambda q: (q["entry_time"] >= h6.SPLIT) & (q["log_value20"] >= 9))):
            q = t[(t["strategy"] == s)]
            q = q[m(q)]
            rt, pt = tick_r(q)
            res[f"{s} {lab}"] = {"bps": gates(q, q["r"].to_numpy(float), q["pct"].to_numpy(float)), "tick": gates(q, rt, pt),
                                 "median_tick_bps": round(float(np.median([idx_tick(x) / x for x in q["entry"]]) * 1e4), 1)}
    (OUT / "ticks.json").write_text(json.dumps(res, indent=1))
    for k, v in res.items():
        b, tk = v["bps"], v["tick"]
        print(f"{k}: n {b['n']} | 10bps exp {b['exp']:+.3f} win {b['win']} pf {b['pf']} demo {b['demo']} gates {b['gates']}"
              f" | tick exp {tk['exp']:+.3f} win {tk['win']} pf {tk['pf']} demo {tk['demo']} dd {tk['dd']} gates {tk['gates']}"
              f" | median tick {v['median_tick_bps']} bps")


if __name__ == "__main__":
    main()
