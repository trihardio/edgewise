"""Zone and level detectors: order blocks, breaker blocks, supply/demand, support/resistance, SR flips, CISD, breakout retests,
swing-leg Fibonacci zones (golden pocket, 0.75), POI and AOI. Vault notes: vault/10-Strategies/Concepts/.

Lookahead rule (same as structure.py): the value at bar t uses bars <= t only. Zones are created at the bar where
they become known (a break, an impulse, a confirmed pivot) and can only be *touched* from the next bar on.
Most of these concepts have no single standard definition; each docstring states the rule Edgewise uses.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from edgewise.ta.indicators import atr
from edgewise.ta.structure import (
    _pivots,
    bos_down,
    bos_up,
    in_fvg_bear,
    in_fvg_bull,
    sweep_high,
    sweep_low,
    swing_high,
    swing_low,
)


def _arrays(df: pd.DataFrame):
    return (df["open"].to_numpy(float), df["high"].to_numpy(float), df["low"].to_numpy(float),
            df["close"].to_numpy(float), atr(df, 14).to_numpy(float))


def _series(values: np.ndarray, df: pd.DataFrame) -> pd.Series:
    return pd.Series(values, index=df.index)


# ── order blocks ────────────────────────────────────────────────────────────────────────────────────────────────
def _ob_candle(o: np.ndarray, c: np.ndarray, t: int, lookback: int, bull: bool) -> int:
    """Index of the last down-close (bull) or up-close (bear) candle within `lookback` bars before bar t, else -1."""
    for j in range(t - 1, max(-1, t - 1 - lookback), -1):
        if (c[j] < o[j]) if bull else (c[j] > o[j]):
            return j
    return -1


def _ob_scan(df: pd.DataFrame, n: int, lookback: int, max_age: int,
             bull: bool) -> tuple[np.ndarray, tuple[float, float] | None]:
    """The flag per bar, and the (low, high) of the block still valid on the last bar. Bullish OB: the last down-close candle within `lookback` bars before a bullish break of structure (bos_up).
    Zone = that candle's high..low, known at the break bar. True on bars after the break that trade into the zone
    and close inside or above it; a close through the far side (below the low) invalidates it. Mirror for bearish."""
    o, h, lo, c, _ = _arrays(df)
    brk = (bos_up(df, n) if bull else bos_down(df, n)).to_numpy()
    out = np.zeros(len(c), bool)
    top = bot = np.nan
    born = -1
    for t in range(len(c)):
        if born >= 0 and t > born:
            if bull:
                if c[t] < bot:
                    born = -1
                elif t - born <= max_age and lo[t] <= top and c[t] >= bot:
                    out[t] = True
            else:
                if c[t] > top:
                    born = -1
                elif t - born <= max_age and h[t] >= bot and c[t] <= top:
                    out[t] = True
        if brk[t] and (j := _ob_candle(o, c, t, lookback, bull)) >= 0:
            top, bot, born = h[j], lo[j], t
    return out, (float(bot), float(top)) if born >= 0 and len(c) - 1 - born <= max_age else None


def _order_block(df: pd.DataFrame, n: int, lookback: int, max_age: int, bull: bool) -> pd.Series:
    return _series(_ob_scan(df, n, lookback, max_age, bull)[0], df)


def ob_now(df: pd.DataFrame, bull: bool, n: int = 3, lookback: int = 10, max_age: int = 50) -> tuple[float, float] | None:
    """(low, high) of the order block in_ob_bull / in_ob_bear is watching on the last bar."""
    return _ob_scan(df, n, lookback, max_age, bull)[1]


def in_ob_bull(df: pd.DataFrame, n: int = 3, lookback: int = 10, max_age: int = 50) -> pd.Series:
    return _order_block(df, n, lookback, max_age, True)


def in_ob_bear(df: pd.DataFrame, n: int = 3, lookback: int = 10, max_age: int = 50) -> pd.Series:
    return _order_block(df, n, lookback, max_age, False)


# ── breaker blocks ──────────────────────────────────────────────────────────────────────────────────────────────
def _breaker_scan(df: pd.DataFrame, n: int, lookback: int, max_age: int, bull: bool) -> np.ndarray:
    """Bullish breaker: a bearish order block (as `in_ob_bear`: the last up candle within `lookback` bars before a
    bearish break of structure) that a bar then CLOSES above. The block failed, so its zone flips to support. True on
    later bars that trade back into the zone from above (low <= top) and close at or above its bottom, until a close
    below the bottom kills it or `max_age` bars pass. A block still unbroken `max_age` bars after its break is dropped.
    The flip is known at the closing bar and can only be touched from the next bar on. Mirror for the bearish breaker
    (a bullish block closed below, retested from below). shortcut: the textbook breaker also asks for a shift in
    structure after the flip; here the close through the block is the only test."""
    o, h, lo, c, _ = _arrays(df)
    brk = (bos_down(df, n) if bull else bos_up(df, n)).to_numpy()  # the block that fails is the opposite side's
    out = np.zeros(len(c), bool)
    top = bot = np.nan   # the block that may still fail
    born = -1
    ztop = zbot = np.nan  # the flipped zone
    flipped = -1
    for t in range(len(c)):
        if flipped >= 0 and t > flipped:
            if t - flipped > max_age or (c[t] < zbot if bull else c[t] > ztop):
                flipped = -1
            elif lo[t] <= ztop if bull else h[t] >= zbot:
                out[t] = True
        if born >= 0 and t > born:
            if t - born > max_age:
                born = -1
            elif c[t] > top if bull else c[t] < bot:
                ztop, zbot, flipped, born = top, bot, t, -1
        if brk[t] and (j := _ob_candle(o, c, t, lookback, not bull)) >= 0:
            top, bot, born = h[j], lo[j], t
    return out


def breaker_bull(df: pd.DataFrame, n: int = 3, lookback: int = 10, max_age: int = 50) -> pd.Series:
    return _series(_breaker_scan(df, n, lookback, max_age, True), df)


def breaker_bear(df: pd.DataFrame, n: int = 3, lookback: int = 10, max_age: int = 50) -> pd.Series:
    return _series(_breaker_scan(df, n, lookback, max_age, False), df)


# ── supply / demand ─────────────────────────────────────────────────────────────────────────────────────────────
def _supply_demand(df: pd.DataFrame, k: float, max_base: int, max_age: int, fresh: bool, bull: bool) -> pd.Series:
    """Demand: a base of 1..max_base small candles (body <= 0.5 × ATR14) left by an impulsive candle
    (body >= k × ATR14, closing beyond the base). Zone = base high (proximal) .. base low (distal), known at the
    impulse bar. True when a later bar trades into the zone; with fresh=True only the first touch counts. A close
    beyond the distal edge deletes the zone. Up to 5 zones are tracked. Supply mirrors it (drop-base pattern)."""
    o, h, lo, c, a = _arrays(df)
    body = np.abs(c - o)
    out = np.zeros(len(c), bool)
    zones: list[list] = []  # [proximal, distal, born, touched]
    for t in range(len(c)):
        keep = []
        for z in zones:
            prox, dist, born, touched = z
            if t - born > max_age or (c[t] < dist if bull else c[t] > dist):
                continue
            if t > born and (lo[t] <= prox if bull else h[t] >= prox):
                if not (fresh and touched):
                    out[t] = True
                z[3] = True
            keep.append(z)
        zones = keep[-5:]
        if np.isfinite(a[t]) and body[t] >= k * a[t] and ((c[t] > o[t]) if bull else (c[t] < o[t])):
            base = []
            j = t - 1
            while j >= 0 and len(base) < max_base and np.isfinite(a[j]) and body[j] <= 0.5 * a[j]:
                base.append(j)
                j -= 1
            if base:
                hi, low = max(h[i] for i in base), min(lo[i] for i in base)
                if bull and c[t] > hi:
                    zones.append([hi, low, t, False])
                elif not bull and c[t] < low:
                    zones.append([low, hi, t, False])
    return _series(out, df)


def in_demand(df: pd.DataFrame, k: float = 1.5, max_base: int = 3, max_age: int = 100, fresh: int = 1) -> pd.Series:
    return _supply_demand(df, k, int(max_base), int(max_age), bool(fresh), True)


def in_supply(df: pd.DataFrame, k: float = 1.5, max_base: int = 3, max_age: int = 100, fresh: int = 1) -> pd.Series:
    return _supply_demand(df, k, int(max_base), int(max_age), bool(fresh), False)


# ── support / resistance ───────────────────────────────────────────────────────────────────────────────────────
def _merge(levels: list[list[float]], p: float, tol: float) -> None:
    """Add a confirmed pivot price to the level list: join the nearest level within tol, else start a new one."""
    best = None
    for lv in levels:
        if abs(lv[0] - p) <= tol and (best is None or abs(lv[0] - p) < abs(best[0] - p)):
            best = lv
    if best is None:
        levels.append([p, 1.0])
        del levels[:-60]  # keep the 60 most recent levels
    else:
        best[0] = (best[0] * best[1] + p) / (best[1] + 1)
        best[1] += 1


def _sr_scan(df: pd.DataFrame, n: int, tol: float):
    """Yield (t, levels) with every swing high and low confirmed by bar t merged into price levels.
    A level's touch count = how many confirmed pivots (highs and lows, either role) formed within tol × ATR of it."""
    _, _, _, c, a = _arrays(df)
    ph = _pivots(df["high"], n, "high").to_numpy(float)
    pl = _pivots(df["low"], n, "low").to_numpy(float)
    levels: list[list[float]] = []
    for t in range(len(c)):
        width = tol * a[t] if np.isfinite(a[t]) else 0.0
        for p in (ph[t], pl[t]):
            if np.isfinite(p):
                _merge(levels, p, width)
        yield t, levels


