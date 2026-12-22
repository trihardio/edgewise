"""Cascade Rebound on paper: buy mid-size coins right after the whole market fell hard in 4 hours, sell a day later (round 19).

The rule is the reviewer's rebuild, `scripts/research/round19/review_events/cascade.py`, copied and not changed
(tests/test_cascade_rebound.py plays its trades again on the same bars):
- Signal on closed 1h bars: the mean return of Binance coin perps ranked 1-40 (weight 0.4) and 41-100 (0.6) by volume.
  When 4 hours compound to -9% or worse, buy ranks 41-100 in equal dollars, 1x equity, at the next hour's open.
- Sell 24 hours later. No stop. One basket at a time: a signal inside those 24 hours is not used.
- Ranks are fixed on the 1st of each month from the median daily volume of the 30 days before (15+ traded days).
- Costs as tested: 0.15% a side and the real funding. `config/round19/cascade_rebound.json` holds the version of each year.

Speed decides this one: reviewed at 14.0% a year on time, 12.4% one hour late, 4.1% three hours late. So a basket is only
bought within the hour that follows the signal bar. A signal the Mac slept through longer than that is counted as missed,
and its 24 hours block new entries just as the tested trade would have. The sale happens when the Mac is awake.
shortcut: ranks leave out coins that only Bybit lists (none to one of the research's first 100 a month), so a rank can be
one place off; add Bybit's volumes if that ever decides a trade.
One look an hour: about 100 small requests. Its own 100,000 USDT account in `cascade_rebound.json`, under the crypto bot's
lock; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import time
from datetime import UTC, datetime
from statistics import median
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data import binance_budget
from edgewise.forwardtest import bot
from edgewise.forwardtest import flow_book as fb
from edgewise.screener.crypto import Binance, _get

log = logging.getLogger(__name__)
RULE, FILE = "crypto-cascade-rebound", "cascade_rebound.json"
PICKS = json.loads((bot.ROOT / "config/round19/cascade_rebound.json").read_text(encoding="utf-8"))
CACHE = bot.ROOT / "data" / "cache" / "cascade_rebound"
TOP, LAST = 40, 100
HALT = 40.0          # percent under the peak: 1.25 x the reviewer's worst fall of 32.3%; it then stops for good
SETTLE = 5           # seconds past the hour: the bar that just closed is final
RETRY = 60           # seconds before another try after a failed read: an hour late is too late
DAY, HOUR = 86_400, 3_600
TESTED = {"sharpe": 0.71, "year_pct": 14.0, "max_drawdown_pct": 32.3, "window": "2022-01 to 2026-11"}
# Hours are counted since 1970. seen: last bar judged. free: hour from which a signal counts again; an open basket is sold then
BLANK: dict[str, Any] = fb.BLANK | {"seen": None, "free": 0, "basket": None, "trades": [], "missed": [], "drop_pct": None,
                                    "funding": 0.0, "cost": 0.0}


# ── the rule ──
def pick(now: float) -> dict[str, Any]:
    year = datetime.fromtimestamp(now, UTC).year
    return PICKS[str(max(int(y) for y in PICKS if y.isdigit() and int(y) <= year))]


def month(hour: int) -> str:
    return datetime.fromtimestamp(hour * HOUR, UTC).strftime("%Y-%m")


def falls(close: pd.DataFrame, qv: pd.DataFrame, names: dict[str, list[str]], rule: dict[str, Any]) -> pd.Series:
    """The signal basket's compounded return over the last `hours` bars. Rows are hours; names: ranked coins by month."""
    r = close.pct_change(fill_method=None).where(qv > 0)
    mix = []
    for h in r.index:
        row, n = r.loc[h], names[month(h)]
        tiers = row.reindex(n[:TOP]).mean(), row.reindex(n[TOP:LAST]).mean()
        mix.append(sum(w * (0.0 if np.isnan(x) else x) for w, x in zip((rule["top"], rule["rest"]), tiers, strict=True)))
    return np.expm1(np.log1p(pd.Series(mix, r.index)).rolling(rule["hours"]).sum())


