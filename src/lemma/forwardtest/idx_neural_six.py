"""IDX Neural Three, average of six versions (round 23, lab costs_stocks, as rebuilt by its reviewer): the ranking of `idx_neural`, held
the way six slot books on all their start days would hold it, in one account. `idx_neural_three` runs on beside it.

The slot books hold 3, 4 or 5 names and look at the ranking every 5 or every 10 sessions: sell what left the best 4 x that number,
refill from the best. Each runs on every start day, so 45 books, and each version counts a sixth. The target is the mean of what they
will hold after the next open. The account sells a name nobody holds, buys a new one in full once its target passes 4% of the account,
and trades a held name back to the edge of a 4% band around its target. No name has a target above a third. No stop, no gate.

The slot books are virtual. A book's day, the locks and the plan for the next open are `idx_vote`'s and `idx_vote_early`'s own code. What
each held on the seed day, after 60 sessions on the live ranking, comes from `scripts/research/round23/wire_idx_neural_six.py` and sits in
`config/round23/idx_neural_six.json`, so the account starts with full targets. From there they are played forward on real bars; `STATE` keeps where they stand, and without
that file they are played again from the seed. Idle rupiah earn nothing, here and in the tested numbers.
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
from lemma.forwardtest import idx_vote_early as ie
from lemma.forwardtest import stock_book as sb

# shortcut: the seed day must stay inside the panel's 800 sessions (to early 2030); the January run of the script moves it
FIXED = json.loads((Path(__file__).resolve().parents[3] / "config/round23/idx_neural_six.json").read_text(encoding="utf-8"))
STATE = idx_panel.CACHE.parent / "idx_neural_six" / "state.json"
SLOTS, EVERY, BAND, MOST = (3, 4, 5), (5, 10), 0.04, 1 / 3
# names|sessions between looks@start day -> the share of the target it decides
WEIGHT = {f"{k}|{e}@{o}": 1 / len(SLOTS) / len(EVERY) / e for k in SLOTS for e in EVERY for o in range(e)}


def rule(key: str) -> str:
    """The same book as a voter of `idx_vote`: the mixed ranking, its slots, how far down it keeps a name, no gate."""
    return f"N|1|{key.split('|')[0]}|{nn.KEEP}|0"


def looks(key: str, since_seed: int) -> bool:
    every, start = (int(x) for x in key.split("|")[1].split("@"))
    return since_seed % every == start


def flat(D: dict[str, Any]) -> dict[str, Any]:
    """`idx_vote` sizes a purchase by breadth; at 52.5% that is exactly one slot, which is what these books buy."""
    return D | {"breadth": np.full(len(D["C"]), 0.525)}


def advance(books: iv.Books, D: dict[str, Any], t: int, since_seed: int, today: dict[str, np.ndarray], best: list[list[int]]) -> None:
    """Play session t on every book; `best` is the ranking at the close before it."""
    for k, b in books.items():
        iv.step(rule(k), b, D, t, today, best if looks(k, since_seed - 1) else None)


def target(books: iv.Books, D: dict[str, Any], s: int, since_seed: int, best: list[list[int]]) -> dict[str, float]:
    """Share of the account by name after the next open, known at the close of s."""
    total: dict[str, float] = {}
    for k, b in books.items():
        for j, x in ie.planned(rule(k), b, D, s, best if looks(k, since_seed) else None).items():
            total[D["names"][j]] = total.get(D["names"][j], 0.0) + WEIGHT[k] * float(x)
    return {n: min(x, MOST) for n, x in total.items() if x > 0}


def play(saved: dict[str, Any], m: dict[str, Any], D: dict[str, Any]) -> tuple[dict[str, Any], dict[str, float]]:
    """The books from the saved session to the panel's last one, and the target for the open after it."""
    days, first, seed = D["days"], pd.Timestamp(saved["day"]), pd.Timestamp(FIXED["day"])
    if first not in days or seed not in days:
        raise RuntimeError(f"the slot books stand at {first.date()}, counted from {seed.date()}, and the panel lacks one of the two")
    start, zero, end, cfg = days.get_loc(first), days.get_loc(seed), len(days) - 1, sb._idx_cfg()
    books, best = iv.unpack(saved["books"], D, start), iv.ranked(m, days[start])
    for t in range(start + 1, end + 1):
        advance(books, D, t, t - zero, iv.locks(m, t, cfg), best)
        best = iv.ranked(m, days[t])
    now = {"seed": FIXED["day"], "day": days[end].date().isoformat(), "books": iv.pack(books, D, end)}
    return now, target(books, D, end, end - zero, best)


