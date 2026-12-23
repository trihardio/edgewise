"""Odd-lot tenders without the results documents (www.sec.gov refuses a nameless reader): buy 99 shares at the close after the offer is filed, sell in the MARKET around the end of the offer. An odd-lot holder gets the tender price instead, which is at or above that market price, so this is the low case."""
from deals import *
x = pd.read_parquet(D / "odd_hits.parquet"); x["fd"] = pd.to_datetime(x.fd); o = x[(x.k == "odd") & (x.form == "SC TO-I")].drop_duplicates("an").sort_values("fd")
key = {str(k).lstrip("0"): j for k, j in col.items()}; o["j"] = o.cik.astype(str).str.lstrip("0").map(key); print("offers", len(o), "in the price panel", o.j.notna().sum(), "last day of the panel", days[-1]); o = o.dropna(subset=["j"]); o = o[o.groupby("j").fd.diff().dt.days.fillna(999) > 40]
from yh import *
rows = []
for q in o.itertuples():
    j = int(q.j); i = int(np.searchsorted(days, np.datetime64(q.fd.date()), side="right"))
    if i < 25 or i > T - 45: continue
    p1 = float(P[i, j]); a = np.asarray(R[i - 1:i + 45, j], "f8"); 
    if not np.isfinite(p1) or np.isfinite(a).sum() < 10: continue
    c = np.cumsum(np.log1p(np.nan_to_num(a))); s = lambda u, v: np.exp(c[v + 1] - c[u + 1]) - 1
    rows.append(dict(name=q.name[:34], y=q.fd.year, d=days[i], p1=p1, dv=float(np.nanmedian(np.asarray(DV[max(0, i - 25):i, j], "f8"))), to10=s(0, 10), to17=s(0, 17), to19=s(0, 19), to25=s(0, 25), to40=s(0, 40)))
r = pd.DataFrame(rows); r.to_parquet(D / "odd_px.parquet"); print("events", len(r), "names", r.name.nunique(), r.groupby("y").size().to_dict())
def ln(n, g): print(f"{n:30} n {len(g):4}", " ".join(f"{k} {100*g[k].mean():5.2f}% (med {100*g[k].median():5.2f} t{g[k].mean()/g[k].std()*len(g)**.5:4.1f})" for k in ("to10", "to17", "to19", "to25", "to40")))
ln("all", r); ln("price 9.4 to 10.8 (shell-like)", r[r.p1.between(9.4, 10.8)]); z = r[~r.p1.between(9.4, 10.8)]; ln("others", z)
for a, b in ((2010, 2014), (2015, 2019), (2020, 2026)): ln(f"others {a}-{b}", z[z.y.between(a, b)])
print("others: worst to19 %.0f%% win %.0f%% dollars an offer %.0f on %.0f" % (100 * z.to19.min(), 100 * (z.to19 > 0).mean(), (99 * z.p1 * z.to19).mean(), (99 * z.p1).mean()))
