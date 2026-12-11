"""IDX round 13, workstream W3 (event families on daily bars): shared data, price-limit flags, simulator, metrics.

Rules are fixed in PREREG.md (same folder). Bars: the round 12 panel (Yahoo daily, split- and dividend-adjusted,
830 stocks of today's All IDX listing minus pump-reviewed stocks, 2009-01-01 .. 2026-11-27), read-only.
IHSG: `IDX:COMPOSITE` 1d from the app cache. Every rule reads closed bars only; fills follow PREREG.md.
"""
from __future__ import annotations

import pickle
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "data" / "results" / "research" / "idx_round13" / "w3_events"
PANEL = ROOT / "data" / "results" / "research" / "idx_round12" / "panel.pkl"
BUY_FEE, SELL_FEE = 0.0015, 0.0025          # config/markets.yaml idx.fees
LOT = 100
WINDOWS = {"design": ("2015-01-01", "2019-12-31"), "validation": ("2020-01-01", "2022-12-31"),
           "holdout": ("2023-01-01", "2026-11-27")}
DAY0 = pd.Timestamp("1970-01-01")


def dnum(s: str) -> int:
    return int((pd.Timestamp(s) - DAY0).days)


def dstr(d: int) -> str:
    return str((DAY0 + pd.Timedelta(days=int(d))).date())


def window_of(d: int) -> str | None:
    for w, (a, b) in WINDOWS.items():
        if dnum(a) <= d <= dnum(b):
            return w
    return None


def tick(p):
    """IDX tick by price band (edgewise.screener.hunt.idx_tick), vectorised."""
    p = np.asarray(p, float)
    return np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25)


# ── auto-rejection regimes (dated sources in PREREG.md) ─────────────────────
_ARB = [("2015-08-25", 10), ("2017-01-03", None), ("2020-03-10", 10), ("2020-03-13", 7), ("2023-06-05", 15),
        ("2023-09-04", None), ("2025-04-08", 15), ("2026-10-19", 7)]  # None = symmetric (ARB = ARA by band)
_ARB_D = np.array([dnum(a) for a, _ in _ARB])


def ara_pct(ref):
    ref = np.asarray(ref, float)
    return np.where(ref <= 200, 35.0, np.where(ref <= 5000, 25.0, 20.0))


def arb_pct(day, ref):
    day, ref = np.asarray(day), np.asarray(ref, float)
    k = np.searchsorted(_ARB_D, day, side="right") - 1          # -1 = before 2015-08-25: symmetric
    flat = np.array([np.nan] + [np.nan if v is None else v for _, v in _ARB])[k + 1]
    return np.where(np.isnan(flat), ara_pct(ref), flat)


def regime(day) -> str:
    v = arb_pct(np.array([day]), np.array([1000.0]))[0]
    return "symmetric" if v == 25 else f"arb{int(v)}"


# ── data ─────────────────────────────────────────────────────────────────────
@dataclass
class Stock:
    sym: str
    day: np.ndarray
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    v: np.ndarray
    atr: np.ndarray
    val20: np.ndarray
    elig: np.ndarray        # universe filter at this bar's close (PREREG: price, value, zero-volume, pump)
    lock_dn: np.ndarray     # close at the lower limit and at the day's low
    full_dn: np.ndarray     # whole bar at the lower limit (high = low = close)
    open_arb: np.ndarray    # opened at the lower limit
    open_ara: np.ndarray    # opened at the upper limit
    rawf: np.ndarray | None = None  # split factor to the price as it traded (adjusted x rawf), for the raw-tick check


def _atr(h, l, c, n=14):
    from edgewise.ta.indicators import atr
    return atr(pd.DataFrame({"high": h, "low": l, "close": c}), n).to_numpy(float)