def orders(want: dict[str, float], value: dict[str, float], ledger: dict[str, Any]) -> list[dict[str, Any]]:
    """Sales first, then the widest gap. The size is set at this close; an open that jumps past the edge never trades the other way:
    a reduction may not spend money, and an addition is a plain purchase."""
    held, out = ledger["positions"], []
    stuck = {o["sym"] for o in ledger["orders"] if o.get("waits")}
    for s in sorted(set(held) | set(want)):
        aim = want.get(s, 0.0)
        have = held[s]["qty"] * held[s]["price"] / ledger["equity"] if s in held else 0.0
        gap, why = aim - have, f"the six versions put {aim:.1%} here, the account holds {have:.1%}"
        if aim == 0:
            out.append((-1.0, {"sym": s, "sell": 1.0, "at": "open", "why": "none of the six versions holds it any more"}))
        elif gap < -BAND:
            out.append((gap, {"sym": s, "to": round(aim + BAND, 5), "max_value": 0.0, "at": "open", "why": why}))
        elif gap > BAND:
            size = gap - BAND if s in held else gap
            out.append((size, {"sym": s, "buy": round(size, 5), "max_value": iv.ADV * value[s], "at": "open", "why": why}))
        elif s in stuck:  # a sale that could not fill is no longer wanted: an order for nothing takes its place
            out.append((0.0, {"sym": s, "buy": 0.0, "at": "open", "why": "back in the ranking, the waiting sale is off"}))
    return [o for _, o in sorted(out, key=lambda x: (x[0] >= 0, -abs(x[0])))]


def decide(session: pd.Timestamp, ledger: dict[str, Any]) -> list[dict[str, Any]]:
    session = pd.Timestamp(session)
    p = idx_panel.load(session)
    if p["index"]["close"].isna().any():
        raise RuntimeError("the IHSG history has a gap")
    m = iv.frames(p, nn.exchange(p))
    D, saved = flat(iv.signals(m)), FIXED
    if STATE.exists():
        kept = json.loads(STATE.read_text(encoding="utf-8"))
        if kept["seed"] == FIXED["day"] and pd.Timestamp(kept["day"]) <= session:
            saved = kept
    now, want = play(saved, m, D)
    if now["day"] != saved["day"]:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATE.with_suffix(".tmp")
        tmp.write_text(json.dumps(now), encoding="utf-8")
        tmp.replace(STATE)
    quoted = p["close"].iloc[-1]  # the account fills at Yahoo's bars, so a name Yahoo lacks cannot be bought
    want = {s: x for s, x in want.items() if quoted.get(s, 0) > 0 or s in ledger["positions"]}
    return orders(want, dict(zip(D["names"], D["value"][-1], strict=True)), ledger)


# Stop rule: 1.25 x 31.5%, the worst fall of the six versions on one set of nets, as they trade here (25.2% is the mean of five sets). Set on 2026-12-25, before the first trade.
BOOK = sb.Book(rule="idx-neural-six", file="idx_neural_six.json", venue="idx", decide=decide, halt_pct=40, tier="MOONSHOT", equity0=1e8,
               tested={"year_pct": 42.8, "sharpe": 1.85, "max_drawdown_pct": 25.2, "window": "2011-01 to 2026-12-21, reviewer's rebuild"})


def tick(now: float | None = None) -> None:
    sb.tick(BOOK, now)


def status() -> dict[str, Any]:
    return sb.status(BOOK)
