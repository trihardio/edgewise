"""The figures on the cards of the four Filing Drift accounts and the Insider Scorecard, in the form that trades, with the dead companies in.

review_us_dead gives them for a blend of five versions chosen each January. The accounts trade the simple form ($50 to 300 million, score over .98,
21 sessions, 20 places), so this runs that form alone on the same table, scores, prices and simulator:
- Filing Drift: bought at the next close. First auction: bought at the first open or close after the report.
- Hedged: IWM short for the whole invested part while it trails SPY over 126 sessions, decided on last evening's figures, changed at the open, 1.5% a year.
- Fresh: without picks whose results came out 3 to 63 sessions before.
- Insider Scorecard: nothing earned on idle money, as in the account.

Run: .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_filing_drift_fresh.py   (about 10 seconds, 0.6 GB)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent / "review_us_dead"))
import fdlib as f

BAND, CUT, HOLD, PLACES = f.VER[f.SIMPLE]
OPEN_WORSE = 0.001  # the reviewer's worse opening price


def account(R, E, limit=99, cost=1.0):
    ok = E["ok"] & (E["age"] < limit) & (E["sc"] > CUT) & (E["mc"] >= f.BANDS[BAND][0]) & (E["mc"] < f.BANDS[BAND][1])
    k = np.flatnonzero(ok)
    k = k[np.lexsort((-E["sc"][k], E["i"][k]))]
    ret, invested, taken, result = f.sim(R, E["i"][k], E["j"][k], E["eo"][k] * (1 + OPEN_WORSE * cost), E["hc"][k] * cost, HOLD, PLACES)
    late = f.yr[E["i"][k[taken]]] >= 2016
    return ret, invested, f"{late.sum()} trades, {100 * (result[late] > 0).mean():.0f}% won"


def hedged(ret, invested, loan=0.015, fee=0.0005):
    """The night at the old size, the change at the open, the day at the new one."""
    ahead = np.cumsum(np.log1p(f.iwm)) - np.cumsum(np.log1p(f.spy))
    behind = np.r_[np.zeros(126), ahead[126:] < ahead[:-126]]
    size, day = np.r_[0, (behind * invested)[:-1]], (1 + f.iwm) / f.iwo - 1
    night = np.r_[0, size[:-1] * (1 + day[:-1])]
    return ret - night * (f.iwo - 1) - size * day - abs(size - night * f.iwo) * fee - size * loan / 252


def next_close(E):
    i = np.where(E["i"] < 0, -1, np.maximum(E["i"], E["a0"] + 1))
    return E | {"i": i, "eo": np.full(len(i), np.nan), "ok": E["ok"] & (i < f.T)}


def insider(R, cost=1.0):
    x = pd.read_parquet(f.W / "ins_new.parquet")
    ok, out = (~x.nofill & (x.i < f.T)).values, []
    for hold in (3, 5, 10):
        score = np.nan_to_num(x[f"q{hold}"].values, nan=-1)
        for top in (0.95, 0.90):
            k = np.flatnonzero((score >= top) & ok)
            k = k[np.lexsort((-score[k], x.i.values[k]))]
            for places in (5, 10):
                out.append(f.sim(R, x.i.values[k], x.j.values[k], x.eo.values[k].astype("f8"), x.cM.values[k] * cost, hold, places, np.zeros(f.T),
                                 int(np.searchsorted(f.days, np.datetime64("2013-01-01"))))[0])
    return np.mean(out, 0)


def main() -> None:
    R, scores = f.paths("new"), np.load(f.W / "grand9_new_drop.npy")
    E = f.table("new", scores)
    E["age"] = f.age(E["j"], E["i"])
    for cost in (1.0, 2.0):
        print(f"== costs x{cost:.0f}: a year, Sharpe (over T-bills), worst fall, without the best year | 2016 to 2026")
        ret, _, n = account(R, next_close(E), cost=cost)
        f.show(f"us-filing-drift ({n})", ret)
        for name, limit in (("us-filing-drift-fast", 99), ("fresh news only", 3)):
            ret, invested, n = account(R, E, limit, cost)
            f.show(f"{name} ({n})", ret)
            f.show(f"{name}, hedged", hedged(ret, invested))
        f.show("us-insider-scorecard, 2013 to 2026", insider(R, cost), a="2013-01-01")


if __name__ == "__main__":
    main()
