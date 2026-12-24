"""Calmness as a filter inside Flow Book v2, Winner Picker (average of 48) and Big Money Lean (average of 243).
A vetoed coin's money goes to the other coins on the same side, so the sides keep their size. Control: 40 random vetoes of as many coins,
each coin keeping its draw for 90 days."""
import importlib.util
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
R = HERE.parents[1]


def load(p, name):
    s = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F = load(R / "round19/flowbook/lib.py", "fblib")
P = F.Panel()
lr = np.log(P.c).diff()
sig = {f"vol{n}": lr.rolling(n, min_periods=int(n * .7)).std() for n in (30, 90)}
names = [c.split(":")[1] for c in P.cols]


def books():
    fb = pd.read_parquet(R / "round19/flowbook/data/T_v2.parquet").astype(float).reindex(index=P.idx, columns=P.cols).fillna(0)
    yield "Flow Book v2", fb, lambda T: F.pnl(P, T), P.idx, P.cols, "2022-01-01"
    Z = pd.read_parquet(R / "round19/ml_crypto/data/T_pick.parquet").astype(float).reindex(index=P.idx, columns=P.cols).fillna(0)
    U = P.uni(100).astype(float)
    yield "Winner Picker", (Z - U.div(U.sum(axis=1), axis=0)).fillna(0) / 2, lambda T: F.pnl(P, T), P.idx, P.cols, "2022-01-01"
    L = load(R / "round20/review_insider_crypto/r2_lean.py", "lean")
    W = pd.DataFrame(np.load(R / "round20/review_insider_crypto/data/my_weights.npz")["W"].astype(float), L.days, L.C)
    r, f, _ = L.returns()
    ix = L.days + pd.Timedelta(days=1)
    yield "Big Money Lean", W, lambda T: pd.Series(L.pnl(T.to_numpy(), r, f, .0015)[0], ix), L.days, L.C, "2023-12-01"


def veto(T, bad_long, bad_short):
    lo, sh = T.clip(lower=0), -T.clip(upper=0)
    out = 0
    for x, bad, sg in ((lo, bad_long, 1), (sh, bad_short, -1)):
        y = x.where(~bad, 0) if bad is not None else x
        s = y.sum(axis=1)
        out = out + sg * y.mul((x.sum(axis=1) / s.where(s > 0)).fillna(0), axis=0)
    return out


def wild(s, T, idx, cols):
    bare = [c.split(":")[-1] for c in cols]
    bare = [c if c in names else c + "USDT" for c in bare]
    x = sig[s].set_axis(names, axis=1)
    x.index = x.index.tz_convert(None) if idx.tz is None else x.index
    return x.reindex(index=idx, columns=bare).set_axis(T.columns, axis=1)
