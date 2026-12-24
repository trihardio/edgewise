"""Anatomy of the forced-side effect: legs, delay, what it correlates with, random check."""
from g2 import *
n = 14; l, s, o = L.rolling(n, min_periods=7).sum(), S.rolling(n, min_periods=7).sum(), O.rolling(n, min_periods=1).mean().where(lambda v: v > 1e4); F = -P.fact((l - s) / o)
Um = U & ~np.isnan(F); zF = z(F); days = range(np.flatnonzero(P.idx >= a)[0], len(P.idx) - 1)
rc = lambda A: round(float(np.nanmean([np.corrcoef(zF[t][m], z(A)[t][m])[0, 1] for t in list(days)[::40] for m in [~np.isnan(zF[t]) & ~np.isnan(np.where(U, A, np.nan)[t])]])), 2)
Z = {"mom3": mom[3], "mom7": mom[7], "mom14": mom[14], "mom30": mom[30], "funding": fund, "vol": vol, "lsr": P.fact(np.log(pv("lsr_account"))), "top_lsr": P.fact(np.log(pv("top_lsr_size")))}
print("rank corr of the signal with", {k: rc(v) for k, v in Z.items()})
W = sleeves(F, U, 14); mk = (Um / np.maximum(Um.sum(1, keepdims=True), 1)); M = mk * .5
line(P, np.where(W > 0, W, 0) - M, "long leg against equal weight", a); line(P, np.where(W < 0, W, 0) + M, "short leg against equal weight", a)
for d in (0, 1, 3, 7, 14, 30, 60): line(P, sleeves(np.vstack([np.full((d, F.shape[1]), np.nan), F[:len(F) - d]]) if d else F, U, 1), f"held 1 day, {d} days late", a)
line(P, sleeves(resid(F, [mom[3], mom[7], mom[14], mom[30], fund, vol, Z["lsr"], Z["top_lsr"]]), U, 14), "residual of 4 mom, fund, vol, lsr, top", a)
rng = np.random.default_rng(1); g = []
for k in range(30):
    p = np.full(F.shape, np.nan); b = rng.standard_normal((len(F) // 14 + 2, F.shape[1])); p = np.repeat(b, 14, 0)[:len(F)]; r, *_ = book(P, sleeves(np.where(Um, p, np.nan), U, 14)); g.append(st(r[P.idx >= a])["sh"])
print("random signals, net Sharpe", np.round(np.percentile(g, [5, 50, 95]), 2))
