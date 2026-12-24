"""Shared tools of the sure_calls lab: honest lower bounds, refusing thresholds, rolling chains.
Every hit rate is judged by blocks of time (the length of the call), never by rows: 500 stocks on one day are one observation."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta, t as tdist

H = Path(__file__).resolve().parent
RS = H.parents[1]
ROOT = RS.parents[1]
DATA = H / "data"
sys.path.append(str(RS / "round19/ml_crypto/data/pylib"))
LEVELS = (.80, .90, .95, .99)


def low(hit, block, conf=.90):
    """Lower bound of the hit rate at one-sided confidence `conf`, counting blocks: the smaller of a clustered t bound and
    Clopper-Pearson with as many tries as there are blocks. conf 0 gives the plain average."""
    hit = np.asarray(hit, float)
    if len(hit) == 0:
        return 0., 0
    _, b = np.unique(np.asarray(block), return_inverse=True)
    n = np.bincount(b).astype(float)
    e = np.bincount(b, 1 - hit)
    B = len(n)
    if B < 3:
        return 0., B
    p = e.sum() / n.sum()
    if not conf:
        return 1 - p, B
    se = np.sqrt(B / (B - 1) * ((e - p * n) ** 2).sum()) / n.sum()
    k = p * B
    up = beta.ppf(conf, k + 1, max(B - k, 1e-9))
    return 1 - max(p + tdist.ppf(conf, B - 1) * se, up), B


def threshold(p, hit, block, target, conf=.90, minrows=30, minblocks=6):
    """Lowest score from which every call made so far would have been right at least `target` of the time (by its bound)."""
    q = np.unique(np.quantile(p, np.r_[np.linspace(0, .98, 50), .985, .99, .995]))
    best = np.inf
    for c in q[::-1]:
        m = p >= c
        if m.sum() < minrows:
            continue
        lo, B = low(hit[m], block[m], conf)
        if B < minblocks:
            continue
        if lo >= target:
            best = c
    return best


def chain(d, target, first, conf=.90, last=2026):
    """d: t (decision day), end (day the answer is known), p (walk-forward score, higher = surer), hit, block. One threshold a year,
    from answers known before that year."""
    out = []
    for y in range(first, last + 1):
        j = pd.Timestamp(y, 1, 1)
        a = d[d.end < j]
        b = d[(d.t >= j) & (d.t < pd.Timestamp(y + 1, 1, 1))]
        if len(a) < 100 or not len(b):
            continue
        c = threshold(a.p.to_numpy(), a.hit.to_numpy(float), a.block.to_numpy(), target, conf)
        out.append(b[b.p >= c].assign(thr=c))
    return pd.concat(out) if out else d.iloc[:0]


def show(x, net="net", months=None):
    """Hit rate, bound, calls a month, blocks, average, when right, when wrong, worst, worst year."""
    if not len(x):
        return dict(n=0)
    lo, B = low(x.hit, x.block)
    y = x.groupby(x.t.dt.year).hit.agg(["mean", "size"])
    months = months or max(1, (x.t.max() - x.t.min()).days / 30.4)
    r = dict(n=len(x), hit=100 * x.hit.mean(), low=100 * lo, blocks=B, per_month=len(x) / months, worst_year=f"{int(y['mean'].idxmin())}:{100 * y['mean'].min():.0f}", years=len(y))
    if net in x:
        w = x[x.hit < .5][net]
        r |= dict(avg=100 * x[net].mean(), med=100 * x[net].median(), right=100 * x[x.hit > .5][net].mean(), wrong=100 * w.mean() if len(w) else np.nan, worst=100 * x[net].min())
    return r


def table(rows):
    print(pd.DataFrame(rows).to_string(index=False, float_format=lambda v: f"{v:.2f}"))


def logit(X, y, w, Xt, lam=50., steps=8):
    """Weighted ridge logit; facts clipped to their own 1st and 99th percentile, holes filled with the median."""
    lo, md, hi = np.nan_to_num(np.array([np.nanpercentile(X[:, i], [1, 50, 99]) for i in range(X.shape[1])]).T)
    f = lambda a: np.where(np.isfinite(a), np.clip(a, lo, hi), md)
    cut = [slice(i, i + 50000) for i in range(0, len(X), 50000)]        # in pieces: a float64 copy of a million rows is over 1 GB
    m1 = sum(f(X[c]).sum(0) for c in cut) / len(X)
    sd = np.sqrt(sum(((f(X[c]) - m1) ** 2).sum(0) for c in cut) / len(X)) + 1e-9
    g = lambda a: np.c_[np.ones(len(a)), (f(a) - m1) / sd]
    b = np.zeros(X.shape[1] + 1)
    w = w / w.mean()
    R = np.eye(len(b)) * lam
    R[0, 0] = 0
    for _ in range(steps):
        K, v = R.copy(), -R @ b
        for c in cut:
            A = g(X[c])
            q = 1 / (1 + np.exp(-A @ b))
            K += A.T @ (A * (w[c] * q * (1 - q))[:, None])
            v += A.T @ (w[c] * (y[c] - q))
        b += np.linalg.solve(K, v)
    return np.concatenate([g(Xt[i:i + 50000]) @ b for i in range(0, len(Xt), 50000)])


def walk(X, y, t, end, first, last=2026, leaves=15, trees=250, min_leaf=400, seeds=2, fit=None):
    """Chance of y, made each January from rows whose answer was already known. Half boosted trees, half ridge logit. Every day weighs the same."""
    import lightgbm as lgb
    t, end = pd.Series(np.asarray(t)), pd.Series(np.asarray(end))
    p = np.full(len(y), np.nan, "f4")
    imp = 0
    w = 1 / t.map(t.value_counts()).to_numpy("f8")
    for yr in range(first, last + 1):
        j = pd.Timestamp(yr, 1, 1)
        tr = (end < j).to_numpy() if fit is None else (end < j).to_numpy() & fit
        te = ((t >= j) & (t < pd.Timestamp(yr + 1, 1, 1))).to_numpy()
        if tr.sum() < 1000 or not te.any() or y[tr].min() == y[tr].max():
            continue
        z, Xa, Xb = 0, X[tr], X[te]
        for s in range(seeds):
            # the native call: the scikit-learn wrapper copies the table to float64, 1.8 GB for the US one
            q = dict(objective="binary", learning_rate=.03, num_leaves=leaves, min_child_samples=min_leaf, colsample_bytree=.5, subsample=.5, subsample_freq=1, reg_lambda=20, random_state=s, num_threads=2, verbose=-1)
            m = lgb.train(q, lgb.Dataset(Xa, y[tr], weight=w[tr] / w[tr].mean()), trees)
            z = z + m.predict(Xb, raw_score=True) / seeds
            imp = imp + m.feature_importance("gain")
        z = z + logit(Xa, y[tr], w[tr], Xb)
        p[te] = 1 / (1 + np.exp(-z / 2))
    return p, imp


def curve(d, first, confs=(.0, .90), levels=LEVELS, net="net", name="", months=None):
    """The whole curve of one statement: base rate, then every wanted level; thresholds by the past average and by the proved bound."""
    b = d[d.t.dt.year >= first]
    months = months or max(1, (b.t.max() - b.t.min()).days / 30.4)
    R = [dict(call=name, want="all", rule="-", **show(b, net, months))]
    keep = {}
    for lev in levels:
        for c in confs:
            x = chain(d, lev, first, c)
            R.append(dict(call=name, want=int(round(100 * lev)), rule="proved" if c else "average", **show(x, net, months)))
            keep[lev, c] = x
    return R, keep


if __name__ == "__main__":  # self-check: the bound holds on made-up clustered answers, and a threshold on noise stays shut
    rng = np.random.default_rng(0)
    miss = 0
    for _ in range(400):
        b = np.repeat(np.arange(60), 20)
        pb = np.repeat(rng.beta(18, 2, 60), 20)
        miss += low(rng.random(1200) < pb, b)[0] > .9
    assert miss / 400 < .13, miss / 400
    p = rng.random(5000)
    assert np.isinf(threshold(p, (rng.random(5000) < .6).astype(float), np.arange(5000) // 20, .9))
    print("ok, bound broken in", miss / 400, "of made-up samples (allowed .10)")
