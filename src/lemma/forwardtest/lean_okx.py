"""Big Money Lean on OKX's coins, on paper: the same bet as big_money_lean.py, only in coins that OKX also lists (round 21, lab more_venues).

The rule is the reviewer's rebuild, `scripts/research/round21/review_more_venues/v1_lean.py`, copied and not changed
(tests/test_lean_okx.py gives his weights again). The facts, the bands and the loaders of members, Gate and Binance are big_money_lean.py's:
- Members: the 100 perps that traded most dollars on Binance in the calendar month before, and of those only the coins OKX trades as a
  USDT swap at the fill. Ranks are made among those coins only.
- Three facts (lean, size, both) over 1, 3 or 7 days; best 10, 20 or 30% long and worst short; bands of 0, 10 or 20 points; held 1, 3
  or 7 days. All 243 versions are averaged: nothing is chosen among them.
- What is chosen, every 1 January and 1 July, is whose ratios to read: Gate, Binance, OKX or a mix, nine sets, the best Sharpe since
  April 2024. `config/round21/lean_okx.json` holds the choice, made by `scripts/research/round21/wire_lean_okx.py`. For the second half
  of 2026 and the first half of 2027 it is Gate alone. A half year without a choice stops with an error.

OKX's own ratios are read and stored every day all the same: OKX answers only for coins it lists today, and the choice of July 2027 needs
them. They decide a trade only when the choice says so. `data/cache/lean_okx/ratios.parquet` keeps every value of the three venues as first
read, for good.

THE CLOCK. Gate and Binance: see big_money_lean.py. OKX stamps a UTC day (`1Dutc`) with its START since 13 August 2026 and with its END
before; rows before that day are never read here. `1D` without `utc` is Hong Kong's day.

OKX also has stock contracts, and two of them share a ticker with a member coin: ON (ON Semiconductor) and QNT. The review matched by name
and counted them as listed (83 member days each in 2026); here only OKX's coin contracts count.

Values are of 00:00 UTC, the trade is made from 04:00 UTC, on Binance's prices. Costs, funding and the account are flow_book.py's, one
rebalance a day, on its own 100,000 USDT account in `lean_okx.json`.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from typing import Any

import httpx
import numpy as np
import pandas as pd

from lemma.forwardtest import big_money_lean as bml
from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb

log = logging.getLogger(__name__)
RULE, FILE = "crypto-lean-okx", "lean_okx.json"
HALT = 15.0          # percent under the peak: 1.25 x the reviewer's worst fall of 11.2% is 14, and 15 is the least; frozen 2026-12-24
TESTED = {"sharpe": 2.59, "year_pct": 65.3, "max_drawdown_pct": 11.2, "window": "2025-01 to 2026-12-21, venues chosen every half year",
          "note": "Plan on 9 to 27% a year: without LAB, PIPPIN and BEAT it made 26.7%, without its best 10 coins 9.4%, without the best 20 "
                  "it lost 4.8%. Shorts made 95 of the 114 points. Not proven better than Big Money Lean, which is the same bet. 56.1% at "
                  "double costs. The last quarter of 2026: -0.2%."}

CONFIG: dict[str, Any] = json.loads((bot.ROOT / "config/round21/lean_okx.json").read_text(encoding="utf-8"))
CACHE = bot.ROOT / "data" / "cache" / "lean_okx"
OKX = "https://www.okx.com/api/v5"
PATHS = ("long-short-position-ratio-contract-top-trader", "long-short-account-ratio-contract-top-trader", "long-short-account-ratio-contract")
CLOCK = pd.Timestamp("2026-08-13", tz="UTC")   # OKX's first day stamped with its start
VENUE = {"B": "binance", "G": "gate", "X": "okx"}
DAY = pd.Timedelta(days=1)
CUTS, BANDS, HOLDS = (0.1, 0.2, 0.3), (0.0, 0.1, 0.2), (1, 3, 7)
MIN_SHARE = 0.9      # of the coins that may be traded, with a value of the newest day (lowest day tested: 0.96)
MIN_LISTED, MAX_LEFT = 150, 5   # OKX lists 288 coins; a shorter list, or more than 5 members gone at once, is a broken answer


# ── the rule: arrays are UTC day x coin ──
def weights(venues: list[dict[str, pd.DataFrame]], mask: np.ndarray, can: np.ndarray) -> np.ndarray:
    """All 243 versions averaged. A venue without a value for a coin takes the mean rank of the others. can: tradable at that day's fill?"""
    ranks = [bml.facts(v, mask) for v in venues]
    total = np.zeros(mask.shape)
    for key in ranks[0]:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)  # a coin no venue has: NaN, and left out
            score = np.nanmean([r[key] for r in ranks], axis=0)
        for cut in CUTS:
            for band in BANDS:
                w = pd.DataFrame(bml.book(score, can, cut, band))
                total += sum(w.rolling(h, min_periods=1).mean().to_numpy() for h in HOLDS) / 243
    return total