# ── public data ──
def ranks(m: str) -> list[str]:
    """Binance coin perps, most traded first, by the median daily volume of the 30 days before month `m`. Kept on disk."""
    path = CACHE / f"ranks_{m}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    first = int(datetime.fromisoformat(f"{m}-01T00:00:00+00:00").timestamp()) // DAY

    def daily(s: str) -> list[float]:
        with binance_budget.bulk():  # waits for room: other books read at the same minute
            return [float(r[7]) for r in fb._klines(s) if first - 30 <= int(r[0]) // (DAY * 1000) < first and float(r[7]) > 0]

    syms = fb.coins()
    got = fb._many(daily, syms)
    if len(got) < fb.MIN_COINS * len(syms):
        raise RuntimeError(f"monthly ranks: only {len(got)} of {len(syms)} coins answered")
    med = {s: median(q) for s, q in got.items() if len(q) >= 15}
    out = sorted(med, key=lambda s: -med[s])
    if len(out) < LAST:
        raise RuntimeError(f"monthly ranks: only {len(out)} coins")
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def hourly(sym: str, bars: int) -> list[list[Any]]:
    return _get(f"{Binance.base}/fapi/v1/klines", symbol=sym, interval="1h", limit=bars)


def panel(hour: int, bars: int) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, list[str]]]:
    """Close and quote volume of the last `bars` closed hours before `hour`, and the ranked coins of each month in them."""
    span = range(hour - bars, hour)
    names = {m: ranks(m) for m in sorted({month(h) for h in span})}
    syms = sorted({s for n in names.values() for s in n[:LAST]})
    raw = fb._many(lambda s: {int(r[0]) // (HOUR * 1000): (float(r[4]), float(r[7])) for r in hourly(s, bars + 1)}, syms)
    fresh = sum(hour - 1 in rows for rows in raw.values())
    if fresh < fb.MIN_COINS * len(syms):
        raise RuntimeError(f"the last hour's bar arrived for {fresh} of {len(syms)} coins")
    frame = lambda i: pd.DataFrame({s: {h: v[i] for h, v in rows.items()} for s, rows in raw.items()}).reindex(span)
    return frame(0), frame(1), names


# ── the account ──
def sell(L: dict[str, Any], px: dict[str, float], now: float, why: str) -> None:
    """Book the funding since the purchase and sell the whole basket at `px`."""
    L["funding"] += fb.settle(L, px, fb.paid(list(L["positions"]), L["last"], now), now)["funding"]
    L["cost"] += fb.trade_to(L, pd.Series(dtype=float), px)
    b, L["basket"] = L["basket"], None
    L["trades"].append(b | {"closed": now, "late_exit_h": round(now / HOUR - L["free"], 2), "why": why,
                            "pnl": round(L["equity"] - b["equity"], 2),
                            "ret_pct": round(100 * (L["equity"] / b["equity"] - 1), 3)})


def buy(L: dict[str, Any], names: list[str], px: dict[str, float], now: float, fall: float) -> None:
    """Equal dollars of every name, the whole account."""
    hour = int(now // HOUR)
    L["basket"] = {"symbol": f"{len(names)} coins ranked {TOP + 1}-{LAST}", "opened": now, "fall_pct": round(100 * fall, 2),
                   "late_min": round((now - hour * HOUR) / 60, 1), "coins": len(names), "equity": L["equity"]}
    L["cost"] += fb.trade_to(L, pd.Series(1 / len(names), names), px)  # flow_book's 0.15% a side is the tested cost here
    L["last"] = now


def check(L: dict[str, Any], now: float) -> None:
    """The hourly work: mark, sell what is due, the stop rule, then judge every bar closed since the last look."""
    hour, rule = int(now // HOUR), pick(now)
    # the first look goes back one holding time; 99 bars is the most Binance gives at its lowest price
    seen = max(hour - 1 - rule["hold"] if L["seen"] is None else L["seen"], hour - 98 + rule["hours"])
    close, qv, names = panel(hour, hour - seen + rule["hours"])
    z, px = falls(close, qv, names, rule), fb.prices()
    if L["positions"]:
        fb.settle(L, px, {}, now)  # funding is booked at the sale
        if hour >= L["free"]:
            sell(L, px, now, "24 hours")
    L["peak"] = max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        L["killed"] = now
        if L["positions"]:
            sell(L, px, now, "stop rule")
    for h in range(seen + 1, hour):
        if L["killed"] or h < L["free"] or not z[h] <= rule["fall"]:
            continue
        L["free"] = h + 1 + rule["hold"]
        if h == hour - 1:
            now_ranked = ranks(month(hour))[TOP:LAST]
            buy(L, [s for s in now_ranked if s in px and (s not in qv or qv[s][h] > 0)], px, now, z[h])
        elif L["since"]:  # a fall before the account opened only blocks its 24 hours
            L["missed"].append({"t": (h + 1) * HOUR, "fall_pct": round(100 * z[h], 2)})
            log.warning("cascade rebound: a signal %d hours ago was missed", hour - h - 1)
    L["seen"], L["drop_pct"], L["since"] = hour - 1, round(100 * float(z[hour - 1]), 2), L["since"] or now
    record(L, now)


def record(L: dict[str, Any], now: float, short: float = 0.0, shorts: int = 0) -> None:
    """Today's row, brought up to date at every look. short: dollars held short. venue_fade.py uses it too."""
    day = datetime.fromtimestamp(now, UTC).date().isoformat()
    row = L["days"].pop() if L["days"] and L["days"][-1]["day"] == day else {"funding": 0.0, "cost": 0.0}
    before = L["days"][-1]["equity"] if L["days"] else fb.EQUITY0
    funding, cost = row["funding"] + L["funding"], row["cost"] + L["cost"]
    longs, short = sum(p["qty"] * p["price"] for p in L["positions"].values()) / L["equity"], short / L["equity"]
    L["days"].append({"day": day, "t": now, "equity": round(L["equity"], 2),
                      "ret_pct": round(100 * (L["equity"] / before - 1), 4),
                      "price": round(L["equity"] - before - funding + cost, 2), "funding": round(funding, 2),
                      "cost": round(cost, 2), "longs": len(L["positions"]), "shorts": shorts,
                      "gross": round(longs + short, 4), "net": round(longs - short, 4)})
    L["funding"] = L["cost"] = 0.0


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: one look an hour, just after the bar closes."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    if now % HOUR < SETTLE:
        return
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        if L["killed"] or now < L["next_try"] or L["seen"] == int(now // HOUR) - 1 or bot.lid_closed():
            return
        new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
        try:
            check(new, now)
            new["error"], new["next_try"], L = None, 0.0, new
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("cascade rebound paper job failed")
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status, plus the closed baskets. Reads the file only: no network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    return fb.status(FILE, RULE, TESTED) | {
        "tier": "MOONSHOT", "venue": "crypto", "halt_pct": HALT, "basket": L["basket"], "drop_pct": L["drop_pct"],
        "trades": L["trades"][-50:][::-1], "closed": len(L["trades"]), "missed": L["missed"][-20:][::-1]}
