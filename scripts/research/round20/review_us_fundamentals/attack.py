"""Attacks on the data both sides share, using my own picks (grand > .98, $50-300m)."""
from book import *; import duckdb
p, g = np.load("data/ev_p.npz"), np.load("data/grand.npz"); u = g["u"]; t0, e0, j, mc, lp, hs, src, dv20, n60 = (p[k][u] for k in ("t0", "e0", "j", "mc", "lp", "hs", "src", "dv20", "n60")); a = np.load("data/ev_a.npz"); ix = p["ix"][u]; GR, ch = g["grand"], g["ch"]; x, f21 = p["x21"][u], p["f21"][u]; y = yr[t0]
base = (lp >= 2) & (ch < .015) & (e0 >= 0) & (mc >= 5e7) & (mc < 3e8) & (y >= 2014) & np.isfinite(x); q = base & (GR > .98); c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2")
print("picks", q.sum(), "Yahoo", src[q].mean().round(3), "x21 by source: SEC prints", round(100 * x[q & (src == 0)].mean(), 2), "n", (q & (src == 0)).sum(), "Yahoo", round(100 * x[q & (src == 1)].mean(), 2))
# 1 price level: panel price v the SEC's as-printed close of the same day and issuer (all band events, Yahoo names)
R9 = str(R19); tk = c.execute(f"select cik, regexp_replace(tk,'[^A-Z]','','g') tk from '{R9}/tk.parquet' group by 1,2").df(); k = np.flatnonzero((lp >= 1) & (mc > 2e7) & (y >= 2014) & (src == 1))
E = pd.DataFrame(dict(r=k, cik=ciks[j[k]], d0=days[t0[k] - 5].astype("datetime64[ns]"), d1=days[np.minimum(t0[k] + 1, T - 1)].astype("datetime64[ns]"), ys=np.char.replace(YS[j[k]].astype(str), "-", ""))); c.register("E", E)
F = c.execute(f"select r, median(f.p) fp, count(*) n from E join '{R9}/ftd.parquet' f on regexp_replace(f.sym,'[^A-Z]','','g')=E.ys and f.s>E.d0 and f.s<=E.d1 group by 1").df(); ra = np.full(len(u), np.nan); ra[F.r.values] = lp[F.r.values] / F.fp.values; lr = np.abs(np.log(ra)); has = np.isfinite(ra)
for nm, m in (("all Yahoo events", np.isin(np.arange(len(u)), k)), ("picks", q & (src == 1)), ("band", base & (src == 1))): print("level check", nm, "compared", (m & has).sum(), "of", m.sum(), "off by >25%:", round(float((lr[m & has] > .22).mean()), 4), "panel too high", round(float((np.log(ra[m & has]) > .22).mean()), 4))
bad = has & (lr > .22); m = bad & np.isfinite(x) & (lp >= 1); print("events with a wrong level: next 21 sessions over IWM: too high", round(100 * np.nanmean(x[m & (ra > 1)]), 2), "n", (m & (ra > 1)).sum(), "too low", round(100 * np.nanmean(x[m & (ra < 1)]), 2), (m & (ra < 1)).sum())
tmc = np.where(has, mc / ra, mc); m = bad & (tmc >= 5e7) & (tmc < 3e8) & (lp / np.where(has, ra, 1) >= 2) & np.isfinite(x); print("true band but wrong level: n", m.sum(), "x21", round(100 * x[m].mean(), 2), "of them scored > .98", (m & (GR > .98)).sum(), "x21", round(100 * np.nanmean(x[m & (GR > .98)]), 2) if (m & (GR > .98)).any() else "")
print("picks without the wrong levels", round(100 * x[q & ~bad].mean(), 2), "n", (q & ~bad).sum()); np.save("data/ra.npy", ra)
# 2 filing dates v EDGAR's own form index
idx = c.execute(f"describe select * from '{R9}/idx.parquet'").df().iloc[:, :2].values.tolist(); print(idx)
# 3 stale prints: value the exit at the next real print instead of the last one
P = np.load(R19 / "P.npy", mmap_mode="r"); R = panel(); px = np.flatnonzero(q); f2, late = [], 0
for r in px:
    i1 = e0[r] + 21; col = j[r]; v = np.prod(1 + R[e0[r] + 1:i1 + 1, col]) - 1
    if not np.isfinite(P[i1, col]):
        late += 1; w = np.flatnonzero(np.isfinite(P[i1 + 1:i1 + 64, col])); i2 = i1 + 1 + w[0] if len(w) else min(T - 1, LAST[col] + 1); v = np.prod(1 + R[e0[r] + 1:i2 + 1, col]) - 1
    f2.append(v)
f2 = np.array(f2); print("exits on a day without a print", late, "mean 21-session return", round(100 * f21[px].mean(), 2), "with the next real print", round(100 * f2.mean(), 2)); s0 = src[px] == 0; print("SEC-priced picks", round(100 * f21[px][s0].mean(), 2), "->", round(100 * f2[s0].mean(), 2)); print("fill waited past t0+1:", (e0[px] > t0[px] + 1).sum())
# 4 how the trades add up
o = np.sort(f21[px] - 2 * (ch[px] + .0005))[::-1]; print("net trades", len(o), "sum", o.sum().round(1), "without best 10/25/50", *(o[n:].sum().round(1) for n in (10, 25, 50)), "median %", round(100 * np.median(o), 2)); print("ended inside the hold", (LAST[j[px]] < e0[px] + 21).sum(), "of them unexplained", ((LAST[j[px]] < e0[px] + 21) & (END[j[px]] == 2)).sum())
print("dollar volume a day $k: 10/25/50/75%", *(int(v / 1e3) for v in np.nanquantile(dv20[px], [.1, .25, .5, .75])), "half-spread charged % 10/50/90", *(round(100 * v, 2) for v in np.quantile(ch[px], [.1, .5, .9])))
b = np.argsort(-f21[px])[:25]; print("best", [(str(YS[j[px[i]]]) or str(ciks[j[px[i]]]), str(days[e0[px[i]]]), round(float(lp[px[i]]), 2), round(float(f21[px[i]]), 2)) for i in b])
