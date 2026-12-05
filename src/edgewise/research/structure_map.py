"""Structure map for a price chart: what a chartist draws by hand, computed by rule from closed bars.

Layers, each a list of drawings in the format Edgewise's chart paints (ui/src/chart/tvdrawings.ts):
- structure: the zigzag through confirmed swings, each swing named HH / HL / LH / LL, and the last breaks of
  structure (a close through the latest confirmed swing: BOS with the trend, CHoCH against it)
- trend: support and resistance trend lines with their touch count (rules: ta/chartlines.py), the parallel channel
  line when swings touch it, and a line broken in the last 30 bars, cut at the break, dashed and grey
- zones: support and resistance zones, where two or more swings turned within half an ATR of each other
- fib: retracement of the main swing of the last 120 bars
- gaps: fair value gaps (three-bar imbalances) that later bars have not filled
- patterns: the XABCD pattern on the last five swings, the latest double top or bottom with its neckline and
  measured target, a regular RSI divergence on the last two swings, and candlestick patterns on the last three bars
- elliott: the latest five-wave count on the confirmed swings that passes the three Elliott rules, labelled (1)-(5)

No lookahead: a swing needs N bars on each side, so it exists only from N bars after it printed, and a swing or a
break drawn today does not move when new bars arrive. The newest N bars can therefore hold no swing yet. Trend lines,
zones and patterns are rebuilt from the confirmed swings, so those do change as new swings confirm.
Drawings go on Edgewise's own charts only; nothing is written to TradingView.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgewise.brief.drawings import _shape, fib, xabcd, zigzag
from edgewise.ta import chartlines as tl
from edgewise.ta.candles import patterns as candle_patterns
from edgewise.ta.indicators import rsi

N = 5  # bars each side that confirm a swing
WINDOW = 120  # bars searched for the Fibonacci swing and for open gaps
NEAR = 250  # a zone must touch the price range of this many latest bars: older history adds touches, not far-off zones
MA = (20, 50, 200)
UP, DOWN, MUTE, AMBER, LILAC = "#7cc9a8", "#f23645", "#8e99b1", "#e3b46a", "#c9b6e4"  # ui/src/styles/tokens.css
FIB = ((0, MUTE), (0.236, AMBER), (0.382, AMBER), (0.5, AMBER), (0.618, AMBER), (0.786, AMBER), (1, MUTE))
LAYERS = ("structure", "trend", "zones", "fib", "gaps", "patterns", "elliott")
# candlestick patterns worth a label, strongest first (ta/candles.py): name, label, +1 bullish / -1 bearish
CANDLES = (("morning_star", "Morning star", 1), ("evening_star", "Evening star", -1),
           ("three_white_soldiers", "Three white soldiers", 1), ("three_black_crows", "Three black crows", -1),
           ("engulfing_bull", "Bullish engulfing", 1), ("engulfing_bear", "Bearish engulfing", -1),
           ("piercing", "Piercing line", 1), ("dark_cloud", "Dark cloud cover", -1),
           ("hammer", "Hammer", 1), ("shooting_star", "Shooting star", -1))


def _rgba(hex_: str, alpha: float) -> str:
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r}, {g}, {b}, {alpha})"


def pivots(x: np.ndarray, high: bool, n: int = N) -> list[int]:
    """Bars that are the extreme of the n bars on each side. Bar j is usable from bar j + n on."""
    out = []
    for j in range(n, len(x) - n):
        w = x[j - n:j + n + 1]
        if x[j] == (w.max() if high else w.min()):
            out.append(j)
    return out


def breaks(c: np.ndarray, h: np.ndarray, lo: np.ndarray, ph: list[int], pl: list[int], n: int = N) -> list[dict[str, Any]]:
    """Closes through the latest confirmed swing, in time order. A swing counts from its confirmation bar, and each
    swing breaks once. The first break against the running direction is a CHoCH; one with it is a BOS."""
    hi_at, lo_at = {j + n: j for j in ph}, {j + n: j for j in pl}
    last_h: int | None = None
    last_l: int | None = None
    trend, out = 0, []
    for k in range(len(c)):
        if k in hi_at:
            last_h = hi_at[k]
        if k in lo_at:
            last_l = lo_at[k]
        if last_h is not None and c[k] > h[last_h]:
            out.append({"bar": k, "swing": last_h, "price": float(h[last_h]), "dir": "up",
                        "kind": "CHoCH" if trend < 0 else "BOS"})
            trend, last_h = 1, None
        if last_l is not None and c[k] < lo[last_l]:
            out.append({"bar": k, "swing": last_l, "price": float(lo[last_l]), "dir": "down",
                        "kind": "CHoCH" if trend > 0 else "BOS"})
            trend, last_l = -1, None
    return out


def _atr(h: np.ndarray, lo: np.ndarray, c: np.ndarray, n: int = 14) -> float:
    pc = np.concatenate(([c[0]], c[:-1]))
    tr = np.maximum(h - lo, np.maximum(np.abs(h - pc), np.abs(lo - pc)))
    return float(tr[-n:].mean())


def _trend_lines(times: list[int], h: np.ndarray, lo: np.ndarray, c: np.ndarray, ph: list[int],
                 pl: list[int]) -> list[dict[str, Any]]:
    """Support lines under the swing lows and resistance lines over the swing highs (ta/chartlines.py), each named
    with its touches; the first line of a side also gets its channel line; a broken line stops at its break."""
    n, frac, last = len(c), tl.range_frac(h, lo, c), float(c[-1])
    out: list[dict[str, Any]] = []
    for support, x, piv, opp in ((True, lo, pl, ph), (False, h, ph, pl)):
        word, col = ("Support", UP) if support else ("Resistance", DOWN)
        text = {"horzLabelsAlign": "right", "vertLabelsAlign": "bottom" if support else "top", "fontsize": 10}
        for k, ln in enumerate(tl.choose(tl.trend_lines(x, c, piv, frac, support), n, frac, last)):
            id_, start = f"trend-{word.lower()}-{k + 1}", (times[ln["a"]], ln["p0"])
            if ln["cut"] is not None:
                out.append(_shape(id_, "LineToolTrendLine", [start, (times[ln["cut"]], tl.at(ln, ln["cut"]))],
                                  {"linecolor": MUTE, "linewidth": 1, "linestyle": 2, "textcolor": MUTE,
                                   "text": f"Broken {word.lower()}", **text}))
                continue
            out.append(_shape(id_, "LineToolTrendLine", [start, (times[-1], tl.at(ln, n - 1))],
                              {"linecolor": col, "linewidth": 2 if len(ln["touches"]) >= 3 else 1, "linestyle": 0,
                               "extendRight": True, "textcolor": col, "text": f"{word} ×{len(ln['touches'])}", **text}))
            ch = tl.channel(ln, h, lo, opp, frac, support) if k == 0 else None
            if ch:
                out.append(_shape(f"channel-{word.lower()}", "LineToolTrendLine",
                                  [(times[ch["a"]], ch["p0"]), (times[-1], tl.at(ch, n - 1))],
                                  {"linecolor": col, "linewidth": 1, "linestyle": 2, "extendRight": True, "textcolor": col,
                                   "text": "Channel", **text, "vertLabelsAlign": "top" if support else "bottom"}))
    return out


def _patterns(times: list[int], d: pd.DataFrame, zz: list[tuple[int, float, str]]) -> list[dict[str, Any]]:
    """XABCD, the latest double top or bottom, an RSI divergence and the last bars' candlestick patterns."""
    h, lo, c = (d[k].to_numpy(float) for k in ("high", "low", "close"))
    n, frac = len(c), tl.range_frac(h, lo, c)
    out = [x for x in [xabcd(times, zz)] if x]
    text = {"horzLabelsAlign": "right", "fontsize": 10}
    found = [p for p in (tl.double(zz, c, frac, True), tl.double(zz, c, frac, False)) if p]
    if found:
        p = max(found, key=lambda p: p["second"][0])  # the later one: both at once is a range
        top = p["kind"] == "double top"
        col, (jm, pm), done = (DOWN if top else UP), p["neck"], p["confirmed"] is not None
        out.append(_shape("double", "LineToolTrendLine", [(times[p["first"][0]], p["first"][1]), (times[p["second"][0]], p["second"][1])],
                          {"linecolor": col, "linewidth": 2, "linestyle": 0, "textcolor": col, "text": p["kind"].capitalize(),
                           "horzLabelsAlign": "center", "vertLabelsAlign": "top" if top else "bottom", "fontsize": 10}))
        out.append(_shape("double-neck", "LineToolTrendLine", [(times[jm], pm), (times[-1], pm)],
                          {"linecolor": col, "linewidth": 1, "linestyle": 2, "extendRight": True, "textcolor": col,
                           "text": "Neckline broken" if done else "Neckline", **text, "vertLabelsAlign": "bottom" if top else "top"}))
        if done and p["target"] > 0:
            out.append(_shape("double-target", "LineToolTrendLine", [(times[p["confirmed"]], p["target"]), (times[-1], p["target"])],
                              {"linecolor": col, "linewidth": 1, "linestyle": 1, "extendRight": True, "textcolor": col,
                               "text": "Measured target", **text, "vertLabelsAlign": "bottom" if top else "top"}))
    dv = tl.divergence(zz, rsi(d["close"]).to_numpy(), n)
    if dv:
        bull = dv["kind"] == "bullish"
        out.append(_shape("divergence", "LineToolTrendLine", [(times[dv["first"][0]], dv["first"][1]), (times[dv["second"][0]], dv["second"][1])],
                          {"linecolor": LILAC, "linewidth": 2, "linestyle": 0, "textcolor": LILAC,
                           "text": f"{'Bullish' if bull else 'Bearish'} RSI divergence", "horzLabelsAlign": "center",
                           "vertLabelsAlign": "bottom" if bull else "top", "fontsize": 10}))
    tail = d.tail(60)  # enough for the patterns' ATR and trend test; only the last three bars are read
    fired = candle_patterns(tail) if len(tail) >= 30 else {}
    for back in range(1, min(3, len(tail)) + 1):
        hit = next(((label, sign) for name, label, sign in CANDLES if bool(fired[name]().iloc[-back])), None) if fired else None
        if hit:
            j = n - back
            out.append(_shape(f"candle-{j}", "LineToolText", [(times[j], lo[j] if hit[1] > 0 else h[j])],
                              {"text": hit[0], "color": UP if hit[1] > 0 else DOWN, "fontsize": 10, "align": "center",
                               "dy": 12 if hit[1] > 0 else -12}))
            break  # one label: the newest bar that shows a pattern
    return out


