"""Month-end panel: prices, size, momentum, spread, forward return. Signal = evening of the last session t of a month; the trade is at the close of t+1. -> data/base.npz (months x issuers)"""
from lib import *
R, P, DV = arr("R"), arr("P"), arr("DV"); M = len(ME_IX); t = ME_IX
f = duckdb.sql(f"""select substr(source_folder,4,10) cik, filed::date f, arg_max(try_cast(val_dec as double), "end") sh from '{O19}/facts/EntityCommonStockSharesOutstanding.parquet'
 where unit='shares' and try_cast(val_dec as double)>1e5 and date_diff('day',"end"::date,filed::date) between -5 and 200 group by 1,2 order by 1,2""").df()
f["i"] = np.searchsorted(days, f.f.values.astype("datetime64[D]"), side="left"); SH = {k: (x.i.values, x.sh.values) for k, x in f.groupby("cik")}   # known on the evening of session i
y = duckdb.connect(); y.execute("set memory_limit='900MB'; set threads=2"); y.register("w", pd.DataFrame({"sym": sorted(set(YS[YS != ""]))}))
H = y.execute(f"select sym,d,h,l,c from '{O19}/yh.parquet' join w using(sym) where d>='2009-12-01' and h>0 and l>0 and c>0 order by sym,d").df(); H["i"] = np.searchsorted(days, H.d.values.astype("datetime64[D]")); HL = {k: (v.i.values, np.log(v.c.values), (np.log(v.h.values) + np.log(v.l.values)) / 2) for k, v in H.groupby("sym")}; del H
names = "p mc sh age dv r1 r3 r6 r12 r12_1 r36 hi52 sd60 sd250 hs fwd stale iss3 iss12 iss24 iss36 iss60 ret5 n60".split(); B = {k: np.full((M, N), np.nan, "f4") for k in names}
def sharesat(si, sv, cum, x, tol):
    """split-adjusted share count known at session x (reported within tol sessions)"""
    q = np.searchsorted(si, x, side="right") - 1; ok = (q >= 0) & (x >= 0); q = np.maximum(q, 0); ok &= x - si[q] <= tol; return np.where(ok, sv[q] / cum[np.minimum(si[q], T - 1)], np.nan)
for j in range(N):
    p = np.array(P[:, j], "f8"); r = np.array(R[:, j], "f8"); L = LAST[j]; fin = np.flatnonzero(np.isfinite(p))
    if len(fin) < 40: continue
    if END[j] == 2 and L < T - 1: r[L + 1] = -.5                       # unexplained end: lose half the day after
    lr = np.log1p(np.maximum(r, -.999)); C = np.r_[0, np.cumsum(lr)]      # C[k] = log growth through session k-1
    s = np.log(p[fin[1:]] / p[fin[:-1]]) - (C[fin[1:] + 1] - C[fin[:-1] + 1]); s = np.where(np.abs(s) > np.log(1.2), s, 0); lc = np.zeros(T); lc[fin[1:]] = s; cum = np.exp(-np.cumsum(lc))   # cum multiplies share counts through splits
    li = np.full(T, -1); li[fin] = fin; li = np.maximum.accumulate(li); alive = (t <= L) & (li[t] >= 0) & (t >= fin[0]) & (t - li[t] <= 10); a = t[alive]; w = np.flatnonzero(alive)
    if not len(a): continue
    B["p"][w, j] = p[li[a]]; B["stale"][w, j] = a - li[a]; B["age"][w, j] = a - fin[0]
    def ret(x, y): return np.where(x >= fin[0], C[y + 1] - C[np.maximum(x, 0) + 1], np.nan)
    B["r1"][w, j] = ret(a - 21, a); B["r3"][w, j] = ret(a - 63, a); B["r6"][w, j] = ret(a - 126, a); B["r12"][w, j] = ret(a - 252, a); B["r12_1"][w, j] = ret(a - 252, a - 21); B["r36"][w, j] = ret(a - 756, a - 252); B["ret5"][w, j] = ret(a - 5, a)
    rs = pd.Series(r); nz = pd.Series((r != 0).astype(float)); B["n60"][w, j] = nz.rolling(60, min_periods=1).sum().values[a]; B["sd60"][w, j] = rs.rolling(60, min_periods=30).std().values[a]; B["sd250"][w, j] = rs.rolling(250, min_periods=120).std().values[a]
    B["hi52"][w, j] = (C[1:] - pd.Series(C[1:]).rolling(252, min_periods=120).max().values)[a]
    if SRC[j]: B["dv"][w, j] = pd.Series(np.array(DV[:, j], "f8")).rolling(40, min_periods=10).median().values[a]
    e = np.r_[t[1:] + 1, T]; x0 = np.minimum(t + 1, T - 1); x1 = np.minimum(e, T - 1); fw = np.exp(C[x1 + 1] - C[x0 + 1]) - 1; B["fwd"][w, j] = fw[w]     # close t+1 -> close of next month's t+1
    if YS[j] in HL and SRC[j]:
        hi, hc, he = HL[YS[j]]; v = np.r_[(hc[:-1] - he[:-1]) * (hc[:-1] - he[1:]), np.nan]; m = pd.Series(v).rolling(60, min_periods=30).mean().values; q = np.searchsorted(hi, a, side="right") - 2; ok = q >= 0; B["hs"][w[ok], j] = np.sqrt(np.maximum(4 * m[q[ok]], 0)) / 2
    if ciks[j] in SH:
        si, sv = SH[ciks[j]]; k = si < T; si, sv = si[k], sv[k]
        if len(si):
            s0 = sharesat(si, sv, cum, a, 200); c0 = cum[a]; B["sh"][w, j] = s0 * c0; B["mc"][w, j] = s0 * c0 * p[li[a]]
            for nm, lag in (("iss3", 63), ("iss12", 252), ("iss24", 504), ("iss36", 756), ("iss60", 1260)): B[nm][w, j] = np.log(s0 / sharesat(si, sv, cum, a - lag, 150))
np.savez(D / "base.npz", t=t, **B); u = (B["p"] >= 3) & (B["mc"] > 1e8)
for m in range(8, M, 12): print(days[t[m]], "alive", int(np.isfinite(B["p"][m]).sum()), "mc", int(np.isfinite(B["mc"][m]).sum()), "p>3 mc>100m", int(u[m].sum()), "of them Yahoo", int((u[m] & (SRC == 1)).sum()), "iss12", int((u[m] & np.isfinite(B["iss12"][m])).sum()), "fwd mean", round(float(np.nanmean(B["fwd"][m][u[m]])) * 100, 2), "hs med", round(float(np.nanmedian(B["hs"][m][u[m]])) * 100, 3))
