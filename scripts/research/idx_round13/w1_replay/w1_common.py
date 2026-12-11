"""W1 shared code: bar loaders for the two windows, the point-in-time universe, a gated run of the OFFICIAL engine.

Nothing here edits src/. The engine's `build_signals` name is patched inside this process only, to (a) reuse one signal
frame for several runs (costs, 2x costs, controls) and (b) AND a point-in-time universe mask / a forced-entry mask onto
`long_entry`. Sizing, fills, slippage, fees, stops, exits and the time caps are the engine's own.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts" / "research" / "idx_round13"))
sys.path.insert(0, str(ROOT / "src"))

import kaggle_bars as kb  # noqa: E402
from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.data.market import _clean  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

TZ = "Asia/Jakarta"
CACHE = ROOT / "data" / "cache"
OUT = ROOT / "data" / "results" / "research" / "idx_round13" / "w1_replay"
HERE = Path(__file__).resolve().parent
STRATS = ["abcd-reversal", "gap-down-reversal", "opening-range-break", "prior-day-high-break", "rsi2-snapback",
          "squeeze-release", "sweep-reclaim", "vwap-reclaim"]
TOPN = 60
LIVE_FLOOR = 1e9          # scan.py IDX_MIN_VALUE: Rp a day, median of 20 sessions (real traded value)
# The hourly-bar measure of traded value (sum of close x volume over a day's hourly bars) undercounts real value because
# Yahoo's 09:00 bar has volume 0 on most days. Measured against daily bars: median ratio 0.72 (see PREREG.md).
FLOOR_ALL = 3.6e9         # the "all stocks above a floor" universe: about Rp 5 bn a day of real value (hunt floor)
WINDOWS = {"replay": ("2020-04-16", "2023-01-06"), "design": ("2024-12-03", "2026-11-27")}


SCALED = bool(os.environ.get("W1_SCALED"))   # diagnostic: the 6/7-rescaled copies in scaled_specs/ (never the verdict)
SUFFIX = "_scaled" if SCALED else ""


def spec_of(name: str):
    base = HERE / "scaled_specs" if SCALED else ROOT / "strategies"
    return load_spec(base / f"idx-intraday-{name}-v3.yaml")


# ── bars ─────────────────────────────────────────────
def design_codes() -> list[str]:
    return sorted({p.name.split("_")[0][4:] for p in CACHE.glob("IDX-*_1h_*.csv")} - {"COMPOSITE"})


def replay_codes() -> list[str]:
    return kb.codes("hourly")


def _design_file(code: str) -> Path | None:
    """The cached file with the most rows (the longest window): every file of a stock holds the same Yahoo bars."""
    fs = list(CACHE.glob(f"IDX-{code}_1h_*.csv"))
    if not fs:
        return None
    return max(fs, key=lambda f: (f.stat().st_size, f.stat().st_mtime))


def bars(window: str, code: str) -> pd.DataFrame:
    if window == "replay":
        df = kb.hourly(code).copy()
    else:
        f = _design_file(code)
        df = _clean(pd.read_csv(f)) if f else pd.DataFrame()
    df.attrs["symbol"] = f"IDX:{code}"
    return df


def jump_days(df: pd.DataFrame) -> set:
    j = kb.jumps(df) if len(df) else pd.DataFrame()
    return set(j.index) if len(j) else set()


def local_day(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return idx.tz_convert(TZ).normalize().tz_localize(None)


# ── point-in-time universe ───────────────────────────────
def daily_value(df: pd.DataFrame) -> pd.Series:
    """Rp traded a session from the hourly bars (close x volume summed over the day)."""
    return (df["close"] * df["volume"]).groupby(local_day(df.index)).sum()


def build_universe(window: str, codes: list[str]) -> dict:
    """{'value20': DataFrame sessions x codes (median of the 20 sessions up to and including that session),
        'top60': bool DataFrame, 'floor': bool DataFrame}, all as known AFTER each session closed. A bar on session D
    reads the row of the session before D (apply with `member_mask`)."""
    vals = {}
    for c in codes:
        b = bars(window, c)
        if len(b) >= 50:
            vals[c] = daily_value(b)
    v = pd.DataFrame(vals).sort_index()
    lo, hi = pd.Timestamp(WINDOWS[window][0]), pd.Timestamp(WINDOWS[window][1]) + pd.Timedelta(days=1)
    v = v[(v.index >= lo - pd.Timedelta(days=45)) & (v.index < hi)]
    first = v.apply(lambda s: s.first_valid_index())
    # a session with no bar for a listed stock is a zero-value session (suspended or untraded), not a missing one
    v0 = v.copy()
    for c in v0:
        v0.loc[v0.index >= first[c], c] = v0.loc[v0.index >= first[c], c].fillna(0.0)
    r20 = v0.rolling(20, min_periods=15).median()
    live = r20.where(r20 >= LIVE_FLOOR)
    rank = live.rank(axis=1, ascending=False, method="first")
    return {"value20": r20, "top60": rank <= TOPN, "floor": r20 >= FLOOR_ALL}


def member_mask(df: pd.DataFrame, flag: pd.Series) -> np.ndarray:
    """Bool per bar: was the stock in the universe at the close of the session BEFORE the bar's session."""
    days = local_day(df.index)
    prev = flag.index.searchsorted(days, side="left") - 1  # last row dated before the bar's day
    ok = prev >= 0
    vals = flag.to_numpy(dtype=bool)
    out = np.zeros(len(df), bool)
    out[ok] = vals[prev[ok]]
    return out


# ── engine with a patched build_signals ──────────────────────
_orig_build = engine.build_signals
_CUR: dict = {"sig": None}


def _patched(spec, df):
    return _CUR["sig"] if _CUR["sig"] is not None else _orig_build(spec, df)


engine.build_signals = _patched


def base_signals(spec, df: pd.DataFrame) -> pd.DataFrame:
    _CUR["sig"] = None
    return _orig_build(spec, df)


def stock_run_spec(spec, df: pd.DataFrame, code: str):
    """The batch's own per-stock spec: IDX costs, long only, the intraday cap (15 sessions) and soft stop (5 sessions)
    in bars from the data's median bars a day."""
    per_day = batch.bars_per_day(df)
    mode = batch.MODES["intraday"]
    return batch.stock_spec(spec, "intraday", f"IDX:{code}", int(mode["cap_days"]) * per_day, None,
                            int(mode["soft_days"]) * per_day), per_day


def run_gated(s_spec, df: pd.DataFrame, code: str, sig: pd.DataFrame, mask: np.ndarray | None,
              cost_k: float = 1.0, forced: np.ndarray | None = None) -> pd.DataFrame:
    """The official engine with `long_entry` = (signal AND mask), or exactly `forced` when given. Returns its trades."""
    s = sig.copy()
    if forced is not None:
        s["long_entry"] = forced
    elif mask is not None:
        s["long_entry"] = s["long_entry"].to_numpy(bool) & mask
    _CUR["sig"] = s
    try:
        costs = engine.Costs.from_spec(s_spec)
        res = engine.run(s_spec, df, f"IDX:{code}", costs=costs.scaled(cost_k) if cost_k != 1.0 else costs)
    finally:
        _CUR["sig"] = None
    return res.trades


def trades_frame(t: pd.DataFrame, code: str) -> pd.DataFrame:
    if t.empty:
        return t.assign(code=pd.Series(dtype=str), pct=pd.Series(dtype=float))
    t = t.copy()
    cost = (t["entry"] * t["qty"]).abs()
    t["pct"] = 100 * t["pnl"] / cost.where(cost > 0)
    t["code"] = code
    return t
