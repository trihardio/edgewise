# ruff: noqa  (research script, kept as the record of what was measured; results in out/candles.md)
"""What happens after each candlestick pattern of ta/candles.py? IDX daily (exchange summaries, liquid stocks)
and BTCUSDT 4h. Gross returns, no costs: this measures the pattern, it is not a strategy backtest.

Run: .venv/bin/python -W ignore scripts/research/ta_modules/m1_candles.py
Entry is the next bar's open (the pattern is only complete at its close). "Confirmed" follows the module's
conservative entry: the next bar must close beyond the pattern bar's high (bullish) or low (bearish); entry is then
the open after that. Each pattern is compared with bars in the same trend state that are NOT the pattern.
"""
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

from edgewise.brief import backtest, data, signals
from edgewise.data.market import load_ohlcv
from edgewise.ta import candles, indicators, zones

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
TREND = 10
REVERSAL_BULL = ["hammer", "inverted_hammer", "dragonfly_doji", "engulfing_bull", "piercing", "tweezer_bottom", "morning_star"]
REVERSAL_BEAR = ["hanging_man", "shooting_star", "gravestone_doji", "engulfing_bear", "dark_cloud", "tweezer_top", "evening_star"]
ORDER = REVERSAL_BULL + ["marubozu_bull", "three_white_soldiers"] + REVERSAL_BEAR + ["marubozu_bear", "three_black_crows", "doji", "spinning_top"]


def one(df: pd.DataFrame, extra: bool = False) -> pd.DataFrame:
    """Per-bar table for one instrument: pattern flags, trend state, forward returns."""
    o, h, lo, c = df["open"], df["high"], df["low"], df["close"]
    d = pd.DataFrame(index=df.index)
    found = candles.patterns(df, TREND)
    for n in ORDER:
        d[n] = found[n]().astype(bool)
    d["dn"] = c.shift(1) < c.shift(1 + TREND)
    d["up"] = c.shift(1) > c.shift(1 + TREND)
    for k in (1, 5, 10):
        d[f"r{k}"] = c.shift(-k) / o.shift(-1) - 1                # in at the next open, out at the close k bars on
        d[f"c{k}"] = c.shift(-k - 1) / o.shift(-2) - 1            # the same, one bar later (after the confirming bar)
    d["flat"] = o == c
    d["conf_bull"] = c.shift(-1) > h
    d["conf_bear"] = c.shift(-1) < lo
    if extra:
        d["near_sup"] = zones.near_support(df, 10, 0.15, 3).astype(bool)
        d["near_res"] = zones.near_resistance(df, 10, 0.15, 3).astype(bool)
        d["hi_vol"] = df["volume"] > df["volume"].rolling(20, min_periods=20).mean().shift(1)
    return d


def tstat(x: pd.Series) -> float:
    """t of the event mean with errors clustered by date (events on one day are not independent)."""
    x = x.dropna()
    if len(x) < 3:
        return float("nan")
    dev = (x - x.mean()).groupby(level=0).sum()
    se = np.sqrt((dev ** 2).sum()) / len(x)
    return float(x.mean() / se) if se > 0 else float("nan")


def excess(hit: pd.DataFrame, base: pd.DataFrame, col: str) -> pd.Series:
    """Each event's return minus the same day's mean over the comparison bars (their overall mean when that day has none)."""
    b = base[col].groupby(level=0).mean().reindex(hit.index.get_level_values(0)).to_numpy()
    return hit[col] - np.where(np.isnan(b), base[col].mean(), b)


