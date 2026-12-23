"""Big Money Lean on paper: go with the exchanges' top traders where they stand against the crowd (round 20, lab insider_crypto).

The rule is the reviewer's rebuild, `scripts/research/round20/review_insider_crypto/r2_lean.py`, copied and not changed
(tests/test_big_money_lean.py gives his weights again from his values). Binance and Gate publish three ratios of long to short a coin:
the top traders' by position size, the top traders' by number of accounts, and all accounts'.
- Lean = log(top traders' positions) - log(all accounts). Size = log(top traders' positions) - log(top traders' accounts). Both = the sum
  of the two ranks. Averaged over 1, 3 or 7 days, ranked among the 100 perps that traded most in the calendar month before, on each
  venue apart; then the two venues' ranks are added. A coin without a value on both is left out.
- Long the best 10, 20 or 30% and short the worst, half the account a side in equal parts, kept until they leave a wider band, held 1,
  3 or 7 days. That is 243 versions, each also upside down. Every 1 January and 1 July the 20 with the best Sharpe so far are averaged:
  `config/round20/big_money_lean.json`, made by `scripts/research/round20/wire_big_money_lean.py pick`. The live job never picks; without
  a new pick it goes on with the last one (all 243 averaged made nearly as much as the choice).

THE CLOCK. Binance stamps a day's value with its END, Gate with its START: Binance's 23 December 00:00 and Gate's 22 December are the
same moment. Read one day early the test shows a false +151% a year. `binance` and `gate` turn both into the day the value closes, and
nothing else in this file reads a stamp. Gate's newest daily row can still show its first minute, so that day is read from the hour 23:00.

Values are of 00:00 UTC and the trade is made from 04:00 UTC, as tested; a day the Mac slept through is traded late (a day late made 40.9%
a year against 48.2%, all 243 averaged). Any coin that trades on a venue and has no value for the newest day stops the day with an error
and the positions stay. Values are kept as first read in `data/cache/big_money_lean/`. Binance gives 30 days back, so a new computer starts
with 30 days of history and does not know which coins were already inside their band: up to 2% of the account differs, 0.2% after 60 days.

Costs, funding and the account are flow_book.py's, one rebalance a day, on its own 100,000 USDT account in `big_money_lean.json`.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import re
import time
from functools import lru_cache
from typing import Any

import httpx
import numpy as np
import pandas as pd

from lemma.data import binance_budget
from lemma.data.crypto_universe import not_a_coin
from lemma.forwardtest import bot
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest.small_coin_carry import read
from lemma.screener.crypto import Binance

log = logging.getLogger(__name__)
RULE, FILE = "crypto-big-money-lean", "big_money_lean.json"
HALT = 26.0          # percent under the peak: 1.25 x the reviewer's worst fall of 20.8%; frozen 2026-12-24, before the first trade
TESTED = {"sharpe": 1.84, "year_pct": 52.7, "max_drawdown_pct": 20.8, "window": "2024-07 to 2026-12-22, versions chosen every half year",
          "note": "Plan on 10 to 30% a year in a normal market, the reviewer says. All 243 versions averaged made 12.5% a year from November 2023 "
                  "to September 2025; the rest came from young coins that jumped since. Without the 10 best coins 8.9% a year is left. 39.2% at "
                  "double costs. Down 7.5% from 1 October to 22 December 2026."}

PICKS: dict[str, list[list[Any]]] = json.loads((bot.ROOT / "config/round20/big_money_lean.json").read_text(encoding="utf-8"))["picks"]
CACHE = bot.ROOT / "data" / "cache" / "big_money_lean"
GATE = "https://api.gateio.ws/api/v4/futures/usdt"
PATHS = ("topLongShortPositionRatio", "topLongShortAccountRatio", "globalLongShortAccountRatio")
KEYS = ["ttp", "tta", "ls"]                                           # top traders' positions, top traders' accounts, all accounts
GATE_KEYS = ("top_lsr_size", "top_lsr_account", "lsr_account")
DAY = pd.Timedelta(days=1)
TOP, WARM, KEEP = 100, 30, 120       # members; days of history Binance gives; days of history used once they are on disk
MIN_NAMES, MIN_SHARE = 20, 0.85      # the reviewer's own floor; share of the members with both venues (lowest whole day tested: 0.88)
OPEN = 4 * 3_600 + fb.AFTER          # the 04:00 funding is posted
SECONDS = 110.0                      # most time one try may spend on Gate; the next one goes on where it stopped


# ── the rule: arrays are UTC day x coin ──
def rk(x: Any) -> np.ndarray:
    return pd.DataFrame(x).rank(axis=1, pct=True).to_numpy()


def facts(ratio: dict[str, pd.DataFrame], member: np.ndarray) -> dict[tuple[str, int], np.ndarray]:
    a, b, c = (np.log(ratio[k].where(ratio[k] > 0)) for k in KEYS)
    out = {}
    for n in (1, 3, 7):
        lean, size = (rk(np.where(member, x.rolling(n, min_periods=1).mean(), np.nan)) for x in (a - c, a - b))
        out |= {("lean", n): lean, ("size", n): size, ("both", n): rk(lean + size)}
    return out


def book(score: np.ndarray, can: np.ndarray, cut: float, band: float) -> np.ndarray:
    """Weights by day: the best `cut` long, the worst short, kept until they leave cut + band."""
    W = np.zeros(score.shape)
    up, down = np.zeros(score.shape[1], bool), np.zeros(score.shape[1], bool)
    for t in range(len(score)):
        x = np.where(can[t], score[t], np.nan)
        ok = np.isfinite(x)
        if ok.sum() < MIN_NAMES:
            up[:] = down[:] = False
            continue
        q = pd.Series(x).rank(pct=True).to_numpy()
        up = ok & ((q > 1 - cut) | (up & (q > 1 - cut - band)))
        down = ok & ((q <= cut) | (down & (q <= cut + band)))
        W[t] = up / max(up.sum(), 1) / 2 - down / max(down.sum(), 1) / 2
    return W


def weights(ratios: dict[str, dict[str, pd.DataFrame]], member: np.ndarray, can: np.ndarray, versions: list[list[Any]]) -> np.ndarray:
    """The average of the versions' weights. ratios: {venue: {ratio: day x coin}}. can: may the coin be traded at that day's fill?"""
    one, two = (facts(r, member) for r in ratios.values())
    made: dict[tuple[Any, ...], np.ndarray] = {}
    total = np.zeros(member.shape)
    for side, fact, n, cut, band, hold in versions:
        key = (fact, n, cut, band)
        if key not in made:
            made[key] = book(rk(one[fact, n] + two[fact, n]), can, cut, band)
        total += side * pd.DataFrame(made[key]).rolling(hold, min_periods=1).mean().to_numpy() / len(versions)
    return total


def pick(fill: pd.Timestamp) -> list[list[Any]]:
    """The versions of the half year the trade is made in."""
    return PICKS[max(d for d in PICKS if d <= f"{fill:%Y-%m-%d}")]


# ── public data ──
def binance(sym: str) -> dict[pd.Timestamp, list[float]]:
    """{UTC day: the three ratios at its end}, the last 30 days. A stamp is the END of its day."""
    got = [{pd.Timestamp(r["timestamp"], unit="ms", tz="UTC"): float(r["longShortRatio"])
            for r in read(f"{Binance.base}/futures/data/{path}", symbol=sym, period="1d", limit=WARM)} for path in PATHS]
    return {end - DAY: [x[end] for x in got] for end in got[0] if end == end.floor("D") and all(end in x for x in got)}


@lru_cache(maxsize=1)
def _client() -> httpx.Client:
    return httpx.Client(timeout=20, headers={"User-Agent": "paper-research-reader"})  # one connection kept open: 0.2 s a coin, not 0.9


def ask(path: str, **params: Any) -> Any:
    r = _client().get(f"{GATE}/{path}", params=params)
    if r.status_code == 400 and "CONTRACT_NOT_FOUND" in r.text:  # Gate never had this coin: an answer, not a failure
        return []
    r.raise_for_status()
    return r.json()


def on_gate(sym: str) -> str:
    return re.sub(r"^1(?:000)+", "", sym[:-4]) + "_USDT"


def _stats(sym: str, interval: str, start: pd.Timestamp, n: int) -> dict[pd.Timestamp, list[float]]:
    """{stamp: the three ratios} from Gate, whose stamps are the START of the hour or day."""
    rows = ask("contract_stats", contract=on_gate(sym), interval=interval, limit=n, **{"from": int(start.timestamp())})
    return {pd.Timestamp(r["time"], unit="s", tz="UTC"): [float(r.get(k) or np.nan) for k in GATE_KEYS] for r in rows}


def gate(sym: str, first: pd.Timestamp, last: pd.Timestamp) -> dict[pd.Timestamp, list[float]]:
    """{UTC day: the three ratios at its end} from `first` to `last`, the last one from the hour that starts at 23:00."""
    out = {}
    if first < last:
        out = {d: v for d, v in _stats(sym, "1d", first, (last - first).days).items() if first <= d < last}
    hour = last + pd.Timedelta(hours=23)
    got = _stats(sym, "1h", hour, 1)
    return out | ({last: got[hour]} if hour in got else {})


def trades_on_gate(sym: str) -> bool:
    """A contract that was taken down answers with an empty list of values, as a failure would."""
    r = ask(f"contracts/{on_gate(sym)}")
    return bool(r) and r["status"] == "trading" and not r["in_delisting"]


def _keep(data: str | pd.DataFrame, name: str) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{name}.{os.getpid()}.tmp"
    if isinstance(data, str):
        tmp.write_text(data, encoding="utf-8")
    else:
        data.to_parquet(tmp)
    os.replace(tmp, CACHE / name)


def members(month: pd.Timestamp) -> list[str]:
    """The 100 perps with the most dollars traded in the calendar month before, coins that stopped trading since included."""
    path, key = CACHE / "members.json", f"{month:%Y-%m}"
    known = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if key in known:
        return known[key]
    start, last = month - pd.offsets.MonthBegin(), month - DAY
    listed = {s["symbol"]: s for s in cn.get("exchangeInfo")["symbols"] if s.get("contractType") == "PERPETUAL"
              and s.get("quoteAsset") == "USDT" and s.get("underlyingType", "COIN") == "COIN"}
    bases = {s[:-4] for s in listed}
    names = [s for s in listed if not not_a_coin(s[:-4], bases)]

    def dollars(s: str) -> dict[int, float]:
        with binance_budget.bulk():  # waits for room: about 650 requests, once a month
            return {int(r[0]): float(r[7]) for r in cn.klines(s, "1d", start.timestamp(), 31) if r[0] < month.timestamp() * 1000}

    got, end = cn.every(dollars, names, "last month's volumes"), int(last.timestamp() * 1000)
    if late := [s for s in names if listed[s]["status"] == "TRADING" and listed[s]["onboardDate"] < end and end not in got[s]]:
        raise RuntimeError(f"last month's volumes are not complete: {', '.join(late[:5])}")
    if len(names) < 2 * TOP:
        raise RuntimeError(f"Binance listed only {len(names)} coins")
    top = pd.Series({s: sum(q.values()) for s, q in got.items()}).nlargest(TOP)
    _keep(json.dumps(known | {key: sorted(top.index)}), "members.json")
    return sorted(top.index)


def values(until: dict[str, pd.Timestamp], first: pd.Timestamp, day: pd.Timestamp, trading: set[str]) -> pd.DataFrame:
    """Rows (venue, sym, day, the three ratios), from disk and, for what is missing, from the venues. `until`: a coin's last day as a
    member. Raises when a coin that trades has no value for `day`."""
    end, path = time.monotonic() + SECONDS, CACHE / "ratios.parquet"
    known = pd.read_parquet(path) if path.exists() else pd.DataFrame({"venue": [], "sym": [], "day": pd.DatetimeIndex([], tz="UTC")})
    last = known.groupby(["venue", "sym"])["day"].max().to_dict()
    todo = {v: [s for s in sorted(until) if max(last.get((v, s), first - DAY), day - WARM * DAY) < until[s]] for v in ("binance", "gate")}
    got: dict[tuple[str, str], dict[pd.Timestamp, list[float]]] = {}
    failed = {"binance": set(todo["binance"]), "gate": set(todo["gate"])}
    for _ in range(2):  # a dropped connection is common among 400 requests
        got |= {("binance", s): x for s, x in fb._many(binance, sorted(failed["binance"])).items()}
        for s in sorted(failed["gate"]):  # one at a time
            if time.monotonic() > end:
                break
            start = max(last.get(("gate", s), first - DAY) + DAY, first)
            got |= {("gate", c): x for c, x in fb._many(lambda c, a=start: gate(c, a, until[c]), [s]).items()}
        failed = {v: {s for s in todo[v] if (v, s) not in got} for v in todo}
    new = [[v, s, d, *x] for (v, s), rows in got.items() for d, x in rows.items() if last.get((v, s), first - DAY) < d <= day]
    if new:
        rows = pd.DataFrame(new, columns=["venue", "sym", "day", *KEYS])
        known = pd.concat([known, rows], ignore_index=True) if len(known) else rows
        _keep(known[known["day"] > day - (KEEP + WARM) * DAY], "ratios.parquet")
    if n := sum(map(len, failed.values())):
        raise RuntimeError(f"{n} of {sum(map(len, todo.values()))} answers are missing, goes on at the next try")
    newest, late = known.groupby(["venue", "sym"])["day"].max().to_dict(), []
    for v, s in ((v, s) for v in todo for s in sorted(until) if until[s] == day and s in trading and newest.get((v, s)) != day):
        if (v, s) in newest and day - 28 * DAY < newest[v, s] < day - 3 * DAY:
            continue  # the venue stopped giving it days ago. Older than 28 days: a coin that was no member in between, nobody asked
        if v == "binance" or trades_on_gate(s):
            late.append(f"{s} on {v}")
    if late:
        raise RuntimeError(f"no value for {day:%Y-%m-%d} yet: {', '.join(late[:5])}")
    return known


# ── today's target ──
@lru_cache(maxsize=1)
def target(day: pd.Timestamp) -> pd.Series:
    """Weights by Binance perp from the values at the end of UTC day `day`, to be traded the next day. An error is not remembered."""
    path = CACHE / "ratios.parquet"
    oldest = pd.read_parquet(path, columns=["day"])["day"].min() if path.exists() else day
    first = min(max(oldest, day - (KEEP - 1) * DAY), day - (WARM - 1) * DAY)
    days, trading = pd.date_range(first, day, freq="D"), set(fb.coins())
    of = {m: set(members(m)) for m in pd.date_range(first.replace(day=1), day, freq="MS")}
    until = {s: min(m + pd.offsets.MonthEnd(), day) for m in sorted(of) for s in of[m]}
    known = values(until, first, day, trading)
    coins = sorted(until)
    wide = {v: {k: known[known["venue"] == v].pivot(index="day", columns="sym", values=k).reindex(index=days, columns=coins) for k in KEYS}
            for v in ("binance", "gate")}
    member = np.array([[s in of[d.replace(day=1)] for s in coins] for d in days])
    can = np.ones(member.shape, bool)
    can[-1] = [s in trading for s in coins]
    whole = np.logical_and.reduce([member[-1], can[-1], *(x.iloc[-1].notna() for v in wide.values() for x in v.values())])
    if (share := whole.sum() / member[-1].sum()) < MIN_SHARE:  # a short list of coins would close the book
        raise RuntimeError(f"only {share:.0%} of the coins trade and have both venues' values for {day:%Y-%m-%d}")
    w = pd.Series(weights(wide, member, can, pick(day + DAY))[-1], coins)
    return w[w.abs() > 1e-9]


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: at most one rebalance a UTC day, from 04:02. flow_book.tick with one check more: it closes a coin that
    is missing from the price list, which is right for a dead coin and wrong for a list that came back short."""
    now = time.time() if now is None else now
    if not bot.settings()["running"] or now % 86_400 < OPEN:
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
            log.exception("big money lean paper job failed")
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + fb.RETRY
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    return fb.status(FILE, RULE, TESTED) | {"tier": "WIN", "venue": "crypto", "halt_pct": HALT}
