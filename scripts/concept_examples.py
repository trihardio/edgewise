"""Real-market examples for the concept library (config/concepts.yaml) -> config/concept-examples.json.

Each example is a real chart window where the concept's own Lemma detector (the DSL the backtests run) fired,
with drawings in the record format Lemma's chart paints (ui/src/chart/tvdrawings.ts: tool, points as unix time
+ price, props). The Strategy panel shows them on Lemma's own chart (ui/src/brief/BriefChart.tsx); nothing is
drawn on TradingView. Free data only: Binance through ccxt, Yahoo for stocks and futures. Windows are closed
(fixed end dates), so a rerun draws the same bars from data/cache/.

    make concepts            # every concept
    make concepts c=fvg      # one concept (the others keep their saved example)

Builders: one function per concept, registered with @example("<id>"). Each gets a Chart (bars + helpers) and
returns the trigger bar, the drawings, up to two overlay lines and a caption. Pick a clear instance (score it) rather
than the first one, and say in the caption what the detector saw.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lemma.data.market import load_ohlcv
from lemma.strategies.expr import Evaluator
from lemma.ta import harmonic as hm
from lemma.ta import indicators as ind
from lemma.ta import structure as st
from lemma.ta import zones as zn

OUT = ROOT / "config" / "concept-examples.json"

# Lemma palette (ui/src/styles/tokens.css): brand red for the idea itself, grey for context, amber/sky for lines
ACCENT, ACCENT_FILL = "#ff5c6c", "rgba(255, 92, 108, 0.14)"
GREY, TEXT = "#8e99b1", "#e6eaf3"
UP_FILL, DOWN_FILL = "rgba(124, 201, 168, 0.12)", "rgba(242, 54, 69, 0.12)"

# Data windows: closed, so the cache serves reruns. One per market the strategies trade.
WINDOWS = {
    "crypto": ("2026-07-01", "2026-11-20"),
    "stocks": ("2024-11-01", "2026-11-20"),
    "crypto_long": ("2025-01-01", "2026-11-20"),  # 4h BTC patterns that need more swings than 4.5 months give
    "crypto_d": ("2024-06-01", "2026-11-20"),  # daily BTC, where crypto-trend-donchian trades
    "stocks_long": ("2021-01-01", "2026-11-20"),  # daily stocks: 252-bar highs and 200-bar averages need the warm-up
    "intraday": ("2025-06-01", "2026-11-20"),  # 1h stocks and futures: Yahoo serves about 730 days
}


@dataclass
class Chart:
    symbol: str
    tf: str
    df: pd.DataFrame
    ev: Evaluator = field(init=False)

    def __post_init__(self) -> None:
        self.ev = Evaluator(self.df)
        self.t = np.array([int(ts.timestamp()) for ts in self.df.index])
        self.o, self.h, self.lo, self.c = (self.df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        self.atr = ind.atr(self.df, 14).to_numpy(float)

    def fires(self, expr: str, pre: int = 24, post: int = 6) -> np.ndarray:
        """Bars where the DSL expression is true and a full window fits around them."""
        hit = self.ev.eval_bool(expr).to_numpy()
        idx = np.flatnonzero(hit)
        return idx[(idx >= pre) & (idx < len(hit) - post)]

    def series(self, expr: str) -> np.ndarray:
        return np.asarray(self.ev.eval(expr), dtype=float)

    def when(self, i: int) -> str:
        fmt = "%Y-%m-%d" if self.tf.endswith(("d", "w")) else "%Y-%m-%d %H:%M UTC"
        return datetime.fromtimestamp(int(self.t[i]), UTC).strftime(fmt)

    def px(self, v: float) -> str:
        return f"{v:,.2f}" if v < 1000 else f"{v:,.0f}"

    # ── drawings (tvdrawings.ts records) ──────────────────────────────────────────────────────────────────────
    def _shape(self, tool: str, points: list[tuple[int, float]], props: dict[str, Any]) -> dict[str, Any]:
        return {"id": f"s{id(props)}", "tool": tool, "points": [{"t": int(self.t[i]), "price": float(p)} for i, p in points],
                "props": props}

    def box(self, i0: int, i1: int, lo: float, hi: float, text: str = "", accent: bool = True) -> dict[str, Any]:
        return self._shape("LineToolRectangle", [(i0, hi), (i1, lo)],
                           {"color": ACCENT if accent else GREY, "backgroundColor": ACCENT_FILL if accent else "rgba(142, 153, 177, 0.10)",
                            "fillBackground": True, "linewidth": 1, "linestyle": 0, "text": text, "textColor": TEXT, "fontSize": 11})

    def level(self, i0: int, i1: int, y: float, text: str = "", accent: bool = False, dash: bool = True) -> dict[str, Any]:
        col = ACCENT if accent else GREY
        return self._shape("LineToolTrendLine", [(i0, y), (i1, y)],
                           {"linecolor": col, "linewidth": 1, "linestyle": 2 if dash else 0, "text": text, "textcolor": col})

    def line(self, pts: list[tuple[int, float]], accent: bool = False, width: int = 1) -> dict[str, Any]:
        return self._shape("LineToolPath", pts, {"linecolor": ACCENT if accent else GREY, "linewidth": width, "linestyle": 0})

    def text(self, i: int, y: float, text: str, accent: bool = True) -> dict[str, Any]:
        return self._shape("LineToolText", [(i, y)], {"text": text, "color": ACCENT if accent else TEXT, "fontsize": 11})

    def below(self, i: int, k: float = 0.6) -> float:
        return self.lo[i] - k * self.atr[i]

    def above(self, i: int, k: float = 0.6) -> float:
        return self.h[i] + k * self.atr[i]


@dataclass
class Shot:
    at: int  # the bar the detector fired on
    shapes: list[dict[str, Any]]
    caption: str
    lines: list[np.ndarray] = field(default_factory=list)  # up to two overlays (amber, sky)
    line_names: list[str] = field(default_factory=list)
    pre: int = 24  # the panel's plot is about 190 px wide: keep a window near 40 bars, up to 70 for multi-swing patterns
    post: int = 6


BUILDERS: dict[str, tuple[str, str, str, Callable[[Chart], Shot]]] = {}


def example(cid: str, symbol: str = "BINANCE:BTCUSDT", tf: str = "1h", market: str = "crypto"):
    def deco(fn: Callable[[Chart], Shot]) -> Callable[[Chart], Shot]:
        BUILDERS[cid] = (symbol, tf, market, fn)
        return fn
    return deco


def best(ch: Chart, idx: np.ndarray, score: Callable[[int], float]) -> int:
    """The highest-scoring candidate; ties go to the most recent."""
    if not len(idx):
        raise LookupError("the detector never fired in this window")
    return max(idx, key=lambda i: (score(int(i)), int(i)))


# ── shared reconstructions of what a detector saw (same logic as src/lemma/ta, with the bar numbers kept) ────
def pivots(ch: Chart, n: int, kind: str) -> np.ndarray:
    """Swing price at the bar that CONFIRMS it (n bars after the pivot), NaN elsewhere."""
    return st._pivots(ch.df["high" if kind == "high" else "low"], n, kind).to_numpy(float)


def zigzag(ch: Chart, n: int) -> list[tuple[tuple[int, float, int], ...]]:
    """The alternating swings known at each bar, as ta/harmonic.py builds them: (+1 high | -1 low, price, pivot bar)."""
    hi, lo = pivots(ch, n, "high"), pivots(ch, n, "low")
    sw: list[tuple[int, float, int]] = []
    out = []
    for i in range(len(ch.c)):
        for kind, v in ((1, hi[i]), (-1, lo[i])):
            if np.isnan(v):
                continue
            if sw and sw[-1][0] == kind:  # two in a row: keep the more extreme one
                if kind * (v - sw[-1][1]) > 0:
                    sw[-1] = (kind, float(v), i - n)
            else:
                sw.append((kind, float(v), i - n))
        del sw[:-5]
        out.append(tuple(sw))
    return out


def fib_legs(ch: Chart, n: int) -> tuple[np.ndarray, ...]:
    """The up-leg in_fib_zone(direction='up') measures at every bar: low bar, low, high bar, high, valid. A leg is the
    last confirmed swing low followed by the swing high confirmed after it (ta/zones.py fib_retrace)."""
    cols = []
    for kind in ("low", "high"):
        p = pivots(ch, n, kind)
        conf = pd.Series(np.where(np.isfinite(p), np.arange(len(p)), np.nan)).ffill().to_numpy()
        cols.append((conf, pd.Series(p).ffill().to_numpy()))
    (il, lo_px), (ih, hi_px) = cols
    return il - n, lo_px, ih - n, hi_px, (il < ih) & (hi_px > lo_px)


def ob_zones(ch: Chart, n: int = 3, lookback: int = 10, max_age: int = 50) -> dict[int, tuple[int, int, float, float]]:
    """in_ob_bull's state on every bar it fires: bar -> (order-block candle, break-of-structure bar, top, bottom)."""
    brk = ch.ev.eval_bool(f"bos_up({n})").to_numpy()
    out: dict[int, tuple[int, int, float, float]] = {}
    top = bot = np.nan
    born = j0 = -1
    for t in range(len(ch.c)):
        if born >= 0 and t > born:
            if ch.c[t] < bot:
                born = -1
            elif t - born <= max_age and ch.lo[t] <= top and ch.c[t] >= bot:
                out[t] = (j0, born, float(top), float(bot))
        if brk[t]:
            for j in range(t - 1, max(-1, t - 1 - lookback), -1):
                if ch.c[j] < ch.o[j]:
                    top, bot, born, j0 = ch.h[j], ch.lo[j], t, j
                    break
    return out