def _sr_levels(df: pd.DataFrame, n: int, tol: float, touches: int):
    """Defaults (n=10, tol=0.15, touches=3) chosen on BTC 1h 2025: ~11% of bars near support, ~3% SR flips; looser
    settings put a "level" next to price on half of all bars. Nearest qualifying level at or below the close (support) and at or above it (resistance), per bar."""
    c = df["close"].to_numpy(float)
    sup = np.full(len(c), np.nan)
    res = np.full(len(c), np.nan)
    for t, levels in _sr_scan(df, n, tol):
        below = [lv[0] for lv in levels if lv[1] >= touches and lv[0] <= c[t]]
        above = [lv[0] for lv in levels if lv[1] >= touches and lv[0] >= c[t]]
        sup[t] = max(below) if below else np.nan
        res[t] = min(above) if above else np.nan
    return _series(sup, df), _series(res, df)


def sr_now(df: pd.DataFrame, n: int = 10, tol: float = 0.15, touches: int = 3) -> list[float]:
    """Every support / resistance price on the last bar (the levels support() and resistance() pick the nearest of)."""
    levels: list[list[float]] = []
    for _, levels in _sr_scan(df, n, tol):
        pass
    return [lv[0] for lv in levels if lv[1] >= touches]


def support(df: pd.DataFrame, n: int = 10, tol: float = 0.15, touches: int = 3) -> pd.Series:
    return _sr_levels(df, n, tol, touches)[0]


