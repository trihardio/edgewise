"""Insider Cluster Burst: grid, rolling proof, luck checks. Clusters filed within 15 sessions of an offering prospectus (424B1/3/4/5) are left out: those buys are part of the offering, not a view on the price."""
from sim import *
import itertools, sys
f = pd.read_parquet(D / "fe.parquet").sort_values("k"); f = f[(f.p >= 2) & ~(f.dv20 < 2e5) & (f.val30 > 25e3)]; f["pm"] = f.val30 / f.mc
o = duckdb.sql(f"select cik, fd::date d from '{D}/cat.parquet' where form in ('424B1','424B3','424B4','424B5')").df(); o["j"] = np.searchsorted(ciks, o.cik); o["k"] = np.searchsorted(days, o.d.values.astype("datetime64[D]"), side="right"); og = {j: np.sort(v.k.values) for j, v in o.groupby("j")}
f["off"] = [(lambda a: np.searchsorted(a, k, side="right") > np.searchsorted(a, k - 15))(og.get(j, np.array([]))) for j, k in zip(f.j, f.k)]; f = f[~f.off]
a0 = int(np.searchsorted(days, np.datetime64("2011-07-01"))); d = pd.DatetimeIndex(days[a0:]); ys = d.year.values
V = list(itertools.product((2, 3, 4), (0, .001, .002, .005), (1e9, 2e9, 5e9), (0, 1), (5, 10, 15, 20), (5, 10))); EV = {}
def events(v): 
    if v[:4] not in EV: nod, pm, mc, fr = v[:4]; EV[v[:4]] = cool(f[(f.nod >= nod) & (f.pm >= pm) & (f.mc < mc) & ((f.fresh > 250) | (fr == 0))])
    return EV[v[:4]]
def grid(only=None, **k): return np.array([sim(events(v), v[4], v[5], a=a0, **k).values if only is None or i in only else np.zeros(T - a0) for i, v in enumerate(V)]).T
def picks(M, top, key):
    P_ = {}
    for Y in range(2014, 2027): p = M[ys < Y]; sc = np.log1p(p).mean(0) if key == "growth" else p.mean(0) / (p.std(0) + 1e-9); P_[Y] = np.argsort(-sc)[:top]
    return P_
def run(M, P_): return pd.concat([pd.Series(M[ys == Y][:, q].mean(1), d[ys == Y]) for Y, q in P_.items()])
if __name__ == "__main__":
    B = grid(); np.save(D / "ins_B.npy", B); SP = pd.Series(etf("SPY")[a0:], d)["2014":]; IWs = pd.Series(etf("IWM")[a0:], d)["2014":]; print("SPY", stats(SP), "IWM", stats(IWs)); use = {}
    for key in ("sharpe", "growth"):
        for top in (5, 20): q = picks(B, top, key); s = run(B, q); use[key, top] = q; print(key, top, stats(s), by_year(s), "corr IWM", round(s.corr(IWs), 2))
    only = set(np.concatenate([np.concatenate(list(q.values())) for q in use.values()])); C2, L8 = grid(only, mult=2), grid(only, late=True)
    for k_, q in use.items(): s = run(B, q); by = by_year(s); b = max(by, key=by.get); print(k_, "2x cost", stats(run(C2, q)), "| enter at the close", stats(run(L8, q)), "| without", b, stats(s[s.index.year != b])); s.rename("ret").rename_axis("date").round(6).to_csv(D / f"ins_roll_{k_[0]}{k_[1]}.csv")
