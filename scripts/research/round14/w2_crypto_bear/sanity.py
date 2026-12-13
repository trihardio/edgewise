"""Bar sanity on the universe the families trade (method item 2): by year, over coin-days ranked in pit_top100."""
from __future__ import annotations

import json

import pandas as pd

import common as C
import sim

coins = sim.build()
mem = json.loads((C.BV / "pit_top100.json").read_text())
union = sorted({s for v in mem.values() for s in v})
missing = [s for s in union if s not in coins]
rows = []
for sym, v in coins.items():
    d = v["d"]
    r = d[d["rank"].notna()]
    if not len(r):
        continue
    rows.append(pd.DataFrame({"year": r.index.year, "zero_vol": r["volume"] <= 0, "flat": r["high"] <= r["low"],
                              "zero_open": r["open"] <= 0, "no_perp": ~(r.index < sim.PERP_START) & ~r["member"] &
                              (r["nbar"] >= sim.MIN_BARS) & (r["volume"] > 0) & (r["high"] > r["low"]),
                              "young": r["nbar"] < sim.MIN_BARS, "member": r["member"],
                              "big_move": (r["close"] / r["prevc"] - 1).abs() > 0.5}))
a = pd.concat(rows)
t = a.groupby("year").agg(ranked=("member", "size"), member=("member", "sum"), zero_vol=("zero_vol", "sum"),
                          flat=("flat", "sum"), zero_open=("zero_open", "sum"), no_perp=("no_perp", "sum"),
                          young=("young", "sum"), moves_over_50pct=("big_move", "sum"))
# gaps inside segments are impossible by construction (> 5 days splits); count 2-5 day holes
holes = sum(int(((v["d"].index.to_series().diff().dt.days.between(2, 5))).sum()) for v in coins.values())
txt = (f"Union of pit_top100 members: {len(union)} pairs; with spot daily bars: {len(coins)}; missing files: "
       f"{len(missing)} {missing[:20]}\nHoles of 2-5 days inside listings: {holes}\n\n" + C.md(t.reset_index()))
(C.OUT / "sanity.md").write_text(txt + "\n")
print(txt[:3000])
