"""My own Fall Alarm, from the text of the claim. state(): 1 = money in the book on that day, using returns up to `lag` days earlier."""
import json, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; O = H / "data"; B = ["flowc", "lean_two", "vote_new1", "three_new", "engineA", "fresh_d"]; PLACE = dict(flowc="cr", lean_two="cr", vote_new1="id", three_new="id", engineA="us", fresh_d="us"); BILL = .04 / 365


def state(r, line, back=.5, lag=1, permanent=False):
    """r: daily returns, line in the same units; falls are of the running sum, the top starts at zero"""
    s = np.cumsum(np.nan_to_num(r)); top = np.maximum(np.maximum.accumulate(s), 0); f = top - s; on = np.empty(len(s), bool); h = True
    for i, x in enumerate(f):
        if h and x > line: h = False
        elif not h and x < back * line and not permanent: h = True
        on[i] = h
    return np.r_[np.ones(lag, bool), on[:-lag]]


def stats(x):
    e = np.cumprod(1 + x.to_numpy()); yr = 100 * (e[-1] ** (365 / len(e)) - 1); top = np.maximum(np.maximum.accumulate(e), 1); y = 100 * ((1 + x).groupby(x.index.year).prod() - 1)
    return dict(yr=float(round(yr, 1)), sh=float(round(x.mean() / x.std() * 365 ** .5, 2)), dd=float(round(100 * (1 - e / top).max(), 1)), years=" ".join(f"{v:+.0f}" for v in y))


def equal(x, b, L=21):
    """gain a year at the swings of b, points, with a Newey-West t"""
    d = (x * b.std() / x.std() - b).to_numpy(); u = d - d.mean(); v = u @ u + 2 * sum((1 - k / (L + 1)) * (u[k:] @ u[:-k]) for k in range(1, L + 1)); return float(round(36500 * d.mean(), 2)), float(round(d.mean() * len(d) / v ** .5, 1))
if __name__ == "__main__":   # check: falls past the line, comes back at half
    s = state(np.array([.1, -.2, 0, .13, 0, 0]), .15); assert s.tolist() == [True, True, False, False, True, True], s
