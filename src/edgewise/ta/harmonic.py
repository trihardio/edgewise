"""Harmonic patterns: five swings whose leg ratios fit Fibonacci numbers.

Ratios: CreepyStocks "Harmonic Pattern" (Modul Lanjutan Expert, read 2026-11-25) for the completion point of each
pattern, with the remaining legs from Scott Carney's published definitions. Where the two differ the note says so:
vault/10-Strategies/Concepts/Harmonic Patterns.md

classify(): names a finished five-swing sequence (what the brief's charts draw).
project(): from the first four swings, the price where the fifth would complete each pattern that still fits. This is
the only form usable in a test without lookahead: the pattern's last point is not a confirmed swing until bars later.

The ratios, for points X A B C D (all are positive in an alternating zigzag):
  XB = AB / XA   AC = BC / AB   BD = CD / BC   XD = AD / XA   XC = XC / XA   CD_XC = CD / XC
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np
import pandas as pd

from edgewise.ta.structure import _pivots

TOL = 0.08  # each ratio may miss its range by 8%
AC = (0.382, 0.886)
SPECS: dict[str, dict[str, tuple[float, float]]] = {
    "Gartley": {"XB": (0.618, 0.618), "AC": AC, "BD": (1.13, 1.618), "XD": (0.786, 0.786)},
    "Bat": {"XB": (0.382, 0.5), "AC": AC, "BD": (1.618, 2.618), "XD": (0.886, 0.886)},
    "Alternate Bat": {"XB": (0.0, 0.382), "AC": AC, "BD": (2.0, 3.618), "XD": (1.13, 1.13)},
    "Butterfly": {"XB": (0.786, 0.786), "AC": AC, "BD": (1.618, 2.24), "XD": (1.27, 1.618)},
    "Crab": {"XB": (0.382, 0.618), "AC": AC, "BD": (2.618, 3.618), "XD": (1.618, 1.618)},
    "Deep Crab": {"XB": (0.886, 0.886), "AC": AC, "BD": (2.24, 3.618), "XD": (1.618, 1.618)},
    # C goes beyond A; D is measured on the whole X-to-C move
    "Cypher": {"XB": (0.382, 0.618), "XC": (1.272, 1.414), "CD_XC": (0.786, 0.786)},
    # extension structures: the second and third legs are each longer than the one before
    "5-0": {"XB": (1.13, 1.618), "AC": (1.618, 2.24), "BD": (0.5, 0.5)},
    # Shark's five points are named O X A B C; in the X A B C D slots used here its rules read as below
    "Shark": {"AC": (1.13, 1.618), "BD": (1.618, 2.24), "XD": (0.886, 1.13)},
}
KNOWN = ("XB", "AC", "XC")  # ratios fixed once the fourth swing is confirmed


def _fits(v: float, rng: tuple[float, float], tol: float) -> bool:
    return rng[0] * (1 - tol) <= v <= rng[1] * (1 + tol)


def ratios(x: float, a: float, b: float, c: float, d: float | None = None) -> dict[str, float]:
    """Signed leg ratios; a negative value means the points do not zigzag the way the pattern needs."""
    xa, ab, bc = a - x, a - b, c - b
    if xa == 0 or ab == 0 or bc == 0 or c == x:
        return {}
    r = {"XB": ab / xa, "AC": bc / ab, "XC": (c - x) / xa}
    if d is not None:
        r |= {"BD": (c - d) / bc, "XD": (a - d) / xa, "CD_XC": (c - d) / (c - x)}
    return r


def classify(prices: list[float], tol: float = TOL) -> dict[str, Any]:
    """Name of the pattern five swing prices fit (first match in SPECS order), with the four ratios the chart prints."""
    r = ratios(*prices)
    name = next((n for n, spec in SPECS.items() if r and all(_fits(r[k], rng, tol) for k, rng in spec.items())), None)
    return {"name": name, "ratios": {k: abs(r[k]) for k in ("XB", "AC", "BD", "XD")} if r else {},
            "labels": "OXABC" if name == "Shark" else "XABCD"}


def project(x: float, a: float, b: float, c: float, tol: float = TOL) -> list[dict[str, Any]]:
    """Patterns the first four swings still allow, each with `d`: the price that completes it (the near end when the
    pattern gives a range, `d_far` the other end) and `side`: +1 when D is a low (bullish), -1 when a high.
    A pattern is listed only when its two ways of measuring D agree: the level from XA must also sit inside the
    allowed projection of BC."""
    r = ratios(x, a, b, c)
    out: list[dict[str, Any]] = []
    for name, spec in SPECS.items():
        if not r or not all(_fits(r[k], spec[k], tol) for k in KNOWN if k in spec):
            continue
        if "XD" in spec:
            lo, hi = (a - k * (a - x) for k in spec["XD"])
        elif "CD_XC" in spec:
            lo = hi = c - spec["CD_XC"][0] * (c - x)
        else:
            lo = hi = c - spec["BD"][0] * (c - b)
        if "BD" in spec and not _fits((c - lo) / (c - b), spec["BD"], tol):
            continue
        out.append({"name": name, "side": 1 if a > x else -1, "d": lo, "d_far": hi})
    return out


# ── zones a strategy can trade (DSL: harmonic_zone, abcd) ────────────────────────────────────────────────────────
# Both follow a zigzag of CONFIRMED swings (structure._pivots places a swing n bars after it formed), so a zone at
# bar t uses only bars up to t. The zone is the price band where the next swing would complete the pattern; it holds
# until the next confirmed swing changes the zigzag.
ABCD_AC = (0.382, 0.886)      # C retraces AB (Carney)
ABCD_CD = (1.0, 1.272)        # CD = AB, or its 1.272 extension


Zone = Callable[[list[tuple[int, float]]], tuple[float, float] | None]


def _zigzag_zone(df: pd.DataFrame, n: int, fn: Zone) -> tuple[np.ndarray, np.ndarray]:
    hi, lo = _pivots(df["high"], n, "high").to_numpy(), _pivots(df["low"], n, "low").to_numpy()
    bottom, top = np.full(len(df), np.nan), np.full(len(df), np.nan)
    sw: list[tuple[int, float]] = []  # alternating (+1 high | -1 low, price)
    zone = None
    for i in range(len(df)):
        changed = False
        for kind, v in ((1, hi[i]), (-1, lo[i])):
            if np.isnan(v):
                continue
            if sw and sw[-1][0] == kind:  # two highs in a row: keep the more extreme one
                if kind * (v - sw[-1][1]) > 0:
                    sw[-1], changed = (kind, float(v)), True
            else:
                sw.append((kind, float(v)))
                changed = True
        if changed:
            del sw[:-5]
            zone = fn(sw)
        if zone:
            bottom[i], top[i] = zone
    return bottom, top


def _harmonic_fn(side: int) -> Zone:
    def fn(sw: list[tuple[int, float]]) -> tuple[float, float] | None:
        last = sw[-4:]
        if len(last) < 4 or last[-1][0] != side:  # C is a high for a bullish D (a low), and the reverse
            return None
        pats = [p for p in project(*(v for _, v in last)) if p["side"] == side]
        if not pats:
            return None
        ends = [x for p in pats for x in (p["d"], p["d_far"])]
        return min(ends), max(ends)
    return fn


def _abcd_fn(side: int) -> Zone:
    def fn(sw: list[tuple[int, float]]) -> tuple[float, float] | None:
        last = sw[-3:]
        if len(last) < 3 or last[-1][0] != side:
            return None
        a, b, c = (v for _, v in last)
        ab = side * (a - b)
        if ab <= 0 or not _fits(side * (c - b) / ab, ABCD_AC, 0.0):
            return None
        d1, d2 = (c - side * k * ab for k in ABCD_CD)
        return min(d1, d2), max(d1, d2)
    return fn


def _touch(df: pd.DataFrame, bottom: np.ndarray, top: np.ndarray, side: int) -> pd.Series:
    if side == 1:  # traded down into the zone and closed at or above its bottom
        hit = (df["low"].to_numpy() <= top) & (df["close"].to_numpy() >= bottom)
    else:
        hit = (df["high"].to_numpy() >= bottom) & (df["close"].to_numpy() <= top)
    return pd.Series(hit, index=df.index)  # NaN zones compare False


def harmonic_zone(df: pd.DataFrame, side: str = "bull", n: int = 5) -> pd.Series:
    """True on a bar that trades into the completion zone (PRZ) of any of the nine patterns the last four confirmed
    swings still allow (`project`), for a bullish D ('bull': price dips into it and closes at or above its bottom) or
    a bearish one ('bear')."""
    s = 1 if side == "bull" else -1
    return _touch(df, *_zigzag_zone(df, n, _harmonic_fn(s)), s)


def abcd(df: pd.DataFrame, side: str = "bull", n: int = 5) -> pd.Series:
    """True on a bar that trades into an AB=CD completion zone: C retraced 0.382-0.886 of AB, and D sits where CD is
    1.0 to 1.272 times AB beyond C (Carney). 'bull' = the A high, B low, C high zigzag whose D is a low."""
    s = 1 if side == "bull" else -1
    return _touch(df, *_zigzag_zone(df, n, _abcd_fn(s)), s)
