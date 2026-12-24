"""Reviewer's rolling chain: 16 versions (own signals, own boosted trees), picked each January on the daily table of earlier years, traded on real minutes. -> data/tr.parquet (every candidate trade with score), corrected returns"""
import sys
from bk import *
b = np.load(W / "base.npz"); S = load(); S = S[(S.mc >= 7e8) & (S.pp >= 3) & (S.dv >= 5e6) & (S.dv < 1e8)].reset_index(drop=True); last = np.flatnonzero(days <= np.datetime64("2026-02-28"))[-1]
def feat(S, c):
    s = np.sign(S[c].fillna(0)).values; a = S[c].abs().fillna(0).values; cnt = np.bincount(S.t[a > .8], minlength=len(days))[S.t]; r5 = np.array([0.]); k = S.t.values; i = S.i.values
    r5 = sum(b["R"][np.maximum(k - j, 0), i] for j in range(1, 6)); n = (S.n if c == "pm" else S.nd).values
    return np.c_[a, S.wmax, n, np.log(S.mc), np.log(S.dv), np.log(S.dv / S.mc), np.log(S.sd), s, np.log(S.pp), S.nas, S.beta, np.log1p(cnt), s * r5 / S.sd, s * S.ry / S.sd].astype("f4"), s, a
NB = 32
def fit(X, y, ntree=100, lr=.05, lam=500., depth=3, seed=0):
    """symmetric boosted trees on binned features"""
    rng = np.random.default_rng(seed); E = [np.unique(np.quantile(X[:, f], np.linspace(0, 1, NB + 1)[1:-1])) for f in range(X.shape[1])]; B = np.column_stack([np.searchsorted(e, X[:, f], side="right") for f, e in enumerate(E)]).astype("i4"); mu = y.mean(); r = (y - mu).astype("f8"); T = []
    for _ in range(ntree):
        m = rng.random(len(r)) < .5; Bm, rm = B[m], r[m]; leaf = np.zeros(len(rm), "i4"); sp = []
        for d in range(depth):
            best = (-1, 0, 0)
            for f in rng.permutation(X.shape[1])[:7]:
                h = leaf * NB + Bm[:, f]; g = np.bincount(h, rm, NB << d).reshape(-1, NB).cumsum(1); c = np.bincount(h, minlength=NB << d).reshape(-1, NB).cumsum(1); G, C = g[:, -1:], c[:, -1:]; q = (g ** 2 / (c + lam) + (G - g) ** 2 / (C - c + lam)); q[(c < 800) | (C - c < 800)] = 0; q = np.where(q == 0, G ** 2 / (C + lam), q).sum(0); j = int(q.argmax())
                if q[j] > best[0]: best = (q[j], f, j)
            sp.append(best[1:]); leaf = leaf * 2 + (Bm[:, best[1]] > best[2])
        v = np.bincount(leaf, rm, 1 << depth) / (np.bincount(leaf, minlength=1 << depth) + lam) * lr; T.append((sp, v)); full = np.zeros(len(r), "i4")
        for f, j in sp: full = full * 2 + (B[:, f] > j)
        r -= v[full]
    return mu, E, T
def pred(M, X):
    mu, E, T = M; B = np.column_stack([np.searchsorted(e, X[:, f], side="right") for f, e in enumerate(E)]); o = np.full(len(X), mu)
    for sp, v in T:
        l = np.zeros(len(X), "i4")
        for f, j in sp: l = l * 2 + (B[:, f] > j)
        o += v[l]
    return o
Xd, sd_, ad = feat(S, "dg"); Xp, sp_, ap = feat(S, "pm"); hd = ((1 / S.O - 1) - S.beta * S.qoc).values; good = np.isfinite(hd) & (np.abs(hd) < 1); yv = np.clip(sd_ * hd / S.sd.values, -5, 5); S["gd"] = 0.; S["gp"] = 0.
for y in range(2013, 2027):
    m = good & (ad > .8) & (S.yr.values < y); Ms = [fit(Xd[m], yv[m], seed=k) for k in (1, 2, 3)]; te = S.yr.values == y
    S.loc[te, "gd"] = np.mean([pred(k, Xd[te]) for k in Ms], 0) * S.sd.values[te] * 1e4 * (ad[te] > .8); S.loc[te, "gp"] = np.mean([pred(k, Xp[te]) for k in Ms], 0) * S.sd.values[te] * 1e4 * (ap[te] > .8)
S["d1"] = sd_; S["ad"] = ad; S["ap"] = ap; S["hd"] = hd; S.to_parquet(W / "tr.parquet"); vers = [(k, h, t) for h in (5e7, 1e8) for k, ts in (("R", (1.5, 2, 2.5, 3)), ("S", (20, 30, 40, 50))) for t in ts]
def dbook(s):
    s = s[~((s.d1 < 0) & (s.ry <= -.10)) & np.isfinite(s.hd)]; n = s.groupby("t").hd.transform("size"); w = np.minimum(.1, 1 / n); nb = (w * s.d1 * s.beta).groupby(s.t).sum().abs(); r = (w * (s.d1 * s.hd - 1e-3)).groupby(s.t).sum() - nb * 1e-3; o = np.zeros(len(days)); o[r.index] = r; return o
XD = {v: dbook(S[(S.dv < v[1]) & ((S.ad if v[0] == "R" else S.gd) > v[2])]) for v in vers}; pick = {}
for y in range(2014, 2027): p = (year >= 2013) & (year < y); pick[y] = max(vers, key=lambda v: XD[v][p].mean() / XD[v][p].std())
print("picked", {y: f"{v[0]}{v[2]}<{v[1] / 1e6:.0f}m" for y, v in pick.items()})
S["pick"] = False
for y, v in pick.items(): S.loc[(S.yr == y) & (S.dv < v[1]) & ((S.ap if v[0] == "R" else S.gp) > v[2]), "pick"] = True
S.to_parquet(W / "tr.parquet")
