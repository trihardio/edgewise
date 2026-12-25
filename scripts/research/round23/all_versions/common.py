"""Shared figures for lab all_versions: every book is run in one simulator, once with the yearly pick and once with the summed positions of many versions."""
import csv
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
ROOT = H.parents[3]
RES = H.parents[1]
(H / "data").mkdir(exist_ok=True)


def st(r):
    r = r.dropna()
    e, y = (1 + r).cumprod(), ((r.index[-1] - r.index[0]).days + 1) / 365.25
    g = r.groupby(r.index.year).apply(lambda v: 100 * ((1 + v).prod() - 1))
    b = g.drop(g.idxmax()) if len(g) > 1 else g
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(r.mean() / r.std() * (len(r) / y) ** .5, 2), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1),
                nobest=round(100 * (np.prod(1 + b / 100) ** (1 / len(b)) - 1), 1), yrs=" ".join(f"{int(k) % 100}:{v:.0f}" for k, v in g.items()))


def show(name, r, r2=None):
    s = st(r)
    print(f"{name[:44]:44s} {s['cagr']:6.1f} /{s['sharpe']:5.2f} /{s['dd']:5.1f} nobest {s['nobest']:5.1f}" + (f" 2x {st(r2)['cagr']:5.1f}/{st(r2)['sharpe']:.2f}" if r2 is not None else "") + f" | {s['yrs']}", flush=True)
    return s


def diff_t(a, b):
    """mean yearly difference a - b in points and its t on weekly sums (paired)"""
    d = (a - b).dropna()
    w = d.groupby(d.index.to_period("W")).sum() if d.index.tz is None else d.tz_localize(None).groupby(d.tz_localize(None).index.to_period("W")).sum()
    return round(100 * w.mean() * 52, 2), round(w.mean() / w.std() * len(w) ** .5, 2)


def save(name, r):
    r = r.rename("ret").rename_axis("date")
    if r.index.tz is not None: r = r.tz_localize(None)
    r.index = r.index.normalize()
    r.to_csv(H / f"returns_{name}.csv", float_format="%.8f")


def trial(book, version, n, s, s2=None, note=""):
    f = H / "trials.csv"
    new = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if new: w.writerow("book version n_versions cagr sharpe dd nobest cagr2x years note".split())
        w.writerow([book, version, n, s["cagr"], s["sharpe"], s["dd"], s["nobest"], "" if s2 is None else s2["cagr"], s["yrs"], note])


def go(book, name, n, r, r2=None, note=""):
    s = show(name, r, r2)
    trial(book, name, n, s, None if r2 is None else st(r2), note)
    return s
