"""Forex and commodity catalogue (config/universe/forex.yaml, commodities.yaml) and the TradingView -> Yahoo ticker
map for every Yahoo-backed market (IDX, US, forex, commodity)."""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
UNIVERSE = ROOT / "config" / "universe"
FILES = {"forex": "forex.yaml", "commodity": "commodities.yaml"}
MARKET_OF_PREFIX = {"FX": "forex", "TVC": "forex", "COMEX": "commodity", "NYMEX": "commodity",
                    "CBOT": "commodity", "ICEUS": "commodity", "CME": "commodity"}
US_EXCHANGES = {"NASDAQ", "NYSE", "AMEX", "ARCA", "BATS", "US"}


@cache
def rows(market: str) -> tuple[dict[str, Any], ...]:
    """Catalogue rows of `forex` or `commodity`: symbol, yahoo, name, group, tier, aliases."""
    cfg = yaml.safe_load((UNIVERSE / FILES[market]).read_text(encoding="utf-8"))
    return tuple({**r, "market": market, "aliases": [str(a) for a in r.get("aliases") or []]} for r in cfg["rows"])


@cache
def _by_symbol() -> dict[str, dict[str, Any]]:
    return {r["symbol"].upper(): r for m in FILES for r in rows(m)}


def row(symbol: str) -> dict[str, Any] | None:
    return _by_symbol().get(symbol.upper())


def is_macro(symbol: str) -> bool:
    """True for forex and commodity symbols (no company, no volume feed from Yahoo FX)."""
    return symbol.partition(":")[0].upper() in MARKET_OF_PREFIX


# IDX indices under their TradingView names; Yahoo lists them with a caret, not as .JK stocks
IDX_INDEXES = {"COMPOSITE": "^JKSE"}


def yahoo_symbol(symbol: str) -> str:
    """TradingView symbol -> Yahoo ticker. DataError for an unknown forex or commodity symbol or a non-Yahoo venue."""
    from edgewise.data.market import DataError  # market imports this module

    prefix, _, ticker = symbol.partition(":") if ":" in symbol else ("", "", symbol)
    prefix = prefix.upper()
    if prefix == "IDX":
        return IDX_INDEXES.get(ticker.upper(), f"{ticker}.JK")
    if prefix in US_EXCHANGES or prefix == "":
        return ticker.replace(".", "-")  # Yahoo writes share classes as BRK-B
    if prefix in MARKET_OF_PREFIX:
        r = row(symbol)
        if r is None:
            raise DataError(f"unknown {MARKET_OF_PREFIX[prefix]} symbol {symbol}; see config/universe/")
        return r["yahoo"]
    raise DataError(f"no Yahoo ticker for {symbol}")
