"""Share of US companies whose sales growth is speeding up, as filed, as a switch for SPY. Families, rolling choice, shifted-switch luck check, daily returns."""
from final import *
b = np.load(D / "base.npz"); tt = b["t"]; M = len(tt); fz = np.load(D / "fac.npz"); keep = fz["keep"]; big = b["mc"][:, keep] >= 3e8; q0 = int(np.flatnonzero(yr[tt] >= 2014)[0]) - 1; d14 = int(np.searchsorted(yr, 2014)); tb = tbill(); A = {}
for nm_, k in (("sales accel", "dqsg"), ("op margin up", "qdom"), ("gross margin up", "qdgm"), ("profit up", "qdni"), ("sales growth", "qsg"), ("sales surprise", "sur"), ("profit surprise", "sue"), ("cash flow up", "qdcfo")): v = np.where(big, fz[k], np.nan); A[nm_] = np.nanmean(np.where(np.isfinite(v), v > 0, np.nan), 1)
def switch(x, form, start=24): z_ = x if form == "level" else np.r_[[np.nan] * 3, x[3:] - x[:-3]]; return np.array([bool(z_[m] > np.nanmedian(z_[start:m])) if m > start + 12 else True for m in range(M)])
def daily(on, base=SPY_, off=tb, lev=1., cost=.0001):
    w = np.zeros(T)
    for m in range(M - 1): w[tt[m] + 2: tt[m + 1] + 2] = on[m]          # signal on the evening of the month's last session, trade at the next close
    w = w * lev; r = w * base + (1 - w) * off - np.maximum(w - 1, 0) * .015 / 252; r[1:] -= np.abs(np.diff(w)) * (cost + .0002); return r, w
G, names = [], []
for k, x in A.items():
    for f in ("level", "3m"): on = switch(x, f); r, w = daily(on); G.append(r); names.append(f"{k} {f}"); s_ = st(r, d14); print(f"{names[-1]:24s} {s_['cagr']:.1f}% sh {s_['sh']:.2f} dd {s_['dd']:.0f} on {on[q0:].mean():.2f} switches {int(np.abs(np.diff(on[q0:].astype(int))).sum())}")
full(SPY_, "SPY"); G = np.array(G)
for top in (1, 5): r, ch = roll(G, names, "sh", top); full(r, f"timer chain top{top}"); print("  ", {y: v[0] for y, v in ch.items()})
on = switch(A["sales accel"], "level"); r, w = daily(on); full(r, "sales accel"); r2, _ = daily(on, lev=2.); full(r2, "sales accel 2x"); base = st(r, d14)["sh"]; sh = []
for s in range(6, M - q0 - 6): o = on.copy(); o[q0:] = np.roll(on[q0:], s); sh.append(st(daily(o)[0], d14)["sh"])
sh = np.array(sh); print("Sharpe", round(base, 2), "against the same switch moved in time: median", np.median(sh).round(2), "95%", np.quantile(sh, .95).round(2), "share as good", (sh >= base).mean().round(3)); print("months on/off", "".join("#" if o else "." for o in on[q0:]))
x = A["sales accel"]; print("level now", x[-4:].round(3), "median", np.nanmedian(x[24:]).round(3), "corr with next month SPY", pd.Series(x[q0:-2]).corr(pd.Series([np.prod(1 + SPY_[tt[m] + 2: tt[m + 1] + 2]) - 1 for m in range(q0, M - 2)])).round(3))
np.savez(D / "timer.npz", r=r, w=w, chain=roll(G, names, "sh", 5)[0] + np.where(yr < 2016, tb, 0))
