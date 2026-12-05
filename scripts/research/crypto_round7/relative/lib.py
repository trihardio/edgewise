"""Crypto round 7, RELATIVE search: shared loader with the holdout guard.

Every bar read here is cut to `< CUT` (2024-07-01) right after loading and asserted. The round-2 harness hooks
(btc(), xrank() peers, funding()) are re-pointed at the same cut loaders so the engine can never see a holdout bar.
Import this module first in every worker (it patches `crypto_pit_data.load` and the expr hooks at import time).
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

CUT = pd.Timestamp("2024-07-01", tz="UTC")
TRAIN_END = pd.Timestamp("2022-07-01", tz="UTC")      # training entries: before this (i.e. through 2022-06-30)
VAL_START = pd.Timestamp("2022-08-01", tz="UTC")      # validation entries: 2022-08-01 .. 2024-06-30
OUT = ROOT / "data" / "results" / "research" / "crypto_round7" / "relative"
OUT.mkdir(parents=True, exist_ok=True)
FEAT = OUT / "feat"
FEAT.mkdir(exist_ok=True)

_raw_load = pit.load


def load(sym: str, tf: str = "1d") -> pd.DataFrame | None:
    """Spot bars of `sym`, cut to < CUT immediately (holdout guard)."""
    d = _raw_load(sym, tf)
    if d is None:
        return None
    d = d[d.index < CUT]
    assert d.empty or d.index.max() < CUT
    return d


def _guard(b: pd.DataFrame | None) -> pd.DataFrame | None:
    if b is None:
        return None
    b = b[b.index < CUT]
    assert b.empty or b.index.max() < CUT
    return b


# ── re-point the round-2 hooks at cut loaders ───────────────────────────────────────────────────────────────────
pit.load = load                    # r2.run_coin and the hooks call pit.load(...)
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
    return _guard(b)


def _peer_set(df: pd.DataFrame, tf: str) -> dict[str, list[str]]:
    return {m: [f"BINANCE:{s}" for s in v] for m, v in members("top40").items()}


def _peer_bars(symbol: str, tf: str, start: str, end: str | None) -> pd.DataFrame | None:
    key = (symbol, tf)
    if key not in _PEER:
        b = load(symbol.split(":")[1], tf)
        _PEER[key] = None if b is None else b[["open", "high", "low", "close", "volume"]]
    b = _PEER[key]
    return None if b is None else _guard(b[b.index < pd.Timestamp(end, tz="UTC")] if end else b)


def _funding_rates(symbol: str, start: str, end: str | None):
    perp = pit.perp_of(symbol.split(":")[1], pit.perp_symbols())
    f = pit.CACHE / "funding" / f"{perp}.parquet"
    if perp is None or not f.exists():
        return None
    r = pd.read_parquet(f)["rate"]
    r = r[r.index < CUT]
    assert r.empty or r.index.max() < CUT
    return r[r.index < pd.Timestamp(end, tz="UTC")] if end else r


expr._btc_bars, expr._peer_set, expr._peer_bars, expr._funding_rates = _btc_bars, _peer_set, _peer_bars, _funding_rates
r2.expr._btc_bars = _btc_bars


# ── point-in-time membership, rebuilt from cut bars ─────────────────────────────────────────────────────────────
_MEM: dict[str, dict[str, list[str]]] = {}


def _spot_panels():
    qv, cl, vol = {}, {}, {}
    for s in pit.symbols():
        d = load(s, "1d")
        if d is None or d.empty or (s[:-4].endswith("B") and d.index[0] >= pit.TOKENIZED_FROM):
            continue
        qv[s], cl[s], vol[s] = d["quote_volume"], d["close"], d["volume"]
    return pd.DataFrame(qv), pd.DataFrame(cl), pd.DataFrame(vol)


def build_members(top_n: int) -> dict[str, list[str]]:
    """pit.pit_members logic on cut bars: months 2017-09 .. 2024-06 (entry months)."""
    f = OUT / f"members_top{top_n}.json"
    if f.exists():
        return json.loads(f.read_text())
    QV, CL, VOL = _spot_panels()
    out: dict[str, list[str]] = {}
    for m in pd.date_range(pd.Timestamp("2017-09-01", tz="UTC"), CUT - pd.Timedelta("1D"), freq="MS"):
        win = QV.loc[(QV.index >= m - pd.Timedelta(days=pit.RANK_DAYS)) & (QV.index < m)]
        hist = CL.loc[CL.index < m]
        n_bars = hist.notna().sum()
        alive = (VOL.loc[(VOL.index >= m - pd.Timedelta(days=pit.ALIVE_DAYS)) & (VOL.index < m)] > 0).any()
        move = CL.loc[(CL.index >= m - pd.Timedelta(days=pit.RANK_DAYS)) & (CL.index < m)].pct_change(fill_method=None).abs().median()
        ok = (n_bars >= pit.MIN_DAYS) & alive & (move >= pit.PEG_MOVE)
        score = win.sum()[ok[ok].index]
        out[f"{m:%Y-%m}"] = list(score.sort_values(ascending=False).index[:top_n])
    f.write_text(json.dumps(out))
    return out


def members(name: str) -> dict[str, list[str]]:
    """'top40' | 'top100' | 'top150' | 'top250' (spot volume rank, point in time), months < 2024-07."""
    if name not in _MEM:
        n = int(name.replace("top", ""))
        m = build_members(max(n, 250)) if n <= 250 else build_members(n)
        _MEM[name] = {k: v[:n] for k, v in m.items() if k < "2024-07"}
        assert max(_MEM[name]) < "2024-07"
    return _MEM[name]


def perp_flags() -> dict[str, set[str]]:
    """{month: spot symbols that had a USDT-M perp with >= 30 days of candles}, months < 2024-07 (from the perp member
    list, which is built from candles before each month's first day)."""
    f = pit.CACHE / "perp_members_9999.json"
    raw = json.loads(f.read_text())
    perps = pit.perp_symbols()
    out = {}
    for m, lst in raw.items():
        if m >= "2024-07":
            continue
        s = set()
        for p in lst:
            base = p[:-4]
            for pre in ("1000000", "1000", "1M", ""):
                if base.startswith(pre) and pre:
                    s.add(base[len(pre):] + "USDT")
            s.add(p)
        out[m] = s
    assert max(out) < "2024-07"
    return out


def month_of(ts: pd.Series) -> pd.Series:
    return ts.dt.strftime("%Y-%m")


def sanity_by_year(syms: list[str]) -> pd.DataFrame:
    """Bar sanity on cut bars, by year (flat = high==low, o_eq_c, zero price fields, zero volume, gaps > 1 day)."""
    rows = []
    for s in syms:
        d = load(s, "1d")
        if d is None or d.empty:
            continue
        gap = pd.Series(d.index).diff().gt(pd.Timedelta("1D")).to_numpy()
        px0 = (d[["open", "high", "low", "close"]].fillna(0) <= 0).any(axis=1).to_numpy()
        rows.append(pd.DataFrame({"year": d.index.year, "flat": (d["high"] == d["low"]).to_numpy(),
                                  "o_eq_c": (d["open"] == d["close"]).to_numpy(), "px0": px0,
                                  "vol0": (d["volume"] <= 0).to_numpy(), "gap": gap, "sym": s}))
    a = pd.concat(rows)
    g = a.groupby("year")
    return pd.DataFrame({"pairs": g["sym"].nunique(), "bars": g.size(),
                         **{f"{k}_n": g[k].sum() for k in ("flat", "o_eq_c", "px0", "vol0", "gap")}})
