"""Shared pieces of the listing-coverage study: the hard date guard, cut readers of the cached Binance archive, coin-name
normalisation, and the non-coin list.

HARD GUARD: every reader drops rows dated 2024-07-01 or later (parquet filter) BEFORE anything is computed, then asserts.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
CUT = pd.Timestamp("2024-07-01", tz="UTC")
VC = ROOT / "data" / "cache" / "binance_vision"
OUT = ROOT / "data" / "results" / "research" / "round8" / "listing-coverage"
OUT.mkdir(parents=True, exist_ok=True)
EPOCH = pd.Timestamp("1970-01-01", tz="UTC")

# Perps that are not coins: Binance index perps still in the archive (exchangeInfo no longer lists them as INDEX).
NONCOIN_BINANCE = {"BLUEBIRDUSDT", "FOOTBALLUSDT", "DEFIUSDT", "BTCDOMUSDT",
                   "DOTECOUSDT"}  # DOTECO opened at 1038 like the composite index perps; no funding file
# Same coin as an existing Binance spot pair under another ticker, measured by twin_check.py (flat price ratio of 1).
ALIAS = {"LUNA2": "LUNA", "DODOX": "DODO"}
_MULT = re.compile(r"^(10+|1M)(?=[A-Z])")
_TAIL = re.compile(r"(?<=[A-Z])(1000|10000)$")


def norm(base: str) -> str:
    """Coin name without a size multiplier: 1000PEPE -> PEPE, SHIB1000 -> SHIB, 1000000MOG -> MOG, 1INCH stays."""
    return _TAIL.sub("", _MULT.sub("", base))


def read_cut(path: Path, cut: pd.Timestamp = CUT) -> pd.DataFrame | None:
    if not path.exists():
        return None
    try:
        d = pd.read_parquet(path, filters=[("time", "<", cut)])
    except Exception:
        try:
            d = pd.read_parquet(path, filters=[("t", "<", cut)])
        except Exception:
            d = pd.read_parquet(path, filters=[("__index_level_0__", "<", cut)])
    assert d.empty or d.index.max() < cut, f"holdout leak {path}"
    return None if d.empty else d


def perp_symbols() -> list[str]:
    return [s for s in json.loads((VC / "perp_coin_symbols.json").read_text()) if s not in NONCOIN_BINANCE]


def spot_symbols() -> list[str]:
    return json.loads((VC / "spot_symbols.json").read_text())


def perp_daily(sym: str, cut: pd.Timestamp = CUT) -> pd.DataFrame | None:
    """Binance USDT-M perp daily bars (UTC days) from the cached 1h archive, hours that traded only, < cut."""
    d = read_cut(VC / "perp_1h" / f"{sym}.parquet", cut)
    if d is None:
        return None
    d = d[d["quote_volume"] > 0]
    if d.empty:
        return None
    g = d.groupby(d.index.floor("D"))
    out = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                        "close": g["close"].last(), "volume": g["volume"].sum(), "quote_volume": g["quote_volume"].sum(),
                        "hours": g["open"].size()})
    out.index.name = "time"
    return out


def spot_daily(sym: str, cut: pd.Timestamp = CUT) -> pd.DataFrame | None:
    return read_cut(VC / "spot_1d" / f"{sym}.parquet", cut)


def binance_funding(perp: str, cut: pd.Timestamp = CUT) -> pd.Series | None:
    for sub in ("funding", "funding_archive"):
        d = read_cut(VC / sub / f"{perp}.parquet", cut)
        if d is not None:
            return d["rate"]
    return None


def day_of(ts) -> int:
    return int((pd.Timestamp(ts).floor("D") - EPOCH).days)


assert norm("1000PEPE") == "PEPE" and norm("SHIB1000") == "SHIB" and norm("1INCH") == "1INCH" and norm("1000000MOG") == "MOG"
assert norm("10000LADYS") == "LADYS" and norm("1000SATS") == "SATS" and norm("BTC") == "BTC"
assert norm("10000000AIDOGE") == "AIDOGE" and norm("1MBABYDOGE") == "BABYDOGE"
