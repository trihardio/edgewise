# ruff: noqa  (research script, kept as the record of what was measured; results in out/lines_pivots.md)
"""Trend lines, classical pivot levels and ATR bands on IDX daily (liquid stocks) and BTCUSDT 1d.

Run: .venv/bin/python -W ignore scripts/research/ta_modules/m3_lines_pivots.py
Trend line: ta/lines.trendline (last two confirmed 5-bar swings). The event is the first bar that comes back to the
line (within 0.25 ATR) after the line exists, which is the "third touch" the module calls the entry. Held = the bar
closes on the line's side; broke = it closes through. Entry for the returns is the next open.
Pivots: yesterday's high, low and close give today's P, R1, S1, R2, S2. A level "rejects" when the day trades at it
and closes back on the side it came from. Each level is compared with two dummy levels a quarter of yesterday's range
nearer and further: if the formula marks a special price, its rejection rate should stand above the line between them.
"""
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

from edgewise.brief import data, signals
from edgewise.data.market import load_ohlcv
from edgewise.ta import indicators, lines

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
BAND = 0.25


def line_events(df: pd.DataFrame, ok: pd.Series) -> pd.DataFrame:
    o, h, lo, c = df["open"], df["high"], df["low"], df["close"]
    atr = indicators.atr(df, 14).shift(1)
    r5, r10 = c.shift(-5) / o.shift(-1) - 1, c.shift(-10) / o.shift(-1) - 1
    out = []
    for side in ("up", "down"):
        ln = lines.trendline(df, side, 5)
        new = ln.notna() & ((ln - ln.shift(1)).round(6) != (ln.shift(1) - ln.shift(2)).round(6))  # slope changed: a new line
        gid = new.cumsum().where(ln.notna())
        near = (lo <= ln + BAND * atr) if side == "up" else (h >= ln - BAND * atr)
        away = (lo.shift(1) > ln.shift(1) + BAND * atr.shift(1)) if side == "up" else (h.shift(1) < ln.shift(1) - BAND * atr.shift(1))
        touch = near & away & ln.notna()
        first = touch & (touch.groupby(gid).cumsum() == 1)
        held = (c >= ln) if side == "up" else (c <= ln)
        e = pd.DataFrame({"side": side, "held": held, "r5": r5, "r10": r10})[first & ok]
        out.append(e)
    return pd.concat(out)


def pivot_rows(df: pd.DataFrame, ok: pd.Series) -> pd.DataFrame:
    o, h, lo, c = df["open"], df["high"], df["low"], df["close"]
    ph, pl, pc = h.shift(1), lo.shift(1), c.shift(1)
    p = (ph + pl + pc) / 3
    rng = ph - pl
    d = pd.DataFrame({"o": o, "h": h, "l": lo, "c": c, "pc": pc, "rng": rng, "p": p, "r1": 2 * p - pl, "s1": 2 * p - ph,
                      "r2": p + rng, "s2": p - rng, "atr": indicators.atr(df, 14).shift(1)})
    return d[ok & (rng > 0)].dropna()


def reject(d: pd.DataFrame, level: pd.Series, above: bool) -> tuple[int, float]:
    """Days that open on the near side, trade at the level, and close back on the near side."""
    if above:
        t = (d["o"] < level) & (d["h"] >= level)
        back = d["c"] < level
    else:
        t = (d["o"] > level) & (d["l"] <= level)
        back = d["c"] > level
    return int(t.sum()), float(back[t].mean()) if t.sum() else float("nan")


