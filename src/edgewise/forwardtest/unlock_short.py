"""Unlock Jump Short on paper: short a coin in the weeks before a big scheduled token unlock, hedged (round 19, lab "shorts").

The rule is the reviewer's rebuild, `scripts/research/round19/review_shorts/unl.py`, copied and not changed
(tests/test_unlock_short.py checks its weights on the same bars):
- S(t) is the unlocked supply of DefiLlama's emissions file, all labels added up. A coin is a short while S(t + 30 days) is
  more than 20% above S(t), so the short ends when the unlock lands. The coin is 30+ days old (first Binance perp or spot
  bar) and its 14-day median volume is above $2m.
- Weight min(0.8% / daily range volatility, 20%), averaged over 3 days, at most 100% short together.
- Hedge: long the same dollars in the 60 most traded Binance coins older than 180 days.
- `config/round19/unlock_short.json` holds the yearly pick and which ticker each file belongs to.

The live book reads what the file says today, and only from the day the file was first served. DefiLlama rewrites old
schedules (7 of 175 files changed their past by over 0.5% from 5 to 22 December 2026), so every version used is kept:
`data/cache/unlock_short/files/<slug>/<day>.json.gz` when its numbers changed, `days/<day>.json` for what was read that day.

One rebalance a UTC day through flow_book's account in `unlock_short.json`; nothing reaches an exchange.
"""

from __future__ import annotations

import gzip
import json
import logging
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from functools import lru_cache
from typing import Any
from urllib.error import HTTPError

import httpx
import numpy as np
import pandas as pd

from edgewise.data import binance_budget
from edgewise.forwardtest import bot
from edgewise.forwardtest import flow_book as fb
from edgewise.forwardtest import listing_short as ls
from edgewise.screener.crypto import Binance, _get

log = logging.getLogger(__name__)
RULE, FILE = "crypto-unlock-jump-short", "unlock_short.json"
CONFIG = json.loads((bot.ROOT / "config/round19/unlock_short.json").read_text(encoding="utf-8"))
CACHE = bot.ROOT / "data" / "cache" / "unlock_short"
SOURCE = "https://defillama-datasets.llama.fi"
RISK, CAP, VOL_FLOOR, SMOOTH, MIN_QV = 0.008, 0.20, 0.04, 3, 2e6
BARS = 50            # daily bars of a flagged coin: 14 for its averages, 3 for the smoothing, 30 to see whether it is new
STALE = 3            # days without a new file list: the feed has stopped
SAME_COIN = (0.4, 2.5)  # Binance price over CoinGecko's: outside, the ticker belongs to another coin (the lab's check)
HALT = 20.0          # percent under the peak, 1.25 x the reviewer's worst fall of 14.9%, rounded up; it then stops for good
TESTED = {"sharpe": 0.66, "year_pct": 8.2, "max_drawdown_pct": 14.9,
          "window": "2022-01 to 2026-11, version chosen each January; +5.0% a year without 2026"}
_target: tuple[int, pd.Series] | None = None   # today's weights, so that a busy lock does not read everything again
_read: dict[str, int] = {}                     # file -> the day it was last checked, so that a retry asks only for the rest


# ── the rule ──
def pick(now: float) -> dict[str, Any]:
    year = datetime.fromtimestamp(now, UTC).year
    return CONFIG[str(max(int(y) for y in CONFIG if y.isdigit() and int(y) <= year))]


def shorts(high: pd.DataFrame, low: pd.DataFrame, close: pd.DataFrame, qv: pd.DataFrame, jump: pd.DataFrame,
           first: pd.Series, rule: dict[str, Any]) -> pd.DataFrame:
    """Short weights (positive) by the UTC day they are held x coin.

    Bars by closed day; `jump` by held day, NaN while the schedule was not public; `first`: each coin's first day of trading."""
    held = jump.index
    known = lambda x: x.set_axis(x.index + pd.Timedelta(days=1)).reindex(held)
    vol = known(np.sqrt(((np.log(high / low) / 1.665) ** 2).rolling(14, min_periods=5).mean()))
    liquid = known(qv.rolling(14, min_periods=5).median()) > MIN_QV
    old = pd.DataFrame({s: held >= first[s] + pd.Timedelta(days=rule["age"]) for s in jump}, held)
    ok = (jump > rule["jump"]) & old & liquid & known(close).notna()
    w = (RISK / vol.clip(lower=VOL_FLOOR)).clip(upper=CAP).where(ok, 0).fillna(0).rolling(SMOOTH, min_periods=1).mean()
    return w.div(w.sum(axis=1).clip(lower=1), axis=0)


