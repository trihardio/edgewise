"""Shared pieces of the ML lab: the flow book lab's panel and cost engine (read only), rolling refits, the trial log."""
import csv
import sys
import time
import warnings
from pathlib import Path

sys.dont_write_bytecode = True
ME = Path(__file__).resolve().parent
sys.path[:0] = [str(ME / "data/pylib"), str(ME.parent / "flowbook")]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import lightgbm as lgb  # noqa: E402
from lib import MAJ, R17, Panel, fifths, hold, pnl, pnl_maker, stat, years  # noqa: E402,F401

warnings.filterwarnings("ignore")
META = ("d", "s", "rank", "vol", "y1", "y3", "y7", "y14", "y28")
LGB = dict(objective="regression", learning_rate=.03, num_leaves=15, min_data_in_leaf=1000, feature_fraction=.3,
           bagging_fraction=.5, bagging_freq=1, lambda_l2=10., max_bin=63, num_threads=2, verbose=-1)


def log(kind, nm, x, start="2022-01-01"):
    x = x[x.index >= pd.Timestamp(start, tz="UTC")]
    s = stat(x)
    print(f"{nm:44} sr{s['sr']:5.2f} cagr{s['cagr']:6.1f} dd{s['dd']:5.1f} vol{s['vol']:5.1f} | {years(x)}", flush=True)
    with open(ME / "trials.csv", "a", newline="") as f:
        csv.writer(f).writerow([kind, nm, x.index[0].date(), x.index[-1].date(), *(round(s[k], 3) for k in ("sr", "cagr", "dd", "vol")), years(x)])
    return s


def target(L, h, kind):
    y, d = L[f"y{h}"], L.d.to_numpy()
    if kind == "rank":
        return (y.groupby(d).rank(pct=True) - .5).to_numpy(np.float32)
    z = (y - y.groupby(d).transform("median")) / (L.vol.clip(lower=.01) * np.sqrt(h))
    return z.clip(-3, 3).to_numpy(np.float32)


def roll(P, L, cols, h, kind="volz", model="lgb", step=3, halflife=None, rounds=300, start="2021-07-01", seeds=(0,), par={}, w=None, imp=None):
    """Refit every `step` months on rows whose outcome was complete before the first decision of the block."""
    X, y, d = L[cols].to_numpy(np.float32), target(L, h, kind), L.d.to_numpy().astype(int)
    out = np.full(len(d), np.nan, np.float32)
    idx = P.idx
    n = np.bincount(d, minlength=len(idx))
    for t0 in pd.date_range(start, idx[-1].tz_localize(None), freq=f"{step}MS", tz="UTC"):
        i, j = idx.searchsorted(t0), min(idx.searchsorted(t0 + pd.DateOffset(months=step)), len(idx))
        last = i - 1 - h - 2                              # row t is judged on opens t+1..t+1+h; the first score uses close i-1
        tr = (d <= last) & np.isfinite(y)
        te = (d >= i - 1) & (d < (j - 1 if j < len(idx) else j))
        ww = 1. / n[d[tr]]                                # every day counts the same
        if halflife:
            ww = ww * .5 ** ((last - d[tr]) / halflife)
        if model == "ridge":
            A, b = np.nan_to_num(X[tr]), y[tr]
            G = (A * ww[:, None]).T @ A
            out[te] = np.nan_to_num(X[te]) @ np.linalg.solve(G + .1 * np.trace(G) / len(cols) * np.eye(len(cols)), (A * ww[:, None]).T @ b)
            continue
        D, s = lgb.Dataset(X[tr], y[tr], weight=ww / ww.mean(), free_raw_data=True), 0
        for sd in seeds:
            m = lgb.train({**LGB, **par, "seed": sd}, D, rounds)
            s = s + m.predict(X[te], num_threads=2)
            if imp is not None:
                imp.append(pd.Series(m.feature_importance("gain"), cols, name=t0))
        out[te] = s / len(seeds)
    return out


def wide(P, L, v):
    S = np.full((len(P.idx), len(P.cols)), np.nan)
    S[L.d.to_numpy().astype(int), L.s.to_numpy().astype(int)] = v
    return pd.DataFrame(S, P.idx, P.cols)


def book(P, S, H, tops=(40, 80), qs=(.1, .2, .3)):
    return hold(sum(fifths(P, S.where(P.uni(t)), q) for t in tops for q in qs) / len(tops) / len(qs), H)
# Positioning files exist mostly for coins that were or soon would be in the top 100: below rank 100 "has data" itself predicts +7 to +22%
# in 14 days. So these facts are never used on wide slices.
POS = ["oi7", "oi30", "oi_qv", "flow_oi7", "flow_oi28", "ls7", "ls_chg", "tta7", "ttp7", "smart7"]
