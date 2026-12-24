"""Lean All Exchanges on paper: Big Money Lean read on Binance, Gate and OKX apart, a third of the account each (round 22, lab coin_books_2).

The rule is the reviewer's rebuild, `scripts/research/round22/review_coin_books_2/lib.py` and e1_lean.py, copied and not changed
(tests/test_lean_all.py gives his weights and his account again). The facts, the 243 versions and the loaders are big_money_lean.py's and
lean_okx.py's, which go on as they are:
- Members: the 100 perps that traded most dollars on Binance in the calendar month before. Each exchange ranks the members it has a value for.
- On each exchange alone all 243 versions are averaged (three facts over 1, 3 or 7 days; best 10, 20 or 30% long and worst short; bands of 0,
  10 or 20 points; held 1, 3 or 7 days). The book is the mean of the three exchanges.
- Do-not-hold list: no long in a coin whose OKX loan rate was over 100% a year on one of the last three closed days, or whose supply grows by
  over 5% within 30 days. Its money goes to the other longs, each at most doubled. The feeds are coin_ban.py's; the limits are this claim's own.
- A coin is traded only when it is further from its target than band x (its cost a side / 0.15%) of the account, or when it must be closed.
  The band is chosen every 1 January and 1 July from five, by the best Sharpe since April 2024: `config/round22/lean_all.json`, made by
  `scripts/research/round22/wire_lean_all.py`. A half year without a choice stops with an error.

It is the same bet as Big Money Lean (0.86 day by day in the review), traded better: do not add the two accounts up. The reviewer's test read OKX's
ratios of ON and QNT, which are OKX's stock contracts of the same name; lean_okx.py's list leaves them out here (at most 1% of the account).

THE CLOCK. See big_money_lean.py and lean_okx.py. Values are of 00:00 UTC, the trade is made from 04:00 UTC on Binance's prices.

Costs as reviewed: 0.05% a side plus 0.02% on majors, 0.10% on other coins and 1% on memecoins; real funding. One rebalance a day on its own
100,000 USDT account in `lean_all.json`. `run` and `rebalance` also serve gate_crowd.py.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import time
from collections.abc import Callable
from datetime import UTC, datetime
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import big_money_lean as bml
from lemma.forwardtest import bot
from lemma.forwardtest import coin_ban as cb
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import lean_okx as lo

log = logging.getLogger(__name__)
RULE, FILE = "crypto-lean-all-exchanges", "lean_all.json"
HALT = 15.0          # percent under the peak: 1.25 x the reviewer's worst fall of 11.4% is 14.3, and 15 is the least; frozen 2026-12-25
TESTED = {"sharpe": 2.27, "year_pct": 41.8, "max_drawdown_pct": 11.4, "window": "2024-07 to 2026-12-22, band chosen every half year",
          "note": "Plan on 10 to 25% a year. Without its ten best coins only 9.5% a year is left, without the best three 25.3%. Without 2026 it made "
                  "25.4%. 39.0% at double costs. The gain over Big Money Lean at equal risk is not proven (t 1.7); the smaller fall is the "
                  "clearer gain. The last quarter of 2026: +0.1%."}

CONFIG: dict[str, Any] = json.loads((bot.ROOT / "config/round22/lean_all.json").read_text(encoding="utf-8"))
CACHE = bot.ROOT / "data" / "cache" / "lean_all"
DAY = pd.Timedelta(days=1)
VENUES = ("binance", "gate", "okx")
MIN_SHARE = {"binance": bml.MIN_SHARE, "gate": bml.MIN_SHARE, "okx": lo.MIN_SHARE}  # of the members the exchange trades, with a value of the newest day


class Wait(Exception):
    """A planned pause, not a fault: `run` tries again after so many seconds and shows no error."""

    def __init__(self, seconds: float) -> None:
        super().__init__(f"{seconds:.0f} seconds")
        self.seconds = seconds


# ── the rule: arrays are UTC day x coin ──
def weights(venues: list[dict[str, pd.DataFrame]], member: np.ndarray, can: np.ndarray) -> np.ndarray:
    """The mean of the exchanges, each with all 243 versions. can: may the coin be traded at that day's fill?"""
    return sum(lo.weights([v], member & can, can) for v in venues) / len(venues)