def build_stock(sym: str, d: dict, min_value: float = 5e9) -> Stock:
    day = d["day"].astype(int)
    o, h, l, c, v = (np.asarray(d[k], float) for k in ("open", "high", "low", "close", "volume"))
    pc = np.r_[np.nan, c[:-1]]
    s = pd.Series
    val = c * v
    val20 = s(val).rolling(20, min_periods=20).mean().to_numpy()
    zero5 = s(v).rolling(5, min_periods=5).min().to_numpy() <= 0
    # batch pump rule (backtest.pumps.pump_expr, defaults from config/screener.yaml)
    dbl = s(c / s(l).rolling(20, min_periods=1).min()).ge(2).astype(float).rolling(20, min_periods=1).max().to_numpy() > 0
    big = s((c / pc - 1) >= 0.15).astype(float).rolling(10, min_periods=1).sum().to_numpy() >= 3
    elig = (c >= 50) & (val20 >= min_value) & ~zero5 & ~dbl & ~big
    tr = tick(pc) / pc
    arb_r = 1 - arb_pct(day, pc) / 100
    ara_r = 1 + ara_pct(pc) / 100
    r_c, r_o = c / pc, o / pc
    eps = 1e-4
    lock_dn = (r_c <= arb_r + tr + 0.001) & (r_c >= arb_r - 0.015) & (l >= c * (1 - eps))
    full_dn = lock_dn & (h <= c * (1 + eps))
    open_arb = (r_o <= arb_r + tr + 0.001) & (r_o >= arb_r - 0.015)
    open_ara = r_o >= ara_r - tr - 0.001
    for a in (lock_dn, full_dn, open_arb, open_ara):
        a[0] = False
    return Stock(sym, day, o, h, l, c, v, _atr(h, l, c), val20, elig, lock_dn, full_dn, open_arb, open_ara)


def load_panel() -> dict:
    return pickle.load(open(PANEL, "rb"))


def load_stocks(min_value: float = 5e9) -> dict[str, Stock]:
    cache = OUT / f"stocks_{int(min_value / 1e9)}bn.pkl"
    if cache.exists():
        return pickle.load(open(cache, "rb"))
    st = {k: build_stock(k, d, min_value) for k, d in load_panel().items() if len(d["day"]) > 30}
    pickle.dump(st, open(cache, "wb"))
    return st


def load_ihsg() -> pd.Series:
    cache = OUT / "ihsg.pkl"
    if cache.exists():
        return pickle.load(open(cache, "rb"))
    sys.path.insert(0, str(ROOT / "src"))
    from edgewise.data.market import load_ohlcv
    df = load_ohlcv("IDX:COMPOSITE", "1d", "2009-01-01", "2026-11-28")
    days = df.index.tz_convert(None).values.astype("datetime64[D]").astype(int)
    s = pd.Series(df["close"].to_numpy(float), index=days)
    s = s[s.index <= dnum("2026-11-27")]
    pickle.dump(s, open(cache, "wb"))
    return s


# ── raw-price ticks (sensitivity) ────────────────────────────────────────────
RAW_TICKS = False  # True: slippage ticks read on the split-unadjusted price (Yahoo split history, splits.json)


def attach_split_factors(stocks: dict) -> int:
    """rawf[i] = product of split ratios with ex-date after bar i (adjusted price x rawf = traded price, dividends aside)."""
    import json
    f = OUT / "splits.json"
    sp = json.load(open(f)) if f.exists() else {}
    n = 0
    for s, S in stocks.items():
        S.rawf = np.ones(len(S.c))
        for d, ratio in sp.get(s, []):
            if ratio and ratio > 0 and ratio != 1:
                S.rawf[S.day < dnum(d)] *= ratio
                n += 1
    return n


def _slip(S: "Stock", j: int, p: float, k: float) -> float:
    """Slippage as a fraction of p: k ticks of the band of the price as traded (RAW_TICKS) or as adjusted (engine)."""
    q = p * S.rawf[j] if RAW_TICKS and S.rawf is not None else p
    return k * float(tick(q)) / q


# ── simulator ────────────────────────────────────────────────────────────────
@dataclass
class Fill:
    ok: bool
    why: str = ""
    entry_day: int = 0
    exit_day: int = 0
    entry: float = 0.0
    exit: float = 0.0
    stop: float = 0.0
    r: float = 0.0
    pct: float = 0.0
    reason: str = ""
    bars: int = 0


