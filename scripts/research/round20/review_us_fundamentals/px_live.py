"""Own price side of each event: fill day, size, spread, price state, 8-K and insider facts, returns to come. -> data/evL_p.npz"""
import duckdb, numpy as np, pandas as pd, warnings; warnings.simplefilter("ignore")
R19 = "../../round19/us_factory/data"; c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2; set timezone='America/New_York'")
z = np.load(R19 + "/meta.npz"); days, ciks, LAST, SRC, END, YS = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END", "YS")); T, N = len(days), len(ciks)
a = np.load("data/evL_a.npz", allow_pickle=True); col = {int(k): j for j, k in enumerate(ciks)}; j = np.array([col.get(int(k), -1) for k in a["ck"]])
et = (pd.to_datetime(a["ta"], unit="s", utc=True).tz_convert("America/New_York")); d = et.tz_localize(None).values.astype("datetime64[D]"); t0 = np.searchsorted(days, d)   # first session on or after the acceptance date
ok = (j >= 0) & (t0 >= 260) & (t0 < T - 1); ix = np.flatnonzero(ok); j, t0 = j[ix], t0[ix]; ok = t0 <= LAST[j]; ix, j, t0 = ix[ok], j[ok], t0[ok]; print("events", len(a["ck"]), "with a live price series", len(ix), flush=True)
P = np.load(R19 + "/P.npy", mmap_mode="r"); assert P.shape == (T, N)
P = np.array(P); has = np.isfinite(P)
lp = np.full(len(ix), np.nan)      # last printed price in the 10 sessions up to t0
for b in range(10): q = P[t0 - b, j]; lp = np.where(np.isfinite(lp), lp, q)
e0 = np.full(len(ix), -1)          # fill day: first printed close from t0+1, at most three sessions later
for b in (3, 2, 1): i = np.minimum(t0 + b, T - 1); e0 = np.where(has[i, j] & (t0 + b < T), i, e0)
pe = np.where(e0 >= 0, P[e0, j], np.nan); hi = np.array([np.nanmax(P[t - 252:t + 1, k]) for t, k in zip(t0, j)]); n60 = np.array([has[t - 59:t + 1, k].sum() for t, k in zip(t0, j)])
del P, has
R = np.array(np.load(R19 + "/R.npy", mmap_mode="r")); u = np.flatnonzero((END == 2) & (LAST < T - 1)); R[LAST[u] + 1, u] = -.5     # unexplained end of a series: half is lost the day after
L = np.zeros((T + 1, N), "f4"); np.cumsum(np.log1p(np.maximum(R, -.999)), 0, out=L[1:]); L = L  # L[t+1] = log growth through the close of t
rr = lambda t1, t2: np.exp(L[np.clip(t2, -1, T - 1) + 1, j] - L[np.clip(t1, -1, T - 1) + 1, j]) - 1
y = c.execute(f"select sym,d,c from '{R19}/yh.parquet' where sym in ('IWM','SPY') and d>='2009-11-25' order by d").df(); dv = c.execute(f"select symbol sym, report_date::date d, amount::double a from '{R19}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol in ('IWM','SPY')").df()
def etf(s):
    q = y[y.sym == s].drop_duplicates("d").set_index("d").c; w = dv[dv.sym == s].groupby("d").a.sum(); r = (q + w.reindex(q.index).fillna(0)) / q.shift(1) - 1; r.index = r.index.values.astype("datetime64[D]"); return r.reindex(days).fillna(0).values
iwm, spy = etf("IWM"), etf("SPY"); LI = np.r_[0, np.cumsum(np.log1p(iwm))]; ri = lambda t1, t2: np.exp(LI[np.clip(t2, -1, T - 1) + 1] - LI[np.clip(t1, -1, T - 1) + 1]) - 1
X = dict(p_r1=rr(t0 - 1, t0), p_r5=rr(t0 - 5, t0) - ri(t0 - 5, t0), p_r21=rr(t0 - 21, t0) - ri(t0 - 21, t0), p_r63=rr(t0 - 63, t0), p_r126=rr(t0 - 126, t0), p_r252=rr(t0 - 252, t0 - 21), p_vol=np.array([R[t - 59:t + 1, k].std() for t, k in zip(t0, j)]), p_max=np.array([R[t - 20:t + 1, k].max() for t, k in zip(t0, j)]), p_hi=lp / hi, p_px=np.log(lp))
fwd, exc = {}, {}
for H in (10, 21, 42):
    full = (e0 >= 0) & (e0 + H < T); fwd[H] = np.where(full, rr(e0, e0 + H), np.nan); exc[H] = np.where(full, fwd[H] - ri(e0, e0 + H), np.nan)
del R, L
DV = np.load(R19 + "/DV.npy", mmap_mode="r"); q = np.array(DV); dv20 = np.array([np.nanmean(q[t - 19:t + 1, k]) if np.isfinite(q[t - 19:t + 1, k]).any() else np.nan for t, k in zip(t0, j)]); del q
# shares: the count on the cover of this filing or the last one before it (200 days), else the filing's own checked count, else basic weighted shares
s = c.execute(f"""select substr(source_folder,4,10)::bigint ck, filed::date f, max(try_cast(val_dec as double)) sh from '{R19}/facts/EntityCommonStockSharesOutstanding.parquet' where unit='shares' and form in ('10-K','10-Q') and try_cast(val_dec as double)>1e5
 and date_diff('day',"end"::date,filed::date) between 0 and 200 group by 1,2 order by 1,2""").df(); print("cover counts to", s.f.max(), flush=True)
