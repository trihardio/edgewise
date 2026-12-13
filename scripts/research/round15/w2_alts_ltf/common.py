"""Shared loaders for round 15 W2: bars, point-in-time universe, regime labels, funding, ticks (see PREREG.md)."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from edgewise.data.crypto_universe import not_a_coin

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BV = ROOT / "data" / "cache" / "binance_vision"
OUT = HERE / "out"
DATA = HERE / "data"
DESIGN_END = pd.Timestamp("2023-01-01", tz="UTC")
START = pd.Timestamp("2020-10-01", tz="UTC")
LAST = pd.Timestamp("2026-11-01", tz="UTC")  # exclusive
MAJORS = {"BTCUSDT", "ETHUSDT"}
Q15 = pd.Timedelta("15min")
FEE, FEE_MAKER, SLIP, SLIP_BTC, FLAT = 0.0005, 0.0002, 0.0010, 0.0002, 0.0001


def strip(sym: str) -> str:
    b = sym[:-4]
    for p in ("1000000", "1000", "1M"):
        if b.startswith(p) and len(b) > len(p):
            return b[len(p):]
    return b


@lru_cache(None)
def members() -> dict[str, frozenset[str]]:
    m = json.loads((BV / "perp_members_100.json").read_text())
    syms = json.loads((BV / "perp_coin_symbols.json").read_text())
    bases = {strip(s) for s in syms}
    return {k: frozenset(s for s in v if s not in MAJORS and not not_a_coin(strip(s), bases)) for k, v in m.items()}


def universe() -> list[str]:
    out = set()
    for k, v in members().items():
        if "2020-10" <= k <= "2026-10":
            out |= v
    return sorted(out)


def member_mask(sym: str, idx: pd.DatetimeIndex) -> np.ndarray:
    mem = members()
    months = idx.strftime("%Y-%m")
    ok = {m for m in np.unique(months) if sym in mem.get(m, ())}
    return np.isin(months, list(ok))


def _raw15(sym: str) -> pd.DataFrame | None:
    for f in (BV / "perp_15m" / f"{sym}.parquet", DATA / "perp_15m" / f"{sym}.parquet"):
        if f.exists():
            d = pd.read_parquet(f)
            d.index = pd.DatetimeIndex(d.index).as_unit("ns")
            d = d[~d.index.duplicated(keep="last")].sort_index()
            return d[(d.index >= START - pd.Timedelta("40D")) & (d.index < LAST)]
    return None


def load15(sym: str) -> pd.DataFrame | None:
    """15m bars on a full grid inside each contiguous segment (a gap over 1 day starts a new segment). Missing bars
    inside a segment are flat at the previous close with zero volume (`filled` = True); `seg` numbers the segments."""
    d = _raw15(sym)
    if d is None or d.empty:
        return None
    d = d[d["quote_volume"] > 0]
    if d.empty:
        return None
    gap = d.index.to_series().diff() > pd.Timedelta("1D")
    seg_id = gap.cumsum().to_numpy()
    parts = []
    for s in np.unique(seg_id):
        x = d[seg_id == s]
        grid = pd.date_range(x.index[0], x.index[-1], freq=Q15)
        y = x.reindex(grid)
        y["filled"] = y["close"].isna()
        y["close"] = y["close"].ffill()
        for c in ("open", "high", "low"):
            y[c] = y[c].fillna(y["close"])
        y[["volume", "quote_volume"]] = y[["volume", "quote_volume"]].fillna(0.0)
        y["seg"] = s
        parts.append(y)
    out = pd.concat(parts)
    out.index.name = "time"
    return out


@lru_cache(None)
def btc15() -> pd.DataFrame:
    d = load15("BTCUSDT")
    assert d is not None and d["seg"].nunique() == 1, "BTC 15m must be one segment"
    return d


def load1h(sym: str) -> pd.DataFrame | None:
    f = BV / "perp_1h" / f"{sym}.parquet"
    if not f.exists():
        return None
    d = pd.read_parquet(f)
    d.index = pd.DatetimeIndex(d.index).as_unit("ns")
    d = d[~d.index.duplicated(keep="last")].sort_index()
    return d[(d["quote_volume"] > 0) & (d.index < LAST)]


@lru_cache(None)
def btc1h() -> pd.DataFrame:
    d = load1h("BTCUSDT")
    grid = pd.date_range(d.index[0], d.index[-1], freq="1h")
    d = d.reindex(grid)
    d["close"] = d["close"].ffill()
    for c in ("open", "high", "low"):
        d[c] = d[c].fillna(d["close"])
    return d


def hourly_beta(sym_1h: pd.DataFrame, n: int = 720, min_n: int = 500) -> pd.DataFrame:
    """Rolling OLS beta of the coin's hourly log returns on BTC's, and the residual std; indexed by AVAILABILITY time
    (hour start + 1h): the value at time T uses only hours that closed at or before T."""
    b = btc1h()["close"]
    c = sym_1h["close"].reindex(b.index)
    rc, rb = np.log(c).diff(), np.log(b).diff()
    ok = rc.notna() & rb.notna()
    rc, rb2 = rc.where(ok), rb.where(ok)
    cnt = ok.astype(float).rolling(n).sum()
    mc, mb = rc.rolling(n, min_periods=min_n).mean(), rb2.rolling(n, min_periods=min_n).mean()
    cov = (rc * rb2).rolling(n, min_periods=min_n).mean() - mc * mb
    var = (rb2 * rb2).rolling(n, min_periods=min_n).mean() - mb * mb
    beta = (cov / var).where(cnt >= min_n)
    res = rc - beta.shift(1) * rb2  # residual with the beta known before this hour
    sres = res.rolling(n, min_periods=min_n).std()
    sd1h = rc.rolling(n, min_periods=min_n).std()
    out = pd.DataFrame({"beta": beta.clip(0.3, 3.0), "sres": sres, "sd1h": sd1h})
    out.index = out.index + pd.Timedelta("1h")
    return out


def asof(series_avail: pd.DataFrame | pd.Series, idx: pd.DatetimeIndex) -> pd.DataFrame | pd.Series:
    """Value available at or before each time in idx (series indexed by availability time)."""
    return series_avail.reindex(series_avail.index.union(idx)).ffill().reindex(idx)


@lru_cache(None)
def daily_labels() -> pd.DataFrame:
    """Per UTC day D: the shared label and fast-bear flag known at D's 00:00 (i.e. computed on day D-1's close)."""
    r = pd.read_csv(ROOT / "scripts" / "research" / "round14" / "regimes_crypto.csv", parse_dates=["time"])
    r = r.set_index("time")
    r.index = pd.DatetimeIndex(r.index).tz_convert("UTC") if r.index.tz else pd.DatetimeIndex(r.index).tz_localize("UTC")
    fast = (r["close"] / r["close"].shift(30) - 1 < -0.15).astype(int).where(r["close"].shift(30).notna())
    lab = pd.DataFrame({"shared": r["regime"], "fast": fast})
    lab.index = lab.index.as_unit("ns") + pd.Timedelta("1D")  # known from the next day's start
    return lab


@lru_cache(None)
def btc_vol_state() -> pd.Series:
    """1 when BTC's 24h realized vol (hourly) is above its 90-day median, by availability time."""
    b = btc1h()["close"]
    rv = np.log(b).diff().rolling(24, min_periods=20).std()
    med = rv.rolling(2160, min_periods=1000).median().shift(1)
    st = (rv > med).astype(float).where(med.notna())
    st.index = st.index + pd.Timedelta("1h")
    return st