def _sell_at_open(S: Stock, j: int, k_ticks: float):
    """A sell at bar j's open under the lower-limit rule: (fill price, bar) or None past the data."""
    n = len(S.c)
    while j < n:
        if S.full_dn[j]:
            j += 1
            continue
        if S.open_arb[j]:
            if S.lock_dn[j]:
                j += 1
                continue
            p = S.c[j]
            return p * (1 - _slip(S, j, p, k_ticks)), j, "open_at_lower_limit_sold_close"
        p = S.o[j]
        return p * (1 - _slip(S, j, p, k_ticks)), j, ""
    return None


def simulate(S: Stock, sig: int, *, entry: str = "next_open", entry_pos: int | None = None, hold: int | None = None,
             exit_close_pos: int | None = None, stop_atr: float = 2.5, k: float = 1.0, last_day: int | None = None,
             check_stop: bool = True) -> Fill:
    """One long trade on stock S.
    sig: bar index of the signal (closed bar). entry 'next_open' = fill at bar sig+1's open; 'close' = fill at bar
    `entry_pos`'s close (a market-on-close order in the pre-closing auction), stop from the ATR at entry_pos-1.
    Exit: `hold` = time exit at the open of bar (entry bar + hold) (engine `time_stop_bars`), or `exit_close_pos` = sell at
    that bar's close (market-on-close). Stop = entry fill - stop_atr x ATR(14) at the signal bar, intrabar, a gap fills at
    the open; sells obey the lower-limit rule (PREREG). k = cost multiplier (fees and ticks)."""
    n = len(S.c)
    last_day = last_day if last_day is not None else dnum(WINDOWS["holdout"][1])
    if entry == "next_open":
        e = sig + 1
        if e >= n:
            return Fill(False, "no_bar")
        if S.open_ara[e]:
            return Fill(False, "open_at_upper_limit")
        px = S.o[e] * (1 + _slip(S, e, S.o[e], k))
        atr = S.atr[sig]
        first_check = e
    else:
        e = entry_pos
        if e is None or e >= n:
            return Fill(False, "no_bar")
        px = S.c[e] * (1 + _slip(S, e, S.c[e], k))
        atr = S.atr[e - 1]
        first_check = e + 1
    if not np.isfinite(atr) or atr <= 0:
        return Fill(False, "no_atr")
    stop = px - stop_atr * atr
    if stop <= 0:
        stop = px * 0.01
    if hold is not None:
        xpos, xkind = e + hold, "open"
    else:
        xpos, xkind = exit_close_pos, "close"
    if xpos is None or xpos >= n or S.day[xpos] > last_day:
        return Fill(False, "exit_after_data")
    fill = None
    j = first_check
    while j <= xpos:
        if xkind == "open" and j == xpos:
            fill = _sell_at_open(S, j, k)
            if fill:
                fill = (*fill[:2], "time" + ("_" + fill[2] if fill[2] else ""))
            break
        if check_stop:
            if S.o[j] <= stop and j > e:
                f = _sell_at_open(S, j, k)
                fill = (*f[:2], "stop_gap") if f else None
                break
            if S.l[j] <= stop:
                p = min(stop, S.o[j]) if j > e else stop
                fill = (p * (1 - _slip(S, j, p, k)), j, "stop")
                break
        if xkind == "close" and j == xpos:
            if S.lock_dn[j]:
                f = _sell_at_open(S, j + 1, k)
                fill = (*f[:2], "close_locked_next_open") if f else None
            else:
                p = S.c[j]
                fill = (p * (1 - _slip(S, j, p, k)), j, "close")
            break
        j += 1
    if fill is None:
        p = S.c[-1]
        fill = (p, n - 1, "end_of_data")
    xp, xj, why = fill
    net = xp * (1 - k * SELL_FEE) - px * (1 + k * BUY_FEE)
    return Fill(True, "", int(S.day[e]), int(S.day[xj]), px, xp, stop, net / (px - stop),
                100 * (xp * (1 - k * SELL_FEE) / (px * (1 + k * BUY_FEE)) - 1), why, xj - e + 1)


