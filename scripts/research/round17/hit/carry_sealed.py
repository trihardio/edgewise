"""The one read of FREEZE_carry.md: primary, 2x cost, secondary, by year."""
import pandas as pd

import carry_book as B

f = B.HERE / "carry_sealed.txt"
assert (B.HERE / "FREEZE_carry.md").exists() and not f.exists(), "read once"
a, b = B.WIN["sealed"]
D = B.C.load(B.U(b))
d, tr = B.run(D, a, b)
d.to_csv(B.HERE / "carry_sealed_days.csv")
tr.to_csv(B.HERE / "carry_sealed_trades.csv", index=False)
d2, t2 = B.run(D, a, b, hi=.001)
L = [B.line("PRIMARY", d, tr), B.line("PRIMARY 2x cost", *B.run(D, a, b, k=2.0)), B.line("secondary >0.10%", d2, t2), B.line("secondary 2x", *B.run(D, a, b, hi=.001, k=2.0))]
for nm, dd, t in (("primary", d, tr), ("secondary", d2, t2)):
    for y, g in dd.groupby(dd.index.year):
        h, w = g[g.n > 0].ret, t.net[t.t.dt.year == y]
        L.append(f"  {nm} {y}: {g.ret.sum()*100:+.2f}%  green days {(h > 0).mean()*100:.0f}%  worst day {g.ret.min()*100:+.2f}%  pairs {g.n.mean():.0f}  trades {len(w)}, win {(w > 0).mean()*100:.0f}%")
f.write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
