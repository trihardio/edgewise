"""The lab's own facts (accounts, volume, price, filings) as ranking, with and without the companies that died. -> data/repaired_labfacts.npz"""
from run5 import *; import duckdb, sys
LW = H.parent / "nasdaq_small/data"; z = np.load(LW / "k8_x.npz"); nm = z["names"].astype(str); X = z["X"]; t0 = pd.read_parquet(LW / "k8_tab.parquet", columns=["j", "k"]); t0["n"] = np.arange(len(t0)); t0 = t0.rename(columns={"k": "k0"})
def lab_sample(kinds, exact=False, drop=("trd",)):
    t = sample(kinds)
    if exact: t = t[(t.k == t.k0) & (t.k - t.b <= 3)]
    t = t.merge(t0, on=["j", "k0"], how="inner").sort_values("k", kind="stable").reset_index(drop=True); A = X[t.n.values].astype("f8"); A[:, nm == "day0"] = t.jump.values[:, None]; keep = ~np.isin(nm, drop) & (np.isfinite(A).mean(0) > .05); return t, A[:, keep]
def ridge(t, A, lam=1.0):
    """as in the lab: 32 rank bins from the training rows, missing = middle, penalty relative to the trace"""
    en = t.e1.values; out = np.full(len(t), np.nan); Y = np.array([t[f"x{h}"].values for h in (21, 42)]).T; qk = t.k.values // 63
    for y in range(2014, 2027):
        s0 = np.flatnonzero(yr == y)[0]; tr = (en + 42 < s0) & np.isfinite(Y).all(1); te = (t.y >= y - 1).values
        E = np.nanpercentile(A[tr], np.linspace(3, 97, 31), axis=0); f = lambda B: np.where(np.isfinite(B), (np.array([np.searchsorted(E[:, c], B[:, c]) for c in range(B.shape[1])]).T - 15.5) / 16, 0)
        B = f(A[tr]); v = pd.DataFrame(np.clip(Y[tr], -.9, 2)).groupby(qk[tr]).transform(lambda x: ((x - x.mean()) / (x.std() + 1e-9)).clip(-3, 4)).fillna(0).values.mean(1); G = B.T @ B / len(B); w = np.linalg.solve(G + lam * np.eye(len(G)) * np.trace(G) / len(G), B.T @ (v - v.mean()) / len(B)); i = np.flatnonzero(te); sc = f(A[te]) @ w; k = t.k.values[i]
        for n in np.flatnonzero(yr[k] == y):
            a, b = np.searchsorted(k, k[n] - 250), np.searchsorted(k, k[n])
            if b - a >= 50: out[i[n]] = (sc[a:b] < sc[n]).mean()
    return out
def bought(t, c, tr):
    p = pd.DataFrame([(i, a, b, x) for y, us in c.items() for u in us for i, a, b, x in tr[u] if yr[a] == y], columns=["i", "a", "b", "r"]).drop_duplicates(["i", "b"]); p["kind"] = t.kind.values[p.i]; p["dead_in_hold"] = p.b > t["last"].values[p.i]; print("    bought", len(p), "on", p.a.nunique(), "days, win %.3f mean %.3f median %.3f" % ((p.r > 0).mean(), p.r.mean(), p.r.median()), p.groupby("kind").r.agg(["size", "mean"]).round(3).to_dict("index"), "ended while held", p.dead_in_hold.sum()); return p
if __name__ == "__main__":
    out = {}
    for name, kinds, exact, drop in (("as the lab: prints on the day only, all facts", ["real", "sec"], True, ()), ("Yahoo names only", ["real"], True, ("trd",)), ("DEAD NAMES IN", ["real", "sec"], False, ("trd",))):
        t, A = lab_sample(kinds, exact, drop); sc = ridge(t, A); a, b, tr = grids(t, sc, tr=True); r, h, c = show(name, a, b); g = t.assign(sc=sc)[t.y.between(2016, 2023)].groupby("kind"); print("    jumps", len(t), "share", (g.size() / g.size().sum()).round(2).to_dict(), "mean rank", g.sc.mean().round(2).to_dict()); P_ = bought(t, c, tr); v = [st(q[A0:])["cagr"] for q in b]; print("    all 72 hedged: worst %.1f median %.1f best %.1f" % tuple(np.percentile(v, [0, 50, 100]))); out[name] = h
        if name.startswith("DEAD"):
            np.savez(W / "repaired_labfacts.npz", r=r, h=h, sc=sc, a=a, b=b); t.assign(sc=sc).to_parquet(W / "t6.parquet"); P_.to_parquet(W / "bought6.parquet"); show("  2x costs", *grids(t, sc, 2.0)); s0 = t.s.copy(); t["s"] = np.where(t.kind == "sec", 1.5 * t.s, t.s); show("  dead names pay 1.5x the median spread", *grids(t, sc)); t["s"] = s0; t["e2"] = np.where(t.e1 + 1 < T, t.e1 + 1, -1); show("  one session later", *grids(t, sc, col="e2")); u = t[(t.dv20 >= 1e6)].index; m = np.where(t.dv20 >= 1e6, sc, np.nan); show("  $1m or more a day (Yahoo names)", *grids(t, m))
    # coverage by public float
    F = H.parents[1] / "round19/us_factory/data"; K8 = H.parents[1] / "round20/us_text/data/k8"; c = duckdb.connect(); c.execute("set memory_limit='400MB'; set threads=2"); z = np.load(F / "meta.npz"); c.register("p", pd.DataFrame({"cik": z["ciks"], "src": z["SRC"], "l": days[np.maximum(z["LAST"], 0)]}))
    q = c.execute(f"""with f as (select substr(source_folder,4,10) cik, year(filed::date) y, max(try_cast(val_dec as double)) v from '{F}/facts/EntityPublicFloat.parquet' group by 1,2), k as (select lpad(cik,10,'0') cik, year(filing_date::date) y, count(*) n from '{K8}/filings_part-*.parquet' where items_raw like '%2.02%' group by 1,2)
      select f.y, count(*) filers, avg((p.cik is not null and year(p.l)>=f.y)::int) in_table, avg((p.src=1)::int) yahoo from f join k using(cik,y) left join p on p.cik=f.cik where f.v between 4e7 and 2.5e8 and k.n>=2 and f.y between 2012 and 2026 group by 1 order by 1""").df(); print("companies with a public float of $40-250m that file earnings releases: share in the table"); print(q.round(2).to_string(index=False))
