"""Deviation 1 (logged in PREREG): is the chosen label a knife edge? L3 with cuts -10% and -20% under P1 (2 versions).
Also descriptive: LDS and DNS mean R by the chosen label's state, and the live-episode detail. Writes out/sens.json."""
import json

import numpy as np
import pandas as pd

import bc
import book
import pools

P = pools.build()
c = bc.btc_close()
base = book.run(P, "P0", None)
out = {"cuts": {}}
for cut in (-0.10, -0.15, -0.20):
    B = (c / c.shift(30) - 1 < cut).reindex(book.DAYS).fillna(False)
    r = book.run(P, "P1", B)
    out["cuts"][str(cut)] = {k: (round(r[k]["pct_1x"] - base[k]["pct_1x"], 2), round(r[k]["pct_2x"] - base[k]["pct_2x"], 2),
                                 r[k]["dd_1x"], r[k]["dd_2x"]) for k in ("design", "validation")}
F = json.loads((bc.OUT / "choice.json").read_text())["chosen"]
fast = book.LAB[F].astype(bool)
for k in ("lds", "dns"):
    x = P[k].copy()
    x["st"] = np.where(fast.reindex(x["day"]).fillna(False).to_numpy(bool), "bear", "not")
    x["sp"] = np.where(x["day"] < bc.CUT, "design", "validation")
    out[k] = {f"{sp} {st}": [int(len(g)), round(float(g["r1"].mean()), 3), round(float(g["r2"].mean()), 3)] for (sp, st), g in x.groupby(["sp", "st"])}
a, b = pd.Timestamp("2026-12-04", tz="UTC"), bc.LAST_DAY
sw = P["swing"]
lv = sw[(sw["day"] >= a) & (sw["day"] <= b)]
out["live_swing"] = {s: {"plans": int(len(g)), "fills": int(g["filled"].sum()), "open_at_end": int(g["open_end"].sum()),
                         "mean_R_fill": round(float(g.loc[g["filled"], "r1"].mean()), 3) if g["filled"].any() else None}
                     for s, g in lv.groupby("side")}
lf = sw[(sw["day"] >= pd.Timestamp("2026-11-13", tz="UTC")) & (sw["day"] <= b)]
out["fast_episode_swing"] = {s: {"plans": int(len(g)), "fills": int(g["filled"].sum()), "open_at_end": int(g["open_end"].sum()),
                                 "mean_R_fill": round(float(g.loc[g["filled"], "r1"].mean()), 3) if g["filled"].any() else None}
                             for s, g in lf.groupby("side")}
(bc.OUT / "sens.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
