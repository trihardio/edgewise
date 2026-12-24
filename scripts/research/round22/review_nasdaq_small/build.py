"""Own event table for the review: every earnings release (8-K item 2.02) of a small US company, with facts of that evening and the price path after it. -> data/ev.parquet, data/paths.npz"""
import duckdb, numpy as np, pandas as pd, warnings; from pathlib import Path
warnings.simplefilter("ignore")
H = Path(__file__).resolve().parent; RS = H.parents[1]; F = RS / "round19/us_factory/data"; K8 = RS / "round20/us_text/data/k8"; W = H / "data"
z = np.load(F / "meta.npz"); days, ciks, LAST, SRC, END, YS = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END", "YS")); T, N = len(days), len(ciks)
R, P, DV = (np.load(F / f"{k}.npy", mmap_mode="r") for k in ("R", "P", "DV")); print(T, N, days[0], days[-1], "fortran", R.flags.f_contiguous, flush=True)
c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2"); c.register("p", pd.DataFrame({"cik": ciks, "j": np.arange(N)}))
q = c.execute(f"""select p.j, f.accession_no an, f.accepted_at_et et, f.items_raw items from '{K8}/filings_part-*.parquet' f join p on lpad(f.cik,10,'0')=p.cik
  where f.items_raw like '%2.02%' and not f.is_amendment and f.accepted_at_et is not null""").df()
