"""Shared data and cost helpers for the LIT AMD research (2026-12-13).

Bars come back as a DataFrame on a UTC DatetimeIndex `time` with open, high, low, close, volume (float).
Sources:
- NQ (CME Nasdaq-100 futures, continuous front month, LSE Data `futures/NASDAQ100`) and forex majors (LSE `forex/*`):
  1m, 2017-01 to 2026-12-11, fetched by fetch_lse.py into data/cache/lit_amd/raw/. NQ rolls at the Sunday/Monday
  session break with a 1.2-1.4% gap (sanity.py), so rules here stay flat across the 17:00 New York break.
- Crypto: Binance USDT-M perp 1m for BTC and ETH (data/cache/round13_crypto/perp_1m, 2020-01 to 2026-12-10) and
  15m for 60 coins (data/cache/binance_vision/perp_15m, 2020-10 to 2026-10-31), plus our own 5m fetches
  (data/cache/lit_amd/crypto_5m, fetch_crypto.py).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "cache" / "lit_amd" / "raw"
CRYPTO_1M = ROOT / "data" / "cache" / "round13_crypto" / "perp_1m"
CRYPTO_15M = ROOT / "data" / "cache" / "binance_vision" / "perp_15m"
CRYPTO_5M = ROOT / "data" / "cache" / "lit_amd" / "crypto_5m"
OUT = ROOT / "data" / "results" / "research" / "lit_amd"
NY = "America/New_York"
COLS = ["open", "high", "low", "close", "volume"]


def load_lse(tag: str) -> pd.DataFrame:
    """NQ / EURUSD / GBPUSD / USDJPY / AUDUSD 1m bars from the yearly LSE parquet files."""
    files = sorted(RAW.glob(f"{tag}_1m_*.parquet"))
    if not files:
        raise FileNotFoundError(f"no LSE 1m files for {tag} in {RAW}")
    d = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    d["time"] = pd.to_datetime(d["time"], utc=True)
    d = d.drop_duplicates("time").set_index("time").sort_index()
    d.index = d.index.as_unit("ns")  # LSE parquet is datetime64[ms]; every gap test here works in ns
    return d[COLS].astype(float)


def load_crypto(coin: str, tf: str) -> pd.DataFrame:
    """Binance USDT-M perp bars for `coin` (e.g. BTCUSDT) at 1m, 5m or 15m."""
    folder = {"1m": CRYPTO_1M, "5m": CRYPTO_5M, "15m": CRYPTO_15M}[tf]
    d = pd.read_parquet(folder / f"{coin}.parquet")
    if "time" in d.columns:
        d = d.set_index("time")
    d.index = pd.to_datetime(d.index, utc=True)
    d = d[~d.index.duplicated()].sort_index()
    d.index = d.index.as_unit("ns")  # Binance parquet is datetime64[us]; every gap test here works in ns
    return d[COLS].astype(float)


def resample(d: pd.DataFrame, rule: str) -> pd.DataFrame:
    """Closed bars only: label = bar start, a bar is used only after its last minute has closed (callers shift)."""
    r = d.resample(rule, label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
    return r.dropna(subset=["open"])


# ── costs, per side, as a fraction of price unless stated ─────────────────────
# NQ: CME E-mini Nasdaq-100, tick 0.25 index points = $5; one tick of slippage a fill plus $2.25 a side commission
# and exchange fee (a retail futures broker's typical all-in figure; PLACEHOLDER until Rassam names his broker).
NQ_TICK = 0.25
NQ_POINT_VALUE = 20.0
NQ_COMMISSION_SIDE = 2.25
# Forex majors: config/markets.yaml forex.slippage_bps.majors = 1 bp a fill (the spread stand-in), no commission.
FX_SLIP = 1e-4
# Crypto perps: config/markets.yaml taker 0.05% a side; slippage majors 2 bps, alts 10 bps, memecoins 100 bps a side.
CRYPTO_FEE = 0.0005
CRYPTO_SLIP = {"major": 2e-4, "alt": 1e-3, "meme": 1e-2}


def side_cost(market: str, price: float, tier: str = "major") -> float:
    """Cost of one fill in price units (fee + slippage), before the 2x stress multiplier."""
    if market == "nq":
        return NQ_TICK + NQ_COMMISSION_SIDE / NQ_POINT_VALUE
    if market == "fx":
        return price * FX_SLIP
    if market == "crypto":
        return price * (CRYPTO_FEE + CRYPTO_SLIP[tier])
    raise ValueError(market)
