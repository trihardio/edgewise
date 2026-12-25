"""Coin Desk on paper: Flow Book v2 and Big Money Lean in one account, half of its money in Treasury bills (round 23, labs costs_crypto,
crash_guard and one_account).

The rule is the reviewers' rebuild, `scripts/research/round23/review_costs_crypto/lib23.py` and r4.py, and the ledger of `review_one_account/tested.py`
(tests/test_coin_desk.py gives his weights and his account again):
- Target of a coin = 0.56 x Flow Book v2 + 0.44 x the lean, added up coin by coin. Flow is flow_v2.py's grid and trend with its volatility scaling
  and without its 0.2% band. The lean is half Binance and Gate together, half Gate on OKX's coins, each with all 243 versions averaged: big_money_lean.py
  trades its 20 best instead, and lean_okx.py may change its exchanges each half year. This one stays as reviewed.
- Do-not-hold list on both parts before they are added: lean_all.py's limits (loan over 100% a year, or over 5% more supply within 30 days).
- Cost Gap: a coin trades only when it is further from its target than 0.05 x (cost a side x size^2 / swing^2)^(1/3), and then to the edge of that gap.
  size = its target, at least half the average target; swing = standard deviation of its last 30 daily returns. A coin without a target is closed.
- Once a day from 04:02 UTC at 1x, the size computed on the whole account. Flow's target is of 00:00 and waits.
- Half of the money stands in 3-month Treasury bills and earns their rate; the other half is on two exchanges, a quarter each, and takes all profit and
  loss. The two halves are evened out on the first trade of a month. When the exchange money is under 75% of what was last placed there, more is asked
  for, and it arrives with the next trade on a weekday. A transfer costs 0.1% of what moves.

It is the same bet as Flow Book v2 and the lean accounts: do not add them up. The test measured the swing on 04:00 prices; here it is on the daily
closes that flow_v2.py has read. The paper money on the two exchanges is not counted apart, and nothing here models an exchange closing positions.

Costs and funding are flow_book.py's (memecoins 0.15% a side), on its own 100,000 USDT account in `coin_desk.json`.
"""

from __future__ import annotations

import copy
import logging
import time
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import big_money_lean as bml
from lemma.forwardtest import bot
from lemma.forwardtest import coin_ban as cb
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import flow_v2 as f2
from lemma.forwardtest import lean_all as la
from lemma.forwardtest import lean_okx as lo
from lemma.forwardtest import small_coin_carry as scc

log = logging.getLogger(__name__)
RULE, FILE = "crypto-coin-desk", "coin_desk.json"
HALT = 15.0          # percent under the peak: 1.25 x the reviewer's worst fall of 5.5% is 6.9, and 15 is the least; frozen 2026-12-25
TESTED = {"sharpe": 3.69, "year_pct": 62.3, "max_drawdown_pct": 5.5, "window": "2024-07 to 2026-12-22, one fixed gap",
          "note": "Plan on 12 to 25% a year: what the reviewer had left without its best twenty and its best ten coins. Only 2.4 years, and the shares "
                  "and one half of the lean were chosen after seeing them. With memecoins at 1% a side 59.6%. The interest on the bills, about 2 "
                  "points a year, is not in these figures. 1 to 22 December 2026: 0.0%."}

FLOW, LEAN = 0.56, 0.44
GAP, DAYS, LOW, HIGH, UNKNOWN = 0.05, 30, 0.02, 0.30, 0.06
OUTSIDE, REFILL, WIRE = 0.5, 0.75, 0.001
DAY = pd.Timedelta(days=1)
VERSIONS = [[1, fact, n, cut, band, hold] for fact in ("lean", "size", "both") for n in (1, 3, 7) for cut in lo.CUTS for band in lo.BANDS for hold in lo.HOLDS]
# bills: money outside the exchanges; bill: its interest a day; placed: put on the exchanges at the last evening-out; asked: when more was asked for
BLANK: dict[str, Any] = fb.BLANK | {"bills": 0.0, "bill": 0.0, "placed": 0.0, "asked": None, "interest": 0.0, "emergencies": 0, "removed": None}