k = s.ck.values * 100000 + s.f.values.astype("datetime64[D]").astype("i8"); q = a["ck"][ix].astype("i8") * 100000 + d[ix].astype("i8") + 1; b = np.searchsorted(k, q, side="right") - 1; hit = (b >= 0) & (q - k[b] <= 201); cov = np.where(hit, s.sh.values[b], np.nan)
shb, so = a["r_shb"][ix], a["r_so"][ix]; shr = np.where(np.isfinite(cov), cov, np.where(so > 1e5, so, np.where(shb > 1e5, shb, np.nan))); mc = lp * shr
print("share source", np.isfinite(cov).mean().round(3), "cover v weighted basic outside 1/3 to 3x:", round(float(np.nanmean(np.abs(np.log(cov / shb))[np.isfinite(cov) & (shb > 1e5)] > np.log(3))), 3))
# spread: Abdi-Ranaldo from Yahoo highs, lows, closes in the 60 sessions to t0
hs = np.full(len(ix), np.nan); o = np.argsort(j, kind="stable"); syms = {}
for r in range(len(ix)): syms.setdefault(str(YS[j[r]]), []).append(r)
syms.pop("", None); c.register("w", pd.DataFrame({"sym": list(syms)}))
h = c.execute(f"select sym,d,h,l,c from '{R19}/yh.parquet' join w using(sym) where d>='2010-01-01' and h>0 and l>0 order by sym,d").fetchnumpy(); hi_ = np.searchsorted(days, h["d"].astype("datetime64[D]")); lc = np.log(h["c"].astype("f8")); em = (np.log(h["h"].astype("f8")) + np.log(h["l"].astype("f8"))) / 2; sy = np.asarray(h["sym"]).astype(str); st = np.r_[0, np.flatnonzero(sy[1:] != sy[:-1]) + 1, len(sy)]
for u0, u1 in zip(st[:-1], st[1:]):
    g = np.r_[(lc[u0:u1 - 1] - em[u0:u1 - 1]) * (lc[u0:u1 - 1] - em[u0 + 1:u1]), np.nan]; w = hi_[u0:u1]
    for r in syms[sy[u0]]:
        q = np.searchsorted(w, t0[r]); v = g[max(0, q - 60):q]
        if len(v) > 20: hs[r] = np.sqrt(max(4 * np.nanmean(v), 0)) / 2
X["p_hs"] = hs; X["p_dv"] = np.log(dv20 / mc); X["p_mc"] = np.log(mc)
# earnings release: sessions since the last 8-K with item 2.02 and the move around it; purchases by insiders in 90 days
k8 = c.execute("select j,k,et from '../us_text/data/k8.parquet' where items like '%2.02%' order by j,k").df(); kk = k8.j.values * 10000 + np.searchsorted(days, k8.et.values.astype("datetime64[D]")); kk = np.sort(kk); b = np.searchsorted(kk, j * 10000 + t0, side="right") - 1; er = np.where((b >= 0) & (kk[b] // 10000 == j), kk[b] % 10000, -1); X["p_er"] = np.where((er >= 0) & (t0 - er <= 60), t0 - er, np.nan)
R = np.load(R19 + "/R.npy", mmap_mode="r"); X["p_err"] = np.array([np.prod(1 + R[max(x - 1, 0):min(x + 2, t + 1), k]) - 1 if x >= 0 and t - x <= 60 else np.nan for x, t, k in zip(er, t0, j)])
bu = c.execute(f"select cik::bigint ck, kd::date f, sum(val) v from '{R19}/buys.parquet' group by 1,2").df(); bj = np.array([col.get(int(x), -1) for x in bu.ck]); bk = bj * 100000 + bu.f.values.astype("datetime64[D]").astype("i8"); o = np.argsort(bk); bk = bk[o]; cv = np.r_[0, np.cumsum(np.clip(bu.v.values[o], 0, 1e8))]; q = j * 100000 + d[ix].astype("i8"); X["p_ins"] = (cv[np.searchsorted(bk, q, side="right")] - cv[np.searchsorted(bk, q - 90)]) / mc
names = list(X); M = np.array([X[x] for x in names], "f4").T
np.savez("data/evL_p.npz", ix=ix, j=j, t0=t0, e0=e0, lp=lp, pe=pe, mc=mc, hs=hs, dv20=dv20, n60=n60, src=SRC[j], names=names, X=M, iwm=iwm, spy=spy, days=days, **{f"f{H}": fwd[H] for H in fwd}, **{f"x{H}": exc[H] for H in exc})
for nm, w in {"50-300m": (mc >= 5e7) & (mc < 3e8), "300m-2bn": (mc >= 3e8) & (mc < 2e9), "2bn+": mc >= 2e9}.items():
    q = w & (lp >= 2); print(nm, q.sum(), "Yahoo", SRC[j][q].mean().round(2), "half-spread median", round(100 * np.nanmedian(hs[q]), 2), "zero", round(float((hs[q] == 0).mean()), 2), "no fill in 3 days", round(float((e0[q] < 0).mean()), 3), "x21 mean %", round(100 * np.nanmean(exc[21][q]), 2))
