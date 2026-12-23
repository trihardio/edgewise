"""IDX Vote Book (round 20, lab idx_improve, as rebuilt by its reviewer): sixty small rule versions vote on each Jakarta stock.

A voter is a Rp 100m account on paper that never resets. Forty are versions of the 52-week Leaders rule (`L|top|gate|slots|calm|stop
|trail`), twenty hold the best names of the neural ranking (`N|score|names|keep|gate`). A stock's target is half the mean weight it
has with the Leaders voters plus half the mean weight with the neural ones; under 1.5% counts as nothing, and the rest is scaled up
by at most a quarter. The book trades a name at the next open when it is more than 1% of the account off target, 10% a name at most.

Who votes in a year is chosen each January on all earlier years. The choice, and what each voter held on the seed day, come from
`scripts/research/round20/wire_idx_vote.py` and sit in `config/round20/idx_vote.json`. From the seed the voters are played forward on
real bars, one session at a time. What they hold now is kept in `STATE`; without that file they are played again from the seed.

Not in the live account: interest on idle rupiah. No feed for that rate exists here, so idle cash earns nothing.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.data.snapshot import idx_limits, idx_tick
from lemma.forwardtest import idx_neural as nn
from lemma.forwardtest import idx_panel
from lemma.forwardtest import stock_book as sb

FIXED = json.loads((Path(__file__).resolve().parents[3] / "config/round20/idx_vote.json").read_text(encoding="utf-8"))
STATE = idx_panel.CACHE.parent / "idx_vote" / "state.json"
MIN_VALUE, MIN_PRICE = 1e9, 60
ADV = 0.05                    # a buy is at most this share of the stock's 20-session average value
FLOOR, STRETCH, MOST, BAND = 0.015, 1.25, 0.10, 0.01
VOTER_CASH = 1e8              # voters are sized, and rounded to lots, as if they always had Rp 100m
BUY, SELL = 1 + sb.VENUE["idx"]["buy"], 1 - sb.VENUE["idx"]["sell"]
EVERY = 5                     # the neural voters look every fifth session, on their own calendar: not the days of `idx_neural`
DEAD = 60                   # sessions without a trade before a voter writes half of a holding off and drops it
Books = dict[str, dict[str, Any]]


# ── the facts ──
def frames(p: dict[str, pd.DataFrame], w: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """The neural book's total-return frames for ordinary shares, plus the open and the exchange's reference price."""
    w = {k: f.loc[:, f.columns.str.fullmatch(r"[A-Z]{4}\.JK")] for k, f in w.items()}
    m = nn.total_return(p, w)
    same = lambda f: f.reindex(index=m["C"].index, columns=m["C"].columns)
    began = (same(p["open"]) / same(p["close"])).where(lambda x: x > 0) * m["R"]  # the exchange often leaves its open empty
    began = began.fillna(w["prev"].where(w["prev"] > 0)).fillna(m["R"])
    return m | {"O": began.clip(w["low"], w["high"]) * m["C"] / m["R"], "prev": w["prev"]}


def signals(m: dict[str, Any]) -> dict[str, Any]:
    """What the voters read, sessions x stocks. Row t is known at the close of t."""
    C, H, L, R = m["C"], m["H"], m["L"], m["R"]
    traded, Cf = C.notna(), C.ffill(limit=60)
    ma50, ma100, ma200 = (Cf.rolling(n, min_periods=n).mean() for n in (50, 100, 200))
    before = Cf.shift(1)
    tr = np.fmax(H - L, np.fmax((H - before).abs(), (L - before).abs()))
    atr14, atr22 = (tr.ewm(alpha=1 / n, min_periods=n, ignore_na=True).mean().ffill() for n in (14, 22))
    value = (R * m["V"]).fillna(0).rolling(20, min_periods=20).mean()
    pool = (traded & (traded.rolling(20, min_periods=20).mean() >= 0.9 - 1e-6) & (traded.cumsum() >= 60) & (R >= MIN_PRICE)
            & (value >= MIN_VALUE))
    strength = (Cf / Cf.shift(252) - 1) / (Cf / before - 1).rolling(250, min_periods=200).std()
    rank = strength.where(pool).rank(axis=1, pct=True)
    known = traded & ma50.notna()
    breadth = (((C > ma50) & known).sum(axis=1) / known.sum(axis=1).clip(lower=1)).to_numpy()
    lead = (ma50 > ma200) & (C > ma50) & (C >= 0.95 * Cf.rolling(250, min_periods=200).max()) & rank.notna()
    X = m["X"]
    x50, x200 = X.rolling(50).mean(), X.rolling(200).mean()
    out = {"O": m["O"], "L": L, "C": C, "F": C.ffill(), "adj": C / R, "value": value, "atr14": atr14, "atr22": atr22, "ma100": ma100,
           "top22": Cf.rolling(22, min_periods=20).max(), "rank": rank, "rise5": Cf / Cf.shift(5) - 1, "lead": lead}
    return {k: f.to_numpy() for k, f in out.items()} | {
        "names": list(C.columns), "days": C.index, "breadth": breadth,
        "gate": [np.ones(len(C), bool), breadth > 0.3, breadth > 0.4, breadth > 0.5, (X > x50).to_numpy(),
                 ((X > x200) & (x50 > x200)).to_numpy()]}


def ranked(m: dict[str, Any], session: pd.Timestamp) -> list[list[int]]:
    """Column numbers, best first, by the nets alone and by the nets with a quarter of one-year strength."""
    day = nn.facts({k: f.loc[:session] for k, f in m.items()}, nn.FIXED["sectors"])
    mixed = nn.score(day)
    nets = (mixed - 0.25 * day["smooth"].rank(pct=True)[mixed.index]) / 0.75
    at = m["C"].columns
    return [list(at.get_indexer(s.sort_index().sort_values(ascending=False, kind="stable").index[:60])) for s in (nets, mixed)]


def locks(m: dict[str, Any], t: int, cfg: dict[str, Any]) -> dict[str, np.ndarray]:
    """Session t: one tick in total-return money, who could not be bought at the open and who could not be sold."""
    R, prev, quoted, day = (m[k].iloc[t].to_numpy(float) for k in ("R", "prev", "O", "C"))
    one, n = m["H"].iloc[t].to_numpy() == m["L"].iloc[t].to_numpy(), len(R)
    tick, nobuy, nosell = np.zeros(n), np.ones(n, bool), np.ones(n, bool)
    for j in np.flatnonzero(np.isfinite(day)):
        tick[j] = idx_tick(R[j], cfg["tick_size_bands"]) * day[j] / R[j]
        if not prev[j] > 0:
            nobuy[j] = nosell[j] = False
            continue
        lim, move = idx_limits(prev[j], cfg, m["C"].index[t].date().isoformat()), R[j] / prev[j] - 1
        # a day of one price near 10% is a watch-board stock stuck at its own, tighter limit
        nobuy[j] = quoted[j] * R[j] / day[j] >= lim["ara"] - 1e-6 or (one[j] and move >= 0.09)
        nosell[j] = one[j] and (R[j] <= lim["arb"] + 1e-6 or move <= -0.065)
    return {"tick": tick, "nobuy": nobuy, "nosell": nosell}


# ── the voters ──
def step(key: str, b: dict[str, Any], D: dict[str, Any], t: int, today: dict[str, np.ndarray], best: list[list[int]] | None) -> None:
    """Play session t on one voter. It decided at the close of t - 1; `best` is that close's ranking if it was a fifth session.
    `held` is column number -> [shares, stop, leaving, idle sessions]; cash and shares are in units of the voter's equity."""
    kind, *spec = key.split("|")
    s, held, C = t - 1, b["held"], D["C"]
    if kind == "L":
        top, gate, slots, calm, stop, trail = (float(v) for v in spec)
        left = lambda i, j: C[i, j] < D["top22"][i, j] - trail * D["atr22"][i, j] or C[i, j] < D["ma100"][i, j]
        rank = D["rank"][s]
        names = np.flatnonzero(D["lead"][s] & (rank >= top) & ((D["rise5"][s] < 0.20) | (not calm)))
        want = [j for j in names[np.argsort(-rank[names], kind="stable")] if not left(s, j)]
    else:
        which, slots, keep, gate = (int(v) for v in spec)
        want = best[which][:slots] if best else []
        for j, h in held.items() if best else ():
            h[2] = j not in best[which][:keep * slots]
    old, room = set(held), slots - len(held) + sum(bool(h[2]) for h in held.values())
    O, F, tick = D["O"][t], D["F"][t], today["tick"]
    for j in [j for j, h in held.items() if h[2] and not today["nosell"][j]]:
        b["cash"] += held.pop(j)[0] * (O[j] - tick[j]) * SELL
    if want and D["gate"][int(gate)][s]:
        size = min(max(0.75 + 2 * (D["breadth"][s] - 0.40), 0.75), 1.25) / slots
        for j in want:
            if len(held) >= slots or room <= 0:
                break
            if j in old:
                continue
            room -= 1  # orders are fixed at the close: a name that cannot be bought is not replaced
            if today["nobuy"][j]:
                continue
            price = O[j] + tick[j]
            lot = sb.VENUE["idx"]["lot"] * price / D["adj"][t, j] / VOTER_CASH
            lots = np.floor(min(size, ADV * D["value"][s, j] / VOTER_CASH, b["cash"] / BUY) / lot + 1e-9)
            if lots >= 1:
                b["cash"] -= lots * lot * BUY
                held[j] = [lots * lot / price, O[j] - stop * D["atr14"][s, j] if kind == "L" else 0.0, False, 0]
    worth = 0.0
    for j, h in list(held.items()):
        trades = np.isfinite(C[t, j])
        if trades and D["L"][t, j] <= h[1] and not today["nosell"][j]:
            b["cash"] += held.pop(j)[0] * (min(O[j], h[1]) - tick[j]) * SELL
            continue
        h[3] = 0 if trades else h[3] + 1
        if h[3] >= DEAD:
            b["cash"] += 0.5 * held.pop(j)[0] * F[j]
            continue
        if kind == "L" and trades and left(t, j):
            h[2] = True
        worth += h[0] * F[j]
    b["ret"] = b["cash"] + worth - 1
    b["cash"] /= 1 + b["ret"]
    for h in held.values():
        h[0] /= 1 + b["ret"]


