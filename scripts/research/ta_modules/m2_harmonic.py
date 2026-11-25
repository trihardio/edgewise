# ruff: noqa  (research script, kept as the record of what was measured; results in out/harmonic.md)
"""Do harmonic ratios mark where price turns? IDX daily (liquid stocks) and BTCUSDT 4h and 1d.

Run: .venv/bin/python -W ignore scripts/research/ta_modules/m2_harmonic.py
No lookahead: swings are 5-bar fractals, used only once confirmed. When the fourth swing (C) of an X-A-B-C sequence
is confirmed, every completion level D is projected. An event is the first later bar that trades at D, before any new
swing is confirmed and within 60 bars. The entry is D itself (the bar's open if it gapped through).

The test: a level counts as "pattern" when ta/harmonic.project() lists a pattern completing there (ratios within 8%),
otherwise the same level on the same kind of structure is the comparison ("no pattern"). If the ratio rules carry
information, price should turn at "pattern" levels more often than at "no pattern" levels.
Outcome: from the entry, which comes first within 20 bars, 2 ATR in the pattern's direction or 2 ATR against it
(a bar that reaches both counts as against); and the signed move after 10 bars.
"""
import warnings
from collections import Counter
from pathlib import Path

warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

from edgewise.brief import data, signals
from edgewise.data.market import load_ohlcv
from edgewise.ta import harmonic, indicators
from edgewise.ta.structure import _pivots

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
N, WAIT, HOLD, K = 5, 60, 20, 2.0
XA_LEVELS = (0.786, 0.886, 1.13, 1.27, 1.618)


def swings(df: pd.DataFrame) -> list[tuple[int, int, float, str]]:
    """(bar confirmed, bar of the swing, price, 'H' or 'L') in the order they become known."""
    ph = _pivots(df["high"], N, "high").to_numpy()
    pl = _pivots(df["low"], N, "low").to_numpy()
    ev = [(t, t - N, float(ph[t]), "H") for t in np.flatnonzero(~np.isnan(ph))]
    ev += [(t, t - N, float(pl[t]), "L") for t in np.flatnonzero(~np.isnan(pl))]
    return sorted(ev, key=lambda e: (e[0], e[1]))