def table(t: pd.DataFrame, label: str) -> list[str]:
    """One row per pattern. Excess = the pattern's return minus that of same-trend bars that are not the pattern."""
    rows = [f"### {label}", "",
            "| Pattern | Reading | Events | Per 1,000 bars | Next bar | 5 bars | 10 bars | 5-bar excess | t | Up after 5 | Same-trend bars up | Confirmed | Confirmed 5 bars | Confirmed excess | t |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    n_all = len(t)
    for n in ORDER:
        bias = candles.BIAS[n]
        word = "bullish" if bias > 0 else "bearish" if bias < 0 else "neutral"
        ctx = t["dn"] if n in REVERSAL_BULL else t["up"] if n in REVERSAL_BEAR else pd.Series(True, index=t.index)
        hit, base = t[t[n]], t[ctx & ~t[n]]
        if len(hit) < 30:
            rows.append(f"| {n} | {word} | {len(hit)} | {1000 * len(hit) / n_all:.2f} | too few | | | | | | | | | | |")
            continue
        ex = excess(hit, base, "r5")
        conf = "conf_bull" if bias >= 0 else "conf_bear"
        ch, cb = hit[hit[conf]], base[base[conf]]
        cex = excess(ch, cb, "c5")
        rows.append(
            f"| {n} | {word} | {len(hit):,} | {1000 * len(hit) / n_all:.2f} "
            f"| {100 * hit['r1'].mean():+.2f}% | {100 * hit['r5'].mean():+.2f}% | {100 * hit['r10'].mean():+.2f}% "
            f"| {100 * ex.mean():+.2f}% | {tstat(ex):+.1f} | {100 * (hit['r5'] > 0).mean():.1f}% | {100 * (base['r5'] > 0).mean():.1f}% "
            f"| {100 * len(ch) / len(hit):.0f}% | {100 * ch['c5'].mean():+.2f}% | {100 * cex.mean():+.2f}% | {tstat(cex):+.1f} |")
    return rows + [""]


def grouped(t: pd.DataFrame, names: list[str], ctx: str, flag: str, what: str, sign: int) -> str:
    """The reversal set as one group, split by a yes/no condition (at a level, on high volume)."""
    any_ = t[names].any(axis=1)
    base = t[t[ctx] & ~any_]
    out = []
    for val in (True, False):
        x = t[any_ & (t[flag] == val)]
        ex = excess(x, base, "r5")
        out.append(f"{len(x):,} | {100 * x['r5'].mean():+.2f}% | {100 * ex.mean():+.2f}% | {tstat(ex):+.1f} | {100 * (sign * x['r5'] > 0).mean():.1f}%")
    return f"| {what} | {out[0]} | {out[1]} |"


def idx() -> list[str]:
    p = data.panel()
    liq = signals.liquid_mask(p["raw_close"], p["raw_volume"], p["value"])
    keep = [s for s in p["close"].columns if liq[s].sum() >= 100]
    parts = []
    for s in keep:
        df = pd.DataFrame({k: p[k][s] for k in ("open", "high", "low", "close", "volume")}).dropna(subset=["open", "high", "low", "close"])
        if len(df) < 60:
            continue
        known = p["open_known"][s].reindex(df.index).fillna(False)
        df["open"] = df["open"].where(known)  # an open nobody published is no open: no pattern, no entry
        d = one(df, extra=True)
        d["price"] = p["raw_close"][s].reindex(df.index)
        d = d[liq[s].reindex(df.index).fillna(False) & (known.astype(int).rolling(3).min() == 1)]
        d["stock"] = s
        parts.append(d.set_index("stock", append=True))
    t = pd.concat(parts).dropna(subset=["r10", "c10"])
    dates = t.index.get_level_values(0)
    rows = [f"IDX daily, {dates.min().date()} to {dates.max().date()}, {t.index.get_level_values(1).nunique()} stocks that were liquid on at least 100 sessions, "
            f"{len(t):,} liquid stock-days. Source: the exchange's daily summaries, split-adjusted (`edgewise.brief.data.panel`). "
            f"Liquid = the brief's rule (median value traded over 20 sessions of Rp10bn or more, price Rp100 or more, traded on each of the last 5 sessions).", "",
            f"All liquid bars: mean 5-bar return {100 * t['r5'].mean():+.2f}%, up after 5 bars {100 * (t['r5'] > 0).mean():.1f}%. "
            f"After a 10-bar fall: {100 * t[t['dn']]['r5'].mean():+.2f}%, up {100 * (t[t['dn']]['r5'] > 0).mean():.1f}%. "
            f"After a 10-bar rise: {100 * t[t['up']]['r5'].mean():+.2f}%, up {100 * (t[t['up']]['r5'] > 0).mean():.1f}%.", ""]
    rows += table(t, "IDX daily, whole period")
    cut = pd.Timestamp(backtest.IS_END)
    rows += table(t[dates <= cut], f"IDX daily, first part (to {backtest.IS_END})")
    rows += table(t[dates > cut], f"IDX daily, second part (after {backtest.IS_END})")
    rows += ["### IDX daily: does a level or volume help? (the seven reversal patterns as one group, 5-bar return)", "",
             "| Group and split | Yes: events | mean | excess | t | went the pattern's way | No: events | mean | excess | t | went the pattern's way |",
             "|---|---|---|---|---|---|---|---|---|---|---|",
             grouped(t, REVERSAL_BULL, "dn", "near_sup", "Bullish reversal, at support (`near_support(10, 0.15, 3)`)", 1),
             grouped(t, REVERSAL_BULL, "dn", "hi_vol", "Bullish reversal, volume above its 20-bar average", 1),
             grouped(t, REVERSAL_BEAR, "up", "near_res", "Bearish reversal, at resistance (`near_resistance(10, 0.15, 3)`)", -1),
             grouped(t, REVERSAL_BEAR, "up", "hi_vol", "Bearish reversal, volume above its 20-bar average", -1), ""]
    # the tick grid makes small candles: how often is a liquid bar a doji, by price band?
    bands = [(0, 200, "under Rp200 (tick Rp1)"), (200, 500, "Rp200 to 500 (tick Rp2)"), (500, 2000, "Rp500 to 2,000 (tick Rp5)"),
             (2000, 5000, "Rp2,000 to 5,000 (tick Rp10)"), (5000, 1e12, "Rp5,000 and up (tick Rp25)")]
    rows += ["### IDX daily: doji share by price band (tick-size effect)", "", "| Price band | Liquid bars | Doji | Open = close exactly |", "|---|---|---|---|"]
    for a, b, name in bands:
        m = (t["price"] >= a) & (t["price"] < b)
        rows.append(f"| {name} | {int(m.sum()):,} | {100 * t['doji'][m].mean():.1f}% | {100 * t['flat'][m].mean():.1f}% |")
    return rows + [""]


def btc() -> list[str]:
    df = load_ohlcv("BINANCE:BTCUSDT", "4h", "2019-01-01", "2026-11-22")
    t = one(df).dropna(subset=["r10", "c10"])
    t["stock"] = "BTC"
    t = t.set_index("stock", append=True)
    d = t.index.get_level_values(0)
    return [f"BINANCE:BTCUSDT 4h, {d.min().date()} to {d.max().date()}, {len(t):,} bars. "
            f"All bars: mean 5-bar return {100 * t['r5'].mean():+.3f}%, up after 5 bars {100 * (t['r5'] > 0).mean():.1f}%. "
            f"t here treats each bar as independent.", ""] + table(t, "BTCUSDT 4h, whole period")


if __name__ == "__main__":
    rows = idx() + btc()
    (OUT / "candles.md").write_text("\n".join(rows) + "\n")
    print("\n".join(rows))
