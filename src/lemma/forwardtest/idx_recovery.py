"""Recovery Leaders, average of 128 (round 23, lab idx_weak, as rebuilt by its reviewer): buys leaders when a weak market turns.

Each of 128 rule versions keeps a wish list. After a weak spell that is over, it wishes for liquid stocks that close above their earlier
closing high, strongest first, until its slots are full; it drops one on a close under its average or its stop. The versions are every mix of
- how long ago the weak spell may be: 20, 40, 60 or 90 sessions;
- the high to beat: 120 or 250 sessions;
- what weak means: the app's IHSG label is bear, or under 30% of stocks stand above their 50-day average (over, once 50% do);
- 5 or 10 slots;
- the way out: A, the 50-day average, 3 ATR14 under the entry or 60 sessions; B, the 100-day average or 3 ATR22 under the 22-day high;
- the least strength rank: none, or 0.7.
The account holds the mean of the 128 lists, 10% a name at most, and trades at the next open what is over 0.5% of the account off target.

Breadth counts every stock that traded, not only the liquid ones: the reviewer found that worth 1.4 points a year. No yearly choice and
no saved state: the lists are played again each evening from the start of the panel. Not in the live account: interest on idle rupiah.
"""

from __future__ import annotations

from itertools import product
from typing import Any

import numpy as np
import pandas as pd

from lemma.data import regime
from lemma.forwardtest import idx_neural as nn
from lemma.forwardtest import idx_panel
from lemma.forwardtest import idx_vote as iv
from lemma.forwardtest import stock_book as sb

VERSIONS = tuple(product((20, 40, 60, 90), (120, 250), ("ihsg", "breadth"), (5, 10), "AB", (0.0, 0.7)))
MIN_VALUE, MIN_PRICE = 1e9, 60
MOST, BAND = 0.10, 0.005
WARM = 260                    # sessions before the first wish: one-year strength needs 252


