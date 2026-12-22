"""IPO age, first tradable day, splits, bonus/rights ex-days, dividends: event map on the exchange summaries."""
import pandas as pd, numpy as np, ix
m = ix.load(); C = m["C"]; D = C.index; tr = m["traded"]; ret = m["ret"]
first = {c: tr[c].values.argmax() for c in C if tr[c].any()}
ipo = {c: i for c, i in first.items() if i > 5}
print("IPOs", len(ipo), pd.Series([D[i].year for i in ipo.values()]).value_counts().sort_index().to_dict())
fd = pd.Series({c: C[c].iloc[i] / (m["prev"][c].iloc[i]) - 1 for c, i in ipo.items()}); print("first day vs offer price: mean %.1f%% median %.1f%% win %.0f%%, at ARA/locked %d" % (fd.mean() * 100, fd.median() * 100, (fd > 0).mean() * 100, sum(m["lock_up"][c].iloc[i] for c, i in ipo.items())))
print("first day by year", fd.groupby([D[ipo[c]].year for c in fd.index]).agg(["mean", "median", "count"]).round(3).to_dict("index"))
def ev(off, cond=lambda c, i: True): return pd.DataFrame([(c, D[i + off] + pd.Timedelta(hours=18)) for c, i in ipo.items() if i + off < len(D) and cond(c, i)], columns=["code", "t"])
for off in (0, 1, 2, 5, 10, 20, 40, 60, 120, 165, 185, 245): ix.show(f"IPO buy after day {off+1}", ix.study(m, ev(off), minval=5e8 if off > 20 else 0))
nl = lambda c, i: not m["lock_up"][c].iloc[i]
ix.show("IPO d1 not locked", ix.study(m, ev(0, nl), minval=0)); ix.show("IPO d1 closed below offer", ix.study(m, ev(0, lambda c, i: fd[c] < 0), minval=0)); ix.show("IPO d1 up not locked", ix.study(m, ev(0, lambda c, i: fd[c] > .05 and nl(c, i)), minval=0))
# split / rights / bonus: the exchange's reference price jumps
f = m["fac"].stack(); f = f[(f < .97) | (f > 1.1)].reset_index(); f.columns = ["d", "code", "fac"]; f = f[f.d > D[5]]
f["i"] = D.get_indexer(f.d); print("reference-price jumps", len(f), "splits(<=.55)", (f.fac <= .55).sum(), "rights .55-.97", ((f.fac > .55) & (f.fac < .97)).sum(), "reverse", (f.fac > 1.1).sum())
for n, q in (("split", f[f.fac <= .55]), ("rights/bonus", f[(f.fac > .55) & (f.fac < .97)]), ("reverse", f[f.fac > 1.1])):
    for off in (-11, -6, -1, 0, 5, 20): 
        z = q[(q.i + off >= 0) & (q.i + off < len(D))]; ix.show(f"{n} buy after ex{off:+d}", ix.study(m, pd.DataFrame(dict(code=z.code, t=D[z.i + off] + pd.Timedelta(hours=18))), minval=5e8))
