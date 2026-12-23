"""Equally fair ways to build the same rule: which fee, how the forward return of a filing is measured. Each runs its own type choice, 21 books and chain."""
from book import *
import sys, json
a = Y0[2015]; m = pd.read_parquet(HH / "meas2.parquet"); c = pd.read_parquet(HH / "meas_c.parquet"); m["rc"], m["gc"] = c.r63.values, c.g63.values; assert (c.i.values == m.i.values).all() and (c.k.values == m.k.values).all()
cI = np.r_[0, np.cumsum(np.log1p(IW))]; ex = np.minimum(m.k.values + 63, np.minimum(m["last"].values, T - 1)); m["iw"] = np.exp(cI[ex + 1] - cI[m.k.values + 1]) - 1
e = pd.read_parquet(HH / "ev.parquet"); e = e[(e.since > 21) & ~e.ty.str.startswith("x")]; names = set(duckdb.sql(f"select distinct ty from '{Path(__file__).parents[1]}/us_text/data/lib_t.parquet'").df().ty); e = e[e.ty.isin(names)]
which = sys.argv[1]; fee, how = which.split("-"); m["fee"] = m["fee_" + fee]; dead = m["last"] < m.k + 63
if how == "close": m["r63"], m["g63"] = m.rc, m.gc
if how == "iwmdead": m["r63"], m["g63"] = m.rc, np.where(dead, m.iw, m.gc)
if how == "iwmall": m["r63"], m["g63"] = m.rc, m.iw
E = e.merge(m[(m.fee < 3) & (m.st >= 0)], on=["i", "k"]); pick, info = choose(E); out = {}
for cm in (1, 2):
    B = {(b, h): run(E, pick, b, h, cm=cm, fm=cm)[0] for b in BARS for h in HOLDS}
    if cm == 1:
        r, ch = chain(B); main = B[((2.5, .02), 63)]; mean = np.mean(list(B.values()), 0); print(which, "CHAIN", stats(r[a:]), years(r)); print("   main", stats(main[a:]), "mean21", stats(mean[a:]), "picked", {k: v for k, v in ch.items() if k in (2018, 2022, 2026)}); np.savez(HH / f"v_{which}.npz", chain=r, main=main, mean=mean)
        y = yr[a:]; best = max(range(2015, 2027), key=lambda q: np.prod(1 + r[yr == q])); print("   without best year", best, stats(r[a:][y != best]))
    else: r2 = np.zeros(T); mm = np.mean(list(B.values()), 0); r2[yr < 2017] = mm[yr < 2017]; [r2.__setitem__(yr == q, B[ch[q]][yr == q]) for q in ch]; print("   double", stats(r2[a:]), flush=True)
