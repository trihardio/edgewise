"""Tender Ride: own the stock while its own company's cash tender is open (20 business days by law), leave before it ends. Offers that mention odd lots = real share tenders, not option swaps. Daily path after the filing, against IWM, with false dates as control."""
from deals import *
y = duckdb.sql(f"select d,c from '{U}/yh.parquet' where sym='IWM' and d>='2009-11-25' order by d").df().drop_duplicates("d"); iwm = pd.Series(y.c.values, y.d.values.astype("datetime64[D]")).pct_change().reindex(days).fillna(0).to_numpy()
def odd():
    x = pd.read_parquet(D / "odd_hits.parquet"); x["fd"] = pd.to_datetime(x.fd); o = x[(x.k == "odd") & (x.form == "SC TO-I")].drop_duplicates("an").sort_values("fd"); key = {str(k).lstrip("0"): j for k, j in col.items()}
    o["j"] = o.cik.astype(str).str.lstrip("0").map(key); o = o.dropna(subset=["j"]); o["j"] = o.j.astype(int); o["i"] = np.searchsorted(days, o.fd.values.astype("datetime64[D]"), side="right"); return o[o.groupby("j").i.diff().fillna(999) > 40]     # i = first session AFTER the filing day
def paths(o, sh=0, L=45):
    A, B, M = [], [], []
    for q in o.itertuples():
        i, j = q.i + sh, q.j
        if i < 130 or i > T - 5 or LAST[j] < i + 2: continue
        p = np.asarray(P[max(0, i - 5):i + 1, j]); p = p[np.isfinite(p)]
        if not len(p) or p[-1] < 2 or not np.isfinite(P[i, j]): continue
        r = np.zeros(L); e = min(T, i + 1 + L); z = np.nan_to_num(np.asarray(R[i + 1:e, j], "f8")); r[:len(z)] = z; m = np.zeros(L); m[:len(z)] = iwm[i + 1:e]; A.append(r); B.append(m)
        dv = np.asarray(DV[i - 30:i, j]); bk = np.asarray(R[i - 130:i - 3, j], "f8"); M.append((i, j, q.name[:30], p[-1], np.nanmedian(dv) if np.isfinite(dv).any() else np.nan, int(SRC[j]), float(np.nansum(np.asarray(R[i - 2:i + 1, j], "f8"))), float(np.nansum(np.asarray(R[max(0, i - 63):i - 2, j], "f8"))), float(np.nanstd(bk)), int((bk == 0).sum())))
    return np.array(A), np.array(B), pd.DataFrame(M, columns="i j name p dv src ann mom sd zero".split())
if __name__ == "__main__":
    o = odd(); A, B, M = paths(o); M["y"] = days[M.i].astype("datetime64[Y]").astype(int) + 1970; X = A - B; print("events", len(M), "Yahoo", (M.src == 1).sum())
    print("mean by day (hedged, capped 15%):", " ".join(f"{k+1}:{v:+.2f}" for k, v in enumerate(100 * np.clip(X, -.15, .15).mean(0)[:32])))
    ex = lambda Z, a, b: np.prod(1 + Z[:, a:b], 1) - 1
    def ln(n, g): u = ex(A[g], 0, 15); v = u - ex(B[g], 0, 15); w = ex(A[g], 0, 17) - ex(B[g], 0, 17); print(f"{n:32} n {g.sum():4} raw15 {100*u.mean():5.2f} t{u.mean()/u.std()*len(u)**.5:4.1f} | hedged15 {100*v.mean():5.2f} med {100*np.median(v):5.2f} t{v.mean()/v.std()*len(v)**.5:4.1f} win {100*(v>0).mean():.0f} worst {100*v.min():.0f} | hedged17 {100*w.mean():5.2f} t{w.mean()/w.std()*len(w)**.5:4.1f}")
    a = np.ones(len(M), bool); ln("all", a); ln("Yahoo names", (M.src == 1).values); ln("not Yahoo", (M.src == 0).values); ln("over $1m a day", (M.dv > 1e6).values); ln("under $1m", ~(M.dv > 1e6).values)
    for lo, hi in ((-9, 0), (0, .03), (.03, .08), (.08, 9)): ln(f"jump at filing {lo} to {hi}", ((M.ann > lo) & (M.ann <= hi)).values)
    for lo, hi in ((-9, -.1), (-.1, .1), (.1, 9)): ln(f"63-day run before {lo} to {hi}", ((M.mom > lo) & (M.mom <= hi)).values)
    for u, v in ((2010, 2013), (2014, 2017), (2018, 2021), (2022, 2026)): ln(f"{u}-{v}", M.y.between(u, v).values)
    for s in (-120, -60, 60, 120):
        a_, b_, m_ = paths(o, s); v = ex(a_, 0, 15) - ex(b_, 0, 15); print(f"false date {s:+}: n {len(v)} hedged15 {100*v.mean():.2f} t{v.mean()/v.std()*len(v)**.5:4.1f}")
    M.to_parquet(D / "ride_ev.parquet"); np.savez(D / "ride_paths.npz", A=A, B=B)