def pivot_report(d: pd.DataFrame, title: str) -> list[str]:
    rows = [f"### {title}", "", f"{len(d):,} days.", "",
            "| Level | Day trades at it | Of those, closes back (rejects) | Dummy level a quarter-range nearer | Dummy a quarter-range further | Level minus the dummies' average |",
            "|---|---|---|---|---|---|"]
    q = 0.25 * d["rng"]
    for name, above in (("r1", True), ("r2", True), ("s1", False), ("s2", False)):
        n, rate = reject(d, d[name], above)
        _, near = reject(d, d[name] - q if above else d[name] + q, above)
        _, far = reject(d, d[name] + q if above else d[name] - q, above)
        rows.append(f"| {name.upper()} | {100 * n / len(d):.1f}% of days | {100 * rate:.1f}% | {100 * near:.1f}% | {100 * far:.1f}% | {100 * (rate - (near + far) / 2):+.1f} points |")
    inside1 = ((d["h"] <= d["r1"]) & (d["l"] >= d["s1"])).mean()
    inside2 = ((d["h"] <= d["r2"]) & (d["l"] >= d["s2"])).mean()
    rows += ["", f"Whole day inside S1 to R1: {100 * inside1:.1f}% of days. Inside S2 to R2: {100 * inside2:.1f}%. "
                 f"Close above the pivot P: {100 * (d['c'] > d['p']).mean():.1f}%; when the open is above P: {100 * (d['c'] > d['p'])[d['o'] > d['p']].mean():.1f}%.", "",
             "| ATR band around yesterday's close | Close stays inside | Whole day (high and low) stays inside |", "|---|---|---|"]
    for k in (1.0, 1.5, 2.0):
        up, dn = d["pc"] + k * d["atr"], d["pc"] - k * d["atr"]
        rows.append(f"| close ± {k} × ATR(14) | {100 * ((d['c'] <= up) & (d['c'] >= dn)).mean():.1f}% | {100 * ((d['h'] <= up) & (d['l'] >= dn)).mean():.1f}% |")
    return rows + [""]


def tstat(x: pd.Series) -> float:
    dev = (x - x.mean()).groupby(level=0).sum()
    se = np.sqrt((dev ** 2).sum()) / len(x)
    return float(x.mean() / se) if se > 0 else float("nan")


if __name__ == "__main__":
    p = data.panel()
    liq = signals.liquid_mask(p["raw_close"], p["raw_volume"], p["value"])
    ev, piv, base = [], [], []
    for s in p["close"].columns:
        if liq[s].sum() < 100:
            continue
        df = pd.DataFrame({k: p[k][s] for k in ("open", "high", "low", "close")}).dropna()
        if len(df) < 120:
            continue
        known = p["open_known"][s].reindex(df.index).fillna(False)
        ok = liq[s].reindex(df.index).fillna(False) & known & known.shift(-1, fill_value=False)
        ev.append(line_events(df, ok))
        piv.append(pivot_rows(df, ok))
        base.append(pd.DataFrame({"r5": df["close"].shift(-5) / df["open"].shift(-1) - 1,
                                  "r10": df["close"].shift(-10) / df["open"].shift(-1) - 1})[ok])
    e, b = pd.concat(ev).dropna(), pd.concat(base).dropna()
    day = b.groupby(level=0).mean()
    rows = [f"IDX daily, {p['close'].index[0].date()} to {p['close'].index[-1].date()}, liquid stock-days with a published open. "
            f"All such bars: mean 5-bar return {100 * b['r5'].mean():+.2f}%, up after 5 bars {100 * (b['r5'] > 0).mean():.1f}%.", "",
            "### Trend lines: the first return to the line (IDX daily)", "",
            "| Line | The bar | Events | 5 bars | 5-bar excess over that day's liquid bars | t | 10-bar excess | t | Up after 5 |",
            "|---|---|---|---|---|---|---|---|---|"]
    for side, nm in (("up", "Rising line under price (support)"), ("down", "Falling line over price (resistance)")):
        for held, word in ((True, "closes on its side (held)"), (False, "closes through (broke)")):
            x = e[(e["side"] == side) & (e["held"] == held)]
            ex5 = x["r5"] - day["r5"].reindex(x.index).to_numpy()
            ex10 = x["r10"] - day["r10"].reindex(x.index).to_numpy()
            rows.append(f"| {nm} | {word} | {len(x):,} | {100 * x['r5'].mean():+.2f}% | {100 * ex5.mean():+.2f}% | {tstat(ex5):+.1f} | {100 * ex10.mean():+.2f}% | {tstat(ex10):+.1f} | {100 * (x['r5'] > 0).mean():.1f}% |")
    for side in ("up", "down"):
        x = e[e["side"] == side]
        rows.append(f"\nFirst return to a {'rising' if side == 'up' else 'falling'} line: {100 * x['held'].mean():.1f}% of {len(x):,} bars closed on the line's side.")
    rows.append("")
    rows += pivot_report(pd.concat(piv), "Classical pivots and ATR bands: IDX daily, liquid stocks")
    btc = load_ohlcv("BINANCE:BTCUSDT", "1d", "2019-01-01", "2026-11-22")
    rows += pivot_report(pivot_rows(btc, pd.Series(True, index=btc.index)), f"Classical pivots and ATR bands: BINANCE:BTCUSDT 1d, {btc.index[0].date()} to {btc.index[-1].date()}")
    (OUT / "lines_pivots.md").write_text("\n".join(rows) + "\n")
    print("\n".join(rows))
