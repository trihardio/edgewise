"""Odd-lot rights: buy 99 shares at the close after the offer is filed, tender them (odd lots are not cut back), receive the final price. Offers with no result document are sold at the market 30 sessions later."""
from deals import *
e = pd.read_parquet(D / "odd_events.parquet"); print("offers", len(e), "names", e.cik.nunique()); key = {str(k).lstrip("0"): j for k, j in col.items()}; e["j"] = e.cik.astype(str).str.lstrip("0").map(key); print("in the price panel", e.j.notna().sum()); e = e.dropna(subset=["j"]); rows = []
num = lambda s: float(str(s).replace(",", "").rstrip(".")) if s is not None and s == s else np.nan
for q in e.itertuples():
    j = int(q.j); i = int(np.searchsorted(days, np.datetime64(q.d0.date()), side="right"))
    if i >= T - 2 or i < 5: continue
    w = np.asarray(P[i:i + 4, j]); k = np.flatnonzero(np.isfinite(w))
    if not len(k): continue
    i += k[0]; p1 = float(P[i, j]); px = num(q.px); f = int(np.searchsorted(days, np.datetime64(q.dfin.date()))) if q.dfin == q.dfin else min(T - 1, i + 30); r = np.asarray(R[i + 1:f + 1, j]).astype("f8"); mk = np.prod(1 + np.nan_to_num(r)) - 1; before = np.asarray(P[max(0, f - 6):f + 1, j]); before = before[np.isfinite(before)]; near = before[-1] if len(before) else np.nan
    fac = 1.
    if px == px and near == near:                                   # Yahoo closes are adjusted for later splits, the offer price is not
        z = px / near; fac = min((1, 2, 3, 1.5, 4, 5, 10, 20, .5, .2, .1, 1 / 15, 1 / 20, 1 / 25, 1 / 30), key=lambda s: abs(np.log(z / s)))
    rows.append(dict(name=q.name[:38], d0=q.d0, y=q.d0.year, j=j, p1=p1 * fac, px=px, mk=mk, days=f - i, fac=fac, near=near * fac, ret=px / (p1 * fac) - 1, src=SRC[j]))
x = pd.DataFrame(rows); x.to_parquet(D / "odd_rows.parquet"); a = x[x.px.notna()]; bad = (a.px / a.near - 1).abs() > .25; print("events", len(x), "with a price", len(a), "price does not fit the chart (left out)", int(bad.sum())); print(a[bad][["name", "d0", "p1", "px", "near"]].head(12).to_string()); a = a[~bad]; no = x[x.px.isna()]
def line(n, g, c="ret"): r = g[c] - .0015; print(f"{n:34} n {len(g):4} mean {100*r.mean():5.2f}% median {100*r.median():5.2f}% win {100*(r>0).mean():3.0f}% worst {100*r.min():5.1f}% t {r.mean()/r.std()*len(r)**.5:4.1f} | market sale {100*g.mk.mean():5.2f}% | sessions {g.days.median():.0f} | dollars each {(99*g.p1*r).mean():.0f} on {(99*g.p1).mean():.0f}")
line("tendered, all", a); line("no result found, sold at 30d", no, "mk")
for b, c in ((2010, 2014), (2015, 2019), (2020, 2022), (2023, 2026)): line(f"tendered {b}-{c}", a[a.y.between(b, c)])
line("SPAC-size price $9.5 to $11", a[a.p1.between(9.5, 11)]); line("others", a[~a.p1.between(9.5, 11)])
x["r"] = np.where(x.px.notna() & ((x.px / x.near - 1).abs() < .25), x.ret, x.mk) - .0015; x["usd"] = 99 * x.p1 * x.r; print("everything together, dollars a year on 99 shares:", x.groupby("y").usd.sum().round().astype(int).to_dict(), "events", x.groupby("y").size().to_dict())
print("if 15% of the proceeds is withheld: mean %.1f%%" % (100 * ((a.px * .85) / a.p1 - 1).mean()))