def signals(m: dict[str, Any]) -> dict[str, Any]:
    """What the versions read, sessions x stocks, from `idx_vote.frames`. Row t is known at the close of t."""
    C, H, L = m["C"], m["H"], m["L"]
    traded, F = C.notna(), C.ffill(limit=60)
    before = F.shift(1)
    ma50, ma100 = (F.rolling(n, min_periods=n).mean() for n in (50, 100))
    tr = np.fmax(H - L, np.fmax((H - before).abs(), (L - before).abs()))
    atr14, atr22 = (tr.rolling(n, min_periods=n // 2).mean() for n in (14, 22))
    value = (m["R"] * m["V"]).fillna(0).rolling(20, min_periods=20).mean()
    pool = (traded & (traded.rolling(20, min_periods=20).mean() >= 0.9 - 1e-9) & (m["R"] >= MIN_PRICE) & (value >= MIN_VALUE))
    strength = (F / F.shift(252) - 1) / (F / before - 1).rolling(250, min_periods=200).std()
    known = traded & ma50.notna()
    breadth = ((F > ma50) & known).sum(axis=1) / known.sum(axis=1).clip(lower=1)
    label = regime.label(m["X"])
    buy = pool & (F > ma50)
    return {"C": F.to_numpy(), "rank": strength.where(pool).rank(axis=1, pct=True).fillna(0).to_numpy(),
            "new_high": {h: (buy & (F > F.rolling(h, min_periods=int(0.8 * h)).max().shift(1))).to_numpy() for h in (120, 250)},
            "average": {"A": ma50.to_numpy(), "B": ma100.to_numpy()}, "stop": (F - 3 * atr14).to_numpy(),
            "trail": (H.rolling(22, min_periods=11).max() - 3 * atr22).to_numpy(),
            "weak": {"ihsg": label < 0, "breadth": breadth < 0.3}, "fine": {"ihsg": label >= 0, "breadth": breadth > 0.5},
            "breadth": breadth, "label": label, "names": list(C.columns), "value": value.iloc[-1]}


def wishes(D: dict[str, Any], version: tuple[Any, ...]) -> np.ndarray:
    """One version's wish list at every close, sessions x stocks: 1 / slots for each name on it."""
    window, high, kind, slots, way_out, least = version
    C, stop, trail, average, rank = D["C"], D["stop"], D["trail"], D["average"][way_out], D["rank"]
    turned = ((D["weak"][kind].rolling(window, min_periods=1).max() > 0) & D["fine"][kind]).to_numpy()
    out, held = np.zeros(C.shape, "float32"), {}  # held: column -> (stop, session it was wished)
    for t in range(WARM, len(C)):
        for j, (line, since) in list(held.items()):
            if way_out == "B":
                line = np.fmax(line, trail[t, j])
            # a name without a price for 60 sessions is dropped too
            if not C[t, j] > line or C[t, j] < average[t, j] or (way_out == "A" and t - since >= 60):
                del held[j]
            else:
                held[j] = (line, since)
        if turned[t] and len(held) < slots:
            names = np.flatnonzero(D["new_high"][high][t] & (rank[t] >= least))
            for j in names[np.argsort(-rank[t, names], kind="stable")]:
                if len(held) < slots and j not in held:
                    held[j] = (stop[t, j], t)
        out[t, list(held)] = 1 / slots
    return out


def target(D: dict[str, Any]) -> np.ndarray:
    """The mean of all wish lists, sessions x stocks, before the 10% limit."""
    total = np.zeros(D["C"].shape)
    for v in VERSIONS:
        total += wishes(D, v)
    return total / len(VERSIONS)


def orders(want: dict[str, float], ledger: dict[str, Any]) -> list[dict[str, Any]]:
    """Sell what no version wishes any more, then close the gaps over 0.5% of the account, sized at the close as in the test."""
    held, out = ledger["positions"], []
    stuck = {o["sym"] for o in ledger["orders"] if o.get("waits")}  # its order is from an older target: replace it
    for s in sorted(set(held) | set(want)):
        aim = min(want.get(s, 0.0), MOST)
        have = held[s]["qty"] * held[s]["price"] / ledger["equity"] if s in held else 0.0
        gap = aim - have
        if aim == 0:
            out.append((-1.0, {"sym": s, "sell": 1.0, "at": "open", "why": "no version wishes for it any more"}))
        elif abs(gap) > BAND or s in stuck:
            size = {"buy": round(gap, 6)} if gap > 0 else {"sell": round(-gap / have, 6)}
            out.append((gap, {"sym": s, **size, "at": "open", "why": f"the 128 versions put {aim:.1%} here, the book holds {have:.1%}"}))
    return [o for _, o in sorted(out, key=lambda x: (x[0] > 0, -abs(x[0])))]


def guard(f: Any) -> dict[str, Any]:
    """The `prev` and `volume` of bars, changed so that the shared account, which knows the wide limits only, treats watch-board stocks
    (they stop at 10% either way) as the test did. A day of one price up over 5% fills no buy: its `prev` is halved, so it opened at the
    limit. A day of one price down over 6.5% fills nothing, as if without volume (the test did let buys fill)."""
    move, one = f["close"] / f["prev"] - 1, f["high"] == f["low"]
    prev = f["prev"].mask(one & (move > 0.05), f["close"] / 2)
    return {"prev": prev, "volume": f["volume"].mask(one & (move < -0.065), 0)}


def bars(syms: list[str], since: pd.Timestamp) -> sb.Bars:
    """Yahoo's bars, guarded."""
    return {s: f if s == idx_panel.INDEX else f.assign(**guard(f)) for s, f in sb.yahoo(syms, since).items()}


def decide(session: pd.Timestamp, ledger: dict[str, Any]) -> list[dict[str, Any]]:
    p = idx_panel.load(pd.Timestamp(session))
    if p["index"]["close"].isna().any():
        raise RuntimeError("the IHSG history has a gap")
    D = signals(iv.frames(p, nn.exchange(p)))
    quoted = p["close"].iloc[-1]  # the account fills at Yahoo's bars, so a name Yahoo lacks cannot be traded
    want = {s: float(x) for s, x in zip(D["names"], target(D)[-1], strict=True)
            if x > 0 and (quoted.get(s, 0) > 0 or s in ledger["positions"])}
    return orders(want, ledger)


# Tested without interest on idle money, as this account runs (with it 15.7, 1.88 and 10.6). 1.25 x the worst fall is 14.1: the least stop is 15.
BOOK = sb.Book(rule="idx-recovery-all", file="idx_recovery.json", venue="idx", decide=decide, bars=bars, halt_pct=15, tier="WIN", equity0=1e8,
               tested={"year_pct": 11.8, "sharpe": 1.45, "max_drawdown_pct": 11.3,
                       "window": "2013-01 to 2026-12-21, reviewer's rebuild, idle money without interest"})


def tick(now: float | None = None) -> None:
    sb.tick(BOOK, now)


def status() -> dict[str, Any]:
    return sb.status(BOOK)
