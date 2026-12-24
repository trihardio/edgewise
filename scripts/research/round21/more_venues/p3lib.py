"""Part 3 helpers: the reviewer's Big Money Lean engine (round 20, r2_lean.py, imported unchanged) and per-coin caps on top of its weights."""
import itertools, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "round20/review_insider_crypto"))
import r2_lean as rl
VERS = list(itertools.product([(f, n) for f in ("lean", "size", "both") for n in (1, 3, 7)], (.1, .2, .3), (0, .1, .2), (1, 3, 7)))


def books(sig, r, f, can, s0, cost=.0015, vers=VERS, each=None):
    """Same rule as rl.book, all (share, band) pairs at once. Returns every version's net return by signal day; each(i, W) sees every weight table."""
    R = [None] * len(vers); cb = sorted({(v[1], v[2]) for v in vers}); C_, B_ = (np.array(x)[:, None] for x in zip(*cb))
    for k in sorted({v[0] for v in vers}):
        q = rl.rk(np.where(can, sig[k], np.nan)).copy(); q[:s0] = np.nan; ok = np.isfinite(q); n = ok.sum(1); m = q.shape[1]
        L, S = np.zeros((len(cb), m), bool), np.zeros((len(cb), m), bool); W = np.zeros((len(cb), len(q), m), "float32")
        for t in range(s0, len(q)):
            if n[t] < 20: L[:] = S[:] = False; continue
            x = np.where(ok[t], q[t], .5)[None]
            L = ok[t] & ((x > 1 - C_) | (L & (x > 1 - C_ - B_))); S = ok[t] & ((x <= C_) | (S & (x <= C_ + B_)))
            W[:, t] = L / np.maximum(L.sum(1), 1)[:, None] / 2 - S / np.maximum(S.sum(1), 1)[:, None] / 2
        for i, v in enumerate(vers):
            if v[0] != k: continue
            w = W[cb.index((v[1], v[2]))]
            if v[3] > 1:
                c = np.cumsum(np.vstack([np.zeros((1, m)), w]), 0); a = np.maximum(np.arange(len(w)) - v[3] + 1, 0)
                w = ((c[1:] - c[a]) / (np.arange(len(w)) - a + 1)[:, None]).astype("float32")
            R[i] = rl.pnl(w, r, f, cost)[0]
            if each: each(i, w)
    return np.array(R).T


def both(sig, r, f, can, s0, s1, ix, first="2024-07-01", best=20, cost=.0015):
    """Weights of the average of all versions and of the rolling choice (every 1 January and 1 July the 20 best Sharpes on all earlier days), and R."""
    W = {"avg": np.zeros(r.shape, "float32"), "chain": np.zeros(r.shape, "float32")}

    def add(i, w): W["avg"] += w / len(VERS)
    R = books(sig, r, f, can, s0, cost, each=add); pts = [t for t in pd.date_range(first, ix[s1 - 1], freq="MS") if t.month in (1, 7)]; use = {}
    for a, b in zip(pts, pts[1:] + [ix[-1] + pd.Timedelta(days=1)]):
        x = R[s0:s1][ix[s0:s1] < a - pd.Timedelta(days=1)]
        for k in np.argsort(-(x.mean(0) / x.std(0)))[:best]: use.setdefault(int(k), []).append((ix >= a) & (ix < b))
    ks = sorted(use)

    def add2(i, w):
        for m in use[ks[i]]: W["chain"][m] += w[m] / best
    books(sig, r, f, can, s0, cost, [VERS[k] for k in ks], add2)
    return W, R


def cap_vol(W, vol, q=.5):
    """Size down coins wilder than the day's q-quantile of held coins, each side brought back to its old gross."""
    out = np.zeros_like(W)
    for t in range(len(W)):
        w = W[t]; h = w != 0
        if not h.any(): continue
        v = np.where(np.isfinite(vol[t]), vol[t], np.nanmax(np.where(h, vol[t], np.nan)) if np.isfinite(vol[t][h]).any() else 1.); ref = np.quantile(v[h], q)
        x = w * np.minimum(1, ref / np.maximum(v, 1e-9))
        for s in (1, -1):
            k = x * s > 0
            if k.any(): out[t, k] = x[k] * np.abs(w[w * s > 0]).sum() / np.abs(x[k]).sum()
    return out


def cap_pnl(W, r, f, lo=None, hi=None, win=30):
    """A coin that has cost more than `lo` or earned more than `hi` of the account over the last `win` days is not held. Uses days that ended before the fill."""
    out = np.zeros_like(W); C = np.zeros((len(W) + 1, W.shape[1])); g = r - f
    for t in range(len(W)):
        c = C[t] - C[max(t - win, 0)]; w = W[t].copy()
        if lo is not None: w[c < -lo] = 0
        if hi is not None: w[c > hi] = 0
        out[t] = w; C[t + 1] = C[t] + w * g[t]
    return out


def sm(x):
    s = rl.stat(x); return f"{s['cagr']:6.1f} sh {s['sharpe']:5.2f} dd {s['dd']:5.1f} {list(s['yr'].values())}"


def tops(W, r, f, n=10):
    """Sum of returns in %: all coins, without the n best, without the n best and n worst."""
    c = (W * (r - f)).sum(0); o = np.argsort(-c); return round(c.sum() * 100), round(np.delete(c, o[:n]).sum() * 100), round(np.delete(c, np.r_[o[:n], o[-n:]]).sum() * 100)


CUT = pd.Timestamp("2026-08-07")


def okx(names, days, fix=True):
    """OKX's three ratios on the day each value closes. Rows up to mid August 2026 carry the END of their day as stamp, later ones the START (p3_clock2.py: before, a change goes with the return of
    the day before its stamp, -0.28 to -0.42, after with that of the day itself). Stamps up to 7 August are moved back one day; the few old ones after it stay, a day stale, never early."""
    import re
    T = {k: {} for k in ("ttp", "tta", "ls")}; R20 = H.parents[1] / "round20/insider_crypto/data/okx"
    for c in names:
        s = re.sub(r"^1(?:000)+", "", c[:-4]); p = next((q for q in (R20 / f"{s}.parquet", H / f"data/okx/{s}.parquet") if q.exists()), None)
        if p is None: continue
        x = pd.read_parquet(p).drop_duplicates(["col", "t"]).pivot(index="t", columns="col", values="v")
        if fix: x.index = x.index.where(x.index > CUT, x.index - pd.Timedelta(days=1))
        for k in T:
            if k in x: T[k][c] = pd.to_numeric(x[k], errors="coerce").reindex(days)
    return {k: pd.DataFrame(v).reindex(index=days, columns=list(names)).to_numpy("float64") for k, v in T.items()}