def pick(fill: pd.Timestamp) -> str:
    """Whose ratios to read in the half year of the trade: letters of VENUE."""
    half = f"{fill.year}-{'01' if fill.month < 7 else '07'}-01"
    if half not in CONFIG["picks"]:
        raise RuntimeError(f"no choice of venues for the half year from {half}: run scripts/research/round21/wire_lean_okx.py")
    return CONFIG["picks"][half]


# ── OKX's public data ──
@lru_cache(maxsize=1)
def _client() -> httpx.Client:
    return httpx.Client(timeout=20, headers={"User-Agent": "paper-research-reader"})


def ask(path: str, **params: Any) -> list[Any]:
    r = _client().get(f"{OKX}/{path}", params=params)
    r.raise_for_status()
    got = r.json()
    if got["code"] != "0":
        raise RuntimeError(f"OKX: {got['code']} {got['msg']}"[:120])
    return got["data"]


def name(sym: str) -> str:
    """OKX's name of a Binance perp: 1000PEPEUSDT is PEPE."""
    return bml.on_gate(sym).removesuffix("_USDT")


def listed(days: pd.DatetimeIndex, coins: list[str]) -> np.ndarray:
    """day x coin: does OKX trade the coin as a USDT swap at that day's fill, 04:00 UTC of the day after? Coins that left are remembered."""
    live = {r["instId"].removesuffix("-USDT-SWAP"): int(r["listTime"]) for r in ask("public/instruments", instType="SWAP")
            if r["instId"].endswith("-USDT-SWAP") and r["instCategory"] == "1" and r["state"] != "preopen"}
    if len(live) < MIN_LISTED:
        raise RuntimeError(f"OKX listed only {len(live)} coins")
    path, today = CACHE / "listed.json", f"{days[-1] + DAY:%Y-%m-%d}"
    known: dict[str, list[Any]] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else CONFIG["left"]
    seen, wanted = max(last for _, last in known.values()), {name(s) for s in coins}
    left = sorted(n for n, (_, last) in known.items() if last == seen and n in wanted and n not in live)
    if len(left) > MAX_LEFT:
        raise RuntimeError(f"{len(left)} members are gone from OKX's list at once: {', '.join(left[:5])}")
    known = known | {n: [min(t, known[n][0]) if n in known else t, today] for n, t in live.items()}
    _keep(json.dumps(known), "listed.json")
    fills = [(int((d + DAY + pd.Timedelta(hours=4)).timestamp() * 1000), f"{d + DAY:%Y-%m-%d}") for d in days]
    row = [known.get(name(s), [np.inf, ""]) for s in coins]
    return np.array([[first <= ms and last >= date for first, last in row] for ms, date in fills])


def okx(sym: str) -> dict[pd.Timestamp, list[float]]:
    """{UTC day: the three ratios at its end}, the last 100 days, today's unfinished one included."""
    got = [{pd.Timestamp(int(t), unit="ms", tz="UTC"): float(v) for t, v in
            ask(f"rubik/stat/contracts/{path}", instId=f"{name(sym)}-USDT-SWAP", period="1Dutc", limit=100)} for path in PATHS]
    return {d: [x[d] for x in got] for d in sorted(got[0]) if d >= CLOCK and all(d in x for x in got)}


def _keep(data: str | pd.DataFrame, file: str) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{file}.{os.getpid()}.tmp"
    if isinstance(data, str):
        tmp.write_text(data, encoding="utf-8")
    else:
        data.to_parquet(tmp)
    os.replace(tmp, CACHE / file)


