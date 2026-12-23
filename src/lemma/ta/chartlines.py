"""Lines a chartist draws by hand, found by rule on closed bars: trend lines with their touches, the parallel channel
line, double tops and bottoms, and RSI divergences. Results are bar indexes and prices; brief/drawings.py turns them
into chart drawings. Note: vault/10-Strategies/Concepts/Trend Line.md

Support trend line (the resistance line is the mirror, on the highs):
- it is anchored on confirmed swing lows only, never on a bar that could still become a lower low;
- from an anchor it is the tangent to the later swing lows: the line with the smallest rise per bar, so every other
  swing low sits on it or above it. A line that cuts through bars between its two anchors is not a trend line;
- it must rise, a swing low within TOUCH of it is a touch, and a close more than BREAK below it ends it;
- two points always make a line: a line counts with three touches, or with two that are MIN_SPAN_2 bars apart.

These are reading aids, not signals: the thresholds are chosen by eye and are not backtested. A line is rebuilt from
the confirmed swings each time, so it can change when a new swing confirms; it never uses an unconfirmed swing.
ta/lines.py holds the causal bar-by-bar trend line the strategy DSL uses; this module is for drawing.
"""

from __future__ import annotations

from typing import Any

import numpy as np

TOUCH = 0.5  # of the typical bar range (range_frac): how near a swing must come to the line to count as a touch
BREAK = 0.25  # of the typical bar range: a close this far through the line ends it
MIN_SPAN = 20  # bars from the first touch to the last, for a line with three touches or more
MIN_SPAN_2 = 60  # the same for a line with only two touches
SEP = 5  # touches closer than this many bars count once
RECENT = 30  # a broken line is still shown for this many bars after the break
NEAR = 8  # bar ranges: a holding line farther than this from the last close is history, not a level in play


def range_frac(h: np.ndarray, lo: np.ndarray, c: np.ndarray) -> float:
    """The median true range as a fraction of the close: one tolerance that holds across years of changing prices."""
    pc = np.concatenate(([c[0]], c[:-1]))
    tr = np.maximum(h - lo, np.maximum(np.abs(h - pc), np.abs(lo - pc)))
    return float(np.nanmedian(tr / c))


def _spaced(idx: list[int]) -> list[int]:
    out: list[int] = []
    for j in idx:
        if not out or j - out[-1] >= SEP:
            out.append(j)
    return out


def trend_lines(x: np.ndarray, c: np.ndarray, piv: list[int], frac: float, support: bool = True) -> list[dict[str, Any]]:
    """Every valid trend line through the confirmed swings `piv` of `x` (lows for support, highs for resistance).
    Each: a (first touch), slope (price per bar), p0 (price at a), touches (bars), cut (bar of the close that broke it,
    or None while it holds), span (bars from first to last touch)."""
    sgn = 1.0 if support else -1.0
    y, cl, n = sgn * x, sgn * c, len(x)
    k = np.arange(n)
    pv = np.asarray(piv, dtype=int)
    out: list[dict[str, Any]] = []
    for ai in range(len(pv) - 1):
        a, later = int(pv[ai]), pv[ai + 1:]
        slopes = (y[later] - y[a]) / (later - a)
        # the tangent as the swings arrived: each new lowest slope replaces the line before it, which price had broken
        best, tangents = np.inf, []
        for j, m in enumerate(slopes):
            if m < best:
                best = float(m)
                tangents.append((int(later[j]), best))
        for t, (b, m) in enumerate(tangents):
            if m <= 0 or b - a < SEP:
                continue
            line = y[a] + m * (k - a)
            tol = np.abs(line) * frac
            if (y[a:b + 1] < line[a:b + 1] - TOUCH * tol[a:b + 1]).any():
                continue  # a bar between the anchors cuts under it
            under = np.nonzero(cl[b + 1:] < line[b + 1:] - BREAK * tol[b + 1:])[0]
            cut = int(b + 1 + under[0]) if len(under) else None
            if cut is None and t < len(tangents) - 1:
                continue  # a later swing sits under it without a close through: neither holding nor cleanly broken
            end = n if cut is None else cut
            touches = _spaced([int(p) for p in pv[ai:] if p < end and abs(y[p] - line[p]) <= TOUCH * tol[p]])
            span = touches[-1] - a
            if len(touches) < 2 or span < (MIN_SPAN if len(touches) >= 3 else MIN_SPAN_2):
                continue
            out.append({"a": a, "slope": sgn * m, "p0": float(x[a]), "touches": touches, "cut": cut, "span": span})
    return out


def at(line: dict[str, Any], k: int) -> float:
    """The line's price at bar k."""
    return line["p0"] + line["slope"] * (k - line["a"])