def supply(raw: dict[str, Any]) -> tuple[int, list[float]]:
    """(first epoch day, unlocked supply by day) of one emissions file."""
    labels = [pd.Series({int(r["timestamp"]) // 86_400: float(r["unlocked"]) for r in x["data"]})
              for x in (raw.get("documentedData") or {}).get("data", []) if x["data"]]
    if not labels:
        return 0, []
    s = pd.concat(labels, axis=1).sort_index()
    s = s.reindex(range(s.index[0], s.index[-1] + 1)).ffill().fillna(0).sum(axis=1)
    return int(s.index[0]), s.tolist()


def jumps(f: dict[str, Any], today: int, ahead: int) -> list[float]:
    """S(t + ahead) / S(t) - 1 for the last SMOOTH days up to today; NaN before the file was first served."""
    at = lambda d: f["s"][d - f["start"]] if 0 <= d - f["start"] < len(f["s"]) else np.nan
    return [at(d + ahead) / at(d) - 1 if d >= f["seen"] and at(d) > 0 else np.nan
            for d in range(today - SMOOTH + 1, today + 1)]


# ── DefiLlama's files, each version kept ──
def _save(name: str, data: bytes) -> None:
    path = CACHE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def _load(name: str) -> Any:
    try:
        return json.loads((CACHE / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


@lru_cache(maxsize=1)
def _client() -> httpx.Client:
    return httpx.Client(timeout=60, headers={"User-Agent": "Edgewise"})


def _http(path: str, etag: str | None = None) -> httpx.Response:
    """An unchanged file answers 304 to its `etag`, without a body."""
    return _client().get(f"{SOURCE}/{path}", headers={"If-None-Match": etag} if etag else {})


def listed(now: float) -> list[str]:
    """The files DefiLlama serves today. Raises when the list has not been written for STALE days."""
    r = _http("emissionsProtocolsList")
    r.raise_for_status()
    age = (now - parsedate_to_datetime(r.headers["last-modified"]).timestamp()) / 86_400
    if age > STALE:
        raise RuntimeError(f"DefiLlama's unlock list is {age:.0f} days old")
    return r.json()


def schedule(slug: str, today: int, new: bool) -> dict[str, Any] | None:
    """Today's version of one file: {etag, seen, gecko, start, s}. None when it is no longer served.

    `new`: the file joined the list after this book started, so it counts as public from today."""
    old = _load(f"now/{slug}.json")
    if old and _read.get(slug) == today:
        return old
    r = _http(f"emissions/{slug}", old and old["etag"])
    if r.status_code == 404:
        return None
    if r.status_code != 304:
        r.raise_for_status()
        raw = r.json()
        raw = (raw[0] if raw else {}) if isinstance(raw, list) else raw
        start, s = supply(raw)
        got = {"etag": r.headers.get("etag"), "seen": old["seen"] if old else today if new else 0, "gecko": raw.get("gecko_id"),
               "start": start, "s": s}
        if not (old and old["start"] == start and len(s) >= len(old["s"]) and np.allclose(s[:len(old["s"])], old["s"], rtol=1e-9)):
            _save(f"files/{slug}/{pd.Timestamp(today, unit='D').date()}.json.gz", gzip.compress(r.content))
        _save(f"now/{slug}.json", json.dumps(got).encode())
        old = got
    _read[slug] = today
    return old


def flagged(now: float, perps: dict[str, str]) -> dict[str, list[float]]:
    """{Binance symbol: its last SMOOTH jumps} for the coins with a jump over the limit on any of those days."""
    today, rule = int(now // 86_400), pick(now)
    slugs, coins = listed(now), CONFIG["coins"] | (_load("coins.json") or {})
    known = set(_load("slugs.json") or slugs)
    unknown = [s for s in slugs if s not in coins and s not in known]
    want = [s for s in slugs if s in unknown or (s in coins and coins[s][1] in perps)]
    with ThreadPoolExecutor(4) as ex:
        files = {s: f for s, f in zip(want, ex.map(lambda s: schedule(s, today, s not in known), want), strict=True) if f}
    if ids := {files[s]["gecko"]: s for s in unknown if s in files and files[s]["gecko"]}:  # a file added since the config
        found = {ids[x["id"]]: [x["id"], x["symbol"].upper()] for x in _gecko(ids)}
        coins |= found
        _save("coins.json", json.dumps((_load("coins.json") or {}) | found).encode())
    # a file nobody could name yet stays out of the list, so that it is asked for again tomorrow
    _save("slugs.json", json.dumps(sorted(known | {s for s in slugs if s in coins})).encode())
    j = {s: jumps(f, today, rule["days"]) for s, f in files.items() if s in coins and coins[s][1] in perps and f["s"]}
    _save(f"days/{pd.Timestamp(today, unit='D').date()}.json",
          json.dumps({s: [files[s]["etag"], None if np.isnan(v[-1]) else round(v[-1], 6)] for s, v in j.items()}).encode())
    hot = {s: v for s, v in j.items() if np.nanmax([-1.0, *v]) > rule["jump"]}
    if not hot:
        return {}
    px, spot = fb.prices(), {x["id"]: x["current_price"] for x in _gecko([coins[s][0] for s in hot])}
    out: dict[str, list[float]] = {}
    for s, v in hot.items():
        sym, price = perps[coins[s][1]], spot.get(coins[s][0])
        if price and sym in px and SAME_COIN[0] < px[sym] / _lot(sym) / price < SAME_COIN[1]:
            out.setdefault(sym, v)
        else:
            log.warning("unlock short: %s is not proven to be %s, skipped", sym, s)
    return out


def _gecko(ids: Any) -> list[dict[str, Any]]:
    return ls._gecko("markets", vs_currency="usd", ids=",".join(ids), per_page=250)


# ── Binance ──
PREFIX = re.compile(r"^(1000000|100000|10000|1000|1M)(?=\w)")


def _lot(sym: str) -> float:
    m = PREFIX.match(sym)
    return float(m[1].replace("1M", "1000000")) if m else 1.0


def first_day(sym: str, rows: list[list[Any]], today: pd.Timestamp) -> pd.Timestamp:
    """The coin's first perp bar, or its first Binance spot bar when that is earlier."""
    day = pd.Timestamp(rows[0][0], unit="ms", tz="UTC")
    if day <= today - pd.Timedelta(days=BARS - 5):  # the answer was cut at BARS, so the coin is older than any limit here
        return day
    try:
        spot = _get("https://api.binance.com/api/v3/klines", symbol=sym, interval="1d", startTime=0, limit=1)
    except HTTPError as e:
        if e.code != 400:  # 400: no such spot pair
            raise
        spot = []
    return min([day, *(pd.Timestamp(r[0], unit="ms", tz="UTC") for r in spot)])


def basket(now: float, live: dict[str, int]) -> list[str]:
    """listing_short's hedge basket, read once a UTC day (one request a coin)."""
    day = datetime.fromtimestamp(now, UTC).date().isoformat()
    got = _load("basket.json")
    if not got or got["day"] != day:
        got = {"day": day, "coins": ls.basket(now, live)}
        _save("basket.json", json.dumps(got).encode())
    return got["coins"]


def target(now: float) -> pd.Series:
    """Today's weights by Binance perp: the shorts, and the same dollars long in the basket."""
    today = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    syms = fb.coins()
    if len(syms) < 100:
        raise RuntimeError(f"Binance listed only {len(syms)} coins")
    hot = flagged(now, {PREFIX.sub("", s[:-4]): s for s in reversed(syms)})
    if not hot:
        return pd.Series(dtype=float)
    with binance_budget.bulk():
        rows = {s: fb._klines(s, BARS) for s in hot}
    frame = lambda i: pd.DataFrame({s: pd.Series([float(r[i]) for r in x], pd.to_datetime([r[0] for r in x], unit="ms", utc=True))
                                    for s, x in rows.items()}).sort_index()[lambda d: d.index < today]
    high, low, close, qv = (frame(i) for i in (2, 3, 4, 7))
    if late := [s for s in hot if close[s].last_valid_index() != today - pd.Timedelta(days=1)]:
        raise RuntimeError(f"yesterday's candle is missing: {', '.join(late)}")
    jump = pd.DataFrame(hot, pd.date_range(end=today, periods=SMOOTH))
    w = shorts(high, low, close, qv, jump, pd.Series({s: first_day(s, x, today) for s, x in rows.items()}), pick(now)).iloc[-1]
    w = w[w > 0]
    if w.empty:
        return w
    launch = {s["symbol"]: int(s["onboardDate"]) for s in _get(f"{Binance.base}/fapi/v1/exchangeInfo")["symbols"]}
    names = basket(now, {s: launch[s] for s in syms})
    return pd.Series(w.sum() / len(names), names).sub(w, fill_value=0.0)


# ── the account ──
def tick(now: float | None = None) -> None:
    """At most one rebalance a UTC day. The reading is done before flow_book takes the lock the other crypto books share."""
    global _target
    now = time.time() if now is None else now
    if not bot.settings()["running"] or not fb.due(fb.BLANK | bot._read(FILE, {}), now) or bot.lid_closed():
        return
    today, failed = int(now // 86_400), None
    if not _target or _target[0] != today:
        try:
            _target = today, target(now)
        except Exception as e:  # noqa: BLE001 - raised again inside fb.tick, which shows it on the ledger and tries later
            failed = e

    def rule(_: float) -> pd.Series:
        if failed:
            raise failed
        return _target[1]

    # shortcut: flow_book charges a memecoin 15 bps a side and the review charged 105 (1 of its 37 coins was one).
    # Give this book its own cost if a memecoin is ever held.
    fb.tick(now, FILE, rule, None, HALT)


def status() -> dict[str, Any]:
    return fb.status(FILE, RULE, TESTED) | {"venue": "crypto", "tier": "MOONSHOT", "halt_pct": HALT}