def _zones(h: np.ndarray, lo: np.ndarray, ph: list[int], pl: list[int], close: float, tol: float,
           times: list[int]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Clusters of swing prices within `tol` of the cluster's mean, two touches or more: up to two each side."""
    pts = sorted([(float(h[j]), j, "H") for j in ph] + [(float(lo[j]), j, "L") for j in pl])
    clusters: list[list[tuple[float, int, str]]] = []
    for p in pts:
        if clusters and p[0] - sum(q[0] for q in clusters[-1]) / len(clusters[-1]) <= tol:
            clusters[-1].append(p)
        else:
            clusters.append([p])
    floor, roof = float(lo[-NEAR:].min()) - 2 * tol, float(h[-NEAR:].max()) + 2 * tol
    found = []
    for cl in clusters:
        if len(cl) < 2 or cl[-1][0] < floor or cl[0][0] > roof:
            continue
        low, high = cl[0][0], cl[-1][0]
        if high - low < tol / 2:  # two swings at one price: still a zone a hand would draw with some height
            mid = (low + high) / 2
            low, high = mid - tol / 4, mid + tol / 4
        side = "resistance" if low > close else "support" if high < close else "pivot"
        found.append({"low": low, "high": high, "touches": len(cl), "side": side, "first": min(q[1] for q in cl),
                      "flip": len({q[2] for q in cl}) == 2})
    # strongest first (touches, then nearness), and never two zones within one ATR of each other: stacked bands hide the bars
    keep: list[dict[str, Any]] = []
    room = {"resistance": 2, "support": 2, "pivot": 1}
    mid = lambda z: (z["low"] + z["high"]) / 2
    for z in sorted(found, key=lambda z: (-z["touches"], abs(mid(z) - close))):
        if room[z["side"]] and all(z["low"] - q["high"] > 2 * tol or q["low"] - z["high"] > 2 * tol for q in keep):
            keep.append(z)
            room[z["side"]] -= 1
    keep.sort(key=lambda z: -z["low"])
    shapes = []
    for k, z in enumerate(keep):
        col = {"resistance": DOWN, "support": UP, "pivot": MUTE}[z["side"]]
        text = f"{'R' if z['side'] == 'resistance' else 'S' if z['side'] == 'support' else 'S/R'} ×{z['touches']}" \
               + (" flip" if z["flip"] and z["side"] != "pivot" else "")
        shapes.append(_shape(f"zone{k + 1}", "LineToolRectangle", [(times[z["first"]], z["high"]), (times[-1], z["low"])],
                             {"color": _rgba(col, 0.55), "linewidth": 1, "backgroundColor": _rgba(col, 0.10),
                              "fillBackground": True, "extendRight": True, "text": text, "textColor": col, "fontSize": 10,
                              "textRight": True}))
    return shapes, [{k: z[k] for k in ("low", "high", "touches", "side", "flip")} for z in keep]


def open_gaps(h: np.ndarray, lo: np.ndarray, atr: float) -> list[tuple[int, float, float]]:
    """(bar, bottom, top) of each three-bar imbalance of at least a quarter ATR, cut down to the part no later bar has
    traded into, so a bullish gap is always below the price and a bearish one above it. The chart draws these and limit
    plans (screener/limits.py) enter at them."""
    n, found = len(h), []
    for i in range(max(2, n - WINDOW), n):
        later_lo = lo[i + 1:].min() if i + 1 < n else np.inf
        later_hi = h[i + 1:].max() if i + 1 < n else -np.inf
        if lo[i] - h[i - 2] >= atr / 4:  # bullish: bar i's low is above the high two bars back
            bottom, top = float(h[i - 2]), float(min(lo[i], later_lo))
        elif lo[i - 2] - h[i] >= atr / 4:  # bearish: the mirror
            bottom, top = float(max(h[i], later_hi)), float(lo[i - 2])
        else:
            continue
        if top > bottom:
            found.append((i, bottom, top))
    return found


def _gaps(h: np.ndarray, lo: np.ndarray, close: float, atr: float, times: list[int]) -> list[dict[str, Any]]:
    """The four open gaps nearest the close, as drawings."""
    found = [(abs((top + bottom) / 2 - close), i, bottom, top) for i, bottom, top in open_gaps(h, lo, atr)]
    return [_shape(f"gap{k + 1}", "LineToolRectangle", [(times[i - 1], top), (times[-1], bottom)],
                   {"color": _rgba(LILAC, 0.5), "linewidth": 1, "backgroundColor": _rgba(LILAC, 0.10),
                    "fillBackground": True, "extendRight": True, "text": "Gap", "textColor": LILAC, "fontSize": 10,
                    "textRight": True})
            for k, (_, i, bottom, top) in enumerate(sorted(found)[:4])]


def elliott(zz: list[tuple[int, float, str]], times: list[int]) -> list[dict[str, Any]]:
    """The latest six alternating swings that pass the three Elliott rules as a five-wave move (the same check as
    brief/story.py): wave 2 keeps wave 1's start, wave 3 is not the shortest, wave 4 stays out of wave 1. Most charts
    hold no clean count; then nothing is drawn rather than a forced one. A reading, not a tested signal."""
    for k in range(len(zz) - 6, -1, -1):
        w = zz[k:k + 6]
        p = [x[1] for x in w]
        s = 1 if w[0][2] == "L" else -1
        w1, w3, w5 = s * (p[1] - p[0]), s * (p[3] - p[2]), s * (p[5] - p[4])
        if w1 > 0 and w3 > 0 and w5 > 0 and s * (p[2] - p[0]) > 0 and w3 >= min(w1, w5) and s * (p[4] - p[1]) > 0:
            col = UP if s > 0 else DOWN
            out = [_shape(f"elliott-{w[0][0]}", "LineToolPath", [(times[j], q) for j, q, _ in w],
                          {"linecolor": _rgba(col, 0.8), "linewidth": 2, "linestyle": 0})]
            for n, (j, q, kind) in enumerate(w[1:], 1):
                out.append(_shape(f"elliott-{j}-w{n}", "LineToolText", [(times[j], q)],
                                  {"text": f"({n})", "color": col, "fontsize": 11, "align": "center",
                                   "dy": -11 if kind == "H" else 11}))
            return out
    return []


def compute(df: pd.DataFrame, bars: int = 1000) -> dict[str, Any]:
    """Drawings and a one-line read for the last `bars` bars of `df` (open, high, low, close; index = bar time).
    Earlier rows only warm up the moving averages."""
    df = df.dropna(subset=["open", "high", "low", "close"])
    ma = {str(p): [None if np.isnan(v) else float(v) for v in df["close"].rolling(p).mean().to_numpy()[-bars:]] for p in MA}
    d = df.tail(bars)
    times = [int(t.timestamp()) for t in d.index]
    h, lo, c = (d[k].to_numpy(float) for k in ("high", "low", "close"))
    close = float(c[-1])
    ph, pl = pivots(h, True), pivots(lo, False)
    zz = zigzag(h, lo, ph, pl)
    out: list[dict[str, Any]] = []

    def add(layer: str, shape: dict[str, Any] | None) -> None:
        if shape:
            out.append({**shape, "layer": layer})

    # structure: the path, a name on each of the last six swings, the last three breaks
    if len(zz) >= 2:
        add("structure", _shape("swings", "LineToolPath", [(times[j], p) for j, p, _ in zz],
                                {"linecolor": _rgba(MUTE, 0.7), "linewidth": 1, "linestyle": 0}))
    prev: dict[str, float] = {}
    names: list[tuple[int, float, str, str]] = []
    for j, p, kind in zz:
        if kind in prev:
            names.append((j, p, kind, ("H" if p > prev[kind] else "L") + kind))
        prev[kind] = p
    for j, p, kind, name in names[-6:]:
        add("structure", _shape(f"swing-{j}", "LineToolText", [(times[j], p)],
                                {"text": name, "color": UP if name in ("HH", "HL") else DOWN, "fontsize": 10,
                                 "align": "center", "dy": -9 if kind == "H" else 9}))
    events = breaks(c, h, lo, ph, pl)
    for e in events[-3:]:
        col = UP if e["dir"] == "up" else DOWN
        add("structure", _shape(f"break-{e['bar']}", "LineToolTrendLine",
                                [(times[e["swing"]], e["price"]), (times[e["bar"]], e["price"])],
                                {"linecolor": col, "linewidth": 1, "linestyle": 2, "text": e["kind"], "textcolor": col}))

    lows, highs = [p for p in zz if p[2] == "L"], [p for p in zz if p[2] == "H"]
    for s in _trend_lines(times, h, lo, c, ph, pl):
        add("trend", s)
    for s in _patterns(times, d, zz):
        add("patterns", s)
    for s in elliott(zz, times):
        add("elliott", s)

    atr = _atr(h, lo, c)
    zone_shapes, zones = _zones(h, lo, ph, pl, close, atr / 2, times)
    for s in zone_shapes:
        add("zones", s)
    add("fib", fib(times, h, lo, WINDOW, FIB))
    for s in _gaps(h, lo, close, atr, times):
        add("gaps", s)

    hh = len(highs) >= 2 and highs[-1][1] > highs[-2][1]
    hl = len(lows) >= 2 and lows[-1][1] > lows[-2][1]
    known = len(highs) >= 2 and len(lows) >= 2
    trend = "unknown" if not known else "up" if hh and hl else "down" if not hh and not hl else "mixed"
    last = events[-1] if events else None
    return {
        "as_of": d.index[-1].date().isoformat(), "confirm_bars": N, "ma": ma, "drawings": out, "zones": zones,
        "summary": {
            "trend": trend,
            "detail": {"up": "higher highs and higher lows", "down": "lower highs and lower lows",
                       "mixed": ("higher highs, lower lows" if hh else "lower highs, higher lows"),
                       "unknown": "too few confirmed swings"}[trend],
            "last_break": {"kind": last["kind"], "dir": last["dir"], "price": last["price"],
                           "t": times[last["bar"]]} if last else None,
            "swings": len(zz),
        },
    }
