"""IDX round 12, part 1 (2026-12-10): anatomy of every plain trade of the six IDX daily strategies, 2009-2026.

Descriptive only (PREREG.md part 1): it does not choose the meta-model's features, which were fixed before it ran.
Reads the samples of meta.py (X0 trades minus those open at the end, with the features at the signal bar).
Writes data/results/research/idx_round12/anatomy.md (markdown tables for the round note).

  .venv/bin/python scripts/research/idx_round12/anatomy.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meta import OUT, samples, stats

from edgewise.quant.sectors import sector_map

SHORT = {"idx-52w-high-hold-v10": "52w v10", "idx-52w-high-hold-alt-v4": "52w Alt v4", "idx-calm-uptrend-v5": "Calm v5",
         "idx-elliott-wave3-swing-v11": "Elliott W3 v11", "idx-near-high-squeeze-release-momentum": "Squeeze",
         "idx-turtle-breakout-sweep": "Turtle"}


def row(label: str, r: np.ndarray) -> str:
    s = stats(r)
    if not s["n"]:
        return f"| {label} | 0 | | | | |"
    return f"| {label} | {s['n']} | {s['win']} | {s['be_win']} | {s['exp']:+.3f} | {s['sum']:+.0f} |"


HEAD = "| Group | Trades | Win % | Break-even win % | Avg R | Total R |\n|---|---|---|---|---|---|"


def table(x: pd.DataFrame, key: pd.Series, order: list | None = None) -> str:
    lines = [HEAD]
    for k in order if order is not None else sorted(key.dropna().unique()):
        lines.append(row(str(k), x.loc[key == k, "r"].to_numpy()))
    return "\n".join(lines)


def main() -> None:
    x = samples()
    x["year"] = x["sig_day"].dt.year
    yrs = (x["sig_time"].max() - x["sig_time"].min()) / (365.25 * 86_400)
    out = [(f"Trades: {len(x)} (plain versions, closed by 2026-11-27), signals "
           f"{x['sig_day'].min().date()} to {x['sig_day'].max().date()}.\n")]
    # 1. per strategy
    lines = [("| Strategy | Trades | a year | Win % | Break-even win % | Avg R | Avg win R | Avg loss R | Winners: median "
             "bars | Losers: median bars | Losers that first reached +1R | Winners' median worst dip (R) |"),
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s, g in x.groupby("strategy"):
        r = g["r"].to_numpy()
        st, w, lo = stats(r), g[g["r"] > 0], g[g["r"] <= 0]
        lines.append(f"| {SHORT[s]} | {st['n']} | {st['n'] / yrs:.0f} | {st['win']} | {st['be_win']} | {st['exp']:+.3f} | "
                     f"{w['r'].mean():+.2f} | {lo['r'].mean():+.2f} | {w['bars'].median():.0f} | {lo['bars'].median():.0f} | "
                     f"{100 * (lo['mfe_r'] >= 1).mean():.0f}% | {w['mae_r'].median():+.2f} |")
    st, w, lo = stats(x["r"].to_numpy()), x[x["r"] > 0], x[x["r"] <= 0]
    lines.append(f"| **All six** | {st['n']} | {st['n'] / yrs:.0f} | {st['win']} | {st['be_win']} | {st['exp']:+.3f} | "
                 f"{w['r'].mean():+.2f} | {lo['r'].mean():+.2f} | {w['bars'].median():.0f} | {lo['bars'].median():.0f} | "
                 f"{100 * (lo['mfe_r'] >= 1).mean():.0f}% | {w['mae_r'].median():+.2f} |")
    out += ["### Per strategy", "\n".join(lines)]
    # 2. year bands
    band = pd.cut(x["year"], [2008, 2014, 2017, 2021, 2026], labels=["2009-2014", "2015-2017", "2018-2021", "2022-2026"])
    out += ["### By signal years", table(x, band.astype(str), ["2009-2014", "2015-2017", "2018-2021", "2022-2026"])]
    # 3. regime
    b = pd.cut(x["breadth50"], [-1, 0.35, 0.5, 0.65, 2], labels=["< 35%", "35-50%", "50-65%", ">= 65%"]).astype(str)
    b[x["breadth50"].isna()] = "no reading"
    out += ["### Breadth (share of stocks above their 50-day average) at the signal",
            table(x, b, ["< 35%", "35-50%", "50-65%", ">= 65%", "no reading"])]
    ih = np.where(x["bench_trend"] > 0, "IHSG above its 200-day", np.where(x["bench_trend"] <= 0, "IHSG below its 200-day", "n/a"))
    out += ["### IHSG trend", table(x, pd.Series(ih, index=x.index), ["IHSG above its 200-day", "IHSG below its 200-day"])]
    # 4. sector
    sec = sector_map()
    sname = x["symbol"].str.split(":").str[-1].map(sec).fillna("Unclassified")
    out += ["### Sector (today's IDX-IC sector)", table(x, sname)]
    sr = pd.cut(x["sector_rank"], [-0.01, 0.2, 0.5, 0.8, 1.01], labels=["top fifth", "upper middle", "lower middle",
                                                                        "bottom fifth"]).astype(str)
    sr[x["sector_rank"].isna()] = "no rank"
    out += ["### Sector strength rank at the signal (126-session return of its liquid members)",
            table(x, sr, ["top fifth", "upper middle", "lower middle", "bottom fifth", "no rank"])]
    # 5. liquidity, volume, distance, volatility
    v = 10 ** x["log_value20"]
    lq = pd.cut(v, [0, 1e9, 5e9, 20e9, 1e15], labels=["< Rp 1 bn", "Rp 1-5 bn", "Rp 5-20 bn", ">= Rp 20 bn"]).astype(str)
    out += ["### Traded value (20-session median) at the signal", table(x, lq, ["< Rp 1 bn", "Rp 1-5 bn", "Rp 5-20 bn", ">= Rp 20 bn"])]
    for f, label, edges, names in [
        ("log_rvol", "Relative volume on the signal bar", [-9, np.log(0.8), np.log(1.5), np.log(3), 9], ["< 0.8x", "0.8-1.5x", "1.5-3x", ">= 3x"]),
        ("dist_high250", "Distance below the 250-session closing high", [-9, -0.15, -0.05, -0.001, 1], ["> 15% below", "5-15% below", "0-5% below", "at the high"]),
        ("atr_pct", "ATR(14) as % of price", [0, 2, 3, 4.5, 99], ["< 2%", "2-3%", "3-4.5%", ">= 4.5%"]),
        ("roc252", "12-month return", [-9, 0, 0.3, 1, 99], ["< 0%", "0-30%", "30-100%", ">= 100%"]),
        ("rsi14", "RSI(14)", [0, 50, 60, 70, 101], ["< 50", "50-60", "60-70", ">= 70"]),
    ]:
        k = pd.cut(x[f], edges, labels=names).astype(str)
        out += [f"### {label}", table(x, k, names)]
    # 6. the scan's chart confirmations
    lines = ["| Confirmation | With: trades | win % | avg R | Without: trades | win % | avg R |", "|---|---|---|---|---|---|---|"]
    for f in ("f_trend", "f_structure", "f_volume", "f_level", "f_relative_strength", "f_volatility"):
        a, b_ = stats(x.loc[x[f] == 1, "r"].to_numpy()), stats(x.loc[x[f] == 0, "r"].to_numpy())
        lines.append(f"| {f[2:].replace('_', ' ')} | {a['n']} | {a.get('win')} | {a.get('exp', 0):+.3f} | {b_['n']} | "
                     f"{b_.get('win')} | {b_.get('exp', 0):+.3f} |")
    out += ["### The scan's six chart confirmations at the signal bar", "\n".join(lines)]
    nf = x[[c for c in x.columns if c.startswith("f_")]].sum(axis=1).astype(int)
    out += ["### Number of chart confirmations (of 6)", table(x, nf.clip(upper=5).astype(str).replace("5", "5-6"),
                                                              ["0", "1", "2", "3", "4", "5-6"])]
    # 7. exits and path
    out += ["### Exit reason", table(x, x["reason"])]
    mfe = pd.cut(x["mfe_r"], [-1, 0.5, 1, 2, 4, 999], labels=["< 0.5R", "0.5-1R", "1-2R", "2-4R", ">= 4R"]).astype(str)
    out += ["### Best price reached while open (MFE)", table(x, mfe, ["< 0.5R", "0.5-1R", "1-2R", "2-4R", ">= 4R"])]
    hold = pd.cut(x["bars"], [0, 5, 20, 60, 999], labels=["1-5", "6-20", "21-60", "61+"]).astype(str)
    out += ["### Sessions held", table(x, hold, ["1-5", "6-20", "21-60", "61+"])]
    ct = pd.crosstab(x["tb"].map({1: "+2R first", -1: "stop first", 0: "neither in 20"}), np.where(x["r"] > 0, "won", "lost"))
    out += ["### Triple-barrier label (+2R first / stop first / 20 sessions) against the trade's own result",
            "| Barrier | lost | won |\n|---|---|---|\n" + "\n".join(
                f"| {k} | {int(v.get('lost', 0))} | {int(v.get('won', 0))} |" for k, v in ct.iterrows())]
    (OUT / "anatomy.md").write_text("\n\n".join(out) + "\n")
    print("\n\n".join(out[:4]))


if __name__ == "__main__":
    main()