# ── the rule ──
def leans(binance: dict[str, pd.DataFrame], gate: dict[str, pd.DataFrame], member: np.ndarray, on_okx: np.ndarray, can: np.ndarray) -> np.ndarray:
    """Both leans, half each, by UTC day x coin, before the do-not-hold list."""
    both = bml.weights({"binance": binance, "gate": gate}, member & can, can, VERSIONS)
    return (both + lo.weights([gate], member & on_okx & can, can)) / 2


def add(flow: pd.Series, lean: pd.Series, bad: set[str]) -> pd.Series:
    return (FLOW * cb.ban(flow, bad)).add(LEAN * cb.ban(lean, bad), fill_value=0.0)


def swing(close: pd.DataFrame) -> pd.Series:
    r = close.pct_change(fill_method=None).tail(DAYS)
    return r.std().where(r.count() >= 10).clip(LOW, HIGH).fillna(UNKNOWN)


def orders(w: pd.Series, held: pd.Series, sd: pd.Series) -> pd.Series:
    """The weights to hold after today's trade. held: the weights now, at the price of the trade."""
    i = w.index.union(held.index)
    w, held = w.reindex(i, fill_value=0.0), held.reindex(i, fill_value=0.0)
    size = w.abs().clip(lower=w[w != 0].abs().mean() / 2 if (w != 0).any() else 0.0)
    cost = pd.Series([fb.side_cost(s) for s in i], i, dtype=float)
    gap = GAP * (cost * size**2 / sd.reindex(i).fillna(UNKNOWN) ** 2) ** (1 / 3)
    off = w - held
    return held.where(off.abs() <= gap, w - np.sign(off) * gap).where(w != 0, 0.0)


# ── the account ──
def place(L: dict[str, Any], now: float) -> None:
    """Move money between the bills and the exchanges when it is time. Runs after the day's trade."""
    if L["killed"]:  # stopped for good, nothing is held: no more money is needed there
        L["asked"] = None
        return
    if len(L["days"]) == 1:
        L["bills"] = OUTSIDE * L["equity"]
        L["placed"] = L["equity"] - L["bills"]
        return
    arrives = L["asked"] and pd.Timestamp(now, unit="s").weekday() < 5  # a bank sends nothing at the weekend
    if arrives or L["days"][-2]["day"][:7] != L["days"][-1]["day"][:7]:
        L["equity"] -= WIRE * abs(L["bills"] - OUTSIDE * L["equity"])
        L["bills"], L["asked"] = OUTSIDE * L["equity"], None
        L["placed"] = L["equity"] - L["bills"]
    elif not L["asked"] and L["equity"] - L["bills"] < REFILL * L["placed"]:
        L["asked"], L["emergencies"] = now, L["emergencies"] + 1


def rebalance(L: dict[str, Any], w: pd.Series, sd: pd.Series, px: dict[str, float], stamps: dict[str, list[dict[str, Any]]],
              rate: float, now: float) -> None:
    """flow_book.rebalance to the edge of the gap, with interest on the bills. rate: what the bills earn a day from now on."""
    before, paid = L["equity"], L["bills"] * L["bill"] * (now - (L["last"] or now)) / 86_400
    for k in ("equity", "bills", "interest"):
        L[k] += paid
    at = copy.deepcopy(L)  # the account at the price of the trade
    fb.settle(at, px, stamps, now)
    held = pd.Series({s: p["qty"] * p["price"] / at["equity"] for s, p in at["positions"].items()}, dtype=float)
    fb.rebalance(L, orders(w, held, sd), px, stamps, now, None, HALT)
    place(L, now)
    L["bill"] = rate
    L["days"][-1] |= {"equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / before - 1), 4), "interest": round(paid, 2),
                      "on_exchanges": round(L["equity"] - L["bills"], 2)}


def bill(L: dict[str, Any], now: float) -> float:
    """What the bills earn a day. A Treasury site that does not answer must not hold up the coin trade: the last rate stays."""
    try:
        return scc.bill(now)
    except Exception:
        if not L["bill"]:
            raise
        log.warning("coin desk: no new bill rate, the last one stays", exc_info=True)
        return L["bill"]


