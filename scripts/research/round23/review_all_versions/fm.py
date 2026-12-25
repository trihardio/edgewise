"""Reviewer's own test of the Flow Machine claim: one layer picked each January against the two best, in one simulator.
Panel: the round 19 reviewer's panel, built from raw archive bars. Weights drift during the day, every resize is charged."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
D = ROOT / "scripts/research/round19/review_flowbook/data"
P = {k: pd.read_parquet(D / f"{k}.parquet") for k in "open close qv taker fsig fpnl".split()}
cols = [c for c in P["close"] if c != "BTCSTUSDT"]
P = {k: v.reindex(columns=cols).astype(float) for k, v in P.items()}
C, idx = P["close"], P["close"].index
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
SIDE = np.array([7e-4 if c in MAJ else 15e-4 for c in cols])
med = P["qv"].rolling(30, min_periods=15).median(); RK = med.rank(axis=1, ascending=False)
age = C.notna().cumsum().where(C.notna()); inv = 1 / C.pct_change(fill_method=None).rolling(30, min_periods=20).std().clip(lower=.01)
last = C.ffill()
OPEN = P["open"].fillna(last.shift(1)).to_numpy(); ALIVE = P["open"].notna().to_numpy(); FUND = np.nan_to_num(P["fpnl"].to_numpy())
NEXT = np.vstack([OPEN[1:], last.to_numpy()[-1:]]); RET = np.nan_to_num(NEXT / OPEN - 1)
NAMES = ["none", "trend", "vt", "trend+vt"]; BAND = {"none": 0, "trend": 0, "vt": .002, "trend+vt": .002}


def account(lists, bands, start="2022-01-01", cmult=1., lag=1, side=SIDE, whole=False):
    """One account trading the mean of several target lists. A band is a number or {year: number}, and is measured on the
    list's own share, which drifts with prices (a shadow book); `whole` measures it on the account's holding instead."""
    k = len(lists); W = [np.asarray(x) for x in lists]; n = len(idx); i0 = idx.get_loc(pd.Timestamp(start, tz="UTC"))
    sh = np.zeros((k, len(cols))); o = np.zeros((n, 5))
    for t in range(i0, n):
        y = idx[t].year; new = np.empty_like(sh); old = sh.sum(0)
        B = [b[y] if isinstance(b, dict) else b for b in bands]
        for i in range(k):
            g = np.nan_to_num(W[i][t - lag]) * ALIVE[t] / k
            new[i] = g if whole else np.where((np.abs(g - sh[i]) > B[i] / k) | (g == 0), g, sh[i])
        h = new.sum(0)
        if whole: h = np.where((np.abs(h - old) > max(B)) | (h == 0), h, old); new[:] = h / k
        d = np.abs(h - old); c = (d * side).sum() * cmult; f = h @ FUND[t]; r = h @ RET[t] - f - c
        o[t] = r, d.sum(), np.abs(h).sum(), c, -f; sh = new * (1 + RET[t]) / (1 + r)
    return pd.DataFrame(o, idx, ["ret", "turn", "gross", "cost", "fund"]).iloc[i0:]


def stats(r):
    e = (1 + r).cumprod(); y = len(r) / 365; g = (1 + r).groupby(r.index.year).prod(); ex = r[r.index.year != g.idxmax()]
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(r.mean() / r.std() * 365 ** .5, 2),
                dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1), vol=round(100 * r.std() * 365 ** .5, 1),
                nobest=round(100 * ((1 + ex).prod() ** (365 / len(ex)) - 1), 1), years=" ".join(f"{k % 100}:{100 * v - 100:+.1f}" for k, v in g.items()))


def voltarget(w, tgt=.15, n=60, cap=3, floor=.05):
    r = last.pct_change(fill_method=None).fillna(0).to_numpy(); W = w.to_numpy(); s = np.full(len(idx), np.nan)
    for t in range(n, len(idx)): s[t] = (r[t - n + 1:t + 1] @ W[t]).std() * 365 ** .5
    return w.mul(pd.Series(np.minimum(tgt / np.maximum(s, floor), cap), idx).fillna(0).ewm(span=5).mean(), axis=0)


def uni(top): return (RK <= top) & (med >= 2e6) & (age >= 30) & C.notna()


def legs(score, q):
    k = score.rank(axis=1, pct=True); a, b = inv.where(k > 1 - q), inv.where(k <= q)
    w = .5 * a.div(a.sum(axis=1), axis=0).fillna(0) - .5 * b.div(b.sum(axis=1), axis=0).fillna(0)
    return w.mul((score.notna().sum(axis=1) >= 15).astype(float), axis=0)


def old_live():
    """Flow Book v1: 7-day taker share minus 3-day funding, top 40 and 80, 20% legs, 7 and 14 day tranches."""
    t7, f3 = P["taker"].rolling(7, min_periods=5).mean(), P["fsig"].rolling(3, min_periods=2).mean(); w = 0
    for top in (40, 80):
        u = uni(top); d = legs((t7.where(u).rank(axis=1, pct=True) - f3.where(u).rank(axis=1, pct=True)).where(u), .2)
        w = w + sum(d.rolling(h, min_periods=1).mean() for h in (7, 14)) / 4
    return w


def trend():
    from lemma.forwardtest import trend_book as tb
    return tb.weights(C, RK, age).fillna(0)


def layers(x, tr): return dict(zip(NAMES, (x, x + tr, voltarget(x), voltarget(x + tr))))


def boot(d, n=4000, block=20, seed=1):
    g = np.random.default_rng(seed); x = d.to_numpy(); m = len(x); k = m // block + 1
    s = [x[((g.integers(0, m, k)[:, None] + np.arange(block)) % m).ravel()[:m]].mean() * 36500 for _ in range(n)]
    return np.percentile(s, [2.5, 97.5]).round(1)


def weekly_t(d):
    w = d.resample("W").sum(); return round(w.mean() / w.std() * len(w) ** .5, 2)
