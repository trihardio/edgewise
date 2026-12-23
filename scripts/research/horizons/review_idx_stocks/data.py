"""Independent rebuild of the IDX price panel, written from PREREG.md only (no idx_stocks.py or common.py)."""
import glob
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]


def load(cols=("prev", "close", "volume")):
    fs = sorted(glob.glob(str(ROOT / "scripts/research/round18/idx_new/cache/ss_2*.parquet"))) + [str(ROOT / "data/cache/brief/idx_official.parquet")]
    t = pd.concat([pd.read_parquet(f, columns=["date", "code", *cols]).assign(date=lambda d: d["date"].astype("datetime64[ns]")) for f in fs])
    t = t.drop_duplicates(["date", "code"], keep="last")
    return {c: t.pivot(index="date", columns="code", values=c).astype("float64") for c in cols}


def adjusted(w):
    """Log price built forwards: each day's move is close over the exchange's reference, chained. No later factor is ever used."""
    c, p = w["close"].where(w["close"] > 0), w["prev"].where(w["prev"] > 0)
    last = c.ffill().shift(1)
    ref = p.where(last.notna(), np.nan).fillna(last)
    r = np.log(c / ref)
    x = r.fillna(0).cumsum().where(c.notna())
    first = c.apply(pd.Series.first_valid_index)
    return x, c, last, p, first
