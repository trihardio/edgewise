"""Walk-forward trees on filing-day events; excess over IWM by slice of the ranking (ranked against the previous 250 sessions' scores), before and after the round trip."""
from lib import *
import gbm
e = np.load(D / "evt.npz"); X, a, j, mc, hs, px, dv, nm = e["X"], e["a"].astype(int), e["j"], e["mc"], e["hs"], e["px"], e["dv"], e["names"]; y0 = 2014; Y = yr[np.minimum(a + 1, T - 1)]
def score(H, fs, seeds=2, tk="ret"):
    y = e[f"y{H}"]; k = [q for q, n in enumerate(nm) if fs == "all" or not n.startswith("m_") or (fs == "acct" and n == "m_mc")]; p = np.full(len(a), np.nan, "f4"); qn = a // 63
    sd = pd.Series(np.clip(y, -.9, 2)).groupby(qn).transform("std").values; mu = pd.Series(np.clip(y, -.9, 2)).groupby(qn).transform("mean").values; t = np.clip((np.clip(y, -.9, 2) - mu) / sd, -3, 4)
    for yy in range(y0, 2027):
        te = np.flatnonzero(Y == yy); f = np.searchsorted(yr, yy); tr = np.flatnonzero((a + 1 + H < f) & np.isfinite(t)); B, E = gbm.bins(X[tr][:, k]); bt = gbm.bins(X[te][:, k], E)[0]; p[te] = np.mean([gbm.predict(bt, gbm.fit(B, t[tr].astype("f4"), seed=z)) for z in range(1, seeds + 1)], 0)
    return p
def rel(p):
    """share of the previous 250 sessions' scores below this one, so the cut is known that evening"""
    o = np.full(len(p), np.nan, "f4"); s = np.argsort(a, kind="stable"); A, Q = a[s], p[s]
    for x in np.unique(A[np.isfinite(Q)]):
        i, h = np.searchsorted(A, x - 250), np.searchsorted(A, x); w = np.sort(Q[i:h][np.isfinite(Q[i:h])]); z = slice(h, np.searchsorted(A, x, side="right"))
        if len(w) > 800: o[s[z]] = np.searchsorted(w, Q[z]) / len(w)
    return o
def show(tag, r, H, lo=5e7, hi=1e15):
    y = np.clip(e[f"y{H}"], -1, 5); u = (mc >= lo) & (mc < hi) & np.isfinite(y) & np.isfinite(r); base = pd.Series(np.where(u, y, np.nan)).groupby(a // 21).transform("mean").values
    for nm_, k in (("top1", r > .99), ("top3", r > .97), ("top10", r > .9), ("bot10", r < .1), ("bot3", r < .03), ("bot1", r < .01)):
        k = k & u; v = y[k] * 100; q = pd.Series(v).groupby(a[k] // 21).mean(); c = 2 * (hs[k].mean() + .0005) * 100; print(f"{tag:22s} {nm_:5s} n {k.sum():5d} mean {v.mean():6.2f} med {np.median(v):6.2f} t {q.mean() / q.std() * len(q) ** .5 / (H / 21) ** .5:5.1f} cost {c:4.2f} v peers {np.nanmean((y - base)[k]) * 100:5.2f} | " + " ".join(f"{v[Y[k] == b].mean():.1f}" if (Y[k] == b).any() else "-" for b in range(y0, 2027)), flush=True)
if __name__ == "__main__":
    out = {}
    for H in (21, 63):
        for fs in ("all", "acct"):
            p = score(H, fs); r = rel(p); out[f"{fs}{H}"] = p
            for bn, lo, hi in (("50-300m", 5e7, 3e8), ("300m-2b", 3e8, 2e9), ("2b+", 2e9, 1e15)): show(f"{fs} H{H} {bn}", r, H, lo, hi)
    np.savez(D / "evm.npz", **out)
