"""IDX Vote Book, one session sooner (round 22, lab idx_books_2, as rebuilt by its reviewer): the voters of `idx_vote`, asked what they
WILL hold instead of what they hold.

What differs from the old book, which runs on beside this one:
- At each close every voter's plan counts: what it holds and is not about to sell, plus what it is about to buy at the planned size.
  The old book copies a voter's trade a session after the voter made it.
- The neural voters run on all five start days, each a fifth of the voter's weight. The old book runs them on one.
- The voters were chosen again, by the same procedure, on the price table that also holds the dead companies.
The band is fixed at 1% of the account, as in the old book, and is not chosen each year. The claim did choose it each January; the
reviewer found that this cost return (35.0% a year against 37.2%, the same worst fall) and advised 1%.

A voter's day, the locks, the ranking and the shape of the orders are `idx_vote`'s own code. Who votes, the band and what each voter
held on the seed day come from `scripts/research/round22/wire_idx_vote_early.py` and sit in `config/round22/idx_vote_early.json`. A key is
a voter of `idx_vote` with its start day behind an @, as in `N|0|3|2|0@4`; the Leaders voters look every day and have none.

Not in the live account: interest on idle rupiah, about 2 points a year in the test.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import idx_neural as nn
from lemma.forwardtest import idx_panel
from lemma.forwardtest import idx_vote as iv
from lemma.forwardtest import stock_book as sb

FIXED = json.loads((Path(__file__).resolve().parents[3] / "config/round22/idx_vote_early.json").read_text(encoding="utf-8"))
STATE = idx_panel.CACHE.parent / "idx_vote_early" / "state.json"
Plans = dict[str, dict[str, float]]


def rule(key: str) -> str:
    return key.split("@")[0]


def looks(key: str, since_anchor: int) -> bool:
    """Does this voter look at the ranking at the close of the session that many sessions after the anchor?"""
    return "@" in key and since_anchor % iv.EVERY == int(key.split("@")[1])


def planned(key: str, b: dict[str, Any], D: dict[str, Any], s: int, best: list[list[int]] | None) -> dict[int, float]:
    """Share of the voter's equity by column that it will hold after the next open, known at the close of `s`. The choice of names is
    the one `iv.step` makes at that open; `best` is the ranking of `s` when the voter looks at it."""
    kind, *spec = rule(key).split("|")
    held, F = b["held"], D["F"][s]
    if kind == "L":
        top, gate, slots, calm, _, trail = (float(v) for v in spec)
        rank, C = D["rank"][s], D["C"][s]
        names = np.flatnonzero(D["lead"][s] & (rank >= top) & ((D["rise5"][s] < 0.20) | (not calm)))
        want = [j for j in names[np.argsort(-rank[names], kind="stable")]
                if not (C[j] < D["top22"][s, j] - trail * D["atr22"][s, j] or C[j] < D["ma100"][s, j])]
        leaving = {j for j, h in held.items() if h[2]}
    else:
        which, slots, keep, gate = (int(v) for v in spec)
        want = best[which][:slots] if best else []
        leaving = {j for j, h in held.items() if (j not in best[which][:keep * slots] if best else h[2])}
    plan = {j: h[0] * F[j] for j, h in held.items() if j not in leaving}
    room, cash = slots - len(plan), b["cash"] + sum(held[j][0] * F[j] for j in leaving) * iv.SELL
    if D["gate"][int(gate)][s]:
        size = min(max(0.75 + 2 * (D["breadth"][s] - 0.40), 0.75), 1.25) / slots
        for j in want:
            if room <= 0:
                break
            if j in held:
                continue
            room -= 1
            plan[j] = max(0.0, min(size, iv.ADV * D["value"][s, j] / iv.VOTER_CASH, cash))
            cash -= plan[j]
    return plan


def of_year(table: dict[str, Any], year: int) -> Any:
    """This year's January choice, else the latest one made before it."""
    return table[max((y for y in table if int(y) <= year), default=min(table))]


def next_year(session: pd.Timestamp) -> int:
    """The year of the next session: January's choice takes over at the last close of December. The exchange never trades on the 31st."""
    day = session + pd.offsets.BDay(1)
    return (day + pd.offsets.BDay(1) if (day.month, day.day) == (12, 31) else day).year