def pack(books: Books, D: dict[str, Any], t: int) -> Books:
    """For a file: holdings by name as shares of the voter's equity and stops as shares of the close, so no price scale is kept."""
    F = D["F"][t]
    return {k: {"cash": b["cash"], "held": {D["names"][j]: [h[0] * F[j], h[1] / F[j], bool(h[2]), h[3]] for j, h in b["held"].items()}}
            for k, b in books.items()}


def unpack(books: Books, D: dict[str, Any], t: int) -> Books:
    at, F = {n: j for j, n in enumerate(D["names"])}, D["F"][t]
    return {k: {"cash": b["cash"], "held": {at[n]: [h[0] / F[at[n]], h[1] * F[at[n]], h[2], h[3]] for n, h in b["held"].items()}}
            for k, b in books.items()}


def voters(year: int) -> list[str]:
    """This year's choice, else the latest one made before it."""
    made = FIXED["voters"]
    return made[max((y for y in made if int(y) <= year), default=min(made))]


def target(books: Books, year: int) -> dict[str, float]:
    """Share of the account by name, from packed voters."""
    total: dict[str, float] = {}
    keys = voters(year)
    for kind in "LN":
        mine = [k for k in keys if k[0] == kind]
        for k in mine:
            for name, h in books[k]["held"].items():
                total[name] = total.get(name, 0.0) + 0.5 * h[0] / len(mine)
    total = {n: x for n, x in total.items() if x >= FLOOR}
    grow = min(STRETCH, 1 / max(sum(total.values()), 0.01))
    return {n: x * grow for n, x in total.items()}


