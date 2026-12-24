"""Fills the empty days of SEC-priced companies from the old snapshots (snap.py). One column per SEC-priced issuer, in the order of js.
A snapshot is used when its daily moves agree with the SEC prints (20+ common days, 85% within 2%), the rule of round 19's panel.
-> data/p2_{R,P,O,DV,MC,HS}.npy (T x n, float32, column-major), data/p2.npz (js, last, src2, end2). R: total return between prints; P: price as printed (nan: none that day); HS: half-spread from highs and lows of the 60 sessions before."""
import sys, numpy as np, pandas as pd, duckdb, warnings; from pathlib import Path
warnings.simplefilter("ignore"); np.seterr(all="ignore"); H = Path(__file__).resolve().parent; RS = H.parents[1]; F = RS / "round19/us_factory/data"; W = H / "data"; sys.path.insert(0, str(RS / "round19/us_factory"))
z = np.load(F / "meta.npz"); days, ciks, LAST, SRC, END = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END")); T, N = len(days), len(ciks); yr = days.astype("datetime64[Y]").astype(int) + 1970; js = np.flatnonzero(SRC == 0); n = len(js)
R, P = (np.load(F / f"{k}.npy", mmap_mode="r") for k in ("R", "P"))
import re; L_ = lambda s: re.sub("[^A-Z]", "", str(s).upper()); t = pd.read_parquet(F / "tk.parquet"); TK = {k: sorted({L_(x) for x in g}) for k, g in t.groupby(t.cik.astype(str)).tk}
S = {}
for w in ("hsmd", "wiki", "sm2020", "sm2022"):
    f = W / f"snap_{w}.parquet"
    if not f.exists(): print("no", w); continue
    x = pd.read_parquet(f); x["i"] = np.searchsorted(days, x.d.values.astype("datetime64[D]")); x = x[(x.i < T)]; x = x[days[x.i.values] == x.d.values.astype("datetime64[D]")]; S[w] = {k: g[["i", "o", "h", "l", "c", "v", "r"]].values for k, g in x.groupby("s")}; print(w, len(S[w]), "series, ends", x.d.max().date(), flush=True)
f = duckdb.sql(f"""select substr(source_folder,4,10) cik, filed::date f, max(try_cast(val_dec as double)) sh from '{F}/facts/EntityCommonStockSharesOutstanding.parquet' where unit='shares' and try_cast(val_dec as double)>1e5 and date_diff('day',"end"::date,filed::date)<200 group by 1,2 order by 1,2""").df()
f["i"] = np.searchsorted(days, f.f.values.astype("datetime64[D]"), side="right"); SH = {k: (g.i.values, g.sh.values) for k, g in f.groupby("cik")}
A = {k: np.lib.format.open_memmap(W / f"p2_{k}.npy", "w+", "f4", (T, n), fortran_order=True) for k in ("R", "P", "O", "DV", "MC", "HS")}
for v in A.values(): v[:] = np.nan
src2 = np.zeros(n, "i1"); last = LAST[js].copy(); ext = np.zeros(n, int); names = {w: k + 1 for k, w in enumerate(S)}; tried = np.zeros(n, "i1"); agr = np.full(n, np.nan)
for q, j in enumerate(js):
    p = np.array(P[:, j], "f8"); h = np.flatnonzero(np.isfinite(p)); r = np.array(R[:, j], "f8"); C = np.cumsum(np.log1p(np.clip(np.nan_to_num(r), -.999, None))); best = None
    for s in TK.get(str(ciks[j]), []):
        for w in S:
            y = S[w].get(s)
            if y is None: continue
            i = y[:, 0].astype(int); tried[q] = max(tried[q], 1); com, a, b = np.intersect1d(h, i, return_indices=True)
            if len(com) < 20: continue
            lc = np.log(y[:, 4]); e = np.abs(np.diff(lc[b]) - np.diff(C[com])) < .02; tried[q] = 2
            if e.mean() > .85 and (best is None or (i[-1], len(i)) > best[0]): best = ((i[-1], len(i)), w, y, com, b, e.mean())
    has = np.zeros(T, bool); has[h] = True; path = C.copy(); o = np.full(T, np.nan); dv = np.full(T, np.nan)
    if best:
        _, w, y, com, b, agr[q] = best; i = y[:, 0].astype(int); lc = np.log(y[:, 4]); src2[q] = names[w]; off = C[com[0]] - lc[b[0]]; k0, k1 = i[0], i[-1]
        end_ = lc[b[-1]] + off - C[com[-1]]; path[k1 + 1:] = C[k1 + 1:] + end_; full = np.full(T, np.nan); full[i] = lc + off; path[k0:k1 + 1] = pd.Series(full[k0:k1 + 1]).ffill().values; has[i[y[:, 5] > 0]] = True
        o[i] = y[:, 1] / y[:, 4]; dv[i] = y[:, 6] * y[:, 5]; ext[q] = k1 - LAST[j]; last[q] = max(LAST[j], k1)
        x = np.r_[(lc[:-1] - (np.log(y[:-1, 2]) + np.log(y[:-1, 3])) / 2) * (lc[:-1] - (np.log(y[1:, 2]) + np.log(y[1:, 3])) / 2), np.nan]; m = pd.Series(x).shift(1).rolling(60, min_periods=20).mean().values; hs = np.full(T, np.nan); hs[i] = np.sqrt(np.maximum(4 * m, 0)) / 2; A["HS"][:, q] = pd.Series(hs).ffill(limit=5).values
    g = np.flatnonzero(has); g = g[g <= last[q]]
    if not len(g): continue
    rr = np.zeros(T); rr[g[1:]] = np.expm1(np.diff(path[g])); raw = np.full(T, np.nan); raw[h] = p[h]; k = np.searchsorted(h, g, side="right") - 1; k = np.maximum(k, 0); raw[g] = np.where(np.isfinite(raw[g]), raw[g], p[h[k]] * np.exp(path[g] - path[h[k]]))
    A["R"][:, q] = rr; A["P"][:, q] = raw; A["O"][:, q] = o; A["DV"][:, q] = dv; s = SH.get(str(ciks[j]))
    if s is not None: u = np.searchsorted(s[0], np.arange(T), side="right") - 1; m = np.where(u >= 0, s[1][np.maximum(u, 0)], np.nan) * pd.Series(raw).ffill(limit=10).values; m[last[q] + 1:] = np.nan; A["MC"][:, q] = m
for v in A.values(): v.flush()
end2 = END[js].copy(); far = ext > 25; np.savez(W / "p2.npz", js=js, last=last, src2=src2, end2=end2, ext=ext, agree=agr)
print("SEC-priced issuers", n, "ticker in a snapshot", (tried > 0).sum(), "20+ common days", (tried > 1).sum(), "filled", (src2 > 0).sum(), {w: int((src2 == k).sum()) for w, k in names.items()}, "| snapshot runs on over 25 sessions after the last SEC print:", far.sum(), "of them booked as an unexplained end:", (far & (END[js] == 2)).sum())
Pj = np.isfinite(A["P"]); i_ = np.arange(T)[:, None]; mc = A["MC"]; band = (mc >= 5e7) & (mc < 2e9) & (i_ <= last)
for y in range(2011, 2027): m = yr == y; old = np.isfinite(np.asarray(P[np.flatnonzero(m)][:, js])); print(y, "in the band: days with a price, old %.2f new %.2f" % (old[band[m]].mean(), Pj[m][band[m]].mean()), "company-days", int(band[m].sum()))