def target(plans: Plans, year: int) -> dict[str, float]:
    """Share of the account by name: half the mean plan of the Leaders voters plus half that of the neural ones."""
    total: dict[str, float] = {}
    keys = of_year(FIXED["voters"], year)
    for kind in "LN":
        mine = [k for k in keys if k[0] == kind]
        for k in mine:
            for name, x in plans[k].items():
                total[name] = total.get(name, 0.0) + 0.5 * x / len(mine)
    total = {n: x for n, x in total.items() if x >= iv.FLOOR}
    grow = min(iv.STRETCH, 1 / max(sum(total.values()), 0.01))
    return {n: x * grow for n, x in total.items()}


def play(saved: dict[str, Any], m: dict[str, Any], D: dict[str, Any]) -> tuple[dict[str, Any], Plans]:
    """The voters from the saved session to the panel's last one, and what each plans for the open after it."""
    days, first, anchor = D["days"], pd.Timestamp(saved["day"]), pd.Timestamp(FIXED["anchor"])
    if first not in days or anchor not in days:
        raise RuntimeError(f"the voters stand at {first.date()} on a calendar from {anchor.date()}, and the panel lacks one of the two")
    start, zero, end, cfg = days.get_loc(first), days.get_loc(anchor), len(days) - 1, sb._idx_cfg()
    books = iv.unpack(saved["books"], D, start)
    best = iv.ranked(m, days[start])
    for t in range(start + 1, end + 1):
        today = iv.locks(m, t, cfg)
        for k, b in books.items():
            iv.step(rule(k), b, D, t, today, best if looks(k, t - 1 - zero) else None)
        best = iv.ranked(m, days[t])
    plans = {k: {D["names"][j]: float(x) for j, x in planned(k, b, D, end, best if looks(k, end - zero) else None).items()}
             for k, b in books.items()}
    return {"seed": FIXED["seed"]["day"], "day": days[end].date().isoformat(), "books": iv.pack(books, D, end)}, plans


def orders(want: dict[str, float], value: dict[str, float], ledger: dict[str, Any], band: float) -> list[dict[str, Any]]:
    """`idx_vote.orders`, for a band of 1% or wider."""
    stuck = {o["sym"] for o in ledger["orders"] if o.get("waits")}

    def gap(o: dict[str, Any]) -> float:
        p = ledger["positions"].get(o["sym"])
        return abs(o["to"] - (p["qty"] * p["price"] / ledger["equity"] if p else 0.0))

    return [o for o in iv.orders(want, value, ledger) if "sell" in o or o["sym"] in stuck or gap(o) > band]


def decide(session: pd.Timestamp, ledger: dict[str, Any]) -> list[dict[str, Any]]:
    session = pd.Timestamp(session)
    p = idx_panel.load(session)
    if p["index"]["close"].isna().any():
        raise RuntimeError("the IHSG history has a gap")
    m = iv.frames(p, nn.exchange(p))
    D, saved = iv.signals(m), FIXED["seed"]
    if STATE.exists():
        kept = json.loads(STATE.read_text(encoding="utf-8"))
        if kept["seed"] == saved["day"] and pd.Timestamp(kept["day"]) <= session:
            saved = kept
    now, plans = play(saved, m, D)
    if now["day"] != saved["day"]:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATE.with_suffix(".tmp")
        tmp.write_text(json.dumps(now), encoding="utf-8")
        tmp.replace(STATE)
    quoted, year = p["close"].iloc[-1], next_year(session)  # the account fills at Yahoo's bars, so a name Yahoo lacks cannot be traded
    want = {s: x for s, x in target(plans, year).items() if quoted.get(s, 0) > 0 or s in ledger["positions"]}
    return orders(want, dict(zip(D["names"], D["value"][-1], strict=True)), ledger, of_year(FIXED["band"], year))


# Stop rule: 1.25 x the reviewer's worst fall of 16.9%. Set on 2026-12-25, before the first trade.
BOOK = sb.Book(rule="idx-vote-early", file="idx_vote_early.json", venue="idx", decide=decide, halt_pct=21, tier="WIN", equity0=1e8,
               tested={"year_pct": 37.2, "sharpe": 2.44, "max_drawdown_pct": 16.9, "window": "2011-01 to 2026-12-21, reviewer's rebuild"})


def tick(now: float | None = None) -> None:
    sb.tick(BOOK, now)


def status() -> dict[str, Any]:
    return sb.status(BOOK)