def pick(fill: pd.Timestamp) -> float:
    """The band of the half year the trade is made in, as a share of the account."""
    half = f"{fill.year}-{'01' if fill.month < 7 else '07'}-01"
    if half not in CONFIG["bands"]:
        raise RuntimeError(f"no band was chosen for the half year from {half}: run scripts/research/round22/wire_lean_all.py")
    return CONFIG["bands"][half]


# ── the account ──
def side_cost(sym: str) -> float:
    return 5e-4 + (1e-2 if cn.meme(sym) else 2e-4 if sym in fb.MAJORS else 1e-3)


def rebalance(L: dict[str, Any], w: pd.Series, px: dict[str, float], stamps: dict[str, list[dict[str, Any]]],
              now: float, band: float, halt: float) -> None:
    """flow_book.rebalance with 1% on memecoins and a band: a coin nearer to its target than band x (its cost / 0.15%) stays as it is."""
    before = L["equity"]
    got = fb.settle(L, px, stamps, now) if L["positions"] else {"price": 0.0, "funding": 0.0}
    eq = L["equity"]
    L["peak"] = max(L["peak"], eq)
    if eq <= L["peak"] * (1 - halt / 100):
        L["killed"], w = now, w.iloc[:0]
    cost, pos = 0.0, {}
    for s in sorted(set(L["positions"]) | set(w.index)):
        old = L["positions"].get(s)
        price = px.get(s, old["price"] if old else None)
        if price is None:
            continue
        have, rate = old["qty"] if old else 0.0, side_cost(s)
        qty = float(w.get(s, 0.0)) * eq / price if s in px else 0.0
        if qty and abs(qty - have) * price <= band * rate / 0.0015 * eq:
            qty = have
        c = abs(qty - have) * price * rate
        cost += c
        L["coins"][s] = L["coins"].get(s, 0.0) - c
        if qty:
            pos[s] = {"qty": qty, "price": price, "weight": round(qty * price / eq, 5)}
    L["positions"], L["equity"], L["since"], L["last"] = pos, eq - cost, L["since"] or now, now
    held = [p["weight"] for p in pos.values()]
    L["days"].append({"day": datetime.fromtimestamp(now, UTC).date().isoformat(), "t": now, "equity": round(L["equity"], 2),
                      "ret_pct": round(100 * (L["equity"] / before - 1), 4), "price": round(got["price"], 2),
                      "funding": round(got["funding"], 2), "cost": round(cost, 2), "longs": sum(x > 0 for x in held),
                      "shorts": sum(x < 0 for x in held), "gross": round(sum(map(abs, held)), 4), "net": round(sum(held), 4)})


def run(now: float, file: str, opens: float, rule: Callable[[float], tuple[pd.Series, float]], halt: float) -> None:
    """At most one rebalance a UTC day, from `opens` seconds after 00:00. rule: the target weights and the band. big_money_lean.tick's order
    of checks: a coin that is missing from the price list is closed only when it is dead, not when the list came back short."""
    if not bot.settings()["running"] or now % 86_400 < opens:
        return
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(fb.BLANK) | bot._read(file, {})
        if not fb.due(L, now) or bot.lid_closed():
            return
        new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
        try:
            (w, band), stamps = rule(now), fb.paid(list(L["positions"]), L["last"] or now, now)
            px = fb.prices()
            fb.priced({*w.index, *L["positions"]}, px)
            rebalance(new, w, px, stamps, now, band, halt)
            new["error"], new["next_try"], L = None, 0.0, new
        except Wait as e:
            L["error"], L["next_try"] = None, now + e.seconds
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("%s paper job failed", file)
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + fb.RETRY
        bot._write(file, L)


