"""The crowd beside the whales: Binance futures positioning ratios, stablecoin supply and spot prices. Free, no key.

Binance (fapi.binance.com/futures/data, 1 h, through the shared request budget):
- top traders long = long share of the open positions of the 20% of accounts with the most margin (topLongShortPositionRatio);
- accounts long = share of all accounts with a net long (globalLongShortAccountRatio);
- taker buy/sell = market-buy volume over market-sell volume in the last hour (takerlongshortRatio).
DefiLlama (stablecoins.llama.fi/stablecoins): circulating supply of every stablecoin now, a day and a week ago.
New supply is dry powder that can buy; shrinking supply is money leaving crypto.
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from typing import Any

from lemma.data import binance_budget

FUT = "https://fapi.binance.com/futures/data/"
STABLES = "https://stablecoins.llama.fi/stablecoins?includePrices=false"
SPOT = "https://api.binance.com/api/v3/ticker/price"


def _get(url: str, **params: Any) -> Any:
    if params:
        url += "?" + urllib.parse.urlencode(params)
    with binance_budget.urlopen(urllib.request.Request(url, headers={"User-Agent": "Lemma"}), timeout=20) as r:
        return json.loads(r.read(32 * 2**20))


def _last(path: str, coin: str) -> dict[str, Any] | None:
    rows = _get(FUT + path, symbol=f"{coin}USDT", period="1h", limit=25)
    return {"now": rows[-1], "day": rows[0]} if rows else None


def crowd(coins: list[str]) -> list[dict[str, Any]]:
    out = []
    for coin in coins:
        top, acc, taker = _last("topLongShortPositionRatio", coin), _last("globalLongShortAccountRatio", coin), _last("takerlongshortRatio", coin)
        out.append({
            "coin": coin,
            "top_long": float(top["now"]["longAccount"]) if top else None,  # Binance names the position share "longAccount" here too
            "top_long_day": float(top["day"]["longAccount"]) if top else None,
            "accounts_long": float(acc["now"]["longAccount"]) if acc else None,
            "accounts_long_day": float(acc["day"]["longAccount"]) if acc else None,
            "taker": float(taker["now"]["buySellRatio"]) if taker else None,
            "at": (top or acc or {"now": {"timestamp": None}})["now"]["timestamp"],
        })
    return out


def stablecoins(keep: tuple[str, ...] = ("USDT", "USDC")) -> dict[str, Any]:
    assets = _get(STABLES)["peggedAssets"]

    def usd(a: dict[str, Any], k: str) -> float:
        return float((a.get(k) or {}).get("peggedUSD") or 0)

    coins = [a for a in assets if a.get("pegType") == "peggedUSD"]
    rows = [{"symbol": a["symbol"], "supply": usd(a, "circulating"), "d1": usd(a, "circulating") - usd(a, "circulatingPrevDay"),
             "d7": usd(a, "circulating") - usd(a, "circulatingPrevWeek")} for a in coins]

    def change(then: str) -> float:  # a coin with no earlier count is new to the list, not new money (USDX, $683M on 2026-12-24)
        return sum(usd(a, "circulating") - usd(a, then) for a in coins if usd(a, then))

    total = {"symbol": "All USD", "supply": sum(r["supply"] for r in rows), "d1": change("circulatingPrevDay"), "d7": change("circulatingPrevWeek")}
    return {"assets": [r for r in rows if r["symbol"] in keep], "total": total}


def prices(coins: tuple[str, ...] = ("BTC", "ETH")) -> dict[str, float]:
    rows = _get(SPOT, symbols=json.dumps([f"{c}USDT" for c in coins], separators=(",", ":")))
    return {r["symbol"].removesuffix("USDT"): float(r["price"]) for r in rows}
