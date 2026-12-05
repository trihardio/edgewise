"""Crypto round 6, TREND search: versions as DSL specs, run on the repo engine, scored on training only.

A version is a dict of parameters (see SPACE); `spec_dict` turns it into a DSL strategy (written to OUT/specs/<vid>.yaml)
that `load_spec` + `batch.stock_spec` + `engine.run` run per coin on the cut bars (common.safe_load). Trades of every
window are stored (OUT/trades/<vid>.parquet), but the search stages read only training rows (`window(t, "train")`);
validation rows are read by select.py for the versions the training stages pick.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

import common as C  # noqa: E402
import custom  # noqa: E402,F401  (registers cbreadth / altbtc / stable)
from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

SPECS, TRADES = C.OUT / "specs", C.OUT / "trades"
SPECS.mkdir(exist_ok=True)
TRADES.mkdir(exist_ok=True)
CAP_DAYS = int(batch.MODES["swing"]["cap_days"])  # 126: the app's swing hold limit (soft exit from 105)

from space import DEFAULT, MANAGE, MKT, full, spec_dict, vid  # noqa: E402,F401


def write_spec(v: dict) -> Path:
    p = SPECS / f"{vid(v)}.yaml"
    if not p.exists():
        p.write_text(yaml.safe_dump(spec_dict(v), sort_keys=False))
    return p


def gap_days(v: dict) -> int:
    v = full(v)
    return max(30, int(v["cap"]) if v["cap"] else CAP_DAYS)


def train_end(v: dict) -> pd.Timestamp:
    return min(C.TRAIN_END, C.VAL_START - pd.Timedelta(days=gap_days(v)))


def window(t: pd.DataFrame, which: str, v: dict) -> pd.DataFrame:
    if t.empty:
        return t
    e = t["entry_time"]
    if which == "train":
        return t[e <= train_end(v) + pd.Timedelta("1D") - pd.Timedelta("1s")]
    if which == "val":
        return t[(e >= C.VAL_START) & (e < C.VAL_END + pd.Timedelta("1D"))]
    raise ValueError(which)


# ── engine runs ──────────────────────────────────────────────────────────────────────────────────────────────
_BARS: dict[str, list[pd.DataFrame]] = {}
_COSTS: dict[tuple[str, float], engine.Costs] = {}
KEEP = ["symbol", "listing", "entry_time", "exit_time", "side", "entry", "exit", "stop", "qty", "pnl", "r", "bars",
        "reason", "mfe_r", "mae_r", "score", "funding", "partials"]


def coin_segments(sym: str) -> list[pd.DataFrame]:
    if sym not in _BARS:
        d = C.safe_load(sym, "1d")
        segs = [] if d is None or d.empty else C.r2.segments(d[["open", "high", "low", "close", "volume"]], "1d")
        for s in segs:
            s.attrs["symbol"] = f"BINANCE:{sym}"
            assert s.index.max() < C.HOLD
        _BARS[sym] = segs
    return _BARS[sym]


def run_spec_coin(spec_path: Path, sym: str, cost_mult: float = 1.0, ltf: bool = False) -> pd.DataFrame:
    spec = load_spec(spec_path)
    out = []
    for k, seg in enumerate(coin_segments(sym)):
        s = batch.stock_spec(spec, "swing", f"BINANCE:{sym}", CAP_DAYS, None, int(batch.MODES["swing"]["soft_days"]))
        costs = engine.Costs.from_spec(s)
        if cost_mult != 1.0:
            costs = costs.scaled(cost_mult)
        lt = None
        if ltf:
            h = C.safe_load(sym, "1h")
            lt = h[["open", "high", "low", "close", "volume"]] if h is not None else pd.DataFrame(
                columns=["open", "high", "low", "close", "volume"], index=pd.DatetimeIndex([], tz="UTC"))
        res = engine.run(s, seg, f"BINANCE:{sym}", costs=costs, ltf=lt)
        if not res.trades.empty:
            t = res.trades.copy()
            t["symbol"], t["listing"] = sym, k
            out.append(t[[c for c in KEEP if c in t]])
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=KEEP)


def _run(args: tuple) -> tuple[str, pd.DataFrame]:
    spec_path, syms, cost_mult, ltf = args
    parts = [run_spec_coin(Path(spec_path), s, cost_mult, ltf) for s in syms]
    parts = [p for p in parts if not p.empty]
    return spec_path, (pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=KEEP))


def universe(v: dict) -> tuple[list[str], dict]:
    mem = C.members(int(full(v)["uni"]))
    return C.ever(mem), mem


def trades_of(v: dict, cost_mult: float = 1.0) -> pd.DataFrame:
    """Member-month trades of every window (cached)."""
    f = TRADES / f"{vid(v)}{'' if cost_mult == 1 else f'-x{cost_mult:g}'}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    p = write_spec(v)
    syms, mem = universe(v)
    _, t = _run((str(p), syms, cost_mult, False))
    if not t.empty:
        t = t[C.member_mask(t, mem).to_numpy()].reset_index(drop=True)
    t.to_parquet(f)
    return t