def resistance(df: pd.DataFrame, n: int = 10, tol: float = 0.15, touches: int = 3) -> pd.Series:
    return _sr_levels(df, n, tol, touches)[1]


def near_support(df: pd.DataFrame, n: int = 10, tol: float = 0.15, touches: int = 3) -> pd.Series:
    """Low trades within tol × ATR of a support level and the close holds above its lower edge."""
    sup, _ = _sr_levels(df, n, tol, touches)
    w = tol * atr(df, 14)
    return ((df["low"] <= sup + w) & (df["close"] >= sup - w)).fillna(False)


def near_resistance(df: pd.DataFrame, n: int = 10, tol: float = 0.15, touches: int = 3) -> pd.Series:
    _, res = _sr_levels(df, n, tol, touches)
    w = tol * atr(df, 14)
    return ((df["high"] >= res - w) & (df["close"] <= res + w)).fillna(False)


def _sr_flip(df: pd.DataFrame, n: int, tol: float, touches: int, within: int, bull: bool) -> pd.Series:
    """Bullish SR flip: a close crosses above a level with >= `touches` touches (old resistance), then within
    `within` bars price comes back to it (low within tol × ATR) and closes above it: old resistance holds as support.
    True on that first retest. A close back below the level minus tol × ATR cancels it. Mirror for bearish."""
    _, h, lo, c, a = _arrays(df)
    out = np.zeros(len(c), bool)
    broken: list[list[float]] = []  # [level, broke_at]
    for t, levels in _sr_scan(df, n, tol):
        w = tol * a[t] if np.isfinite(a[t]) else 0.0
        keep = []
        for lvl, at in broken:
            if t - at > within or (c[t] < lvl - w if bull else c[t] > lvl + w):
                continue
            if t > at and (lo[t] <= lvl + w and c[t] > lvl if bull else h[t] >= lvl - w and c[t] < lvl):
                out[t] = True
                continue
            keep.append([lvl, at])
        broken = keep
        if t > 0:
            for lvl, cnt in levels:
                if cnt >= touches and (c[t] > lvl >= c[t - 1] if bull else c[t] < lvl <= c[t - 1]):
                    broken.append([lvl, t])
    return _series(out, df)


