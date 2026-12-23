"""Round 20 crypto_regime lab: the nine round 19 crypto books, daily market facts, weight rules, statistics, trial log.

Timing: a weight for day d uses market facts to the close of d-1 and book returns to d-2 (the options book closes its day later).
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ME = Path(__file__).resolve().parent
RES = ME.parents[1]
R19, D = RES / "round19", ME / "data"
sys.path.insert(0, str(R19 / "flowbook"))
sys.dont_write_bytecode = True
# file, yearly % at 2x cost as the round 19 reviewer measured it (portfolio/lib.py), gross notional of the book per unit
BOOKS = dict(
    flow=("review_flowbook/rebuilt_flow_grid10.csv", 27.9, 1.0),
    ml=("review_ml_crypto/corrected_ml_book_choice_from_all_models.csv", 0.0, 1.0),
    pick=("review_ml_crypto/rebuilt_picker_chooser_with_december.csv", 21.5, 1.0),
    rot=("review_trend/returns_rotation_rebuilt.csv", None, 1.0),
    list=("review_shorts/returns_listing_short_review.csv", 25.0, 2.0),
    bounce=("review_rescue_crypto/returns_failed_bounce_corrected.csv", 11.5, 1.0),
    casc=("review_events/returns_cascade_rebuilt.csv", 11.0, 1.0),
    venue=("review_events/returns_venue_fade_corrected.csv", 6.8, 1.0),
    opt=("review_options/returns_vol_regime_corrected.csv", 9.6, 1.0),
)
NM = list(BOOKS)
GROSS = pd.Series({n: BOOKS[n][2] for n in NM})
MOVE = .0015                                      # cost of moving one unit of notional when a weight changes (alt taker + slippage)


def books(cost=1):
    o = {}
    for n, (p, y2, _) in BOOKS.items():
        d = pd.read_csv(R19 / p)
        s = pd.Series(pd.to_numeric(d.ret).to_numpy(float), pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed").dt.tz_localize(None).dt.normalize())
        s = s.groupby(level=0).apply(lambda x: (1 + x).prod() - 1)
        s = s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0.)
        if cost == 2:                             # flat daily charge that lands on the reviewer's own 2x-cost yearly return
            g = np.log1p(s["2022":"2026-11-30"]).sum() / 1795 * 365
            s = s - (max(0, g - np.log1p(y2 / 100)) if y2 is not None else .02) / 365
        o[n] = s
    return pd.DataFrame(o)


def stat(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    e = np.r_[1., np.cumprod(1 + x)]
    y = len(x) / 365
    return dict(yr=100 * (e[-1] ** (1 / y) - 1), vol=100 * x.std() * 365 ** .5, sr=x.mean() / max(x.std(), 1e-9) * 365 ** .5,
                dd=100 * (1 - e / np.maximum.accumulate(e)).max())


def years(x):
    return " ".join(f"{y % 100}:{100 * ((1 + g).prod() - 1):+.0f}" for y, g in x.groupby(x.index.year))


def log(kind, nm, x, quiet=False):
    s = stat(x)
    if not quiet:
        print(f"{nm:34} yr{s['yr']:6.1f} vol{s['vol']:5.1f} sr{s['sr']:5.2f} dd{s['dd']:5.1f} | {years(x)}", flush=True)
    with open(ME / "trials.csv", "a", newline="") as f:
        csv.writer(f).writerow([kind, nm, x.index[0].date(), x.index[-1].date(), *(round(s[k], 3) for k in ("yr", "vol", "sr", "dd")), years(x)])
    return s


def run(W, R, k=1.0):
    """W: weight per book for each day, already lagged. Costs: the change in weight times the book's gross."""
    W = W.reindex(R.index).fillna(0.)
    dW = (W - W.shift(1).fillna(0)).abs()
    return (W * R.fillna(0)).sum(axis=1) - k * MOVE * (dW * GROSS[W.columns]).sum(axis=1)