def play(saved: dict[str, Any], m: dict[str, Any], D: dict[str, Any]) -> dict[str, Any]:
    """The voters from the saved session to the panel's last one."""
    days, first = D["days"], pd.Timestamp(saved["day"])
    if first not in days:
        raise RuntimeError(f"the voters stand at {first.date()}, which is not in the panel")
    start, cfg, anchor = days.get_loc(first), sb._idx_cfg(), days.get_loc(pd.Timestamp(FIXED["anchor"]))
    books = unpack(saved["books"], D, start)
    for t in range(start + 1, len(days)):
        best = ranked(m, days[t - 1]) if (t - 1 - anchor) % EVERY == 0 else None
        today = locks(m, t, cfg)
        for k, b in books.items():
            step(k, b, D, t, today, best)
    return {"seed": FIXED["seed"]["day"], "day": days[-1].date().isoformat(), "books": pack(books, D, len(days) - 1)}


# ── the account ──
def orders(want: dict[str, float], value: dict[str, float], ledger: dict[str, Any]) -> list[dict[str, Any]]:
    """Sell what nobody holds any more, then move names more than 1% of the account off target, the widest gap first."""
    held, out = ledger["positions"], []
    stuck = {o["sym"] for o in ledger["orders"] if o.get("waits")}  # its order is from an older target: replace it
    for s in sorted(set(held) | set(want)):
        aim = min(want.get(s, 0.0), MOST)
        have = held[s]["qty"] * held[s]["price"] / ledger["equity"] if s in held else 0.0
        if aim == 0:
            out.append((-1.0, {"sym": s, "sell": 1.0, "at": "open", "why": "the voters have left it"}))
        elif abs(aim - have) > BAND or s in stuck:
            out.append((aim - have, {"sym": s, "to": round(aim, 5), "max_value": ADV * value[s], "at": "open",
                                     "why": f"the votes put {aim:.1%} here, the book holds {have:.1%}"}))
    return [o for _, o in sorted(out, key=lambda x: (x[0] > 0, -abs(x[0])))]


