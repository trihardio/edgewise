"""The three backtests of v0 on the DESIGN window (choose + check), every coin, point in time.

  python v0.py x1|x2
1. official engine / reconciled simulator: prove_x1.py (X1 15m vs W2 1m) and prove_x2.py (X2 walker vs engine).
2. every coin: trades, tables by liquidity tier, exchange, coin class, regime, year, side; per-coin CSV; demo account
   at 0.25% and 1% (halted per config/risk.yaml, and the no-halt figure beside it) on choose, check and design.
3. stress: 2x costs; both controls; 5,000-draw day-clustered Monte Carlo; without the best 3 coins / best 10 days.
Writes out/v0_<s>_*.parquet, out/v0_<s>.json, out/v0_<s>_tables.md.
"""
from __future__ import annotations

import json
import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import pandas as pd  # noqa: E402

import core  # noqa: E402
import lib  # noqa: E402
import params  # noqa: E402

OUT = lib.HERE / "out"


def tables(t: pd.DataFrame, t2: pd.DataFrame, path) -> None:
    md = []
    for by in ("slice", "tier", "exchange", "bybit_only", "dead", "cls", "regime", "year", "side", "why", "fund_src"):
        if by in t:
            md.append(f"### by {by}\n\n" + lib.md(core.group_table(t, by, t2)) + "\n")
    path.write_text("\n".join(md), encoding="utf-8")


def main(s: str) -> None:
    rows = core.coins()
    v = params.v0(s)
    run = core.run_x1 if s == "x1" else core.run_x2
    t = run(v, "design", rows=rows)
    t2 = run(v, "design", k=2.0, rows=rows)
    c = run(v, "design", rows=rows, controls=1)
    t.to_parquet(OUT / f"v0_{s}_design.parquet")
    t2.to_parquet(OUT / f"v0_{s}_design_2x.parquet")
    c.to_parquet(OUT / f"v0_{s}_design_ctl.parquet")
    tables(t, t2, OUT / f"v0_{s}_tables.md")
    core.per_coin(t, rows, s).to_csv(OUT / f"v0_{s}_per_coin_design.csv", index=False)
    res = {"coins_tested": int(len(rows)), "coins_traded": int(t["sym"].nunique())}
    for sl in ("choose", "check", "design"):
        g = t if sl == "design" else t[t["slice"] == sl]
        g2 = t2 if sl == "design" else t2[t2["slice"] == sl]
        sc = lib.score(g, s, sl)
        sc1 = lib.score(g, s, sl, risk=1.0)
        nh = lib.score(g, s, sl, halt=False)
        res[sl] = {"score_025": sc, "score_1": {k: sc1[k] for k in ("ret_yr", "dd", "taken", "halted")},
                   "nohalt_025": {k: nh[k] for k in ("ret_yr", "dd", "taken")},
                   "meanR_2x": round(float(g2["R"].mean()), 4) if len(g2) else None,
                   "score_2x": {k: lib.score(g2, s, sl)[k] for k in ("ret_yr", "dd")} if len(g2) else None}
    res["design_extra"] = {**lib.drop_best(t), "mc": lib.boot_day(t),
                           "ctl": {n: {"n": int((c.ctl == n).sum()), "meanR": round(float(c.loc[c.ctl == n, "R"].mean()), 4)}
                                   for n in ("ctl_random", "ctl_shift")} if not c.empty else {}}
    (OUT / f"v0_{s}.json").write_text(json.dumps(res, indent=1, default=str))
    d = res["design"]["score_025"]
    print(s, "design n", d["n"], "meanR", d["meanR"], "2x", res["design"]["meanR_2x"], "ret_yr", d["ret_yr"], "dd", d["dd"],
          "| choose", res["choose"]["score_025"]["ret_yr"], res["choose"]["score_025"]["dd"],
          "| check", res["check"]["score_025"]["ret_yr"], res["check"]["score_025"]["dd"],
          "| ctl", res["design_extra"]["ctl"], "| mc5", res["design_extra"]["mc"]["mean_r"][0])


if __name__ == "__main__":
    main(sys.argv[1])
