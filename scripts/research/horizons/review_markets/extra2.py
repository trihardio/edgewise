"""Direction chances against a flat 50%, the one forecast behind "yields, 1 week", design coverage, and the design choice re-run for four spans."""
import json

import numpy as np
import pandas as pd

import score as s

print("C. Brier gain % of the model over: own base rate | flat 50% | the test years' own up share (hindsight); + = above noise")
for f in s.FAM:
    for sp, hs in s.H.items():
        o = pd.read_parquet(s.OUT / f"markets_test_{f}_{sp}.parquet").dropna(subset=["mod"])
        if len(o) < 100:
            continue
        u, days = (o.y > 0).astype(float), max(30, hs[f == "crypto"] * (1 if f == "crypto" else 1.4))
        g = []
        for ref in (o.base, .5, u.mean()):
            v = (ref - u) ** 2 - (o["mod"] - u) ** 2
            g.append(f"{100 * v.mean() / ((ref - u) ** 2).mean():.2f}{'+' if s.boot(o.date, v, days)[0] > 0 else ''}")
        print(f"  {f}:{sp} {' | '.join(g)}", end=";")
    print()
px, picks = s.prices(), json.loads((s.OUT / "markets_choice.json").read_text())
o = pd.read_parquet(s.OUT / "markets_test_rates_1w.parquet")
d = s.table(px, "rates", 5, 5)
d["mine"] = s.updown(d, 5, 5, 2013)[1]
j = o.merge(d[["key", "date", "mine"]], on=["key", "date"])
print("D. yields 1w rows where the call flips:", j[(j["mod"] > .5) != (j.mine > .5)][["key", "date", "y", "mod", "mine"]].to_string(index=False, header=False))
print("E. design-period coverage", {f"{f}:{sp}": round(100 * float(((q.y >= q.q0) & (q.y <= q.q4)).mean()), 1) for f, sp in
      (("equity", "1w"), ("equity", "1m"), ("equity", "3m"), ("equity", "1y"), ("equity", "3y"), ("rates", "1y"), ("fx", "1y"))
      for q in [pd.read_parquet(s.OUT / f"markets_design_{f}_{sp}.parquet")]})
MIX = [(a, b, r) for a in (0, .1, .2, .35, .5, .7, .9, 1) for b in (0, .15, .3, .5, .7, 1) for r in ("slow", "all") if a + b < 1 or (a + b == 1 and r == "slow")]
for f, sp in (("commodity", "1m"), ("commodity", "3m"), ("rates", "1w"), ("crypto", "1m")):
    h, step = s.H[sp][f == "crypto"], 10 if sp == "3m" else 5
    d = s.table(px, f, h, step)
    y1 = 2019 if f == "crypto" else 2012
    d = d[d.date.dt.year <= y1].reset_index(drop=True)
    d.loc[~(d.end <= f"{y1}-12-31"), "y"] = np.nan
    first = next(y for y in range(1975, y1 + 1) if ((d.end < f"{y}-01-01") & d.y.notna()).sum() >= 100)

    def L(mix, k):
        q = s.ranges(d, s.size(d, h, mix), h, step, k, first)
        ok = d.y.notna().to_numpy() & np.isfinite(q[:, 0])
        return s.loss(d.y.to_numpy()[ok], q[ok]).mean()
    a = sorted((L(m, 10), m, 10) for m in MIX)
    b = min([a[0]] + [(L(a[0][1], k), a[0][1], k) for k in (0, 40)] + [(L((0, 0, "none"), k), (0, 0, "none"), k) for k in (0, 10, 40)])
    print("F. design choice", f, sp, "mine", b[1:], "theirs", picks[f"{f}:{sp}"], "runner-up loss +%.2f%%" % (100 * (a[1][0] / a[0][0] - 1)), "versions", len(MIX) + 5, flush=True)
