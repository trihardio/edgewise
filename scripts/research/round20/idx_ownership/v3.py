"""Quarter Opener chain with the fill at the volume-weighted price of the day instead of the open, 1x and 2x cost, the idle days in cash at nothing and at the policy rate less 1 point; and holding 5, 10, 15 or 20 names."""
import numpy as np, pandas as pd, lib, panel
from final_quarter import era, f
m, mv, gate, S = era(False); x = panel.load(["volume", "close"]); vw = (m["value"] / x["volume"].where(x["volume"] > 0)); bad = ((vw / x["close"] - 1).abs() > .4); print("odd day averages dropped", int(bad.sum().sum())); vw = (vw.where(~bad) * m["adj"]).where(m["traded"]); m2 = dict(m); m2["O"] = vw.where(vw.notna(), m["C"].where(m["traded"]))
pick = {2021: ("liq+mom", 10)} | {y: ("forbank+mom", 10) for y in range(2022, 2027)}            # the chain's own choices, out/final_quarter.txt
for nm, mm in (("open", m), ("day average", m2)):
    for c in (1., 2.):
        B = {s: lib.book(mm, S[s], n=n, every=400, start="2020-12-29", gate=gate(0), cost=c)[0] for s, n in set(pick.values())}; r = pd.concat([B[pick[y][0]].loc[str(y)] for y in pick]); print(nm, f"{c:.0f}x cost", f(r)); lib.log("check", f"v3 chain {nm} fill cost {c:g}", "chain choices of final_quarter", f(r)[:45])
        if c == 1: y = lib.stat(r)["yr"]; b = max(y, key=y.get); print("   without", b, lib.stat(r[r.index.year != b])["cagr"]); r.rename("ret").rename_axis("date").to_csv(panel.H / f"out/chain_{nm.replace(' ', '_')}.csv")
        if c == 2: y = lib.stat(r)["yr"]; b = max(y, key=y.get); print("   without", b, lib.stat(r[r.index.year != b])["cagr"])
for n in (5, 10, 15, 20, 30):
    r = lib.book(m2, S["forbank+mom"], n=n, every=400, start="2020-12-29", gate=gate(0))[0]["2021":]; print("day average fill, fixed rule,", n, "names", f(r)); lib.log("book", f"v3 n={n}", "day average fill", f(r)[:45])
for e in (1e7, 1e8, 1e9, 5e9): r = lib.book(m2, S["forbank+mom"], n=10, every=400, start="2020-12-29", gate=gate(0), eq0=e)[0]["2021":]; print(f"account Rp {e:g}", f(r)[:50])
