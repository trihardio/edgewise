"""Reviewer's own engine for Big Money Lean, written from the claim text only. 486 versions, average of the 243 follow versions, rolling chain."""
import itertools, sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
Z = np.load(H / "data/panel.npz", allow_pickle=True)
grid, days, C = pd.DatetimeIndex(Z["grid"]), pd.DatetimeIndex(Z["days"]), [str(c) for c in Z["coins"]]
O, F, M = Z["O"].astype("float64"), Z["F"].astype("float64"), Z["M"]


def returns(hour=4, lag=1):
    """Price return and funding from `hour` UTC of day D+lag to the same hour a day later, one row a signal day D. A coin that stops trading earns 0 from its last price."""
    P = pd.DataFrame(O).ffill().to_numpy()
    i = pd.Series(range(len(grid)), grid).reindex(days + pd.Timedelta(days=lag, hours=hour)).to_numpy()
    n = len(days)
    r, f, can = np.zeros((n, len(C))), np.zeros((n, len(C))), np.zeros((n, len(C)), bool)
    for t in range(n):
        if not np.isfinite(i[t]):
            continue
        a = int(i[t])
        b = min(a + 6, len(grid) - 1)
        can[t] = np.isfinite(O[a])
        r[t] = np.where(np.isfinite(P[a]) & (P[a] > 0), P[b] / P[a] - 1, 0)
        f[t] = np.nansum(F[a:b], 0)
    return np.nan_to_num(r), f, can


def rk(x):
    return pd.DataFrame(x).rank(axis=1, pct=True).to_numpy()


def facts(ex, mask, shift=0):
    a, b, c = (pd.DataFrame(np.where(Z[f"{ex}_{k}"] > 0, Z[f"{ex}_{k}"], np.nan)).shift(shift) for k in ("ttp", "tta", "ls"))
    lean, size = np.log(a) - np.log(c), np.log(a) - np.log(b)
    out = {}
    for n in (1, 3, 7):
        l = rk(np.where(mask, lean.rolling(n, min_periods=1).mean(), np.nan))
        s = rk(np.where(mask, size.rolling(n, min_periods=1).mean(), np.nan))
        out |= {("lean", n): l, ("size", n): s, ("both", n): rk(l + s)}
    return out


def book(sig, can, c, band, h, start):
    """Target weights by day: best c long, worst c short, kept until they leave c + band, averaged over h days."""
    n, k = sig.shape
    W = np.zeros((n, k))
    L, S = np.zeros(k, bool), np.zeros(k, bool)
    for t in range(start, n):
        x = np.where(can[t], sig[t], np.nan)
        ok = np.isfinite(x)
        if ok.sum() < 20:
            L[:] = S[:] = False
            continue
        q = pd.Series(x).rank(pct=True).to_numpy()
        L = ok & ((q > 1 - c) | (L & (q > 1 - c - band)))
        S = ok & ((q <= c) | (S & (q <= c + band)))
        W[t] = L / max(L.sum(), 1) / 2 - S / max(S.sum(), 1) / 2
    return pd.DataFrame(W).rolling(h, min_periods=1).mean().to_numpy() if h > 1 else W


def pnl(W, r, f, cost):
    d = np.abs(np.diff(W, axis=0, prepend=np.zeros((1, W.shape[1])))).sum(1)
    return (W * r).sum(1) - (W * f).sum(1) - d * cost, d


def stat(x):
    x = pd.Series(x).dropna()
    e = (1 + x).cumprod()
    return dict(cagr=round(100 * (e.iloc[-1] ** (365 / len(x)) - 1), 1), sharpe=round(float(x.mean() / x.std() * 365 ** .5), 2), dd=round(float(100 * (1 - e / e.cummax()).max()), 1),
                yr={int(y): round(float(100 * ((1 + g).prod() - 1)), 1) for y, g in x.groupby(x.index.year)})


def chain(R, best=20, first="2024-07-01"):
    """On each 1 January and 1 July average the `best` versions by Sharpe on all earlier days. Index = day of the fill."""
    pts = [t for t in pd.date_range(first, R.index[-1], freq="MS") if t.month in (1, 7)]
    out, pick = [], []
    for a, b in zip(pts, pts[1:] + [R.index[-1] + pd.Timedelta(days=1)]):
        p = R[R.index < a - pd.Timedelta(days=1)]
        top = (p.mean() / p.std()).nlargest(best).index
        out.append(R.loc[(R.index >= a) & (R.index < b), top].mean(axis=1))
        pick.append(sum(R.columns[0][0] == c[0] for c in top))
    return pd.concat(out), pick


if __name__ == "__main__":
    r, f, can = returns()
    s0 = int(np.searchsorted(days, pd.Timestamp("2023-11-01")))
    s1 = len(days) - 1                                   # the last full 24 hours start on 2026-12-22 04:00
    fb, fg = facts("B", M), facts("G", M)
    comb = {k: rk(fb[k] + fg[k]) for k in fb}
    vers = list(itertools.product(comb, (.1, .2, .3), (0, .1, .2), (1, 3, 7)))
    res, avgW, turn = {}, {}, {}
    for name, sig in (("both venues", comb), ("binance", fb), ("gate", fg)):
        A = np.zeros((len(days), len(C)))
        for v in vers:
            W = book(sig[v[0]], can, v[1], v[2], v[3], s0)
            A += W / len(vers)
            for sgn in (1, -1):
                g, d = pnl(sgn * W, r, f, 0)
                res[(name, sgn, *v[0], *v[1:])] = (g, d)
        avgW[name] = A
    ix = days + pd.Timedelta(days=1)
    for name in avgW:
        for cost in (.0015, .003):
            R = pd.DataFrame({k[1:]: g - d * cost for k, (g, d) in res.items() if k[0] == name}, ix).iloc[s0:s1]
            m = R[1].mean(axis=1)
            print(name, "cost", cost, "average of 243:", stat(m), "above zero", int((R[1].sum() > 0).sum()), "netted", stat(pd.Series(pnl(avgW[name], r, f, cost)[0], ix).iloc[s0:s1]))
            if name == "both venues" or cost == .0015:
                ch, pick = chain(R)
                print("   chain", stat(ch), "follow picked", pick, "dec", round(100 * float((1 + ch["2026-12"]).prod() - 1), 1), "q4", round(100 * float((1 + ch["2026-10":]).prod() - 1), 1))
                if cost == .0015 and name == "both venues":
                    ch.rename("ret").rename_axis("date").to_csv(H / "data/my_chain.csv")
                    R.to_parquet(H / "data/my_versions.parquet") if False else np.savez_compressed(H / "data/my_versions.npz", R=R.to_numpy("float32"))
                    m.rename("ret").rename_axis("date").to_csv(H / "data/my_average.csv")
    np.savez_compressed(H / "data/my_weights.npz", W=avgW["both venues"].astype("float32"), WB=avgW["binance"].astype("float32"), WG=avgW["gate"].astype("float32"))
