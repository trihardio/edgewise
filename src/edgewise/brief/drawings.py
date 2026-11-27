"""Chart drawings the brief computes itself, in the record format Edgewise's chart already paints
(ui/src/chart/tvdrawings.ts: tool name, points as bar time + price, props). They go on Edgewise's own charts only;
nothing is ever written to TradingView.

for_card(): support and resistance rays, a Fibonacci retracement of the last 120 sessions' main swing, the trend line
through the last two confirmed swing lows (or highs), and the XABCD pattern on the last five confirmed swings.
position(): the long position box for a pick (entry, stop, target, R:R).

Every swing used here is confirmed (5 bars on each side), so a drawing made today does not move when new bars arrive.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from edgewise.ta.harmonic import classify as harmonic  # rules: ta/harmonic.py

GREEN, RED, GREY, BLUE = "#089981", "#f23645", "#787b86", "#2962ff"
FIB = ((0, GREY), (0.382, "#ff9800"), (0.5, "#4caf50"), (0.618, GREEN), (1, GREY))  # the three that matter, plus the ends
DAY = 86_400


def _shape(id_: str, tool: str, points: list[tuple[int, float]], props: dict[str, Any]) -> dict[str, Any]:
    return {"id": id_, "tool": tool, "points": [{"t": int(t), "price": float(p)} for t, p in points], "props": props}


def zigzag(h: np.ndarray, lo: np.ndarray, ph: list[int], pl: list[int]) -> list[tuple[int, float, str]]:
    """Confirmed swings in time order, alternating high and low (of two highs in a row the higher one stays)."""
    pts = sorted([(j, float(h[j]), "H") for j in ph] + [(j, float(lo[j]), "L") for j in pl])
    out: list[tuple[int, float, str]] = []
    for p in pts:
        if out and out[-1][2] == p[2]:
            if (p[2] == "H" and p[1] >= out[-1][1]) or (p[2] == "L" and p[1] <= out[-1][1]):
                out[-1] = p
            continue
        out.append(p)
    return out


def _label(hm: dict[str, Any]) -> str:
    """Pattern name for the chart. A Shark's points are O X A B C, but the chart letters them X A B C D."""
    return "Shark (points O X A B C)" if hm["labels"] == "OXABC" else hm["name"] or ""


def fib(times: list[int], h: np.ndarray, lo: np.ndarray, window: int,
        levels: tuple[tuple[float, str], ...] = FIB) -> dict[str, Any] | None:
    """Fibonacci of the main swing in the last `window` bars: low -> high after a rise, high -> low after a fall."""
    w = max(0, len(h) - window)
    i_hi, i_lo = w + int(np.nanargmax(h[w:])), w + int(np.nanargmin(lo[w:]))
    if i_hi == i_lo or not h[i_hi] > lo[i_lo]:
        return None
    first, second = ((i_lo, lo[i_lo]), (i_hi, h[i_hi])) if i_lo < i_hi else ((i_hi, h[i_hi]), (i_lo, lo[i_lo]))
    props: dict[str, Any] = {"trendline": {"color": GREY, "visible": True, "linewidth": 1, "linestyle": 2},
                             "showText": True, "showPrices": True, "extendLines": True}
    for k, (coeff, col) in enumerate(levels):
        props[f"level{k + 1}"] = [coeff, col, True, ""]
    return _shape("fib", "LineToolFibRetracement", [(times[first[0]], first[1]), (times[second[0]], second[1])], props)


def for_card(times: list[int], h: np.ndarray, lo: np.ndarray, c: np.ndarray, lv: dict[str, Any],
             tick: float) -> list[dict[str, Any]]:
    n = len(c)
    out: list[dict[str, Any]] = []
    start = times[max(0, n - 60)]
    # the two nearest levels each side, named only: their prices are listed beside the chart
    for k, s in enumerate(lv["supports"][:2]):
        out.append(_shape(f"s{k + 1}", "LineToolHorzRay", [(start, s["price"])],
                          {"linecolor": GREEN, "linewidth": 1, "linestyle": 0, "textcolor": GREEN, "text": f"S{k + 1}"}))
    for k, r in enumerate(lv["resistances"][:2]):
        out.append(_shape(f"r{k + 1}", "LineToolHorzRay", [(start, r["price"])],
                          {"linecolor": RED, "linewidth": 1, "linestyle": 0, "textcolor": RED, "text": f"R{k + 1}"}))
    f = fib(times, h, lo, 120)
    if f:
        out.append(f)
    ph, pl = lv["pivot_highs"], lv["pivot_lows"]
    if len(pl) >= 2 and lo[pl[-1]] > lo[pl[-2]]:  # rising lows: the support trend line
        out.append(_shape("trend", "LineToolTrendLine", [(times[pl[-2]], lo[pl[-2]]), (times[pl[-1]], lo[pl[-1]])],
                          {"linecolor": GREY, "linewidth": 1, "linestyle": 0, "extendRight": True}))
    elif len(ph) >= 2 and h[ph[-1]] < h[ph[-2]]:  # falling highs: the resistance trend line
        out.append(_shape("trend", "LineToolTrendLine", [(times[ph[-2]], h[ph[-2]]), (times[ph[-1]], h[ph[-1]])],
                          {"linecolor": GREY, "linewidth": 1, "linestyle": 0, "extendRight": True}))
    zz = zigzag(h, lo, ph, pl)
    if len(zz) >= 5:
        five = zz[-5:]
        hm = harmonic([p[1] for p in five])
        if hm["ratios"]:
            out.append(_shape("xabcd", "LineTool5PointsPattern", [(times[j], price) for j, price, _ in five],
                              {"color": BLUE, "linewidth": 1, "textcolor": "#ffffff", "fontsize": 11,
                               "backgroundColor": "rgba(41, 98, 255, 0.10)", "fillBackground": True,
                               "name": _label(hm), "ratios": {k: round(v, 3) for k, v in hm["ratios"].items()}}))
    return out


def position(last_t: int, plan: dict[str, Any], tick: float, kind: str) -> dict[str, Any]:
    """Long position box from the session after the brief: entry at the reference close, stop and target as planned."""
    span = 16  # bars wide: room for the labels. The holding time is in the pick's text, not in this width
    return _shape(f"position-{kind}", "LineToolRiskRewardLong",
                  [(last_t + 3 * DAY, plan["entry"]), (last_t + (span + 3) * DAY, plan["entry"])],
                  {"stopLevel": round(plan["stop_dist"] / tick), "profitLevel": round(plan["target_dist"] / tick),
                   "linecolor": GREY, "linewidth": 1, "textcolor": "#ffffff", "fontsize": 10,
                   "profitBackground": "rgba(8, 153, 129, 0.22)", "stopBackground": "rgba(242, 54, 69, 0.22)",
                   "showPriceLabels": True})