def labels_at(idx: pd.DatetimeIndex) -> pd.DataFrame:
    lab = daily_labels()
    day = idx.floor("D")
    out = lab.reindex(day)
    out.index = idx
    out["vol"] = asof(btc_vol_state(), idx).to_numpy()
    out["shared"] = out["shared"].fillna("none")
    return out


@lru_cache(None)
def funding(sym: str) -> tuple[np.ndarray, np.ndarray] | None:
    """(stamp times int64 ns, cumulative rate) or None."""
    for d in ("funding", "funding_archive"):
        f = BV / d / f"{sym}.parquet"
        if f.exists():
            r = pd.read_parquet(f)["rate"].astype(float)
            r.index = pd.DatetimeIndex(r.index).floor("s").as_unit("ns")
            r = r[~r.index.duplicated()].sort_index()
            if len(r):
                return r.index.asi8, np.concatenate([[0.0], np.cumsum(r.to_numpy())])
    return None


def funding_sum(sym: str, t0: np.ndarray, t1: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Sum of funding rates over stamps in (t0, t1] (int64 ns arrays) and a flag where the flat fallback was used."""
    fs = funding(sym)
    eight = 8 * 3600 * 10**9
    flat = (np.floor(t1 / eight) - np.floor(t0 / eight)) * FLAT
    if fs is None:
        return flat, np.ones(len(t0), bool)
    ts, cum = fs
    i0 = np.searchsorted(ts, t0, side="right")
    i1 = np.searchsorted(ts, t1, side="right")
    real = cum[i1] - cum[i0]
    covered = (t0 >= ts[0]) & (t1 <= ts[-1] + eight)
    return np.where(covered, real, flat), ~covered


def tick_proxy(df: pd.DataFrame) -> np.ndarray:
    """Per bar: the smallest positive step between distinct closes of the coin in that month (price grid proxy)."""
    months = df.index.strftime("%Y-%m")
    out = np.empty(len(df))
    c = df["close"].to_numpy()
    for m in np.unique(months):
        sel = months == m
        u = np.unique(c[sel])
        dif = np.diff(u)
        dif = dif[dif > 0]
        out[sel] = dif.min() if len(dif) else c[sel][0] * 1e-4
    return out


def md(df: pd.DataFrame, index: bool = True) -> str:
    """Pipe table without the optional tabulate dependency."""
    x = df.reset_index() if index else df
    cols = [str(c) for c in x.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for row in x.itertuples(index=False):
        lines.append("| " + " | ".join(f"{v:.4g}" if isinstance(v, float) else str(v) for v in row) + " |")
    return "\n".join(lines)