def sr_flip_bull(df: pd.DataFrame, n: int = 10, tol: float = 0.15, touches: int = 3, within: int = 30) -> pd.Series:
    return _sr_flip(df, n, tol, touches, within, True)


def sr_flip_bear(df: pd.DataFrame, n: int = 10, tol: float = 0.15, touches: int = 3, within: int = 30) -> pd.Series:
    return _sr_flip(df, n, tol, touches, within, False)


# ── untested area after a breakout ──────────────────────────────────────────────────────────────────────────────
def _breakout_retest(df: pd.DataFrame, n: int, tol: float, within: int, bull: bool) -> pd.Series:
    """Bullish: a close breaks the last confirmed swing high (bos_up). The area just above that level stays
    'untested' while price is away from it; the first bar that comes back into it (low within tol × ATR of the
    level) and closes above the level fires. Price must first leave the area (one low above level + tol × ATR).
    A close below the level, or `within` bars passing, cancels. Mirror for bearish."""
    _, h, lo, c, a = _arrays(df)
    brk = (bos_up(df, n) if bull else bos_down(df, n)).to_numpy()
    lvl_s = (swing_high(df, n) if bull else swing_low(df, n)).to_numpy(float)
    out = np.zeros(len(c), bool)
    level = np.nan
    born = -1
    left = False
    for t in range(len(c)):
        w = tol * a[t] if np.isfinite(a[t]) else 0.0
        if born >= 0 and t > born:
            if t - born > within or (c[t] < level if bull else c[t] > level):
                born = -1
            elif not left:
                left = lo[t] > level + w if bull else h[t] < level - w
            elif (lo[t] <= level + w and c[t] >= level) if bull else (h[t] >= level - w and c[t] <= level):
                out[t] = True
                born = -1
        if brk[t] and np.isfinite(lvl_s[t]):
            level, born, left = lvl_s[t], t, False
    return _series(out, df)


def breakout_retest_bull(df: pd.DataFrame, n: int = 3, tol: float = 0.25, within: int = 50) -> pd.Series:
    return _breakout_retest(df, n, tol, within, True)


def breakout_retest_bear(df: pd.DataFrame, n: int = 3, tol: float = 0.25, within: int = 50) -> pd.Series:
    return _breakout_retest(df, n, tol, within, False)


# ── CISD (change in state of delivery) ─────────────────────────────────────────────────────────────────────────
def _cisd(df: pd.DataFrame, min_run: int, bull: bool) -> pd.Series:
    """Bullish CISD: take the most recent unbroken run of down-close candles (>= min_run long); its level is the OPEN
    of the first candle in that run. The first later candle that is not down-close and CLOSES above that level fires
    (a body close, not a wick). A newer down run replaces the level. Mirror for bearish with up-close runs.
    Third-party definition (LuxAlgo library, TradingView scripts); ICT's own wording varies."""
    o, _, _, c, _ = _arrays(df)
    out = np.zeros(len(c), bool)
    pending = np.nan
    run_open = np.nan
    run_len = 0
    for t in range(len(c)):
        against = c[t] < o[t] if bull else c[t] > o[t]
        if against:
            if run_len == 0:
                run_open = o[t]
            run_len += 1
            continue
        if run_len >= min_run:
            pending = run_open
        run_len = 0
        if np.isfinite(pending) and (c[t] > pending if bull else c[t] < pending):
            out[t] = True
            pending = np.nan
    return _series(out, df)


