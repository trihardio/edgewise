"""Compact panel of US filers that ever were worth $700m, and one row per results release (8-K item 2.02). -> data/pan_*.npy, data/pan.npz, data/ev.parquet"""
import sys; sys.dont_write_bytecode = True
import duckdb, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; RS = H.parents[1]; D = H / "data"; F = RS / "round19/us_factory/data"
z = np.load(F / "meta.npz"); days, ciks, YS, SRC, END, LAST = (z[k] for k in ("days", "ciks", "YS", "SRC", "END", "LAST")); T, N = len(days), len(ciks)
A = {k: np.load(F / f"{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV", "MC")}
mx = np.zeros(N)
for a in range(0, N, 600): m = np.array(A["MC"][:, a:a + 600]); mx[a:a + 600] = np.where((np.isfinite(m) & (m >= 7e8)).sum(0) >= 60, 1, 0)
J = np.flatnonzero(mx); n = len(J); print("names", n, "Yahoo priced", int((SRC[J] == 1).sum()))
ndx = np.load(RS / "round22/ndx_rotation/data/ndx.npz", allow_pickle=True); fix = {int(j): i for i, j in enumerate(ndx["j"]) if j >= 0}
for k in A:
    X = np.empty((T, n), "f4")
    for a in range(0, n, 300): X[:, a:a + 300] = A[k][:, J[a:a + 300]]
    if k in ("R", "P", "DV"):
        c = 0
        for q, j in enumerate(J):
            if int(j) in fix: v = ndx[k][:, fix[int(j)]] if k not in globals().get("CACHE", {}) else CACHE[k][:, fix[int(j)]]; X[:, q] = np.where(np.isfinite(v), v, X[:, q]) if k != "R" else np.nan_to_num(v); c += 1
        print(k, "columns taken from ndx.npz", c)
    if k == "O": print("O median", np.nanmedian(X), "share finite", np.isfinite(X).mean())
    np.save(D / f"pan_{k}.npy", X); del X
nq = pd.read_csv(RS / "round22/ndx_stocks_in_play/data/nasdaqlisted.txt", sep="|"); now = set(nq.Symbol.dropna()); ys = YS[J].astype(str); dead = LAST[J] < T - 15
L4 = np.array([len(s) >= 4 for s in ys]); nas = np.where(dead, L4, [s in now for s in ys]); print("nasdaq", nas.sum(), "dead", dead.sum(), "dead without symbol", int((dead & (ys == "")).sum()))
sic = duckdb.sql(f"select cik, mode(sic) s from '{F}/idx/*.parquet' where sic is not null group by 1").df(); sic["cik"] = sic.cik.astype(str).str.zfill(10); sm = dict(zip(sic.cik, sic.s)); s = np.array([int(sm.get(c, 0) or 0) for c in ciks[J].astype(str)]); print("sic missing", int((s == 0).sum()))
MM = np.zeros((T, n), bool); ix = {int(j): q for q, j in enumerate(J)}
for j, i in fix.items():
    if j in ix: MM[:, ix[j]] = ndx["M"][:, i]
np.savez(D / "pan.npz", days=days, J=J, ys=ys, cik=ciks[J], src=SRC[J], end=END[J], last=LAST[J], nas=nas, sic=s, mem=MM, qqq=ndx["qqq"], spy=ndx["spy"], bil=ndx["bil"]); print("members a day", MM.sum(1)[::500])
k = pd.read_parquet(RS / "round20/us_text/data/k8.parquet"); k = k[k["items"].fillna("").str.contains("2.02", regex=False) & ~k.am.fillna(False).astype(bool) & k.j.isin(J)].copy(); k["q"] = k.j.map(ix).astype(int)
t = pd.to_datetime(k.et); d = t.values.astype("datetime64[D]"); mi = (t.dt.hour * 60 + t.dt.minute).values; isd = np.isin(d, days)
bmo = isd & (mi < 565); mid = isd & (mi >= 565) & (mi < 950); k["when"] = np.where(bmo, "B", np.where(mid, "M", "A")); k["rd"] = np.where(bmo | mid, np.searchsorted(days, d), np.searchsorted(days, d, side="right")); k["mi"] = mi
k = k.sort_values(["q", "et"]); k["prev"] = k.groupby("q").rd.shift(1); k = k[~((k.rd - k.prev) < 20)]; k = k[(k.rd < T)]; k[["q", "an", "et", "items", "ni", "when", "rd", "mi"]].to_parquet(D / "ev.parquet"); print(len(k), k.when.value_counts().to_dict(), pd.to_datetime(k.et).dt.year.value_counts().sort_index().to_dict())