# ── builders ──────────────────────────────────────────────────────────────────────────────────────────────────
@example("fvg")
def _fvg(ch: Chart) -> Shot:
    formed = ch.series("low - prev(high, 2)")
    def origin(t: int) -> int:  # the bar that completed the gap price traded back into
        return max(f for f in range(t - 21, t) if formed[f] > 0)  # in_fvg_bull: zone formed <= 20 bars before t - 1
    def score(t: int) -> float:
        f = origin(t)
        return formed[f] / ch.atr[t] if 3 <= t - f <= 15 else -1
    t = best(ch, ch.fires("in_fvg_bull(20)"), score)
    f = origin(t)
    lo, hi = ch.h[f - 2], ch.lo[f]
    return Shot(t, [ch.box(f - 2, t + 4, lo, hi, "FVG"), ch.text(t, ch.below(t), "back in the gap")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The bullish gap {ch.px(lo)} to {ch.px(hi)} left by the candles of "
                f"{ch.when(f - 2)} to {ch.when(f)}; {t - f} bars later price traded back into it and closed inside.")


@example("liquidity-sweep")
def _sweep(ch: Chart) -> Shot:
    sl = ch.series("prev(swing_low(3), 1)")
    def pivot(t: int) -> int:
        return max(j for j in range(t - 60, t - 3) if ch.lo[j] == sl[t])
    def score(t: int) -> float:
        depth = (sl[t] - ch.lo[t]) / ch.atr[t]
        return depth if 8 <= t - pivot(t) <= 22 else -1
    t = best(ch, ch.fires("sweep_low(3)"), score)
    p = pivot(t)
    return Shot(t, [ch.level(p, t + 3, sl[t], "swing low"), ch.text(t, ch.below(t), "sweep")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The wick ran {ch.px(sl[t] - ch.lo[t])} under the swing low of "
                f"{ch.when(p)} ({ch.px(sl[t])}) and the candle closed back above it.")


@example("cisd")
def _cisd(ch: Chart) -> Shot:
    def run(t: int) -> int:  # first candle of the down-close run the close at t reclaimed
        j = t - 1
        while j > 0 and not ch.c[j] < ch.o[j]:
            j -= 1
        while j > 0 and ch.c[j - 1] < ch.o[j - 1]:
            j -= 1
        return j
    def score(t: int) -> float:
        k = run(t)
        n = sum(ch.c[j] < ch.o[j] for j in range(k, t))
        return n + (ch.o[k] - min(ch.lo[k:t])) / ch.atr[t] if 3 <= n <= 7 and t - k <= 20 else -1
    t = best(ch, ch.fires("cisd_bull(1)"), score)
    k = run(t)
    return Shot(t, [ch.level(k, t + 3, ch.o[k], "open of the down run", accent=True), ch.text(t, ch.above(t), "CISD")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. Down-close candles from {ch.when(k)} opened at {ch.px(ch.o[k])}; this "
                f"candle's body closed above that open.")


@example("poi")
def _poi(ch: Chart) -> Shot:
    obs = ob_zones(ch)
    formed = ch.series("low - prev(high, 2)")

    def fvg(t: int) -> tuple[int, float, float] | None:  # the gap in_fvg_bull(20) tests at t: (bar that completed it, bottom, top)
        fs = [f for f in range(max(2, t - 21), t) if formed[f] > 0]
        if not fs:
            return None
        f = fs[-1]
        return (f, ch.h[f - 2], ch.lo[f]) if ch.lo[t] <= ch.lo[f] and ch.c[t] >= ch.h[f - 2] else None

    def overlap(t: int) -> float:
        g = fvg(t)
        if g is None:
            return -9.0
        return (min(obs[t][2], g[2]) - max(obs[t][3], g[1])) / ch.atr[t]

    cand = [t for t in ch.fires("poi_bull(3)", pre=30) if t in obs and t - obs[t][0] <= 28 and fvg(t)]
    t = best(ch, np.array(cand), lambda t: overlap(t) if 2 <= t - obs[t][1] <= 25 else -9.0)
    j, _, top, bot = obs[t]
    f, glo, ghi = fvg(t)  # type: ignore[misc]
    both = overlap(t) > 0
    return Shot(t, [ch.box(j, t + 3, bot, top, "OB"), ch.box(f - 2, t + 3, glo, ghi, "FVG", accent=False),
                    ch.text(t, ch.below(t), "POI")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. Price traded back into a bullish order block ({ch.px(bot)} to {ch.px(top)}, "
                f"the last down candle of {ch.when(j)} before the break of structure) and a bullish gap ({ch.px(glo)} to {ch.px(ghi)}, "
                f"formed {t - f} bars earlier){' that overlap' if both else ''}: poi_bull(3) is true on either zone.",
                pre=t - min(j, f - 2) + 2)


@example("order-block")
def _order_block(ch: Chart) -> Shot:
    obs = ob_zones(ch)
    def score(t: int) -> float:
        j, born, top, _ = obs[t]
        return (ch.c[born] - top) / ch.atr[born] if 2 <= born - j <= 8 and 3 <= t - born <= 20 and t - j <= 30 else -1
    t = best(ch, np.array([t for t in ch.fires("in_ob_bull(3)", pre=30) if t in obs]), score)
    j, born, top, bot = obs[t]
    return Shot(t, [ch.box(j, t + 3, bot, top, "OB"), ch.text(born, ch.above(born), "BOS"), ch.text(t, ch.below(t), "retest")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The last down candle before the break of structure on {ch.when(born)} "
                f"({ch.px(bot)} to {ch.px(top)}, from {ch.when(j)}) became the bullish order block; {t - born} bars later price "
                f"traded back into it and closed at {ch.px(ch.c[t])}.", pre=t - j + 2)


@example("bos")
def _bos(ch: Chart) -> Shot:
    sh = ch.series("swing_high(3)")
    def pivot(t: int) -> int:
        return max(j for j in range(t - 40, t - 2) if ch.h[j] == sh[t])
    t = best(ch, ch.fires("bos_up(3)", pre=30),
             lambda t: (ch.c[t] - sh[t]) / ch.atr[t] if 8 <= t - pivot(t) <= 28 else -1)
    p = pivot(t)
    return Shot(t, [ch.level(p, t + 3, sh[t], "swing high"), ch.text(t, ch.above(t), "BOS")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The swing high of {ch.when(p)} ({ch.px(sh[t])}) was confirmed 3 bars "
                f"after it formed; this candle closed at {ch.px(ch.c[t])}, above it, the first close past that level.",
                pre=t - p + 2)


@example("premium-discount")
def _premium_discount(ch: Chart) -> Shot:
    pos = ch.series("range_pos(50)")
    hh = pd.Series(ch.h).rolling(50).max().to_numpy()
    ll = pd.Series(ch.lo).rolling(50).min().to_numpy()
    t = best(ch, ch.fires("discount(50)", pre=30), lambda t: (hh[t] - ll[t]) / ch.atr[t] if 0.05 <= pos[t] <= 0.3 else -1)
    eq = (hh[t] + ll[t]) / 2
    a = t - 30  # the 50-bar range reaches past the left edge
    return Shot(t, [ch.box(a, t + 3, eq, hh[t], "premium", accent=False), ch.box(a, t + 3, ll[t], eq, "discount"),
                    ch.level(a, t + 3, eq, "50%"), ch.text(t, ch.below(t), "discount")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The last 50 bars ran {ch.px(ll[t])} to {ch.px(hh[t])}, midpoint {ch.px(eq)}. "
                f"The close of {ch.px(ch.c[t])} sat at {pos[t] * 100:.0f}% of that range, inside the lower half (discount(50)).",
                pre=30)


@example("fibonacci")
def _fibonacci(ch: Chart) -> Shot:
    lo_b, lo_px, hi_b, hi_px, ok = fib_legs(ch, 5)
    inz = ch.series("in_fib_zone(0.5, 0.786, 5)") > 0
    def r(t: int) -> float:
        return (hi_px[t] - ch.c[t]) / (hi_px[t] - lo_px[t])
    def score(t: int) -> float:
        good = ok[t] and not inz[t - 1] and 6 <= hi_b[t] - lo_b[t] <= 20 and 3 <= t - hi_b[t] <= 12
        return (hi_px[t] - lo_px[t]) / ch.atr[t] - 10 * abs(r(t) - 0.62) if good else -99
    t = best(ch, ch.fires("in_fib_zone(0.5, 0.786, 5)", pre=34), score)
    a, b = int(lo_b[t]), int(hi_b[t])
    levels = ((0, GREY), (0.382, "#ff9800"), (0.5, "#4caf50"), (0.618, ACCENT), (0.786, "#2962ff"), (1, GREY))
    props: dict[str, Any] = {"trendline": {"color": GREY, "visible": True, "linewidth": 1, "linestyle": 2},
                             "showText": True, "showPrices": True, "extendLines": True}
    for k, (coeff, col) in enumerate(levels):
        props[f"level{k + 1}"] = [coeff, col, True, ""]
    fib = ch._shape("LineToolFibRetracement", [(a, lo_px[t]), (b, hi_px[t])], props)
    return Shot(t, [fib, ch.text(t, ch.below(t), f"{r(t):.2f}")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The last confirmed swing leg ran {ch.px(lo_px[t])} ({ch.when(a)}) to "
                f"{ch.px(hi_px[t])} ({ch.when(b)}). The close of {ch.px(ch.c[t])} retraced {r(t):.3f} of it, inside the "
                f"0.5 to 0.786 zone (in_fib_zone(0.5, 0.786, 5)).", pre=t - a + 2)


@example("kill-zones")
def _kill_zones(ch: Chart) -> Shot:
    lon, ny = ch.series("session('london')") > 0, ch.series("session('ny_am')") > 0
    def runs(m: np.ndarray, s: int) -> tuple[int, int] | None:  # first run of True starting at or after bar s
        i = next((i for i in range(s, len(m)) if m[i] and not m[i - 1]), None)
        if i is None:
            return None
        e = i
        while e + 1 < len(m) and m[e + 1]:
            e += 1
        return i, e
    def score(s: int) -> float:
        n = runs(ny, s)
        if n is None or n[1] > s + 9 or n[0] <= s + 2:
            return -1
        return (max(ch.h[s:n[1] + 1]) - min(ch.lo[s:n[1] + 1])) / ch.atr[s]
    s = best(ch, np.array([i for i in ch.fires("session('london')", pre=24, post=12) if not lon[i - 1]]), score)
    e = max(i for i in range(s, s + 4) if lon[i])
    n0, n1 = runs(ny, s)  # type: ignore[misc]
    fmt = lambda i: datetime.fromtimestamp(int(ch.t[i]), UTC).strftime("%H:%M")
    return Shot(s, [ch.box(s, e, min(ch.lo[s:e + 1]), max(ch.h[s:e + 1]), ""), ch.text(s, max(ch.h[s:e + 1]) + 0.5 * ch.atr[s], "London"),
                    ch.box(n0, n1, min(ch.lo[n0:n1 + 1]), max(ch.h[n0:n1 + 1]), "", accent=False),
                    ch.text(n0, min(ch.lo[n0:n1 + 1]) - 0.7 * ch.atr[s], "NY AM", accent=False)],
                f"{ch.symbol} {ch.tf}, {ch.when(s)}. session('london') (02:00 to 05:00 New York) covers the {fmt(s)} to {fmt(e)} UTC "
                f"candles, range {ch.px(min(ch.lo[s:e + 1]))} to {ch.px(max(ch.h[s:e + 1]))}. session('ny_am') (07:00 to 10:00 "
                f"New York) follows at {fmt(n0)} to {fmt(n1)} UTC, range {ch.px(min(ch.lo[n0:n1 + 1]))} to {ch.px(max(ch.h[n0:n1 + 1]))}.",
                post=12)


@example("time-filter", "NASDAQ:NVDA", "1h", "intraday")
def _time_filter(ch: Chart) -> Shot:
    hr = ch.series("hour('America/New_York')")
    day = pd.Series(ch.df.index.tz_convert("America/New_York").date)
    def score(t: int) -> float:
        s = t - 1  # the 09:30 candle the filter drops
        same = day[s] == day[t] and hr[s] == 9
        if not same or t + 8 >= len(ch.c) or day[t + 5] != day[t]:
            return -1
        d = day == day[t]
        return (ch.h[s] - ch.lo[s]) / ch.atr[t] + (ch.h[s] >= ch.h[d.to_numpy()].max() or ch.lo[s] <= ch.lo[d.to_numpy()].min())
    t = best(ch, ch.fires("hour('America/New_York') >= 10", pre=12, post=8), score)
    s = t - 1
    return Shot(t, [ch.box(s, t, ch.lo[s], ch.h[s], "dropped", accent=False), ch.text(t, ch.below(t), "first allowed")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. hour('America/New_York') >= 10 drops the 09:30 candle (range {ch.px(ch.lo[s])} to "
                f"{ch.px(ch.h[s])}, {(ch.h[s] - ch.lo[s]) / ch.atr[t]:.1f} ATR) and lets the next candle through.",
                pre=12, post=8)


@example("displacement")
def _displacement(ch: Chart) -> Shot:
    body = ch.c - ch.o
    t = best(ch, np.array([i for i in ch.fires("highest(close - open, 6) > 1.5 * atr(14)")
                           if body[i] > 1.5 * ch.atr[i] and not (body[i - 1] > 1.5 * ch.atr[i - 1])]),
             lambda t: body[t] / ch.atr[t] + (ch.c[t] - ch.lo[t]) / (ch.h[t] - ch.lo[t]) if body[t] / (ch.h[t] - ch.lo[t]) > 0.7 else -1)
    return Shot(t, [ch.box(t, t + 4, ch.o[t], ch.c[t], "", accent=True), ch.text(t, ch.below(t), f"{body[t] / ch.atr[t]:.1f} ATR")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The candle opened at {ch.px(ch.o[t])} and closed at {ch.px(ch.c[t])}, a body of "
                f"{ch.px(body[t])} against an ATR(14) of {ch.px(ch.atr[t])} ({body[t] / ch.atr[t]:.2f}x, the rule asks for more than 1.5x).")


@example("ma-trend", "IDX:BBRI", "1d", "stocks_long")
def _ma_trend(ch: Chart) -> Shot:
    fast, slow = ch.series("sma(close, 50)"), ch.series("sma(close, 200)")
    crosses = ch.fires("crosses_above(sma(close, 50), sma(close, 200))")
    crosses = crosses[np.isfinite(slow[crosses - 24])]  # both averages already drawn across the window, not mid warm-up
    t = best(ch, crosses,
             # a cross is always a hair wide on its own bar: pick one whose gap opens up within the bars shown after it
             lambda t: (fast[t + 6] - slow[t + 6]) / ch.atr[t])
    return Shot(t, [ch.text(t, ch.above(t), "50 over 200")], f"{ch.symbol} {ch.tf}, {ch.when(t)}. The 50-day average ({ch.px(fast[t])}) "
                f"closed above the 200-day average ({ch.px(slow[t])}) after sitting below it the day before; the close was "
                f"{ch.px(ch.c[t])}. The IDX strategies read sma(close, 50) > sma(close, 200) as an uptrend.",
                lines=[fast, slow], line_names=["SMA 50", "SMA 200"])


@example("breadth", "IDX:BBRI", "1d", "stocks_long")
def _breadth(ch: Chart) -> Shot:
    share, avg = 100 * ch.series("breadth(50)"), ch.series("sma(close, 50)")
    # the crossing that the next bars confirm: breadth keeps rising after it
    t = best(ch, ch.fires("crosses_above(breadth(50), 0.5)"), lambda t: share[t + 6] - share[t])
    return Shot(t, [ch.text(t, ch.above(t), f"breadth {share[t]:.0f}%")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. {share[t]:.0f}% of IDX stocks closed above their own 50-day average, up from "
                f"{share[t - 1]:.0f}% the day before; six sessions later it was {share[t + 6]:.0f}%. The chart is one of those stocks. "
                f"The IDX strategies count breadth(50) > 0.5 as a market where most stocks rise.", lines=[avg], line_names=["SMA 50"])


@example("relative-volume")
def _rvol(ch: Chart) -> Shot:
    rv = ch.series("rvol(20)")
    t = best(ch, ch.fires("rvol(20) > 2"), lambda t: rv[t] if abs(ch.c[t] - ch.o[t]) > 0.5 * ch.atr[t] else -1)
    avg = ch.series("sma(volume, 20)")[t]
    return Shot(t, [ch.text(t, ch.above(t), f"RVOL {rv[t]:.1f}")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. Volume of {ch.df['volume'].iloc[t]:,.0f} against a 20-bar average of {avg:,.0f}: "
                f"rvol(20) = {rv[t]:.2f}. The candle moved {ch.px(ch.c[t] - ch.o[t])} ({ch.px(ch.o[t])} to {ch.px(ch.c[t])}).")


@example("rsi")
def _rsi(ch: Chart) -> Shot:
    r = ch.series("rsi(close, 14)")
    t = best(ch, ch.fires("rsi(close, 14) < 25"), lambda t: -r[t])
    return Shot(t, [ch.text(t, ch.below(t), f"RSI {r[t]:.1f}")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. rsi(close, 14) = {r[t]:.1f} on a close of {ch.px(ch.c[t])}, under 25 "
                f"(the neutral line the strategies use is 50).")


@example("adx", tf="4h")
def _adx(ch: Chart) -> Shot:
    ax = ch.series("adx(14)")
    t = best(ch, ch.fires("crosses_above(adx(14), 20)"), lambda t: abs(ch.c[t] - ch.c[t - 12]) / ch.atr[t])
    return Shot(t, [ch.text(t, ch.below(t), f"ADX {ax[t]:.1f}")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. adx(14) rose through 20 ({ax[t - 1]:.1f} to {ax[t]:.1f}); price moved "
                f"{ch.px(ch.c[t] - ch.c[t - 12])} over the last 12 bars to {ch.px(ch.c[t])}. crypto-trend-donchian requires adx(14) > 20.")


@example("efficiency", tf="1h")
def _efficiency(ch: Chart) -> Shot:
    er = ch.series("efficiency(close, 30)")
    def travelled(t: int) -> float:
        return float(np.abs(np.diff(ch.c[t - 30:t + 1])).sum())
    t = best(ch, ch.fires("efficiency(close, 30) < 0.1", pre=32), lambda t: travelled(t) / ch.atr[t])
    path = travelled(t)
    return Shot(t, [ch.line([(i, ch.c[i]) for i in range(t - 30, t + 1)]), ch.line([(t - 30, ch.c[t - 30]), (t, ch.c[t])], accent=True, width=2),
                    ch.text(t, ch.above(t), f"ER {er[t]:.2f}")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. Over 30 bars the close travelled {ch.px(path)} bar to bar but ended only "
                f"{ch.px(abs(ch.c[t] - ch.c[t - 30]))} from where it began: efficiency(close, 30) = {er[t]:.3f} (btc-range-reversion asks for under 0.3).",
                pre=32)


@example("macd")
def _macd(ch: Chart) -> Shot:
    hist = ch.series("macd_hist(close)")
    t = best(ch, ch.fires("crosses_above(macd_hist(close), 0)"), lambda t: -min(hist[t - 8:t]) / ch.atr[t])
    return Shot(t, [ch.text(t, ch.below(t), "hist > 0")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The MACD histogram (12, 26, 9) turned from {hist[t - 1]:.1f} to {hist[t]:.1f}, "
                f"the first bar above zero after a low of {min(hist[t - 8:t]):.1f}; the close was {ch.px(ch.c[t])}.")


@example("breakout-retest", tf="4h")
def _breakout_retest(ch: Chart) -> Shot:
    brk = ch.ev.eval_bool("bos_up(3)").to_numpy()
    lvl_s = ch.series("swing_high(3)")
    found: dict[int, tuple[float, int]] = {}
    level, born, left = np.nan, -1, False
    for t in range(len(ch.c)):
        w = 0.25 * ch.atr[t] if np.isfinite(ch.atr[t]) else 0.0
        if born >= 0 and t > born:
            if t - born > 50 or ch.c[t] < level:
                born = -1
            elif not left:
                left = ch.lo[t] > level + w
            elif ch.lo[t] <= level + w and ch.c[t] >= level:
                found[t] = (float(level), born)
                born = -1
        if brk[t] and np.isfinite(lvl_s[t]):
            level, born, left = lvl_s[t], t, False
    assert set(found) == set(np.flatnonzero(ch.ev.eval_bool("breakout_retest_bull(3, 0.25, 50)").to_numpy())), "replica differs"
    def pivot(t: int) -> int:
        lv, bn = found[t]
        return max(j for j in range(bn - 40, bn) if ch.h[j] == lv)
    def score(t: int) -> float:
        lv, bn = found[t]
        return (max(ch.h[bn:t]) - lv) / ch.atr[t] if 5 <= t - bn <= 18 and t - pivot(t) <= 30 else -1
    t = best(ch, np.array([t for t in found if t >= 40 and t < len(ch.c) - 6]), score)
    lv, bn = found[t]
    p = pivot(t)
    return Shot(t, [ch.level(p, t + 3, lv, "old high"), ch.text(bn, ch.above(bn), "break"), ch.text(t, ch.below(t), "retest")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. A close broke the swing high of {ch.when(p)} ({ch.px(lv)}) on {ch.when(bn)}; "
                f"price left the area, then {t - bn} bars after the break its low ({ch.px(ch.lo[t])}) came back to the level "
                f"and it closed above it at {ch.px(ch.c[t])}.", pre=t - p + 2)


@example("sr-flip")
def _sr_flip(ch: Chart) -> Shot:
    found: dict[int, tuple[float, int, int]] = {}
    broken: list[list[float]] = []
    c = ch.c
    for t, levels in zn._sr_scan(ch.df, 10, 0.15):
        w = 0.15 * ch.atr[t] if np.isfinite(ch.atr[t]) else 0.0
        keep = []
        for lvl, at, cnt in broken:
            if t - at > 30 or c[t] < lvl - w:
                continue
            if t > at and ch.lo[t] <= lvl + w and c[t] > lvl:
                found[t] = (lvl, int(at), int(cnt))
                continue
            keep.append([lvl, at, cnt])
        broken = keep
        if t > 0:
            for lvl, cnt in levels:
                if cnt >= 3 and c[t] > lvl >= c[t - 1]:
                    broken.append([lvl, t, cnt])
    assert set(found) == set(np.flatnonzero(ch.ev.eval_bool("sr_flip_bull(10, 0.15, 3, 30)").to_numpy())), "replica differs"
    def score(t: int) -> float:
        lv, at, cnt = found[t]
        return cnt + (max(ch.h[at:t]) - lv) / ch.atr[t] if 5 <= t - at <= 22 else -1
    t = best(ch, np.array([t for t in found if 30 <= t < len(c) - 6]), score)
    lv, at, cnt = found[t]
    return Shot(t, [ch.level(at - 6, t + 3, lv, "old resistance", accent=True), ch.text(at, ch.above(at), "break"), ch.text(t, ch.below(t), "holds")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. A level of {ch.px(lv)} that {cnt} confirmed swings had touched was closed above on "
                f"{ch.when(at)}. {t - at} bars later the low ({ch.px(ch.lo[t])}) came back to it and the close of {ch.px(c[t])} held "
                f"above: old resistance acting as support.", pre=t - at + 8)


@example("donchian", tf="1d", market="crypto_d")
def _donchian(ch: Chart) -> Shot:
    up, lowch = ch.series("prev(donchian_upper(20), 1)"), ch.series("prev(donchian_lower(20), 1)")
    expr = "close > prev(donchian_upper(20), 1) and prev(close, 1) <= prev(donchian_upper(20), 2)"
    t = best(ch, ch.fires(expr, pre=40), lambda t: (ch.c[t] - up[t]) / ch.atr[t] + (up[t] - lowch[t]) / ch.atr[t] / 10)
    return Shot(t, [ch.text(t, ch.below(t), "breakout")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The close of {ch.px(ch.c[t])} is above the 20-day high of the days before it "
                f"({ch.px(up[t])}), the first close outside the channel (20-day low {ch.px(lowch[t])}). crypto-trend-donchian enters on this.",
                lines=[up, lowch], line_names=["20-day high", "20-day low"], pre=40)


@example("bollinger")
def _bollinger(ch: Chart) -> Shot:
    lo_b, up_b = ch.series("bb_lower(close, 20, 2)"), ch.series("bb_upper(close, 20, 2)")
    t = best(ch, ch.fires("close < bb_lower(close, 20, 2) and adx(14) < 20"), lambda t: (lo_b[t] - ch.c[t]) / ch.atr[t])
    return Shot(t, [ch.text(t, ch.below(t), "below band")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The close of {ch.px(ch.c[t])} is {ch.px(lo_b[t] - ch.c[t])} under the lower Bollinger "
                f"band (20, 2) at {ch.px(lo_b[t])}, with adx(14) = {ch.series('adx(14)')[t]:.1f}, the range condition of btc-range-reversion.",
                lines=[up_b, lo_b], line_names=["Upper band", "Lower band"])


@example("vwap")
def _vwap(ch: Chart) -> Shot:
    vw = ch.series("avwap('D')")
    hour = ch.series("hour('UTC')")
    def score(t: int) -> float:
        below = 0
        while ch.c[t - 1 - below] < vw[t - 1 - below] and below < 20:
            below += 1
        return below + (ch.c[t] - vw[t]) / ch.atr[t] if hour[t] >= 8 and hour[t] <= 16 else -1
    t = best(ch, ch.fires("crosses_above(close, avwap('D'))"), score)
    day = vw.copy()
    day[:t - int(hour[t])] = np.nan  # the line restarts at 00:00 UTC: show only today's
    day[t + 7:] = np.nan
    return Shot(t, [ch.text(t, ch.below(t), "reclaim")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The close of {ch.px(ch.c[t])} crossed above the day's VWAP ({ch.px(vw[t])}, "
                f"restarted at 00:00 UTC); the bar before closed at {ch.px(ch.c[t - 1])}, under it ({ch.px(vw[t - 1])}).",
                lines=[day], line_names=["Daily VWAP"])


@example("squeeze")
def _squeeze(ch: Chart) -> Shot:
    sq = ch.series("squeeze(20)") > 0
    run = np.zeros(len(sq), int)
    for i in range(1, len(sq)):
        run[i] = run[i - 1] + 1 if sq[i] else 0
    ends = np.array([i for i in range(len(sq) - 6) if sq[i] and not sq[i + 1] and 40 <= i])
    t = best(ch, ends, lambda t: run[t] if 6 <= run[t] <= 20 else -1)
    n = int(run[t])
    return Shot(t, [ch.box(t - n + 1, t, min(ch.lo[t - n + 1:t + 1]), max(ch.h[t - n + 1:t + 1]), "squeeze", accent=False)],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. squeeze(20) was true for {n} bars up to this one: the Bollinger bands "
                f"(20, 2) stayed inside the Keltner channel (20, 1.5), the range narrowing to {ch.px(min(ch.lo[t - n + 1:t + 1]))} "
                f"to {ch.px(max(ch.h[t - n + 1:t + 1]))}. The next bar's squeeze is off.",
                lines=[ch.series("bb_upper(close, 20, 2)"), ch.series("keltner_upper(20, 1.5)")],
                line_names=["Bollinger upper", "Keltner upper"], pre=n + 3)


@example("volatility-rank")
def _volatility_rank(ch: Chart) -> Shot:
    rk, gk = ch.series("pct_rank(gk_vol(24, 8760), 720)"), ch.series("gk_vol(24, 8760)")
    t = best(ch, ch.fires("pct_rank(gk_vol(24, 8760), 720) <= 20"), lambda t: -rk[t])
    hh, ll = max(ch.h[t - 23:t + 1]), min(ch.lo[t - 23:t + 1])
    return Shot(t, [ch.box(t - 23, t + 3, ll, hh, "24-bar box", accent=False), ch.text(t, ch.above(t), f"rank {rk[t]:.0f}")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The 24-bar Garman-Klass volatility is {gk[t]:.1f}% a year, lower than "
                f"{100 - rk[t]:.0f}% of the previous 720 bars (pct_rank = {rk[t]:.1f}, the strategy calls under 20 compressed). "
                f"The last 24 bars span {ch.px(ll)} to {ch.px(hh)}.", pre=24)


@example("zscore")
def _zscore(ch: Chart) -> Shot:
    z = ch.series("zscore(close, 50)")
    mean = pd.Series(ch.c).rolling(50).mean().to_numpy()
    sd = pd.Series(ch.c).rolling(50).std().to_numpy()
    t = best(ch, ch.fires("zscore(close, 50) < -2.5"), lambda t: -z[t])
    return Shot(t, [ch.text(t, ch.below(t), f"z {z[t]:.1f}")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The close of {ch.px(ch.c[t])} is {abs(z[t]):.2f} standard deviations under its "
                f"50-bar mean of {ch.px(mean[t])} (sd {ch.px(sd[t])}); crypto-capitulation-reversal asks for z below -2.5.",
                lines=[mean, mean - 2.5 * sd], line_names=["50-bar mean", "Mean minus 2.5 sd"])


def zigzag_zones(ch: Chart, expr: str, fn: hm.Zone, k: int) -> dict[int, tuple[tuple[tuple[int, float, int], ...], tuple[float, float]]]:
    """For every bar `expr` (harmonic_zone or abcd, n=5) fires on: the last k confirmed swings and the completion zone
    (bottom, top) they give, rebuilt with the same functions the detector uses."""
    snaps = zigzag(ch, 5)
    hit = ch.ev.eval_bool(expr).to_numpy()
    out = {}
    for t in np.flatnonzero(hit):
        zone = fn([(kind, px) for kind, px, _ in snaps[t]])
        if zone is None:
            raise AssertionError(f"no zone rebuilt for bar {t}")
        out[int(t)] = (snaps[t][-k:], zone)
    return out


def swing_marks(ch: Chart, sw: tuple[tuple[int, float, int], ...], names: str) -> list[dict[str, Any]]:
    """Letters outside each swing: above a high, below a low."""
    return [ch.text(p, px + (1 if kind > 0 else -1.2) * 0.5 * ch.atr[p], n) for (kind, px, p), n in zip(sw, names, strict=True)]


@example("harmonic", tf="4h", market="crypto_long")
def _harmonic(ch: Chart) -> Shot:
    zones = zigzag_zones(ch, "harmonic_zone('bull', 5)", hm._harmonic_fn(1), 4)
    hit = ch.ev.eval_bool("harmonic_zone('bull', 5)").to_numpy()
    def score(t: int) -> float:
        sw, (bot, top) = zones[t]
        if hit[t - 1] or t - sw[0][2] > 55 or t - sw[-1][2] < 6 or top - bot < 0.3 * ch.atr[t]:  # a real zone, not a single price
            return -1
        return min(abs(sw[i + 1][1] - sw[i][1]) for i in range(3)) / ch.atr[t] - 0.5 * (top - bot) / ch.atr[t]
    t = best(ch, np.array([t for t in zones if 60 <= t < len(ch.c) - 6]), score)
    sw, (bot, top) = zones[t]
    (_, x, xi), (_, a, ai), (_, b, bi), (_, c, ci) = sw
    names = ", ".join(p["name"] for p in hm.project(x, a, b, c) if p["side"] == 1)
    return Shot(t, [ch.line([(xi, x), (ai, a), (bi, b), (ci, c)], accent=True), *swing_marks(ch, sw, "XABC"),
                    ch.box(ci, t + 3, bot, top, "PRZ")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. Confirmed swings X {ch.px(x)}, A {ch.px(a)}, B {ch.px(b)}, C {ch.px(c)} "
                f"(from {ch.when(xi)}) still fit {names}; those patterns complete between {ch.px(bot)} and {ch.px(top)}. "
                f"This candle's low ({ch.px(ch.lo[t])}) entered that zone and it closed at {ch.px(ch.c[t])}.",
                pre=t - xi + 3)


@example("abcd")
def _abcd(ch: Chart) -> Shot:
    zones = zigzag_zones(ch, "abcd('bull', 5)", hm._abcd_fn(1), 3)
    hit = ch.ev.eval_bool("abcd('bull', 5)").to_numpy()
    def score(t: int) -> float:
        sw, _ = zones[t]
        if hit[t - 1] or t - sw[0][2] > 55 or t - sw[-1][2] < 4:
            return -1
        return (sw[0][1] - sw[1][1]) / ch.atr[t]
    t = best(ch, np.array([t for t in zones if 60 <= t < len(ch.c) - 6]), score)
    sw, (bot, top) = zones[t]
    (_, a, ai), (_, b, bi), (_, c, ci) = sw
    return Shot(t, [ch.line([(ai, a), (bi, b), (ci, c)], accent=True), *swing_marks(ch, sw, "ABC"), ch.box(ci, t + 3, bot, top, "D zone")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. A {ch.px(a)} to B {ch.px(b)} fell {ch.px(a - b)}; C at {ch.px(c)} retraced "
                f"{(c - b) / (a - b):.2f} of it. D completes where CD is 1.0 to 1.272 times AB: {ch.px(bot)} to {ch.px(top)}. "
                f"This candle's low ({ch.px(ch.lo[t])}) entered the zone.", pre=t - ai + 3)


@example("candlestick")
def _candlestick(ch: Chart) -> Shot:
    down = ch.c < ch.o
    def score(t: int) -> float:
        return (ch.c[t] - ch.o[t]) / ch.atr[t] + sum(down[t - 5:t]) if ch.c[t] > ch.o[t - 1] else -1
    t = best(ch, ch.fires("candle('engulfing_bull')"), score)
    return Shot(t, [ch.box(t - 1, t, min(ch.lo[t - 1:t + 1]), max(ch.h[t - 1:t + 1]), "engulfing", accent=True)],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. A down candle ({ch.px(ch.o[t - 1])} to {ch.px(ch.c[t - 1])}) after "
                f"{int(sum(down[t - 5:t]))} down closes in the last 5, then an up candle that opened at {ch.px(ch.o[t])} "
                f"and closed at {ch.px(ch.c[t])}, covering the whole body before it (candle('engulfing_bull')).")


@example("cmf", "IDX:BBRI", "1d", "stocks_long")
def _cmf(ch: Chart) -> Shot:
    cm = ch.series("cmf(20)")
    t = best(ch, ch.fires("crosses_above(cmf(20), 0)"), lambda t: cm[t] + (ch.c[t] - ch.c[t - 10]) / ch.atr[t] / 10)
    return Shot(t, [ch.text(t, ch.below(t), f"CMF {cm[t]:+.2f}")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. cmf(20) went from {cm[t - 1]:+.3f} to {cm[t]:+.3f}: over the last 20 sessions "
                f"the closes sat in the upper part of the daily range, weighted by volume. The close was {ch.px(ch.c[t])}. "
                f"idx-calm-uptrend asks for cmf(20) > 0.")


@example("consecutive-closes", "NASDAQ:NVDA", "1d", "stocks_long")
def _consecutive_closes(ch: Chart) -> Shot:
    dn = ch.c[1:] < ch.c[:-1]
    def run(t: int) -> bool:
        return bool(dn[t - 3:t].all())  # dn[i] is close[i + 1] < close[i]
    s200 = ch.series("sma(close, 200)")
    t = best(ch, np.array([t for t in ch.fires("falling(close, 3) and close > sma(close, 200)") if run(t)]),
             lambda t: (ch.c[t - 3] - ch.c[t]) / ch.atr[t])
    return Shot(t, [ch.line([(i, ch.c[i]) for i in range(t - 3, t + 1)], accent=True, width=2), ch.text(t, ch.below(t), "3 lower")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. Closes of {', '.join(ch.px(v) for v in ch.c[t - 3:t + 1])}: each lower than "
                f"the one before. falling(close, 3) tests the last close against the one 3 sessions earlier ({ch.px(ch.c[t - 3])}); "
                f"the close is still above its 200-day average ({ch.px(s200[t])}).")


@example("elliott-wave3", tf="4h", market="crypto_long")
def _elliott_wave3(ch: Chart) -> Shot:
    lo_b, lo_px, hi_b, hi_px, ok = fib_legs(ch, 5)
    sh = ch.series("swing_high(5)")
    inz = ch.series("in_fib_zone(0.5, 0.786, 5)") > 0
    def wave2(t: int) -> tuple[int, int] | None:  # (bar of the last in-zone close, bar of the wave-2 low)
        zs = [f for f in range(t - 14, t + 1) if inz[f]]
        if not zs or not ok[zs[-1]] or hi_px[zs[-1]] != sh[t]:
            return None
        f = zs[-1]
        return f, int(hi_b[f]) + 1 + int(np.argmin(ch.lo[int(hi_b[f]) + 1:t]))
    def score(t: int) -> float:
        w = wave2(t)
        if w is None or t - lo_b[w[0]] > 60:
            return -1
        return (hi_px[w[0]] - lo_px[w[0]]) / ch.atr[t]
    expr = "highest(in_fib_zone(0.5, 0.786, 5), 15) > 0 and bos_up(5) and close > ema(close, 200)"
    t = best(ch, ch.fires(expr, pre=40), score)
    f, w2 = wave2(t)  # type: ignore[misc]
    a, b, lo, hi = int(lo_b[f]), int(hi_b[f]), lo_px[f], hi_px[f]
    return Shot(t, [ch._shape("LineToolElliottImpulse", [(a, lo), (b, hi), (w2, ch.lo[w2]), (t, ch.h[t])],
                              {"linecolor": ACCENT, "color": ACCENT, "linewidth": 1, "linestyle": 0}),
                    ch.level(b, t + 3, hi, "wave 1 high")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. Wave 1 ran {ch.px(lo)} ({ch.when(a)}) to {ch.px(hi)} ({ch.when(b)}). Wave 2 "
                f"pulled back to a low of {ch.px(ch.lo[w2])} ({ch.when(w2)}); the close of {ch.px(ch.c[f])} on {ch.when(f)} had retraced "
                f"{(hi - ch.c[f]) / (hi - lo):.3f} of wave 1, inside 0.5 to 0.786. This candle closed at {ch.px(ch.c[t])}, above the wave 1 high and the 200-bar EMA "
                f"({ch.px(ch.series('ema(close, 200)')[t])}).", pre=t - a + 3)


@example("elliott-abc", "IDX:BBRI", "1d", "stocks_long")
def _elliott_abc(ch: Chart) -> Shot:
    expr = "abcd('bull', 5) and sma(close, 50) > sma(close, 200) and close > open"
    zones = zigzag_zones(ch, "abcd('bull', 5)", hm._abcd_fn(1), 3)
    ok = ch.ev.eval_bool(expr).to_numpy()
    def score(t: int) -> float:
        sw, _ = zones[t]
        return (sw[0][1] - sw[1][1]) / ch.atr[t] if t - sw[0][2] <= 55 and t - sw[-1][2] >= 3 else -1
    t = best(ch, np.array([t for t in zones if ok[t] and 60 <= t < len(ch.c) - 6]), score)
    sw, (bot, top) = zones[t]
    (_, a, ai), (_, b, bi), (_, c, ci) = sw
    return Shot(t, [ch._shape("LineToolElliottCorrection", [(ai, a), (bi, b), (ci, c), (t, ch.lo[t])],
                              {"linecolor": ACCENT, "color": ACCENT, "linewidth": 1, "linestyle": 0}),
                    ch.box(ci, t + 3, bot, top, "")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. A correction from {ch.px(a)} ({ch.when(ai)}) down to {ch.px(b)} (A), up to {ch.px(c)} (B), "
                f"then down again: C completes where it equals A, {ch.px(bot)} to {ch.px(top)}. The low of {ch.px(ch.lo[t])} entered the zone "
                f"and the day closed up ({ch.px(ch.o[t])} to {ch.px(ch.c[t])}) with the 50-day average above the 200-day.",
                pre=t - ai + 3)


@example("high-52w", "IDX:BBRI", "1d", "stocks_long")
def _high_52w(ch: Chart) -> Shot:
    yh = ch.series("prev(highest(close, 250), 1)")
    expr = "close > prev(highest(close, 250), 1) and sma(close, 50) > sma(close, 200)"
    def where(t: int) -> int:
        return t - 250 + int(np.argmax(ch.c[t - 250:t]))
    t = best(ch, ch.fires(expr, pre=60), lambda t: (ch.c[t] - yh[t]) / ch.atr[t] + (3 if t - where(t) <= 60 else 0))
    j = where(t)
    return Shot(t, [ch.level(max(j, t - 60), t + 3, yh[t], "250-day high", accent=True), ch.text(t, ch.below(t), "new high")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The close of {ch.px(ch.c[t])} is above the highest close of the previous 250 sessions "
                f"({ch.px(yh[t])}, set on {ch.when(j)}), with the 50-day average above the 200-day. idx-52w-high-hold buys this.",
                lines=[ch.series("sma(close, 50)"), ch.series("sma(close, 200)")], line_names=["SMA 50", "SMA 200"], pre=60)


@example("gap", "NASDAQ:GOOGL", "1d", "stocks_long")
def _gap(ch: Chart) -> Shot:
    gp = ch.series("(open / prev(close, 1) - 1) * 100")
    t = best(ch, ch.fires("(open / prev(close, 1) - 1) * 100 > 4 and rvol(20) > 3 and close > open"), lambda t: gp[t])
    return Shot(t, [ch.box(t - 1, t + 4, ch.c[t - 1], ch.o[t], "gap"), ch.text(t, ch.below(t), "held")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The day opened at {ch.px(ch.o[t])}, {gp[t]:.1f}% above the prior close of "
                f"{ch.px(ch.c[t - 1])}, on {ch.series('rvol(20)')[t]:.1f}x its 20-day volume, and closed at {ch.px(ch.c[t])}, above "
                f"its open: the gap held (nasdaq-gap-drift buys the next open).")


@example("daily-range", "COMEX:GC1!", "1h", "intraday")
def _daily_range(ch: Chart) -> Shot:
    idx = ch.df.index.tz_convert("UTC")
    days = pd.Series(idx.date)
    found = []
    for d in sorted(set(days)):
        prev = days == d - timedelta(days=1)
        flat = pd.Timestamp(datetime(d.year, d.month, d.day, 16, 58), tz="America/New_York")  # orders cancelled, trades closed
        cur = (days == d).to_numpy() & (idx < flat)
        if idx[0].date() >= d or prev.sum() < 20 or cur.sum() < 8 or d.weekday() > 3:
            continue
        pdh, pdl = ch.h[prev.to_numpy()].max(), ch.lo[prev.to_numpy()].min()
        ids = np.flatnonzero(cur)
        fill = next((i for i in ids if ch.h[i] >= pdh), None)
        if fill is None or ch.lo[fill] <= pdl or ids[0] < 30 or fill > ids[0] + 10:
            continue
        entry = max(pdh, ch.o[fill])
        target = entry + 2 * (entry - pdl)
        if ch.h[fill] >= target or ch.lo[fill] <= pdl:  # both inside the filling candle: its order is unknown
            continue
        end = next((i for i in ids if i > fill and (ch.h[i] >= target or ch.lo[i] <= pdl)), int(ids[-1]))
        how = "target" if ch.h[end] >= target else "stop" if ch.lo[end] <= pdl else "flat"
        if how != "flat" and ch.h[end] >= target and ch.lo[end] <= pdl:
            continue
        r = ((target if how == "target" else pdl if how == "stop" else ch.c[end]) - entry) / (entry - pdl)
        found.append(((how == "target", r > 0, end - fill <= 14), int(ids[0]), fill, end, how, r, float(pdh), float(pdl), float(entry), float(target)))
    if not found:
        raise LookupError("no breakout day in this window")
    _, d0, t, end, how, r, pdh, pdl, entry, target = max(found, key=lambda f: (f[0], f[2]))
    shown = min(end, t + 14)
    outcome = {"target": f"the 2R target was reached at {ch.when(end)}", "stop": f"the stop was hit at {ch.when(end)}",
               "flat": f"neither was reached and the trade closed at {ch.px(ch.c[end])} ({r:+.2f}R) at 16:58 New York"}[how]
    return Shot(t, [ch.level(d0, shown + 1, entry, "buy stop", accent=True), ch.level(d0, shown + 1, pdl, "sell stop", accent=False),
                    ch.level(t, shown + 1, target, "2R target", accent=True), ch.text(t, ch.below(t), "fill")],
                f"{ch.symbol} {ch.tf}, {ch.when(t)}. The previous UTC day ranged {ch.px(pdl)} to {ch.px(pdh)}. At 00:00 UTC the buy stop sat at "
                f"{ch.px(pdh)} and the sell stop at {ch.px(pdl)}. The long filled at {ch.px(entry)} (stop {ch.px(pdl)}, 2R target "
                f"{ch.px(target)}); {outcome}.", pre=t - d0 + 12, post=shown - t + 2)


def fit_labels(ch: Chart, shot: Shot, a: int, b: int) -> None:
    """The plot is ~190 px wide and labels are ~6 px per character: a line's label moves to the line's start (above
    it) and a text that would run off the right edge is shifted left so it fits."""
    px_bar = 190 / (b - a)
    extra = []
    for sh in shot.shapes:
        pr, pts = sh["props"], sh["points"]
        if sh["tool"] == "LineToolTrendLine" and pr.get("text"):
            extra.append(ch._shape("LineToolText", [(int(np.searchsorted(ch.t, pts[0]["t"])), pts[0]["price"] + 0.25 * ch.atr[shot.at])],
                                   {"text": pr.pop("text"), "color": pr["textcolor"], "fontsize": 11}))
        if sh["tool"] == "LineToolText":
            i = int(np.searchsorted(ch.t, pts[0]["t"]))
            over = i + len(pr["text"]) * 6 / px_bar - (b - 1)
            if over > 0:
                pts[0]["t"] = int(ch.t[max(a, i - int(np.ceil(over)))])
    shot.shapes.extend(extra)


# ── output ────────────────────────────────────────────────────────────────────────────────────────────────────
def render(cid: str, frames: dict[tuple[str, str, str], pd.DataFrame]) -> dict[str, Any]:
    symbol, tf, market, fn = BUILDERS[cid]
    key = (symbol, tf, market)
    if key not in frames:
        start, end = WINDOWS[market]
        frames[key] = load_ohlcv(symbol, tf, start, end)
    ch = Chart(symbol, tf, frames[key])
    shot = fn(ch)
    a, b = shot.at - max(shot.pre, 24), shot.at + shot.post + 1  # never narrower than 24 bars before the signal
    fit_labels(ch, shot, a, b)
    lo_t, hi_t = int(ch.t[a]), int(ch.t[min(b + 2, len(ch.t) - 1)])  # a few bars past the last candle is fine
    for sh in shot.shapes:
        if any(not lo_t <= q['t'] <= hi_t for q in sh['points']):
            raise ValueError(f"a {sh['tool']} point lies outside the {b - a} bar window")
    round_to = 2 if ch.c[shot.at] < 1000 else 1
    return {
        "symbol": symbol, "tf": tf, "caption": shot.caption, "at": int(ch.t[shot.at]),
        "candles": [{"t": int(ch.t[i]), "o": round(ch.o[i], round_to), "h": round(ch.h[i], round_to),
                     "l": round(ch.lo[i], round_to), "c": round(ch.c[i], round_to)} for i in range(a, b)],
        "lines": [[None if not np.isfinite(v) else round(float(v), round_to) for v in s[a:b]] for s in shot.lines[:2]],
        "line_names": shot.line_names[:2],
        "shapes": shot.shapes,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("concepts", nargs="*", help="concept ids (default: every builder)")
    args = ap.parse_args()
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    frames: dict[tuple[str, str, str], pd.DataFrame] = {}
    failed = []
    for cid in args.concepts or list(BUILDERS):
        if cid not in BUILDERS:
            sys.exit(f"no builder for '{cid}'. Builders: {', '.join(BUILDERS)}")
        try:
            out[cid] = render(cid, frames)
            print(f"{cid:20s} {out[cid]['symbol']} {out[cid]['tf']}  {out[cid]['caption'][:110]}")
        except Exception as e:  # noqa: BLE001  report every concept, then fail
            failed.append(cid)
            print(f"{cid:20s} FAILED: {type(e).__name__}: {e}")
    OUT.write_text(json.dumps(dict(sorted(out.items())), indent=1) + "\n", encoding="utf-8")
    if failed:
        sys.exit(f"{len(failed)} failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
