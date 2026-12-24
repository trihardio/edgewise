"""Shared figures: yearly return, Sharpe, worst fall and return by year of a daily series; pots that are refilled seldom or never."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
R22, RS = H.parent, H.parents[1]


def read(p):
    s = pd.read_csv(p).iloc[:, :2]
    return pd.Series(s.iloc[:, 1].to_numpy(float), pd.to_datetime(s.iloc[:, 0], utc=True).dt.tz_localize(None), name="ret").sort_index()


def st(r):
    """Calendar years for the yearly return, so daily and weekday series compare."""
    r = r.dropna()
    e, y = (1 + r).cumprod(), ((r.index[-1] - r.index[0]).days + 1) / 365.25
    return dict(cagr=round(100 * (float(e.iloc[-1]) ** (1 / y) - 1), 1), sharpe=round(float(r.mean() / r.std() * (len(r) / y) ** .5), 2),
                dd=round(100 * float((1 - e / e.cummax().clip(lower=1)).max()), 1), yr={int(k): round(100 * float((1 + g).prod() - 1), 1) for k, g in r.groupby(r.index.year)})


def show(name, r):
    print(f"{name:52s}", json.dumps(st(r)), flush=True)
    return r


def save(name, r):
    r.rename("ret").rename_axis("date").to_csv(H / f"returns_{name}_one_account.csv", float_format="%.8f")


def pots(X, refill=None):
    """Mean money of the pots in X (days x versions): never refilled, or evened out at the start of every `refill` period ('M')."""
    if refill is None:
        q = (1 + X).cumprod().mean(axis=1)
        return q / q.shift(1).fillna(1) - 1
    return pd.concat([pots(g) for _, g in X.groupby(X.index.to_period(refill))])