def events(df: pd.DataFrame, ok: np.ndarray) -> tuple[list[dict], Counter]:
    o, h, lo, c = (df[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close"))
    atr = indicators.atr(df, 14).to_numpy()
    n = len(c)
    ev = swings(df)
    zz: list[tuple[int, float, str]] = []
    out: list[dict] = []
    names: Counter = Counter()
    for q, (t0, j, price, kind) in enumerate(ev):
        if zz and zz[-1][2] == kind:  # two highs (or lows) in a row: the more extreme one stays
            if (kind == "H" and price >= zz[-1][1]) or (kind == "L" and price <= zz[-1][1]):
                zz[-1] = (j, price, kind)
            else:
                continue
        else:
            zz.append((j, price, kind))
            if len(zz) >= 5:  # a new fifth swing: what would hindsight call the last five?
                names[harmonic.classify([p[1] for p in zz[-5:]])["name"] or "none"] += 1
        if len(zz) < 4:
            continue
        (_, x, _), (_, a, _), (_, b, _), (jc, cc, _) = zz[-4:]
        r = harmonic.ratios(x, a, b, cc)
        if not r or min(r.values()) <= 0:
            continue
        side = 1 if a > x else -1
        fit = {round(p["d"], 6): p["name"] for p in harmonic.project(x, a, b, cc)}
        levels = [("XA %.3f" % k, a - k * (a - x)) for k in XA_LEVELS]
        if r["XC"] > 1:
            levels.append(("XC 0.786", cc - 0.786 * (cc - x)))
        if r["XB"] > 1 and r["AC"] > 1:
            levels.append(("BC 0.500", cc - 0.5 * (cc - b)))
        end = min(n - 1, t0 + WAIT, ev[q + 1][0] - 1 if q + 1 < len(ev) else n - 1)  # until the next swing is known
        for label, d in levels:
            if d <= 0 or (cc - d) * side <= 0:
                continue
            seen = lo[jc + 1:t0 + 1].min() <= d if side > 0 else h[jc + 1:t0 + 1].max() >= d
            if seen or t0 + 1 > end:
                continue  # the level traded before the fourth swing could be known
            win = np.flatnonzero((lo[t0 + 1:end + 1] <= d) if side > 0 else (h[t0 + 1:end + 1] >= d))
            if not len(win):
                continue
            e = t0 + 1 + int(win[0])
            if e + HOLD >= n or not ok[e] or not np.isfinite(atr[e - 1]):
                continue
            fill = min(o[e], d) if side > 0 else max(o[e], d)
            up, dn = fill + K * atr[e - 1], fill - K * atr[e - 1]
            res = "none"
            for m in range(e, e + HOLD + 1):  # the entry bar counts only against (order inside it is unknown)
                bad = lo[m] <= dn if side > 0 else h[m] >= up
                good = m > e and (h[m] >= up if side > 0 else lo[m] <= dn)
                if bad:
                    res = "against"
                    break
                if good:
                    res = "with"
                    break
            out.append({"level": label, "pattern": fit.get(round(d, 6)), "side": side, "res": res,
                        "move10": side * (c[e + 10] / fill - 1), "date": df.index[e]})
    return out, names


def report(ev: list[dict], names: Counter, title: str, cut: pd.Timestamp | None = None) -> list[str]:
    t = pd.DataFrame(ev)
    rows = [f"### {title}", ""]
    tot = sum(names.values())
    named = tot - names["none"]
    rows += [f"Hindsight naming: of {tot:,} five-swing sequences, {named:,} ({100 * named / tot:.1f}%) fit one of the nine patterns within 8%: "
             + ", ".join(f"{k} {v}" for k, v in names.most_common() if k != "none") + ".", "",
             "| Level touched | Group | Events | Turned first (2 ATR with, of those decided) | Undecided in 20 bars | Mean move after 10 bars |",
             "|---|---|---|---|---|---|"]

    def line(label: str, group: str, x: pd.DataFrame) -> str:
        dec = x[x["res"] != "none"]
        if len(x) < 30:
            return f"| {label} | {group} | {len(x)} | too few | | |"
        return (f"| {label} | {group} | {len(x):,} | {100 * (dec['res'] == 'with').mean():.1f}% | {100 * (x['res'] == 'none').mean():.0f}% "
                f"| {100 * x['move10'].mean():+.2f}% |")

    for lv in sorted(t["level"].unique()):
        x = t[t["level"] == lv]
        rows.append(line(lv, "pattern fits", x[x["pattern"].notna()]))
        rows.append(line(lv, "no pattern", x[x["pattern"].isna()]))
    rows += ["", "| By pattern (at its own level) | Events | Turned first | Undecided | Mean move after 10 bars |", "|---|---|---|---|---|"]
    for name in harmonic.SPECS:
        x = t[t["pattern"] == name]
        if len(x) >= 30:
            dec = x[x["res"] != "none"]
            rows.append(f"| {name} | {len(x):,} | {100 * (dec['res'] == 'with').mean():.1f}% | {100 * (x['res'] == 'none').mean():.0f}% | {100 * x['move10'].mean():+.2f}% |")
        else:
            rows.append(f"| {name} | {len(x)} | too few | | |")
    a, b = t[t["pattern"].notna()], t[t["pattern"].isna()]
    for nm, x in (("All pattern levels", a), ("All no-pattern levels", b)):
        dec = x[x["res"] != "none"]
        rows.append(f"| **{nm}** | {len(x):,} | {100 * (dec['res'] == 'with').mean():.1f}% | {100 * (x['res'] == 'none').mean():.0f}% | {100 * x['move10'].mean():+.2f}% |")
    for sd, nm in ((1, "bullish (D is a low)"), (-1, "bearish (D is a high)")):
        for grp, x in (("pattern", a[a["side"] == sd]), ("no pattern", b[b["side"] == sd])):
            dec = x[x["res"] != "none"]
            rows.append(f"| {nm}, {grp} | {len(x):,} | {100 * (dec['res'] == 'with').mean():.1f}% | {100 * (x['res'] == 'none').mean():.0f}% | {100 * x['move10'].mean():+.2f}% |")
    def gap(x: pd.DataFrame, y: pd.DataFrame) -> tuple[float, float, int, int]:
        """Difference in the share that turned first, with errors clustered by date (same-day events move together)."""
        dx, dy = x[x["res"] != "none"], y[y["res"] != "none"]
        if len(dx) < 5 or len(dy) < 5:
            return float("nan"), float("nan"), len(dx), len(dy)
        var = 0.0
        for d_ in (dx, dy):
            w = (d_["res"] == "with").astype(float)
            dev = (w - w.mean()).groupby(d_["date"]).sum()
            var += float((dev ** 2).sum()) / len(d_) ** 2
        return float((dx["res"] == "with").mean() - (dy["res"] == "with").mean()), float(np.sqrt(var)), len(dx), len(dy)

    g, se, na, nb = gap(a, b)
    rows += ["", f"Pattern minus no-pattern, share that turned first: {100 * g:+.1f} points, standard error {100 * se:.1f} (clustered by date), "
                 f"from {na:,} and {nb:,} decided events."]
    if cut is not None:
        for nm, m in ((f"to {cut.date()}", t["date"] <= cut), (f"after {cut.date()}", t["date"] > cut)):
            g, se, na, nb = gap(a[m.reindex(a.index)], b[m.reindex(b.index)])
            rows.append(f"- {nm}: {100 * g:+.1f} points, standard error {100 * se:.1f}, from {na:,} and {nb:,} decided events.")
    rows.append("")
    return rows


if __name__ == "__main__":
    rows = ["Swings: 5-bar fractals, confirmed 5 bars later. Tolerance 8%. Wait up to 60 bars for the level, hold 20, 2 ATR(14) each way.", ""]
    p = data.panel()
    liq = signals.liquid_mask(p["raw_close"], p["raw_volume"], p["value"])
    ev, names, used = [], Counter(), 0
    for s in p["close"].columns:
        if liq[s].sum() < 100:
            continue
        df = pd.DataFrame({k: p[k][s] for k in ("open", "high", "low", "close")}).dropna()
        if len(df) < 120:
            continue
        ok = (liq[s].reindex(df.index).fillna(False) & p["open_known"][s].reindex(df.index).fillna(False)).to_numpy()
        e, nm = events(df, ok)
        ev += e
        names += nm
        used += 1
    rows += report(ev, names, f"IDX daily, {p['close'].index[0].date()} to {p['close'].index[-1].date()}, {used} stocks (events on liquid days only)", pd.Timestamp("2025-05-31"))
    for tf in ("4h", "1d"):
        df = load_ohlcv("BINANCE:BTCUSDT", tf, "2019-01-01", "2026-11-22")
        e, nm = events(df, np.ones(len(df), bool))
        rows += report(e, nm, f"BINANCE:BTCUSDT {tf}, {df.index[0].date()} to {df.index[-1].date()}, {len(df):,} bars")
    (OUT / "harmonic.md").write_text("\n".join(rows) + "\n")
    print("\n".join(rows))