def cisd_bull(df: pd.DataFrame, min_run: int = 1) -> pd.Series:
    return _cisd(df, int(min_run), True)


def cisd_bear(df: pd.DataFrame, min_run: int = 1) -> pd.Series:
    return _cisd(df, int(min_run), False)


# ── Fibonacci on the last confirmed swing leg ───────────────────────────────────────────────────────────────────
def fib_retrace(df: pd.DataFrame, n: int = 5, direction: str = "up") -> pd.Series:
    """How far price has retraced the last confirmed swing leg: 0 = at the leg's end, 1 = back at its start.
    direction='up': leg = last confirmed swing low -> the swing high confirmed after it; retrace = (high - close) / leg.
    direction='down': leg = swing high -> later swing low; retrace = (close - low) / leg. NaN when the last two
    confirmed pivots are not in that order. Unlike `fib()` (rolling n-bar range), this follows real swing points."""
    ph = _pivots(df["high"], n, "high")
    pl = _pivots(df["low"], n, "low")
    pos = pd.Series(np.arange(len(df), dtype=float), index=df.index)
    ih, il = pos.where(ph.notna()).ffill(), pos.where(pl.notna()).ffill()
    hi, lo = ph.ffill(), pl.ffill()
    leg = hi - lo
    if direction == "up":
        r = (hi - df["close"]) / leg
        ok = il < ih
    else:
        r = (df["close"] - lo) / leg
        ok = ih < il
    return r.where(ok & (leg > 0))


def in_fib_zone(df: pd.DataFrame, lo: float, hi: float, n: int = 5, direction: str = "up") -> pd.Series:
    r = fib_retrace(df, n, direction)
    return ((r >= lo) & (r <= hi)).fillna(False)


def golden_zone(df: pd.DataFrame, n: int = 5, direction: str = "up") -> pd.Series:
    """Golden pocket: 0.618-0.65 retracement of the last swing leg (LuxAlgo, CoinGecko). Some traders say 'golden
    zone' for 0.5-0.618; use in_fib_zone(0.5, 0.618) for that reading."""
    return in_fib_zone(df, 0.618, 0.65, n, direction)


def fib75(df: pd.DataFrame, n: int = 5, direction: str = "up", width: float = 0.025) -> pd.Series:
    """The 0.75 retracement area of the last swing leg: 0.75 ± width (default 0.725-0.775), a deep-discount entry
    inside ICT's OTE band (0.62-0.79)."""
    return in_fib_zone(df, 0.75 - width, 0.75 + width, n, direction)


# ── POI / AOI (composites) ─────────────────────────────────────────────────────────────────────────────────────
def poi_bull(df: pd.DataFrame, n: int = 3, sweep: int = 0) -> pd.Series:
    """Point of interest (SMC): price inside a bullish order block, a bullish FVG or a fresh demand zone.
    sweep > 0 also requires a sell-side liquidity sweep within the last `sweep` bars (a stricter school)."""
    hit = in_ob_bull(df, n) | in_fvg_bull(df, 20) | in_demand(df)
    if sweep:
        hit &= sweep_low(df, n).astype(float).rolling(int(sweep), min_periods=1).max().astype(bool)
    return hit


def poi_bear(df: pd.DataFrame, n: int = 3, sweep: int = 0) -> pd.Series:
    hit = in_ob_bear(df, n) | in_fvg_bear(df, 20) | in_supply(df)
    if sweep:
        hit &= sweep_high(df, n).astype(float).rolling(int(sweep), min_periods=1).max().astype(bool)
    return hit


def aoi_bull(df: pd.DataFrame, n: int = 20, tol: float = 0.5, touches: int = 4) -> pd.Series:
    """Area of interest (Edgewise convention): a broad support area, i.e. a level built from larger swings
    (n=20) with >= 4 touches and a wider band (0.5 × ATR); on BTC 1h 2025 it is true on ~10% of bars. Sources often use POI and AOI interchangeably;
    here AOI is the wider, multi-touch area and POI the precise entry zone inside or near it."""
    return near_support(df, n, tol, touches)


def aoi_bear(df: pd.DataFrame, n: int = 20, tol: float = 0.5, touches: int = 4) -> pd.Series:
    return near_resistance(df, n, tol, touches)