# ── metrics ──────────────────────────────────────────────────────────────────
def boot_p5(df: pd.DataFrame, col: str = "r", B: int = 2000, seed: int = 7) -> float:
    """5th percentile of the mean, resampling entry days (day-clustered)."""
    if df.empty:
        return float("nan")
    g = df.groupby("entry_day")[col].agg(["sum", "count"])
    s, c = g["sum"].to_numpy(), g["count"].to_numpy()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(g), size=(B, len(g)))
    means = s[idx].sum(1) / c[idx].sum(1)
    return float(np.percentile(means, 5))


def pf(r) -> float:
    r = np.asarray(r, float)
    neg = -r[r < 0].sum()
    return float(r[r > 0].sum() / neg) if neg > 0 else float("inf")


def demo(df: pd.DataFrame) -> dict | None:
    sys.path.insert(0, str(ROOT / "src"))
    from edgewise.backtest import batch
    ts = [{"entry_time": int(a), "exit_time": int(b), "symbol": s, "entry": float(e), "stop": float(st), "pct": float(p)}
          for a, b, s, e, st, p in df[["entry_day", "exit_day", "sym", "entry", "stop", "pct"]].itertuples(index=False)]
    d = batch.demo_account(ts, 100_000_000, LOT, "idx")
    return None if d is None else {k: d[k] for k in ("return_pct", "max_drawdown_pct", "taken", "skipped")}


def summary(df: pd.DataFrame, years: float | None = None) -> dict:
    if df.empty:
        return {"trades": 0}
    r = df["r"].to_numpy()
    wins, losses = r[r > 0], r[r <= 0]
    be = (-losses.mean() / (wins.mean() - losses.mean())) if len(wins) and len(losses) else float("nan")
    out = {"trades": int(len(df)), "days": int(df["entry_day"].nunique()), "symbols": int(df["sym"].nunique()),
           "mean_r": round(float(r.mean()), 4), "win_pct": round(100 * float((r > 0).mean()), 1),
           "breakeven_win_pct": round(100 * float(be), 1) if np.isfinite(be) else None,
           "pf": round(pf(r), 3), "mean_net_pct": round(float(df["pct"].mean()), 3),
           "median_net_pct": round(float(df["pct"].median()), 3),
           "hit_3pct": round(100 * float((df["pct"] >= 3).mean()), 1),
           "boot_p5_r": round(boot_p5(df), 4), "mean_bars": round(float(df["bars"].mean()), 2)}
    if years:
        out["trades_per_year"] = round(len(df) / years, 1)
    return out


def without_best(df: pd.DataFrame, frac: float = 0.05) -> float:
    if df.empty:
        return float("nan")
    tot = df.groupby("sym")["r"].sum().sort_values(ascending=False)
    drop = set(tot.index[: max(1, int(np.ceil(frac * len(tot))))])
    rest = df[~df["sym"].isin(drop)]
    return round(float(rest["r"].mean()), 4) if len(rest) else float("nan")


def by_year(df: pd.DataFrame) -> list[dict]:
    if df.empty:
        return []
    y = df["entry_day"].map(lambda d: dstr(d)[:4])
    out = []
    for yr, g in df.groupby(y):
        out.append({"year": yr, "trades": len(g), "days": int(g["entry_day"].nunique()),
                    "mean_r": round(float(g["r"].mean()), 3), "win_pct": round(100 * float((g["r"] > 0).mean()), 1),
                    "mean_net_pct": round(float(g["pct"].mean()), 2)})
    return out


def drop_year_min(df: pd.DataFrame) -> float:
    """Lowest mean R after removing any one calendar year (the 'no single year carries it' check)."""
    y = df["entry_day"].map(lambda d: dstr(d)[:4])
    vals = [float(df.loc[y != yr, "r"].mean()) for yr in y.unique() if (y != yr).any()]
    return round(min(vals), 4) if vals else float("nan")


def years_in(w: str) -> float:
    a, b = WINDOWS[w]
    return (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25
