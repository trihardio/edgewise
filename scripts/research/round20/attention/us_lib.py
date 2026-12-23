"""US panel slice, attention features, forward returns, small book engine. Signals known at the close of day t (views to 19:59 UTC), trades at the open of t+1."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).parent; O = ME / "data/us"
days = pd.DatetimeIndex(np.load(O / "days.npy").astype("datetime64[ns]")); cols = pd.read_csv(O / "cols.csv"); T, N = len(days), len(cols)
ld = lambda k: np.load(O / f"{k}.npy", mmap_mode="r")


def views(col="h", src=("wiki_us", "wiki_us_top")):
    """calendar day x issuer views, float32, 0 where the article had none; every finished chunk of the downloads"""
    cal = pd.date_range("2015-05-02", days[-1] + pd.Timedelta(days=1)); fs = sorted(p for s in src for p in (ME / "data" / s).glob("*.parquet")); p = O / f"V_{src[0]}_{len(fs)}_{col}.npy"
    if not p.exists():
        pos = {int(j): k for k, j in enumerate(cols.j)}; V = np.zeros((len(cal), N), "f4")
        for f in fs:
            a = pd.read_parquet(f, columns=["d", "id", col]); d = (pd.to_datetime(a.d) - cal[0]).dt.days.values; k = a.id.astype(float).astype(int).map(pos).values; ok = (d >= 0) & (d < len(cal)); V[d[ok], k[ok].astype(int)] = a[col].values[ok]
        np.save(p, V)
    return cal, np.load(p, mmap_mode="r")


def roll(x, n):
    """sum over the last n rows; nan before n rows exist"""
    c = np.cumsum(np.vstack([np.zeros((1, x.shape[1])), x]), 0, dtype="f8"); r = np.full(x.shape, np.nan, "f4"); r[n - 1:] = (c[n:] - c[:-n]); return r


def oo():
    """return from the open of t to the open of t+1 (a name without opens trades at closes)"""
    R, F = np.array(ld("R")), np.array(ld("O")); F = np.where((F > .5) & (F < 2), F, 1.); r = np.zeros_like(R); r[:-1] = (1 + R[1:]) * F[1:] / F[:-1] - 1; r[-1] = 1 / F[-1] - 1; return r


def universe(lo=1e9, dvmin=5e6):
    """alive, printed in the last 5 days, raw price over $5, market value over lo; dollar volume filter where the volume is known"""
    P, MC, DV = ld("P"), np.array(ld("MC")), np.array(ld("DV20")); pr = pd.DataFrame(np.array(P)).ffill(limit=5).to_numpy(); last = cols["last"].values
    MC = np.where(MC > 5e12, np.nan, MC); return (pr > 5) & (MC > lo) & ~(DV < dvmin) & (np.arange(T)[:, None] < last[None])


def rank(x): return pd.DataFrame(x).rank(axis=1, pct=True).to_numpy("f4")


def resid(x, u, Z, minn=100):
    """rank of x inside u, minus what the ranks of Z explain, day by day; nan outside"""
    y = rank(np.where(u, x, np.nan)) - .5; fin = np.isfinite(y); Zs = [np.nan_to_num(rank(np.where(fin, z, np.nan)) - .5) for z in Z]; o = np.full(y.shape, np.nan, "f4")
    for t in range(len(y)):
        k = fin[t]
        if k.sum() >= minn: A = np.column_stack([z[t, k] for z in Zs]); o[t, k] = y[t, k] - A @ np.linalg.lstsq(A, y[t, k], rcond=None)[0]
    return o


def legs(x, u, r, hold, q=.2):
    """daily returns before cost of the top fifth, the bottom fifth and all ranked names (equal weight, `hold` overlapping daily tranches), and the turnover of top and bottom"""
    k = rank(np.where(u, x, np.nan)); out = []
    for s in (k > 1 - q, k <= q, np.isfinite(k)):
        w = s.astype("f4"); w /= np.maximum(w.sum(1, keepdims=True), 1); W = np.nan_to_num(roll(w, hold) / hold); W = np.vstack([np.zeros((1, N), "f4"), W[:-1]]); out += [(W * r).sum(1), np.abs(np.diff(W, axis=0, prepend=W[:1] * 0)).sum(1)]
    return out


def evaluate(fam, name, x, u, r, holds=(5, 21, 63), y0="2016-07-01", half="2021-07-01", cost=5e-4, borrow=.01, inv=False):
    """prints top-minus-all and bottom-minus-all a year (t) in two halves, and the long-short after costs; logs the long-short in the direction of the first half's sign"""
    from lib2 import log, yrs
    a, h = days.searchsorted(pd.Timestamp(y0)), days.searchsorted(pd.Timestamp(half)); res = {}
    for H in holds:
        t, tt, b, tb, m, _ = legs(x, u, r, H); s = lambda d: f"{252e2 * d.mean():+5.1f} ({d.mean() / d.std() * len(d) ** .5:+4.1f})"; ls = pd.Series(.5 * (t - b), days); sg = np.sign(ls.iloc[a:h].mean()) or 1; net = (sg * ls - .5 * cost * (tt + tb) - .5 * borrow / 252).iloc[a:-1]
        z = log(fam, f"{name} H{H} {'long top' if sg > 0 else 'long bottom'}", net, 252); print(f"{name:12} H{H:2} top-all {s((t - m)[a:h])} {s((t - m)[h:-1])} | bot-all {s((b - m)[a:h])} {s((b - m)[h:-1])} | LS{'+' if sg > 0 else '-'} net sr{z['sr']:5.2f} h2 {np.sqrt(252) * net.iloc[h - a:].mean() / net.iloc[h - a:].std():5.2f} | {yrs(net)}", flush=True); res[H] = net
    return res
