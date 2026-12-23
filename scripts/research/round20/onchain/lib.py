"""On-chain lab, round 20: tables, simulator, statistics, trial log.

Clock. Coin Metrics labels a day d and its PriceUSD is the price at 00:00 UTC of d+1. Chain figures for d come out some hours after that, so a chain
signal of day d trades one full day later (LAG = 2: it earns the return of day d+2). A price signal trades at that same close (lag 1).
"""
import csv, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = H / "data"; LAG = 2; SPOT = .0012


def cm(asset, cols=None):
    f = pd.read_parquet(D / "cm.parquet", filters=[("asset", "==", asset)], columns=None if cols is None else ["asset", "day", *cols])
    return f.drop(columns="asset").set_index("day").sort_index()


def sim(w, ret, cost=SPOT, band=.02):
    """w: weight wanted for the day it is labelled with (already lagged), Series or frame. Cost on the change from the drifted weight."""
    W, R = (np.asarray(x, float).reshape(len(w), -1) for x in (w, ret)); W, R = np.nan_to_num(W), np.nan_to_num(R); c = np.broadcast_to(cost, W.shape)
    out = np.zeros(len(W)); h = np.zeros(W.shape[1])
    for i in range(len(W)):
        t = np.where((np.abs(W[i] - h) > band) | ((W[i] == 0) & (h > 0)), W[i], h); fee = (np.abs(t - h) * c[i]).sum()
        out[i] = (t * R[i]).sum() - fee; h = t * (1 + R[i]) / (1 + (t * R[i]).sum())
    return pd.Series(out, index=w.index)


def st(r, ann=365):
    r = r.dropna(); e = (1 + r).cumprod(); y = len(r) / ann
    return dict(cagr=round(float(e.iloc[-1] ** (1 / y) - 1) * 100, 1), sh=round(float(r.mean() / r.std() * ann ** .5), 2) if r.std() > 0 else 0, dd=round(float((1 - e / e.cummax().clip(lower=1)).max() * 100), 1))


def yr(r): return " ".join(f"{y % 100}:{x * 100:+.0f}" for y, x in ((1 + r).groupby(r.index.year).prod() - 1).items())


def ex_best(r):
    """Yearly growth without the best calendar year."""
    g = (1 + r).groupby(r.index.year).prod(); k = r[r.index.year != g.idxmax()]; return st(k)["cagr"]


def log(family, rows):
    """rows: list of dicts with at least name; appended to trials.csv."""
    p = H / "trials.csv"; new = not p.exists()
    with open(p, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["family", "name", "cagr", "sharpe", "max_dd", "note"])
        for r in rows: w.writerow([family, r["name"], r.get("cagr", ""), r.get("sh", ""), r.get("dd", ""), r.get("note", "")])


if __name__ == "__main__":  # self-check: costs, drift and a known curve
    i = pd.date_range("2020-01-01", periods=4); r = pd.Series([.1, -.1, 0, .1], i)
    assert abs((1 + sim(pd.Series(1., i), r, 0)).prod() - 1.1 * .9 * 1.1) < 1e-12
    x = sim(pd.Series([1, 0, 0, 1.], i), r, .01); assert np.allclose(x, [.09, -.01, 0, .09]); assert st(r)["dd"] == 10.0; print("ok")
