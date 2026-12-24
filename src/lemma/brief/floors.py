"""Price floors: the price a market, stock or coin closed above about 99 times in 100, a day, a week and a month ahead.

Round 22, lab sure_calls (scripts/research/round22/sure_calls/report.md). The floor is today's price less a multiple of the
recent daily swing; config/round22/price_floors.json holds the multiples, made by scripts/research/round22/wire_price_floors.py.
A span whose promise broke in the test, or a name outside the tested groups, gets no floor and a reason, never a guess.

    view(closes, group)   the floors of one daily close series; `group` is a key of the table, or None when it was not tested
    of_market, of_idx, of_coin, of_us   the same for one of ours, which must be one the test covered
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

TABLE = Path(__file__).resolve().parents[3] / "config" / "round22" / "price_floors.json"
LABEL = {1: "1 day", 5: "1 week", 7: "1 week", 20: "1 month", 30: "1 month"}
MARKET = {"ES": "^GSPC", "IHSG": "^JKSE", "XAU": "GC=F", "WTI": "CL=F", "BTC": "BTC", "ETH": "ETH"}  # brief/week.py key: group
COINS, IDX, US = "top 100 coins", "IDX liquid stocks", "US 500 largest"
IDX_MIN_VALUE = 1e9  # rupiah traded a day, 20-session average: the test's own line for a liquid stock
TESTED = {"^GSPC": "the S&P 500", "^JKSE": "the IHSG", "GC=F": "gold", "CL=F": "WTI oil", "BTC": "Bitcoin", "ETH": "Ethereum",
          COINS: "the 100 most traded coins", IDX: "IDX stocks that trade at least Rp 1 billion a day", US: "the 500 largest US companies"}


@lru_cache(maxsize=1)
def table() -> dict[str, Any]:
    return json.loads(TABLE.read_text(encoding="utf-8"))


def swings(closes: pd.Series) -> dict[str, float] | None:
    """Daily swing of the log price, the test's four recipes. None under 60 returns."""
    r2 = np.log(closes / closes.shift(1)) ** 2
    if r2.notna().sum() < 60:
        return None
    e = {h: float(r2.ewm(halflife=h, min_periods=60, ignore_na=True).mean().iloc[-1]) for h in (10, 30, 120, 500)}
    mid, slow = (e[10] + e[30] + e[120]) / 3, (e[30] + e[120] + e[500]) / 3
    return {"fast": e[10] ** 0.5, "mid": mid**0.5, "slow": slow**0.5, "floor": max(mid, 0.6 * slow) ** 0.5}


def _none(why: str) -> dict[str, Any]:
    return {"rows": [], "broke": [], "tested_on": None, "made": table()["made"], "why": why}


def view(closes: pd.Series, group: str | None, untested: str = "This one was not in the test.") -> dict[str, Any]:
    """{rows, broke, tested_on, made, why}. A row: the floor, how often it held and the average result when it did not.
    `broke`: the spans where the promise failed in the test. `why`: set when there is no floor at all."""
    from lemma.brief.horizons import _until

    if group is None:
        return _none(untested)
    c = closes.dropna().astype(float)
    s = swings(c)
    if s is None or min(s.values()) < 1e-5:
        return _none("It has under three months of moving prices.")
    price, rows, broke = float(c.iloc[-1]), [], []
    for days, q in sorted(table()["floors"][group].items(), key=lambda kv: int(kv[0])):
        h = int(days)
        if not q["holds"]:
            broke.append({"label": LABEL[h], "held": q["was"]})
            continue
        low, worst = price * float(np.exp(q["lo"] * s[q["swing"]] * h**0.5)), q["worst_year"].split(":")
        rows.append({"label": LABEL[h], "until": _until(c.index, h, group in ("BTC", "ETH", COINS)), "low": low,
                     "pct": 100 * (low / price - 1), "held": q["was"], "when_wrong": q["when_wrong"], "tries": q["periods"],
                     "worst_year": int(worst[0]), "worst_held": int(worst[1])})
    return {"rows": rows, "broke": broke, "tested_on": TESTED[group], "made": table()["made"], "why": None}


def of_market(key: str, closes: pd.Series) -> dict[str, Any]:
    """`key`: a market of brief/week.py. The Nasdaq 100, yields and currencies were not in the test."""
    return of_coin("SOL", closes) if key == "SOL" else view(closes, MARKET.get(key), "This market was not in the test.")


def of_idx(closes: pd.Series, value: pd.Series) -> dict[str, Any]:
    """`value`: rupiah traded a day."""
    v = value.iloc[-20:]
    liquid = v.notna().sum() >= 15 and v.mean() >= IDX_MIN_VALUE
    return view(closes, IDX if liquid else None, "It trades under Rp 1 billion a day, and the test covered only stocks above that.")


def of_coin(base: str, closes: pd.Series) -> dict[str, Any]:
    group = base if base in ("BTC", "ETH") else COINS if base in table()["members"][COINS] else None
    return view(closes, group, "It was not one of the 100 most traded coins when the floors were tested.")


def of_us(ticker: str, closes: pd.Series) -> dict[str, Any]:
    group = US if ticker.replace(".", "-") in table()["members"][US] else None
    return view(closes, group, "It was not one of the 500 largest US companies when the floors were tested.")