et = pd.to_datetime(q.et); et = et.dt.tz_localize(None) if et.dt.tz is not None else et; d = et.values.astype("datetime64[D]"); mins = (et.dt.hour * 60 + et.dt.minute).values
q["et"] = et; q["mins"] = mins; q["k"] = np.where(mins >= 570, np.searchsorted(days, d, side="right"), np.searchsorted(days, d, side="left"))
print("2.02 filings", len(q), "by hour", np.bincount(mins // 60, minlength=24).tolist(), flush=True)
q = q[(q.k > 70) & (q.k < T - 1)].sort_values(["j", "k", "et"]).drop_duplicates(["j", "k"]).reset_index(drop=True); q = q[q.k.values <= LAST[q.j.values]]
# share counts by filing date
sh = c.execute(f"""select substr(source_folder,4,10) cik, filed::date f, max(try_cast(val_dec as double)) s from '{F}/facts/EntityCommonStockSharesOutstanding.parquet' where unit='shares' and try_cast(val_dec as double)>1e5
  and date_diff('day',"end"::date,filed::date) between -5 and 200 group by 1,2 order by 1,2""").df(); sh["i"] = np.searchsorted(days, sh.f.values.astype("datetime64[D]"), side="right"); SH = {k: (x.i.values, x.s.values) for k, x in sh.groupby("cik")}; del sh
sp = c.execute(f"select symbol sym, report_date::date d, split_factor sf from '{F}/defeatbeta/data/US/stock_split_events.parquet' where report_date>='2009-12-01'").df()
def fr(x): a = str(x).replace("/", ":").split(":"); return float(a[0]) / float(a[1]) if len(a) > 1 else float(a[0])
sp["a"] = sp.sf.map(fr); sp["i"] = np.searchsorted(days, sp.d.values.astype("datetime64[D]")); SP = {k: (x.i.values, x.a.values) for k, x in sp.groupby("sym")}
def etf(s):
    y = c.execute(f"select d,c from '{F}/yh.parquet' where sym='{s}' and d>='2009-11-25' order by d").df(); y = y.drop_duplicates("d").set_index("d").c
    v = c.execute(f"select report_date::date d, amount::double a from '{F}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol='{s}'").df().groupby("d").a.sum(); r = (y + v.reindex(y.index).fillna(0)) / y.shift(1) - 1; r.index = r.index.values.astype("datetime64[D]"); return r.reindex(days).fillna(0).values
IWM, SPY = etf("IWM"), etf("SPY"); LI = np.r_[0, np.cumsum(np.log1p(IWM))]
M = 80; rows, path, pr = [], [], []
for j, g in q.groupby("j"):
    s = SH.get(ciks[j]);
    if s is None: continue
    p = np.array(P[:, j], "f8"); r = np.array(R[:, j], "f8"); dv = np.array(DV[:, j], "f8"); r[LAST[j] + 1:] = 0; L = np.r_[0, np.cumsum(np.log1p(np.clip(r, -.995, None)))]; has = np.isfinite(p); sx = SP.get(str(YS[j])) if SRC[j] else None
    for k, mn, an, it in zip(g.k.values, g.mins.values, g.an.values, g["items"].values):
        w = np.flatnonzero(has[max(0, k - 3):k])
        if not len(w) or not has[k]: continue
        q0 = max(0, k - 3) + w[-1]; n = np.searchsorted(s[0], k - 1, side="right") - 1
        if n < 0: continue
        sc = s[1][n]
        if sx is not None: u = (sx[0] > s[0][n]) & (sx[0] <= q0); sc = sc * np.prod(sx[1][u])
        cap = sc * p[q0]
        if not (2.5e7 < cap < 6e8) or p[q0] < 1.5: continue
        x = r[max(0, k - 60):k]; f = lambda h: L[k] - L[k - h] if k >= h and has[max(0, k - h - 5):k - h + 1].any() else np.nan
        dq = np.nanmean(dv[max(0, k - 20):k]) if np.isfinite(dv[max(0, k - 20):k]).any() else np.nan
        e = np.flatnonzero(has[k + 1:k + 4]); e1 = k + 1 + e[0] if len(e) else -1
        rows.append((j, k, mn, an, it, q0, cap, p[q0], p[k], L[k + 1] - L[q0 + 1], np.std(x[x != 0]) if (x != 0).sum() > 20 else np.nan, *(f(h) for h in (5, 21, 63, 126, 252)), dq, dv[k], L[k + 1] - L[max(0, k - 252):k + 2].max(), has[max(0, k - 60):k].sum(), e1, SRC[j], s[0][n]))
        v = np.full(M, np.nan, "f4"); h2 = np.zeros(M, bool); b = min(T, k + M); v[:b - k] = L[k + 1:b + 1] - L[k + 1]; h2[:b - k] = has[k:b]; path.append(v); pr.append(h2)
e = pd.DataFrame(rows, columns="j k mins an items q0 cap p0 pk jump sd60 r5 r21 r63 r126 r252 dv20 dvk hi52 n60 e1 src shf".split())
# half-spread from Yahoo highs, lows, closes of the 60 sessions before k
e["hs"] = np.nan; sy = {str(YS[j]): j for j in e.j.unique() if SRC[j]}; ns = sorted(sy); hs = e.hs.values.copy(); by = e.groupby("j").indices
for a in range(0, len(ns), 500):
    c.register("w", pd.DataFrame({"sym": ns[a:a + 500]})); y = c.execute(f"select sym,d,h,l,c from '{F}/yh.parquet' join w using(sym) where d>='2009-12-01' and h>0 and l>0 order by sym,d").df(); y["i"] = np.searchsorted(days, y.d.values.astype("datetime64[D]"))
    for s, x in y.groupby("sym"):
        i = x.i.values; lc = np.log(x.c.values.astype("f8")); m = (np.log(x.h.values.astype("f8")) + np.log(x.l.values.astype("f8"))) / 2; u = np.r_[(lc[:-1] - m[:-1]) * (lc[:-1] - m[1:]), np.nan]
        for n in by[sy[s]]:
            b = np.searchsorted(i, e.k.values[n]); v = u[max(0, b - 61):b - 1]; hs[n] = np.sqrt(max(4 * np.nanmean(v), 0)) / 2 if len(v) > 20 else np.nan
    del y; c.unregister("w")
e["hs"] = hs; e["day"] = days[e.k.values]; e["end"] = END[e.j.values]; e["last"] = LAST[e.j.values]
e.to_parquet(W / "ev.parquet"); np.savez(W / "paths.npz", L=np.array(path), has=np.array(pr), IWM=IWM, SPY=SPY, days=days)
e["y"] = pd.to_datetime(e.day).dt.year; b = e[(e.cap.between(4e7, 3e8)) & (e.p0 >= 2)]
print("events", len(e), "in the band", len(b)); print(b.groupby("y").agg(n=("k", "size"), cos=("j", "nunique"), yahoo=("src", "mean"), j5=("jump", lambda x: (x > np.log(1.05)).sum()), hs=("hs", "median"), nohs=("hs", lambda x: x.isna().mean()), dead=("last", lambda x: (x < T - 25).mean())).round(3).to_string())
