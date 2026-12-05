"""Crypto round 7, BASIS search: shared loaders with the holdout guard, and the research copy of the `basis(n)` input.

Every bar read here is cut to `< CUT` (2024-07-01 00:00 UTC) right after loading and the cut is asserted. The
round-2 harness hooks (btc(), xrank() peers, funding()) are re-pointed at cut loaders, and `crypto_round2`'s output
folder is moved under this search's results, before anything runs. Import this module first in every worker.

`basis(n)` (research copy, the main session adds the real one to src/ with a causality test): the mean of the coin's
Binance USDT-M perpetual premium index over the last `n` days, in %, from the hourly premium-index klines whose hour
has CLOSED at or before the bar's close (close = bar open + bar size), skipping flat hours (high = low: no samples,
a halted or delisted perp). Premium index = (perp impact price - index
price) / index price, sampled every 5 s by Binance; each hourly kline's close is the last sample of that hour.
Live source: public `GET https://fapi.binance.com/fapi/v1/premiumIndexKlines?symbol=<PERP>&interval=1h&limit=1500`
(the same series as the archive `data/futures/um/monthly/premiumIndexKlines/<PERP>/1h/`). NaN when the window starts
before the perp's first premium bar or the coin has no perp. `BINANCE:PEPEUSDT` reads `1000PEPEUSDT` (as funding()).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
RESEARCH = ROOT / "scripts" / "research"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(RESEARCH))
import crypto_pit_data as pit  # noqa: E402
import crypto_round2 as r2  # noqa: E402

from edgewise.strategies import expr  # noqa: E402

CUT = pd.Timestamp("2024-07-01", tz="UTC")            # holdout starts here: nothing at or after it is ever read
TRAIN_START = pd.Timestamp("2020-01-01", tz="UTC")    # first premium-index month in the archive
TRAIN_END = pd.Timestamp("2022-07-01", tz="UTC")      # training entries before this (through 2022-06-30)
VAL_START = pd.Timestamp("2022-08-01", tz="UTC")      # validation entries 2022-08-01 .. 2024-06-30
OUT = ROOT / "data" / "results" / "research" / "crypto_round7" / "basis"
OUT.mkdir(parents=True, exist_ok=True)
PREM = pit.CACHE / "premium_1h"
r2.OUT = OUT / "engine"                                # crypto_round2.all_trades caches its trades here, not in round 2's folder
r2.RUNS, r2.LOOKS = r2.OUT / "runs.jsonl", r2.OUT / "looks.json"


def _cut(d):
    if d is None:
        return None
    d = d[d.index < CUT]
    assert d.empty or d.index.max() < CUT
    return d


_raw_load = pit.load


def load(sym: str, tf: str = "1d") -> pd.DataFrame | None:
    """Spot bars of `sym`, cut to < CUT immediately."""
    return _cut(_raw_load(sym, tf))


pit.load = load                    # crypto_round2.run_coin and the hooks call pit.load(...)


def premium(perp: str) -> pd.DataFrame | None:
    f = PREM / f"{perp}.parquet"
    return _cut(pd.read_parquet(f)) if f.exists() else None


def perp_1h(perp: str) -> pd.DataFrame | None:
    f = pit.CACHE / "perp_1h" / f"{perp}.parquet"
    return _cut(pd.read_parquet(f)) if f.exists() else None


def funding(perp: str) -> pd.Series | None:
    for d in ("funding_archive", "funding"):
        f = pit.CACHE / d / f"{perp}.parquet"
        if f.exists():
            return _cut(pd.read_parquet(f))["rate"]
    return None


_PERPS: set[str] | None = None


def perp_of(sym: str) -> str | None:
    """USDT-M perp of a spot pair, or of a `.P` symbol itself."""
    global _PERPS
    if _PERPS is None:
        _PERPS = set(json.loads((pit.CACHE / "perp_coin_symbols.json").read_text())) | pit.perp_symbols()
    return pit.perp_of(sym, _PERPS)


def mult_of(perp: str, sym: str) -> float:
    """Contract multiplier: 1000PEPEUSDT quotes 1000 PEPE."""
    base = sym[:-4]
    pre = perp[: len(perp) - len(base) - 4]
    return {"": 1.0, "1000": 1e3, "1000000": 1e6, "1M": 1e6}[pre]


# ── round-2 hooks on cut loaders ────────────────────────────────────────────────────────────────────────────────
_BTCF: dict[str, pd.DataFrame] = {}
_PEER: dict[tuple, pd.DataFrame | None] = {}


def _btc_bars(tf: str, start: str, end: str | None) -> pd.DataFrame:
    if tf not in _BTCF:
        b = load("BTCUSDT", tf)[["open", "high", "low", "close", "volume"]].copy()
        b.attrs["symbol"] = "BINANCE:BTCUSDT"
        _BTCF[tf] = b
    b = _BTCF[tf]
    b = b[b.index >= pd.Timestamp(start, tz="UTC")]
    if end:
        b = b[b.index < min(pd.Timestamp(end, tz="UTC"), CUT)]
    out = _cut(b)
    out.attrs["symbol"] = "BINANCE:BTCUSDT"
    return out


def _peer_set(df: pd.DataFrame, tf: str) -> dict[str, list[str]]:
    return {m: [f"BINANCE:{s}" for s in v] for m, v in members("top40").items()}


def _peer_bars(symbol: str, tf: str, start: str, end: str | None) -> pd.DataFrame | None:
    key = (symbol, tf)
    if key not in _PEER:
        b = load(symbol.split(":")[1], tf)
        _PEER[key] = None if b is None else b[["open", "high", "low", "close", "volume"]]
    b = _PEER[key]
    return None if b is None else _cut(b[b.index < pd.Timestamp(end, tz="UTC")] if end else b)


def _funding_rates(symbol: str, start: str, end: str | None):
    p = perp_of(symbol.split(":")[1].removesuffix(".P"))
    r = funding(p) if p else None
    if r is None:
        return None
    return r[r.index < pd.Timestamp(end, tz="UTC")] if end else r


expr._btc_bars, expr._peer_set, expr._peer_bars, expr._funding_rates = _btc_bars, _peer_set, _peer_bars, _funding_rates
r2.expr._btc_bars = _btc_bars


# ── basis(n): research copy of the new DSL input ───────────────────────────────────────────────────────────────
_PMEMO: dict[str, pd.Series | None] = {}


def _prem_close(sym: str) -> pd.Series | None:
    if sym not in _PMEMO:
        p = perp_of(sym.removesuffix(".P"))
        d = premium(p) if p else None
        if d is not None:
            d = d[d["p_high"] > d["p_low"]]  # a flat hour had no samples (halted or delisted perp): not a reading
        _PMEMO[sym] = None if d is None or d.empty else d["p_close"].astype(float)
    return _PMEMO[sym]


def basis_series(df: pd.DataFrame, n: float, prem: pd.Series | None = None) -> pd.Series:
    """Mean hourly premium close (in %) over hours that closed inside (close - n days, close], close = open + step."""
    if len(df) < 2:
        return pd.Series(np.nan, index=df.index)
    if prem is None:
        sym = str(df.attrs.get("symbol") or "").upper().partition(":")[2]
        prem = _prem_close(sym) if sym else None
    if prem is None or prem.empty:
        return pd.Series(np.nan, index=df.index)
    step = pd.Series(df.index).diff().median()
    close = df.index + step
    ct = (prem.index + pd.Timedelta("1h")).values             # the hour's close time
    cum = np.concatenate([[0.0], np.cumsum(prem.to_numpy())])
    hi = np.searchsorted(ct, close.values, side="right")       # hours closed at or before the bar's close
    lo = np.searchsorted(ct, (close - pd.Timedelta(days=n)).values, side="right")
    cnt = hi - lo
    with np.errstate(invalid="ignore", divide="ignore"):
        out = 100 * (cum[hi] - cum[lo]) / np.where(cnt > 0, cnt, np.nan)
    first = prem.index[0]
    return pd.Series(out, index=df.index).where(close - pd.Timedelta(days=n) >= first)


_orig_build = expr.build_functions


def _build_functions(df: pd.DataFrame):
    f = _orig_build(df)
    f["basis"] = lambda n=1: basis_series(df, float(n))
    return f


expr.build_functions = _build_functions


# ── point-in-time membership (cached lists, entry months before 2024-07 only) ──────────────────────────────────
_MEM: dict[str, dict[str, list[str]]] = {}


def members(name: str) -> dict[str, list[str]]:
    """'top40' | 'top100' | 'top250': spot quote-volume rank on each month's first day (crypto_pit_data rules, built
    from bars before that day). Only months before 2024-07 are kept."""
    if name not in _MEM:
        raw = json.loads((pit.CACHE / f"pit_{name}.json").read_text())
        _MEM[name] = {k: v for k, v in raw.items() if k < "2024-07"}
        assert max(_MEM[name]) < "2024-07"
    return _MEM[name]


def log(rec: dict, name: str) -> None:
    with open(OUT / name, "a") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