# ── today's target ──
@lru_cache(maxsize=1)
def lean(day: pd.Timestamp) -> pd.Series:
    """Both leans from the values at the end of UTC day `day`, before the do-not-hold list. An error is not remembered. The window and the values are
    big_money_lean.py's own, so a day it has read costs no request here."""
    path = bml.CACHE / "ratios.parquet"
    oldest = pd.read_parquet(path, columns=["day"])["day"].min() if path.exists() else day
    first = min(max(oldest, day - (bml.KEEP - 1) * DAY), day - (bml.WARM - 1) * DAY)
    days, trading = pd.date_range(first, day, freq="D"), set(fb.coins())
    of = {m: set(bml.members(m)) for m in pd.date_range(first.replace(day=1), day, freq="MS")}
    until = {s: min(m + pd.offsets.MonthEnd(), day) for m in sorted(of) for s in of[m]}
    coins = sorted(until)
    known = bml.values(until, first, day, trading)
    wide = {v: {k: known[known["venue"] == v].pivot(index="day", columns="sym", values=k).reindex(index=days, columns=coins) for k in bml.KEYS}
            for v in ("binance", "gate")}
    member = np.array([[s in of[d.replace(day=1)] for s in coins] for d in days])
    on_okx = lo.listed(days, coins)
    can = np.ones(member.shape, bool)
    can[-1] = [s in trading for s in coins]
    has = {v: np.logical_and.reduce([can[-1], *(x.iloc[-1].notna() for x in wide[v].values())]) for v in wide}
    for name, mask, got, least in (("both exchanges'", member[-1], has["binance"] & has["gate"], bml.MIN_SHARE),
                                   ("Gate's", member[-1] & on_okx[-1], has["gate"], lo.MIN_SHARE)):
        if (n := (mask & got).sum()) < max(bml.MIN_NAMES, least * mask.sum()):  # a short list of coins would close the book
            raise RuntimeError(f"only {n} of {mask.sum()} coins trade and have {name} values for {day:%Y-%m-%d}")
    return pd.Series(leans(wide["binance"], wide["gate"], member, on_okx, can)[-1], coins)


def flow(now: float) -> tuple[pd.Series, pd.DataFrame]:
    """Flow Book v2's scaled weights without its band, and the daily closes they come from."""
    D, trend = f2.panel(now)
    w = f2.grid(D).tail(f2.WARM + 1).add(trend, fill_value=0.0).reindex(columns=D["close"].columns)
    return f2.scaled(w, D["close"]).iloc[-1], D["close"]


def target(now: float) -> tuple[pd.Series, pd.Series, dict[str, str]]:
    """The day's target weights, the swing of every coin, and the longs the do-not-hold list took out with the reason."""
    (a, close), b = flow(now), lean(cb._today(now) - DAY)
    bad = la.flags(now, sorted({*a.index[a > 1e-9], *b.index[b > 1e-9]}))
    return add(a, b, set(bad)), swing(close), bad


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: at most one rebalance a UTC day, from 04:02."""
    now = time.time() if now is None else now
    if not bot.settings()["running"] or now % 86_400 < bml.OPEN:
        return
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        if not fb.due(L, now) or bot.lid_closed():
            return
        new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
        try:
            w, sd, new["removed"] = target(now)
            rate, stamps, px = bill(L, now), fb.paid(list(L["positions"]), L["last"] or now, now), fb.prices()
            fb.priced({*w.index, *L["positions"]}, px)
            rebalance(new, w, sd, px, stamps, rate, now)
            new["error"], new["next_try"], L = None, 0.0, new
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("coin desk paper job failed")
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + fb.RETRY
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """`on_exchanges` stands half on each of two exchanges. `top_up`: money asked for from the bills and not there yet; `emergencies`: how often that
    was needed. `removed`: the longs the do-not-hold list took out at the last trade."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    on = L["equity"] - L["bills"] if L["since"] else 0.0
    return fb.status(FILE, RULE, TESTED) | {
        "tier": "MOONSHOT", "venue": "crypto", "halt_pct": HALT, "removed": L["removed"] or {},
        "removed_today": None if L["removed"] is None else len(L["removed"]),
        "on_exchanges": round(on, 2), "in_bills": round(L["bills"], 2), "bill_rate_pct": round(36_500 * L["bill"], 2), "interest": round(L["interest"], 2),
        "top_up": round((1 - OUTSIDE) * L["equity"] - on, 2) if L["asked"] else 0.0, "emergencies": L["emergencies"]}
