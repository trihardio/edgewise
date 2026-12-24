"""Is the short-VIX box more than leveraged stocks? Compare with the S&P held on the same days, at the same volatility, and all the time."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from vxbox import *
o1, o2 = [], []; cols = [c for c in X if c[-1] == 0]
for y in range(2010, 2027):
    p = X[cols].loc[:str(y - 1)]; q = (p.mean() / p.std() * 252 ** .5).where((p != 0).sum() > 100).sort_values(ascending=False); o1.append(X[q.index[0]].loc[str(y)]); o2.append(X[q.index[:20]].loc[str(y)].mean(axis=1))
R = {"roll best": pd.concat(o1).astype(float), "roll top20": pd.concat(o2).astype(float)}
for k in ((("RC21", "<", .5, ">", .3, -1, 0)), ("COR3M", "<", .5, ">", .3, -1, 0), ("COR1M", "<", .7, ">", .5, -1, 0)): R[str(k)] = X[k].loc["2010":].astype(float)
R["short VX when VIX rank<.5 only"] = run((kv < .5) * -1., 0).loc["2010":]; R["short VX always"] = run(pd.Series(-1., P.index), 0).loc["2010":]; R["short VX when f1<f2*.95"] = run((P.f1 < .95 * P.f2) * -1., 0).loc["2010":]
def ols(y, x): 
    A = np.c_[np.ones(len(x)), x]; b, *_ = np.linalg.lstsq(A, y, rcond=None); e = y - A @ b; se = np.sqrt(np.linalg.inv(A.T @ A)[0, 0] * e.var() * len(y) / (len(y) - 2)); return b, b[0] / se
s = ex.reindex(R["roll best"].index); print("S&P always: Sharpe 2010+", round(sr(s), 2), "2019+", round(sr(s["2019":]), 2))
for n, r in R.items():
    on = (r != 0); sb = s * on; b, t = ols(r.to_numpy(), sb.to_numpy()); b2, t2 = ols(r["2019":].to_numpy(), sb["2019":].to_numpy()); mix = s / s.std() + r / r.std()
    print(f"{n:42s} Sharpe {sr(r):.2f} vol {r.std()*1587:.1f} on {on.mean():.2f} | S&P same days {sr(sb):.2f} beta {b[1]:.2f} alpha %/yr {b[0]*25200:.1f} t {t:.1f} | 2019+ alpha {b2[0]*25200:.1f} t {t2:.1f} | corr S&P {r.corr(s):.2f} | S&P plus box half risk each {sr(mix):.2f} 2019+ {sr(mix['2019':]):.2f} worst {r.min()*100:.1f} on {r.idxmin().date()}")
w = ((kv < .5) & (K["RC21"] > .3)).loc["2017-12-15":"2018-02-12"]; print("RC21 box around Feb 2018:", {d.strftime("%m-%d"): int(v) for d, v in w.items() if d >= pd.Timestamp("2018-01-20")}); print("VX largest jumps", P.vx.nlargest(6).round(2).to_dict())