def decide(session: pd.Timestamp, ledger: dict[str, Any]) -> list[dict[str, Any]]:
    session = pd.Timestamp(session)
    p = idx_panel.load(session)
    if p["index"]["close"].isna().any():
        raise RuntimeError("the IHSG history has a gap")
    m = frames(p, nn.exchange(p))
    D, saved = signals(m), FIXED["seed"]
    if STATE.exists():
        kept = json.loads(STATE.read_text(encoding="utf-8"))
        if kept["seed"] == saved["day"] and pd.Timestamp(kept["day"]) <= session:
            saved = kept
    now = play(saved, m, D)
    if now["day"] != saved["day"]:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATE.with_suffix(".tmp")
        tmp.write_text(json.dumps(now), encoding="utf-8")
        tmp.replace(STATE)
    quoted = p["close"].iloc[-1]  # the account fills at Yahoo's bars, so a name Yahoo lacks cannot be traded
    want = {s: x for s, x in target(now["books"], session.year).items() if quoted.get(s, 0) > 0 or s in ledger["positions"]}
    return orders(want, dict(zip(D["names"], D["value"][-1], strict=True)), ledger)


# Stop rule: 1.25 x the reviewer's worst fall of 22.2%. Set on 2026-12-23, before the first trade.
BOOK = sb.Book(rule="idx-vote-book", file="idx_vote.json", venue="idx", decide=decide, halt_pct=28, tier="WIN", equity0=1e8,
               tested={"year_pct": 38.7, "sharpe": 2.26, "max_drawdown_pct": 22.2, "window": "2011-01 to 2026-12-22, reviewer's rebuild"})


def tick(now: float | None = None) -> None:
    sb.tick(BOOK, now)


def status() -> dict[str, Any]:
    return sb.status(BOOK)
