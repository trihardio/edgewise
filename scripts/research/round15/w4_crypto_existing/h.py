"""W4 (round 15) harness: round 10's existing_exec loaders re-pointed to the full 2020-2026-10 window, this folder as
output, the shared labels, signal gates and engine runs on the official engine (`edgewise.backtest.engine`).

Read-only on everything outside this folder. Results go to ./out/ and ./data/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts" / "research" / "crypto_round10" / "existing_exec"))
import lib  # noqa: E402  (round 10 loaders; CUT/OUT re-pointed below before any use)

lib.CUT = pd.Timestamp("2026-11-01", tz="UTC")     # perp_1h ends 2026-10-31 23:00 UTC; spot_1d runs on
lib.OUT = OUT

from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies import spec as specmod  # noqa: E402
from edgewise.strategies.spec import load_spec, trade_kind  # noqa: E402

STRAT = ROOT / "strategies"
BV = ROOT / "data" / "cache" / "binance_vision"
SPLIT_INTRADAY = pd.Timestamp("2023-01-01", tz="UTC")   # round 15 brief: design < 2023-01-01
SPLIT_DAILY = pd.Timestamp("2022-01-01", tz="UTC")      # round 14 brief: design < 2022-01-01
LAST = pd.Timestamp("2026-10-31 23:00", tz="UTC")
RT_COST = {"majors": 0.14, "alts": 0.30}                # round-trip % (fee 0.05 x2 + slippage 2 / 10 bps x2), config/markets.yaml
_REAL_BUILD = specmod.build_signals


def members_by_coin(top_n: int = 100) -> dict[str, set[str]]:
    m = json.loads((BV / f"perp_members_{top_n}.json").read_text())
    out: dict[str, set[str]] = {}
    for month, coins in m.items():
        for c in coins:
            out.setdefault(c, set()).add(month)
    return out


def labels() -> pd.DataFrame:
    """Daily labels (UTC day index): shared (bull/mixed/bear/none) and L3 fast-bear 0/1 (round 14.5 out/labels.csv; its
    L3 = BTC spot close / close 30 days earlier - 1 < -0.15, which is `edgewise.data.regime.fast_bear`)."""
    d = pd.read_csv(ROOT / "scripts/research/round14_5/b_crypto/out/labels.csv", parse_dates=["day"])
    d["day"] = pd.to_datetime(d["day"], utc=True)
    return d.set_index("day")[["shared", "L3"]].rename(columns={"L3": "fast"})


_LAB = labels()


def label_arrays(index: pd.DatetimeIndex, daily: bool) -> tuple[np.ndarray, np.ndarray]:
    """Shared label and fast-bear flag known at each bar's DECISION time. Daily bars: the bar's own day (its close is
    the decision). Intraday bars: the last fully closed UTC day before the bar opens (conservative, no lookahead)."""
    day = index.normalize() if daily else index.normalize() - pd.Timedelta("1D")
    lab = _LAB.reindex(day)
    return lab["shared"].fillna("none").to_numpy(), lab["fast"].fillna(0).to_numpy()


def tier(sym: str) -> str:
    return batch.crypto_tier(f"BINANCE:{sym}.P")


def segs(sym: str, tf: str, min_seg: int):
    df = lib.bars(sym, tf)
    if df is None:
        return []
    return lib.segments(df, tf, min_seg)


def spec_with(raw: dict, tag: str) -> specmod.StrategySpec:
    """Write `raw` to a temp spec file in this folder and load it with the app's own loader."""
    tmp = OUT / "tmp_specs"
    tmp.mkdir(exist_ok=True)
    p = tmp / f"{tag}.yaml"
    p.write_text(yaml.safe_dump(raw, sort_keys=False))
    return load_spec(str(p))


def run_engine(s, seg, name, sig, cst, ltf=None):
    engine.build_signals = lambda _s, _d, g=sig: g
    try:
        return engine.run(s, seg, name, costs=cst, ltf=ltf)
    finally:
        engine.build_signals = _REAL_BUILD


def with_funding(t: pd.DataFrame, sym: str, seg: pd.DataFrame, partials: list[dict]) -> pd.DataFrame:
    t = t.copy()
    t["fund_r"] = lib.funding_r(t, sym, seg, partials)
    t["R"] = t["r"] + t["fund_r"]
    return t


def split_of(entry_time: pd.Series, intraday: bool) -> np.ndarray:
    cut = SPLIT_INTRADAY if intraday else SPLIT_DAILY
    return np.where(pd.to_datetime(entry_time, utc=True) < cut, "design", "validation")