def choose(lines: list[dict[str, Any]], n: int, frac: float, last: float, keep: int = 1) -> list[dict[str, Any]]:
    """The lines worth drawing: up to `keep` that still hold and sit within NEAR bar ranges of the last close (most
    touches first, then the longest; a second line must be at a different price now, not the first one re-anchored),
    plus the latest one broken within RECENT bars, unless it is a kept line re-anchored."""
    def same(p: dict[str, Any], q: dict[str, Any]) -> bool:
        return abs(at(p, n - 1) - at(q, n - 1)) <= 1.5 * frac * last

    live = [x for x in lines if x["cut"] is None and abs(at(x, n - 1) / last - 1) <= NEAR * frac]
    out: list[dict[str, Any]] = []
    for ln in sorted(live, key=lambda x: (-len(x["touches"]), -x["span"])):
        if len(out) < keep and not any(same(ln, q) for q in out):
            out.append(ln)
    broken = [x for x in lines if x["cut"] is not None and x["cut"] >= n - RECENT and not any(same(x, q) for q in out)]
    if broken:
        out.append(max(broken, key=lambda x: (x["cut"], len(x["touches"]), x["span"])))
    return out


def channel(line: dict[str, Any], h: np.ndarray, lo: np.ndarray, opp: list[int], frac: float,
            support: bool = True) -> dict[str, Any] | None:
    """The parallel line on the other side of a holding trend line: moved until it rests on the farthest bar since
    the line began. Kept only when two or more opposite swings (`opp`) touch it, so the channel is real, and when it
    is within NEAR bar ranges of the last bar, so it is in play."""
    n, a = len(h), line["a"]
    k = np.arange(a, n)
    base = line["p0"] + line["slope"] * (k - a)
    far = (h[a:] - base) if support else (lo[a:] - base)
    shift = float(np.nanmax(far) if support else np.nanmin(far))
    x = h if support else lo
    touches = _spaced([j for j in opp if j >= a and abs(x[j] - (at(line, j) + shift)) <= TOUCH * frac * abs(x[j])])
    far_now = at(line, n - 1) + shift
    if len(touches) < 2 or abs(far_now / ((h[-1] + lo[-1]) / 2) - 1) > NEAR * frac:
        return None
    return {"a": a, "slope": line["slope"], "p0": line["p0"] + shift, "touches": touches}


def double(zz: list[tuple[int, float, str]], c: np.ndarray, frac: float, top: bool = True, recent: int = 60,
           gap: tuple[int, int] = (10, 120), depth: float = 3.0) -> dict[str, Any] | None:
    """The latest double top (or bottom) in the alternating swings `zz`: two swings of one kind within one typical
    bar range of each other, `gap` bars apart, the swing between them at least `depth` ranges away, and the move into
    the first one at least as large as the pattern. Dropped once a close goes back through the two tops (bottoms).
    `confirmed`: the bar whose close went through the neckline, or None while it is still forming."""
    kind, n = "H" if top else "L", len(c)
    for i in range(len(zz) - 1, 2, -1):
        j2, p2, k2 = zz[i]
        if k2 != kind:
            continue
        if j2 < n - recent:
            break
        (j1, p1, _), (jm, pm, _), (_, p_in, _) = zz[i - 2], zz[i - 1], zz[i - 3]
        height = abs((p1 + p2) / 2 - pm)
        if abs(p1 - p2) > frac * p2 or not gap[0] <= j2 - j1 <= gap[1] or height < depth * frac * p2:
            continue
        if abs(p1 - p_in) < height:
            continue  # no real move into the first one: a range, not a reversal
        after = c[j2 + 1:]
        edge = max(p1, p2) if top else min(p1, p2)
        if ((after > edge) if top else (after < edge)).any():
            continue
        through = np.nonzero((after < pm) if top else (after > pm))[0]
        return {"kind": "double top" if top else "double bottom", "first": (j1, p1), "second": (j2, p2),
                "neck": (jm, pm), "target": pm - height if top else pm + height,
                "confirmed": int(j2 + 1 + through[0]) if len(through) else None}
    return None


def divergence(zz: list[tuple[int, float, str]], rsi: np.ndarray, n: int, recent: int = 60,
               min_gap: float = 2.0) -> dict[str, Any] | None:
    """Regular RSI divergence on the last two swings of one kind, the second inside the last `recent` bars.
    Bullish: a lower low in price with a higher RSI low, the first RSI low under 40. Bearish: a higher high with a
    lower RSI high, the first RSI high over 60."""
    for kind in ("L", "H"):
        s = [p for p in zz if p[2] == kind]
        if len(s) < 2 or s[-1][0] < n - recent:
            continue
        (j1, p1, _), (j2, p2, _) = s[-2], s[-1]
        r1, r2 = float(rsi[j1]), float(rsi[j2])
        if not (np.isfinite(r1) and np.isfinite(r2)):
            continue
        if kind == "L" and p2 < p1 and r2 > r1 + min_gap and r1 < 40:
            return {"kind": "bullish", "first": (j1, p1), "second": (j2, p2), "rsi": (r1, r2)}
        if kind == "H" and p2 > p1 and r2 < r1 - min_gap and r1 > 60:
            return {"kind": "bearish", "first": (j1, p1), "second": (j2, p2), "rsi": (r1, r2)}
    return None
