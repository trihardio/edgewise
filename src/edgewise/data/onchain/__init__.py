"""On-chain data for crypto ("insider" = public on-chain data): the Insider screen and the insider bot's tools.
Free public sources, no keys (config/onchain.yaml; vault note "On-chain Data Sources"). `python -m edgewise onchain`.

The big-move tools read what the live feeds recorded (data/onchain/moves/), and the feeds run only while the Insider
screen is open: hours nobody watched have no rows. The smart-money, stablecoin and crowd tools fetch fresh data.
"""
from __future__ import annotations

import time
from typing import Any

from edgewise.data.onchain import crowd as _crowd
from edgewise.data.onchain import feed as _feed
from edgewise.data.onchain import hyperliquid, labels


def transfers(asset: str | None = None, hours: float = 24, min_usd: float | None = None) -> list[dict[str, Any]]:
    """Recorded big moves (BTC >= btc_min, ETH/USDT/USDC >= usd_min), newest first, at most 200."""
    rows = _feed.read_moves(_feed.MOVES, time.time() - hours * 3600)[0]
    rows = [r for r in rows if (asset is None or r["asset"] == asset.upper()) and (min_usd is None or (r.get("usd") or 0) >= min_usd)]
    return sorted(rows, key=lambda r: -r["seen"])[:200]


def exchange_flows(asset: str = "BTC", hours: float = 24) -> dict[str, Any]:
    """Into and out of labelled exchanges, from the recorded big moves; `labelled` says how much carried any label."""
    rows = transfers(asset, hours)
    out = _feed.flows(rows).get(asset.upper(), {"in": 0.0, "out": 0.0, "net": 0.0, "moved": 0.0, "labelled": 0.0, "n": 0})
    return {"asset": asset.upper(), "hours": hours, **out, "labels": labels.book().stats()}


def smart_money(coin: str | None = None) -> dict[str, Any]:
    """Hyperliquid's top traders now: net long or short by coin and their biggest positions (about 40 calls)."""
    hl = labels.config()["hyperliquid"]
    snap = hyperliquid.snapshot(hyperliquid.leaders(int(hl["top"]), float(hl["min_account"]), float(hl["leaders_hours"])))
    s = hyperliquid.summarize(snap, coins=50)
    if coin:
        s["coins"] = [c for c in s["coins"] if c["coin"] == coin.upper()]
        s["biggest"] = [p for p in s["biggest"] if p["coin"] == coin.upper()]
    return s


def stablecoins() -> dict[str, Any]:
    """USDT, USDC and all USD stablecoins: supply now and its change over a day and a week (DefiLlama)."""
    return _crowd.stablecoins()


def positioning(coins: list[str] | None = None) -> list[dict[str, Any]]:
    """Binance futures: top traders' long share, all accounts' long share and taker buy/sell, now and a day ago."""
    return _crowd.crowd(coins or list(labels.config()["crowd"]))
