"""Shared loaders with the holdout guard: no bar or funding settlement stamped on or after 2024-07-01 is ever read."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
CUT = pd.Timestamp("2024-07-01", tz="UTC")          # holdout starts here: nothing at or after it is ever read
TRAIN_END = pd.Timestamp("2023-03-31 23:59:59", tz="UTC")
VAL_START, VAL_END = pd.Timestamp("2023-05-01", tz="UTC"), pd.Timestamp("2024-06-30 23:59:59", tz="UTC")
CACHE = ROOT / "data" / "cache" / "binance_vision"
OUT = ROOT / "data" / "results" / "research" / "pump_round1" / "news"
OUT.mkdir(parents=True, exist_ok=True)

def _read(path):
    if not path.exists():
        return None
    try:
        d = pd.read_parquet(path, filters=[("time", "<", CUT)])
    except Exception:
        d = pd.read_parquet(path, filters=[("__index_level_0__", "<", CUT)])
    assert d.empty or d.index.max() < CUT, f"holdout leak {path}"
    return None if d.empty else d

def load_perp(sym, tf="1h"):
    """USDT-M perp candles that traded (quote volume > 0), < CUT. A delisted perp stops at its last real bar."""
    d = _read(CACHE / f"perp_{tf}" / f"{sym}.parquet")
    return None if d is None else d[d["quote_volume"] > 0]

def funding(perp_sym):
    f = CACHE / "funding" / f"{perp_sym}.parquet"
    if not f.exists():
        f = CACHE / "funding_archive" / f"{perp_sym}.parquet"
    if not f.exists():
        return None
    d = pd.read_parquet(f)
    d = d[d.index < CUT]
    assert d.empty or d.index.max() < CUT
    return d["rate"] if len(d) else None

def assert_event_ok(t_known):
    assert pd.Timestamp(t_known) < CUT, f"event {t_known} is in the holdout: never score it"

def r_stats(r):
    r = np.asarray(r, float)
    if not len(r):
        return {"n": 0}
    w, lo = r[r > 0], r[r <= 0]
    aw, al = (w.mean() if len(w) else 0.0), (lo.mean() if len(lo) else 0.0)
    return {"n": int(len(r)), "avg_r": round(float(r.mean()), 3), "win": round(100 * len(w) / len(r), 1),
            "be_win": round(100 * -al / (aw - al), 1) if aw - al > 0 else None}

def t_by_day(entry_time, r):
    g = pd.Series(np.asarray(r, float)).groupby(pd.DatetimeIndex(entry_time).normalize()).mean()
    if len(g) < 3 or g.std(ddof=1) == 0:
        return float("nan"), len(g)
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))), int(len(g))
