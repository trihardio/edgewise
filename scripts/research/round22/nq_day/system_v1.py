"""The frozen pieces of the Nasdaq day book, as daily gross and cost streams, and the January procedure that weighs them."""
from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd

from lib import G, by_year, stats
from nb import EW, P, path, pnl, sh

warnings.filterwarnings("ignore")
M, OFF, WIN = (.5, .75, 1., 1.25), range(6), (15, 30, 60, 120)


def pieces(p: P) -> dict[str, tuple[pd.Series, pd.Series]]:
    g, days = p.g, p.days
    noise = p.sig[:, -1]
    r1 = p.x[:, -1] / p.Cp - 1
    z = np.r_[np.nan, r1[:-1]] / noise
    band = np.mean([path(p, offset=o, mult=m, exit="vwap", last_entry=360) for o in OFF for m in M], 0)
    ok = ~np.isnan(z)
    w = np.where(z > -1, 1.0, np.where(z > -1.5, .5, 0.0)) * ok
    fade = ((z < -1.5) & (p.gap < 0)) * 1.0
    gr, c = pnl(p, band)
    # night: decided on the 15:55-16:00 close, filled at the 16:00 open; contract change taken out, two sides of cost
    o = pd.DataFrame(g.open).bfill(axis=1).to_numpy()[:, 0]
    last = pd.DataFrame(g.close).ffill(axis=1).to_numpy()[:, -1]
    ew = np.array([d in EW for d in days])
    e16 = np.r_[np.nan, p.fill[:-1, 78]] * np.where(ew, np.r_[np.nan, o[1:] / last[:-1]], 1.0)
    v = np.mean([np.r_[False, (p.x[:, -1] < p.x[:, 77 - m // 5])[:-1]] for m in WIN], 0)
    c2 = 2 * g.cost / p.O
    ng = v * (p.O / e16 - 1)
    # opening range
    s = np.sign(p.x[:, 0] - p.O)
    h, l = p.hi[:, 0], p.lo[:, 0]
    with np.errstate(all="ignore"):
        take = (np.abs(p.x[:, 0] - p.O) / (h - l) >= .25) & (s != 0)
    e, stop, ex, done = p.fill[:, 1], np.where(s > 0, l, h), p.fill[:, 78].copy(), np.zeros(len(s), bool)
    for j in range(1, 78):
        hit = ~done & (((s > 0) & (p.lo[:, j] <= stop)) | ((s < 0) & (p.hi[:, j] >= stop)))
        ex = np.where(hit, np.where(s > 0, np.minimum(stop, p.fill[:, j]), np.maximum(stop, p.fill[:, j])), ex)
        done |= hit
    S = lambda a: pd.Series(np.nan_to_num(np.asarray(a, float)), days)
    return {"plain": (S(gr), S(c)), "band": (S(gr * w), S(c * w)), "fade": (S(-gr * fade), S(c * fade)),
            "night": (S(ng), S(v * c2)), "orb": (S(take * s * (ex - e) / p.O), S(take * c2))}


def table(tags, mult=1.0, end=None):
    out = {}
    for t in tags:
        for k, (g, c) in pieces(P(G(t, None, end))).items():
            out[f"{t}.{k}"] = g - mult * c
    return pd.DataFrame(out).fillna(0)


DAY, NIGHT = ("band", "fade", "orb"), ("night",)


def chain(R: pd.DataFrame, first=2020, use=None, Rc=None):
    """Weights from earlier years only (on R); returns of Rc (default R) with those weights."""
    Rc = R if Rc is None else Rc
    cols = [c for c in R if c.split(".")[1] != "plain" and (use is None or c in use)]
    out, ws = [], {}
    for y in range(first, R.index[-1].year + 1):
        past = R.loc[:f"{y - 1}-12-31", cols]
        k = (past.mean() / past.var()).clip(lower=0).fillna(0)
        for kind in (DAY, NIGHT):
            m = [c for c in cols if c.split(".")[1] in kind and not c.endswith(".fade")]
            t = k[m].sum()
            if t > 0:
                k[m] /= t
        for c in cols:                 # the fade trades only when its market's band stands aside: it gets the day's whole size
            if c.endswith(".fade"):
                n = [x for x in cols if x.endswith(".fade") and k[x] > 0]
                k[c] = 1 / len(n) if c in n else 0
        ws[y] = k.round(2)
        out.append((Rc.loc[str(y), cols] * k).sum(axis=1))
    return pd.concat(out), pd.DataFrame(ws)


if __name__ == "__main__":
    end = sys.argv[1] if len(sys.argv) > 1 else "2023-01-01"
    a = sys.argv[2] if len(sys.argv) > 2 else "2017"
    tags = sys.argv[3].split(",") if len(sys.argv) > 3 else ["NQ", "ES"]
    R, R2 = table(tags, end=end), table(tags, 2.0, end)
    for c in R:
        r = R[c][a:]
        act = r[r != 0]
        print(f"{c:9s} net {sh(r):5.2f} 2x {sh(R2[c][a:]):5.2f} {r.mean() * 1e4:5.2f}bp n{len(act):4d} hit {(act > 0).mean() * 100:.0f}% | {by_year(r)}")
