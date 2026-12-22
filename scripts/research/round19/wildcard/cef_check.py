from cef_map import *
s = yh.get("SPY", "us").adj.reindex(C.index).pct_change(fill_method=None); nr = na.pct_change(fill_method=None); pr = r
for lo, hi in ((2000, 2006), (2007, 2012), (2013, 2019), (2020, 2026)):
    m = (C.index.year >= lo) & (C.index.year <= hi); a = {k: nr[m].corrwith(s.shift(-k)[m]) for k in (-2, -1, 0, 1, 2)}; eq = a[0] > .5; early = (a[1] > .15).sum()
    print(lo, "equity funds", int(eq.sum()), {k: round(v[eq].median(), 3) for k, v in a.items()}, "funds whose NAV leads SPY by a day", int(early), list(a[1][a[1] > .15].index)[:8], "price", {k: round(pr[m].corrwith(s.shift(-k)[m])[eq].median(), 3) for k in (-1, 0, 1)})
d = (-q).where(ok); rk = F["dev60"].where(ok).rank(axis=1, pct=True) > .8; b = r.where(ok.shift(2, fill_value=False))
print("event path of top-fifth dev60, excess % per day after signal:", [round(100 * float((r.shift(-k).sub(r.shift(-k).where(ok).mean(axis=1), axis=0)).where(rk).stack().mean()), 3) for k in range(0, 16)])
print("same by year, day+2..+6 sum:", {y: round(100 * float(sum((r.shift(-k).sub(r.shift(-k).where(ok).mean(axis=1), axis=0)).where(rk).loc[str(y)].stack().mean() for k in range(2, 7))), 2) for y in range(2002, 2027)})
ov = (O * A / C) / A.shift(1) - 1; print("signal t, buy next OPEN: open->close day+1 excess", round(100 * float(((A / (O * A / C) - 1).shift(-1).sub((A / (O * A / C) - 1).shift(-1).where(ok).mean(axis=1), axis=0)).where(rk).stack().mean()), 3))
print("median dollar volume a day of eligible", usd.where(ok).median(axis=1).groupby(C.index.year).median().round(-4).astype(int).to_dict())
