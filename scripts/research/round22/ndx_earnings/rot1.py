"""Rotation by report reactions: hold the k members with the best score, five staggered weekly parts, trade at the next open (weekly part = close-to-close returns after one session's delay), 5 bps a side.
Scores known at the close of t: ear1 (last reaction z), ear4 (sum of four), min2, share of the last 8 that rose, with and without 12-month momentum."""
from lab import *
k = events(); k = k[k.prt]; z0 = np.clip(k.x0 / k.sd.clip(.008), -8, 8).values; k = k.assign(z=z0); g = k.groupby("q").z
k["e1"] = z0; k["e2"] = np.minimum(z0, g.shift(1)); k["e4"] = g.rolling(4, min_periods=3).sum().reset_index(0, drop=True); k["e8"] = g.rolling(8, min_periods=6).sum().reset_index(0, drop=True); k["w8"] = (k.z > 0).astype(float).groupby(k.q).rolling(8, min_periods=6).mean().reset_index(0, drop=True)
C = np.array(cabn()); r = np.clip(np.nan_to_num(np.array(R)), -.95, 3); live = np.arange(T)[:, None] <= last; age = np.full((T, N), 999, "i2"); SC = {}
for c in ("e1", "e2", "e4", "e8", "w8"): SC[c] = np.full((T, N), np.nan, "f4")
for q, gg in k.groupby("q"):
    rd = gg.rd.values
    for i, a in enumerate(rd):
        b = rd[i + 1] if i + 1 < len(rd) else min(T, a + 90); b = min(b, a + 90, T)
        for c in SC: SC[c][a:b, q] = gg[c].values[i]
def pr(x): return pd.DataFrame(x).rank(axis=1, pct=True).values
mo = np.full((T, N), np.nan, "f4"); mo[252:] = C[232:T - 20] - C[0:T - 252]; m1 = np.full((T, N), np.nan, "f4"); m1[126:] = C[126 + 1:T + 1] - C[1:T - 125]
def book(S, U, K, sign=1):
    """equal weight of the K best, refreshed each session for one fifth of the money, positions of day t earn day t+2 on (signal at close t, bought at the close of t+1: conservative)"""
    W = np.zeros((T, N), "f4"); X = np.where(U & np.isfinite(S), S * sign, -np.inf)
    for t in range(260, T - 2):
        x = X[t]; n = np.isfinite(x).sum()
        if n < K: continue
        j = np.argpartition(-x, K - 1)[:K]; W[t, j] = 1 / K
    H = np.zeros((T, N), "f4")
    for h in range(2, 7): H[h:] += W[:-h] / 5
    H *= live; p = (H * r).sum(1); to = np.abs(np.diff(H, axis=0, prepend=0)).sum(1); return p - 5e-4 * to, to
def rep(lab, p, to):
    m = yr >= 2012; x = p[m]; e = x - qqq[m]; cg = np.exp(np.log1p(x).mean() * 252) - 1; cq = np.exp(np.log1p(qqq[m]).mean() * 252) - 1; dd = (1 - np.cumprod(1 + x) / np.maximum.accumulate(np.cumprod(1 + x))).max()
    print(f"{lab:30s} CAGR {100 * cg:5.1f} (QQQ {100 * cq:.1f}) Sh {x.mean() / x.std() * 15.87:.2f} DD {100 * dd:.0f} vs QQQ {252e2 * e.mean():+.1f}%/y t {e.mean() / e.std() * np.sqrt(len(e)):.1f} turn {252 * to[m].mean():.0f}x |", " ".join(f"{a % 100}:{100 * (np.prod(1 + p[yr == a]) - np.prod(1 + qqq[yr == a])):+.0f}" for a in range(2012, 2027)), flush=True)
mc = np.array(MC); dv = np.array(np.load(D / "dv20.npy", mmap_mode="r")); P_ = np.array(P); big = np.nan_to_num(mc) * nas * (np.nan_to_num(P_) >= 5) * (np.nan_to_num(dv, nan=2e7) >= 2e7); rk = pd.DataFrame(-big).rank(axis=1).values; U3 = (big > 0) & (rk <= 300); del mc, dv, P_
for un, U, K in (("members", mem.astype(bool), 20), ("Nasdaq top 300", U3, 30)):
    H = np.where(U, 1., 0.); H = H / np.maximum(H.sum(1, keepdims=True), 1); H = np.vstack([np.zeros((2, N)), H[:-2]]) * live; rep(un + " equal weight", (H * r).sum(1), np.abs(np.diff(H, axis=0, prepend=0)).sum(1))
    PR = {c: pr(np.where(U, x, np.nan)) for c, x in list(SC.items()) + [("mo", mo), ("m126", m1)]}
    for c in PR: rep(f"{un} {c}", *book(PR[c], U, K))
    for c in ("e2", "e4", "e8"): rep(f"{un} {c}+mo", *book(PR[c] + PR["mo"], U, K))
    rep(f"{un} e4 worst", *book(PR["e4"], U, K, -1))
