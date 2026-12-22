"""Where my chain and the lab's differ: per version, then trade by trade for the 30%-gain versions."""
import warnings; warnings.filterwarnings("ignore")
import pickle, numpy as np, pandas as pd, duckdb
from lock_book import *
from lock_own import L
z = np.load(L / "lock_grid.npz"); S = z["S"]; ld = z["days"].astype("datetime64[D]"); V2 = list(itertools.product((10, 15, 20), (-1, 0, 3), ("big", "win", "either", "both", "all"), (2e6, 1e7)))
B = [sim(cands_, v) for cands_ in [pd.read_pickle(O / "cands.pkl")] for v in VERS]; pickle.dump(B, open(O / "B.pkl", "wb"))
m = np.searchsorted(days, ld); LB = {}
for q, v in enumerate(V2): x = np.zeros(T); x[m] = S[:, q]; LB[v] = x
LBl = [LB[v] for v in VERS]; mm = yr >= 2011
print("lab grid through my chain:", chain(LBl)[:2]); print("version corr quantiles", np.quantile([np.corrcoef(a[mm], b[mm])[0, 1] for a, b in zip(B, LBl)], [.1, .5, .9]).round(2))
print("mean of all 90, 2014 on: mine", st(np.mean(B, 0), yr >= 2014), "lab", st(np.mean(LBl, 0), yr >= 2014)); print("2014-18 / 2019-21 / 2022-26 mine", [st(np.mean(B, 0), (yr >= a) & (yr <= b)) for a, b in ((2014, 2018), (2019, 2021), (2022, 2026))])
nowin = [k for k, v in enumerate(VERS) if v[2] in ("big", "all")]; print("no 30% filter: mine", chain([B[k] for k in nowin], vers=[VERS[k] for k in nowin])[0], "lab", chain([LBl[k] for k in nowin], vers=[VERS[k] for k in nowin])[0])
# trades of (15,0,both|win,1e7): lab list from its own panel
C = pd.read_pickle(O / "cands.pkl"); C["cik"] = [U[n]["cik"] for n in C.n]; C["r"] = [-(U[n]["p"][min(e, T - 1) - U[n]["lo"]] / U[n]["p"][i - U[n]["lo"]] - 1) for n, i, e in zip(C.n, C.i, C.e)]
M = np.load(L / "meta.npz"); ck = {k: j for j, k in enumerate(M["ciks"])}; md = M["days"]; I = pd.read_parquet(L / "ipo.parquet"); MC, Pf, DV, PP, RR = (np.load(L / f"{k}.npy", mmap_mode="r") for k in ("MC", "Pf", "DV20", "P", "R")); off = int(np.searchsorted(days, md[0]))
rows = []
for c in I.itertuples():
    t = c.e - 15
    if t + 1 >= len(md): continue
    x = min(c.e, len(md) - 1); rows.append(dict(cik=c.cik, lg=np.prod(1 + RR[c.fp + 1:t, c.j].astype("f8")) - 1, lmc=MC[t - 1, c.j], ldv=DV[t - 1, c.j], lp=Pf[t - 1, c.j], lr=1 - np.prod(1 + RR[t + 1:x + 1, c.j].astype("f8")), day=str(days[t + off])))
W = pd.DataFrame(rows).merge(C[C.b == 15][["cik", "tk", "mc", "gain", "dv", "r"]], on="cik", how="outer")
lw = (W.lg >= .3) & (W.lp >= 5) & ((W.ldv >= 1e7) | (W.ldv.isna() & (W.lmc >= 5e8))); mw = (W.gain >= .3) & ((W.dv >= 1e7) | (W.dv.isna() & (W.mc >= 5e8))); 
print("gain trades both", (lw & mw).sum(), "lab only", (lw & ~mw).sum(), "mine only", (~lw & mw).sum(), "return per trade: both", W.lr[lw & mw].mean().round(4), W.r[lw & mw].mean().round(4), "lab only", W.lr[lw & ~mw].mean().round(4), "mine only", W.r[~lw & mw].mean().round(4)); print("return diff both > 1%:", (abs(W.lr - W.r)[lw & mw] > .01).sum())
print(W[lw & ~mw][["tk", "day", "lg", "gain", "lmc", "mc", "ldv", "dv", "lr", "r"]].round(3).head(14).to_string())
Q = W[lw & ~mw & W.tk.isna()]; tk = pd.read_parquet(O / "tk.parquet"); ip = pd.read_parquet(O / "ipo.parquet").set_index("cik"); inU = {u["cik"] for u in U}
c = duckdb.connect()
for r in Q.itertuples():
    if r.cik not in ip.index: print(r.cik, "not in my ipo list"); continue
    t = tk[tk.cik == r.cik].sort_values("a"); d = ip.d[r.cik]
    f = c.execute(f"select sym, cusip, min(s), count(*) from '{L}/ftd.parquet' where p>0 and sym in {tuple(t.tk)+('',)} and s between date '{str(d)[:10]}'-10 and date '{str(d)[:10]}'+200 group by 1,2 order by 4 desc limit 2").fetchall()
    print(r.cik, str(d)[:10], r.day, round(r.lr, 3), list(t.tk)[:4], [(a, b, str(x), n) for a, b, x, n in f], r.cik in inU)
