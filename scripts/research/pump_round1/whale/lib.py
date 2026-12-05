"""Pump round 1, WHALE search (P1-P3): shared loaders with the holdout guard.

Protocol: vault/30-Research/2026-12-05 Pump and dump strategies, round 1.md (read only).

Holdout guard: every bar, funding and metrics file is read with a parquet filter `time < 2024-07-01` where the file
allows it, and the cut is asserted again on what was read. Point-in-time member lists keep months before 2024-07 only.
Nothing in this search reads a row stamped on or after CUT.

Windows: training entries < TRAIN_END (2023-04-01, i.e. through 2023-03-31); gap 2023-04 (30 days, longer than the
longest hold of 72 h); validation entries VAL_START (2023-05-01) .. 2024-06-30.

Metrics causality rule (fixed before any return was computed): a metrics row stamped T (create_time, UTC) is used only
for decisions taken at or after T + 5 min. A decision at the close of a 1 h bar that opened at t (close = t + 1 h) uses
the last row with create_time <= t + 1 h - 5 min. This holds whether the row describes the 5 minutes ending at T or the
5 minutes starting at T. The archive equals Binance's live 5 m endpoints at the same timestamp (main session check,
2026-12-03, BTC and DOGE); rows are not sorted in the files and are sorted here.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[4]
RESEARCH = ROOT / "scripts" / "research"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(RESEARCH))

CUT = pd.Timestamp("2024-07-01", tz="UTC")          # holdout starts here: nothing at or after it is ever read
TRAIN_END = pd.Timestamp("2023-04-01", tz="UTC")    # training entries before this
VAL_START = pd.Timestamp("2023-05-01", tz="UTC")    # validation entries VAL_START .. CUT
CACHE = ROOT / "data" / "cache" / "binance_vision"
MCACHE = CACHE / "metrics"
OUT = ROOT / "data" / "results" / "research" / "pump_round1" / "whale"
OUT.mkdir(parents=True, exist_ok=True)
MAJORS = {"BTCUSDT", "ETHUSDT"}


def _index_col(path: Path) -> str:
    meta = pq.read_schema(path).pandas_metadata or {}
    cols = meta.get("index_columns") or ["time"]
    return cols[0] if isinstance(cols[0], str) else "time"


def _read_cut(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    d = pd.read_parquet(path, filters=[(_index_col(path), "<", CUT)])
    assert d.empty or d.index.max() < CUT, f"holdout leak {path}"
    return None if d.empty else d


def perp_1h(sym: str) -> pd.DataFrame | None:
    """USDT-M perp 1 h candles that traded (quote volume > 0), < CUT."""
    d = _read_cut(CACHE / "perp_1h" / f"{sym}.parquet")
    return None if d is None else d[d["quote_volume"] > 0]


def funding(sym: str) -> pd.Series | None:
    """Real funding settlements (rate per settlement, index = settlement time), < CUT."""
    for sub in ("funding", "funding_archive"):
        d = _read_cut(CACHE / sub / f"{sym}.parquet")
        if d is not None:
            return d["rate"].astype(float).sort_index()
    return None


def members(n: int = 9999) -> dict[str, list[str]]:
    """Point-in-time perp lists (crypto_perp_data.members: built from candles before each month), months < 2024-07."""
    raw = json.loads((CACHE / f"perp_members_{n}.json").read_text())
    out = {k: v for k, v in raw.items() if k < "2024-07"}
    assert max(out) < "2024-07"
    return out


MCOLS = ["sum_open_interest", "sum_open_interest_value", "count_toptrader_long_short_ratio",
         "sum_toptrader_long_short_ratio", "count_long_short_ratio", "sum_taker_long_short_vol_ratio"]


def metrics(sym: str) -> pd.DataFrame | None:
    """Every cached 5-min metrics row of `sym` (index = create_time UTC, sorted, deduplicated), < CUT."""
    d = MCACHE / sym
    files = sorted(f for f in d.glob("*.parquet") if f.stem < "2024-07-01") if d.exists() else []
    if not files:
        return None
    m = pd.concat([pd.read_parquet(f) for f in files])
    m = m[~m.index.duplicated(keep="last")].sort_index()
    m = m[m.index < CUT]
    assert m.empty or m.index.max() < CUT
    return None if m.empty else m


def asof(m: pd.DataFrame, col: str, t: np.ndarray) -> np.ndarray:
    """Value of `col` at decision times `t` (int64 ns): the last row with create_time <= t - 5 min (causality rule)."""
    ts = m.index.as_unit("ns").asi8
    pos = np.searchsorted(ts, t - 5 * 60 * 10**9, side="right") - 1
    v = m[col].to_numpy(float)
    out = np.where(pos >= 0, v[np.clip(pos, 0, None)], np.nan)
    stale = (pos >= 0) & (t - 5 * 60 * 10**9 - ts[np.clip(pos, 0, None)] > 30 * 60 * 10**9)
    out[stale] = np.nan   # no row in the 30 min before the decision: a gap, not a reading
    return out


def log(rec: dict, name: str) -> None:
    with open(OUT / name, "a") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