# ── today's target ──
@lru_cache(maxsize=1)
def lean(day: pd.Timestamp) -> pd.Series:
    """Weights by Binance perp from the values at the end of UTC day `day`, before the do-not-hold list. An error is not remembered.
    Every value is read and kept by the two older books' own loaders, so a day they have read costs no request here."""
    path = bml.CACHE / "ratios.parquet"
    oldest = pd.read_parquet(path, columns=["day"])["day"].min() if path.exists() else day
    first = min(max(oldest, day - (bml.KEEP - 1) * DAY), day - (bml.WARM - 1) * DAY)   # the same window as big_money_lean.target
    days, trading = pd.date_range(first, day, freq="D"), set(fb.coins())
    of = {m: set(bml.members(m)) for m in pd.date_range(first.replace(day=1), day, freq="MS")}
    until = {s: min(m + pd.offsets.MonthEnd(), day) for m in sorted(of) for s in of[m]}
    coins = sorted(until)
    others = bml.values(until, first, day, trading)
    member = np.array([[s in of[d.replace(day=1)] for s in coins] for d in days])
    on = lo.listed(days, coins)[-1] & member[-1]
    today = [s for s, x in zip(coins, on, strict=True) if x]
    for _ in range(2):  # a dropped connection is common; what was read is kept
        known, dry = lo.store(others, today, day)
    for s in dry:
        if any(d >= day - 3 * DAY for d in lo.okx(s)):  # a coin OKX gives no ratios for is left out; a late or failed one stops the day
            raise RuntimeError(f"no OKX value of {s} for {day:%Y-%m-%d} yet")
    wide = [{k: known[known["venue"] == v].pivot(index="day", columns="sym", values=k).reindex(index=days, columns=coins) for k in bml.KEYS}
            for v in VENUES]
    can = np.ones(member.shape, bool)
    can[-1] = [s in trading for s in coins]
    for v, x in zip(VENUES, wide, strict=True):
        has = np.logical_and.reduce([member[-1], can[-1], *(k.iloc[-1].notna() for k in x.values())]).sum()
        of_all = (on if v == "okx" else member[-1]).sum()
        if has < max(bml.MIN_NAMES, MIN_SHARE[v] * of_all):  # a short list of coins would close the book
            raise RuntimeError(f"only {has} of {of_all} coins trade and have {v}'s values for {day:%Y-%m-%d}")
    return pd.Series(weights(wide, member, can)[-1], coins)


def _load(day: pd.Timestamp) -> dict[str, Any]:
    path = CACHE / f"{day:%Y-%m-%d}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _save(day: pd.Timestamp, got: dict[str, Any]) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{day:%Y-%m-%d}.{os.getpid()}.tmp"
    tmp.write_text(json.dumps(got, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, CACHE / f"{day:%Y-%m-%d}.json")


def flags(now: float, syms: list[str]) -> dict[str, str]:
    """{perp: why it may not be held long} among `syms`, by this book's limits. Loan rates the do-not-hold accounts read today are not asked again."""
    day, rule = cb._today(now), CONFIG["ban"]
    got, seen = _load(day) or {"day": f"{day:%Y-%m-%d}", "borrow": {}}, cb._load(day)
    if "unlock" not in got:
        got["unlock"] = cb.unlocks(now, int(rule["days"]))
    if "lent" not in got:
        got["lent"] = seen.get("lent") or cb.lent()
    try:
        for c in sorted({cb.bare(s) for s in syms} & set(got["lent"]) - set(got["borrow"])):
            got["borrow"][c] = seen.get("borrow", {}).get(c) or [round(x, 5) for x in cb.loan(c, day)]
    finally:
        _save(day, got)
    said = {s: cb.why(got["borrow"].get(cb.bare(s), []), got["unlock"].get(cb.bare(s)), rule) for s in syms}
    return {s: x for s, x in said.items() if x}


def target(now: float) -> tuple[pd.Series, float]:
    """The day's weights without the banned longs, and the band."""
    today = cb._today(now)
    band, w = pick(today), lean(today - DAY)
    bad = flags(now, list(w.index[w > 1e-9]))
    _save(today, _load(today) | {"removed": bad})
    return cb.ban(w, set(bad)), band


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: at most one rebalance a UTC day, from 04:02."""
    run(time.time() if now is None else now, FILE, bml.OPEN, target, HALT)


def status() -> dict[str, Any]:
    """`removed`: the longs the do-not-hold list took out today and why; `removed_today`: how many, None before today's trade."""
    got = _load(cb._today(time.time())).get("removed")
    return fb.status(FILE, RULE, TESTED) | {"tier": "WIN", "venue": "crypto", "halt_pct": HALT, "removed": got or {},
                                            "removed_today": None if got is None else len(got)}
