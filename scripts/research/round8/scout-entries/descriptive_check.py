"""Round 8 scout (entries): can a STRUCTURAL stop work on 52-Week High Hold v8? One descriptive check, design set only.

Design trades = entries 2018-01-01..2026-11-27 (harness `h` flag dropped first; nothing about holdout trades is printed
or aggregated). For each trade: distance from the fill to the signal bar's low and to the lowest low of the last 10
sessions (signal bar included), in ATR(14) of the signal bar; split winners (r > 0) / losers; and the share of winners
that never traded below the signal bar's low (first 5 sessions / first 10 / whole hold).
Run from the repo root:  .venv/bin/python scripts/research/round8/scout-entries/descriptive_check.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import idx_round6_harness as h6  # noqa: E402
from edgewise.ta import indicators as ind  # noqa: E402

SPEC = "strategies/idx-52w-high-hold-v8.yaml"
OUT = ROOT / "data/results/research/round8/scout-entries"


def rows() -> list[dict]:
    ts = [t for t in h6.trades(str(ROOT / SPEC)) if not t["h"]]  # design set only
    out, by_sym = [], {}
    for t in ts:
        by_sym.setdefault(t["symbol"], []).append(t)
    for sym, lst in by_sym.items():
        df = h6.bars(sym)
        a = ind.atr(df, 14).to_numpy(float)
        lo, hi, cl = (df[k].to_numpy(float) for k in ("low", "high", "close"))
        stamps = np.array([int(x.timestamp()) for x in df.index])
        for t in lst:
            e = int(np.searchsorted(stamps, t["entry_time"]))
            if e >= len(stamps) or stamps[e] != t["entry_time"] or e < 11:
                continue
            x = int(np.searchsorted(stamps, t["exit_time"], side="right")) - 1
            x = max(x, e)
            s = e - 1  # signal bar = the closed bar before the fill bar
            if not np.isfinite(a[s]) or a[s] <= 0:
                continue
            sig_low, low10 = lo[s], lo[s - 9: s + 1].min()
            ent = t["entry"]
            risk = ent - t["stop"]
            def below(level: float, n: int | None) -> bool:
                end = x if n is None else min(x, e + n - 1)
                return bool(lo[e: end + 1].min() < level)
            out.append({
                "sym": sym, "r": t["r"], "year": pd.Timestamp(t["entry_time"], unit="s").year,
                "d_sig_atr": (ent - sig_low) / a[s], "d_10_atr": (ent - low10) / a[s],
                "d_sig_pct": 100 * (ent - sig_low) / ent, "d_10_pct": 100 * (ent - low10) / ent,
                "stop_atr": risk / a[s], "d_sig_r": (ent - sig_low) / risk, "d_10_r": (ent - low10) / risk,
                "sig_range_atr": (hi[s] - lo[s]) / a[s], "gap_atr": (ent - cl[s]) / a[s],
                "sig_below5": below(sig_low, 5), "sig_below10": below(sig_low, 10), "sig_below_all": below(sig_low, None),
                "l10_below5": below(low10, 5), "l10_below10": below(low10, 10), "l10_below_all": below(low10, None),
            })
    return out


def q(v: pd.Series) -> str:
    return f"{v.quantile(.25):.2f}/{v.median():.2f}/{v.quantile(.75):.2f}"


def main() -> None:
    d = pd.DataFrame(rows())
    d.to_csv(OUT / "descriptive_rows.csv", index=False)
    w, l = d[d.r > 0], d[d.r <= 0]
    lines = [f"v8 design trades with signal-bar data: {len(d)} (winners r>0: {len(w)}, losers: {len(l)}); "
             f"stocks {d.sym.nunique()}; check stop_atr median {d.stop_atr.median():.2f} (should be ~3)"]
    for name, g in (("all", d), ("winners", w), ("losers", l), ("winners r>=2", d[d.r >= 2])):
        lines.append(f"{name:13s} n={len(g):4d} | entry-to-signal-low ATR q25/med/q75 {q(g.d_sig_atr)}  % {q(g.d_sig_pct)} "
                     f"R {q(g.d_sig_r)} | entry-to-10d-low ATR {q(g.d_10_atr)}  % {q(g.d_10_pct)} R {q(g.d_10_r)}")
    lines.append("signal bar range in ATR (q25/med/q75): " + q(d.sig_range_atr) + " | gap fill vs signal close in ATR: " + q(d.gap_atr))
    for name, g in (("winners", w), ("winners r>=2", d[d.r >= 2]), ("losers", l)):
        lines.append(f"{name:13s} NEVER below signal-bar low: first5 {100*(1-g.sig_below5.mean()):.0f}% first10 "
                     f"{100*(1-g.sig_below10.mean()):.0f}% whole hold {100*(1-g.sig_below_all.mean()):.0f}% | "
                     f"NEVER below 10d low: first5 {100*(1-g.l10_below5.mean()):.0f}% first10 {100*(1-g.l10_below10.mean()):.0f}% "
                     f"whole hold {100*(1-g.l10_below_all.mean()):.0f}%")
    # share of ALL trades by wide-vs-narrow structural distance, in ATR
    for lo_, hi_ in ((0, 1), (1, 1.5), (1.5, 2), (2, 3), (3, 99)):
        g = d[(d.d_sig_atr >= lo_) & (d.d_sig_atr < hi_)]
        lines.append(f"signal-low distance {lo_}-{hi_} ATR: n={len(g)} ({100*len(g)/len(d):.0f}%) win {100*(g.r>0).mean():.0f}% "
                     f"avg R {g.r.mean():+.2f} | never below sig low whole hold (winners) {100*(1-g[g.r>0].sig_below_all.mean()) if (g.r>0).any() else float('nan'):.0f}%")
    lines.append("by year (n, winners never below signal low whole hold %): " + "; ".join(
        f"{y}: {len(g)}, {100*(1-g[g.r>0].sig_below_all.mean()):.0f}%" for y, g in d.groupby("year") if (g.r > 0).any()))
    txt = "\n".join(lines)
    (OUT / "descriptive_check.txt").write_text(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