def store(others: pd.DataFrame, on_okx: list[str], day: pd.Timestamp) -> tuple[pd.DataFrame, list[str]]:
    """Every value as first read, OKX's fetched up to `day` and the other venues' copied. Returns all of it and OKX's coins not read."""
    path = CACHE / "ratios.parquet"
    known = pd.read_parquet(path) if path.exists() else others.iloc[:0]
    last = known.groupby(["venue", "sym"])["day"].max().to_dict()
    old = pd.Timestamp(0, tz="UTC")

    def one(s: str) -> dict[pd.Timestamp, list[float]] | None:
        try:
            return okx(s)
        except (httpx.HTTPError, RuntimeError, KeyError, ValueError) as e:
            log.warning("lean okx: %s not read (%s)", s, type(e).__name__)
            return None

    todo = [s for s in on_okx if last.get(("okx", s), old) < day]
    with ThreadPoolExecutor(3) as ex:  # 207 requests in 6 seconds; OKX counts its limit by coin
        got = dict(zip(todo, ex.map(one, todo), strict=True))
    new = pd.DataFrame([["okx", s, d, *x] for s, rows in got.items() for d, x in (rows or {}).items() if last.get(("okx", s), old) < d <= day],
                       columns=["venue", "sym", "day", *bml.KEYS])
    seen = pd.Series([last.get(k, old) for k in zip(others["venue"], others["sym"], strict=True)], others.index, dtype=others["day"].dtype)
    parts = [x for x in (known, others[others["day"] > seen], new) if len(x)]
    if len(parts) > 1 or not path.exists():
        known = pd.concat(parts, ignore_index=True)
        _keep(known, "ratios.parquet")
    return known, [s for s in todo if day not in (got[s] or {})]


# ── today's target ──
@lru_cache(maxsize=1)
def target(day: pd.Timestamp) -> pd.Series:
    """Weights by Binance perp from the values at the end of UTC day `day`, to be traded the next day. An error is not remembered."""
    use = pick(day + DAY)
    path = bml.CACHE / "ratios.parquet"
    oldest = pd.read_parquet(path, columns=["day"])["day"].min() if path.exists() else day
    first = min(max(oldest, day - (bml.KEEP - 1) * DAY), day - (bml.WARM - 1) * DAY)   # the same window as big_money_lean.target
    days, trading = pd.date_range(first, day, freq="D"), set(fb.coins())
    of = {m: set(bml.members(m)) for m in pd.date_range(first.replace(day=1), day, freq="MS")}
    until = {s: min(m + pd.offsets.MonthEnd(), day) for m in sorted(of) for s in of[m]}
    coins = sorted(until)
    others = bml.values(until, first, day, trading)
    mask = listed(days, coins) & np.array([[s in of[d.replace(day=1)] for s in coins] for d in days])
    today = [s for s, on in zip(coins, mask[-1], strict=True) if on]
    known, dry = store(others, today, day)
    if dry and "X" in use:
        raise RuntimeError(f"no OKX value for {day:%Y-%m-%d} yet: {', '.join(dry[:5])}")
    wide = [{k: known[known["venue"] == VENUE[v]].pivot(index="day", columns="sym", values=k).reindex(index=days, columns=coins)
             for k in bml.KEYS} for v in use]
    can = np.ones(mask.shape, bool)
    can[-1] = [s in trading for s in coins]
    whole = np.logical_and.reduce([mask[-1], can[-1], *(x.iloc[-1].notna() for v in wide for x in v.values())])
    if whole.sum() < max(bml.MIN_NAMES, MIN_SHARE * mask[-1].sum()):  # a short list of coins would close the book
        raise RuntimeError(f"only {whole.sum()} of {mask[-1].sum()} coins trade and have a value for {day:%Y-%m-%d}")
    w = pd.Series(weights(wide, mask, can)[-1], coins)
    return w[w.abs() > 1e-9]


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: at most one rebalance a UTC day, from 04:02. big_money_lean.tick with this book's file and rule."""
    now = time.time() if now is None else now
    if not bot.settings()["running"] or now % 86_400 < bml.OPEN:
        return
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(fb.BLANK) | bot._read(FILE, {})
        if not fb.due(L, now) or bot.lid_closed():
            return
        new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
        try:
            w, stamps = target(pd.Timestamp(now, unit="s", tz="UTC").floor("D") - DAY), fb.paid(list(L["positions"]), L["last"] or now, now)
            px = fb.prices()
            if (lost := {*w.index, *L["positions"]} - set(px)) and (lost := sorted(lost & {*w.index, *fb.coins()})):
                raise RuntimeError(f"no price for {', '.join(lost[:5])}")
            fb.rebalance(new, w, px, stamps, now, None, HALT)
            new["error"], new["next_try"], L = None, 0.0, new
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("lean okx paper job failed")
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + fb.RETRY
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    return fb.status(FILE, RULE, TESTED) | {"tier": "MOONSHOT", "venue": "crypto", "halt_pct": HALT}
