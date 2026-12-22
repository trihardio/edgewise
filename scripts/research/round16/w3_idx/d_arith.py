"""Part D: low-timeframe arithmetic on IDX (no strategy). Round trip (buy 0.15% + sell 0.25% + one tick a side)
against the median bar range and the median |close - open| of each bar, by tick band and liquidity tier, on the
Kaggle 1-minute bars (2021-11..2023-01) resampled to 1, 5, 15, 30, 60 minutes, and the daily panel 2023-2026.

  .venv/bin/python scripts/research/round16/w3_idx/d_arith.py
Writes out/d_arith.md and out/d_arith.json.
"""
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import w3common as K

MIN = K.ROOT / "data/cache/kaggle_ihsg/minutes"
FEES = 0.15 + 0.25
RES = [1, 5, 15, 30, 60]
TB = [(0, 200, "<200 (tick 1)"), (200, 500, "200-500 (tick 2)"), (500, 2000, "500-2k (tick 5)"),
      (2000, 5000, "2k-5k (tick 10)"), (5000, 1e12, ">=5k (tick 25)")]
TIER = [(5e9, 12e9, "5-12bn"), (12e9, 50e9, "12-50bn"), (50e9, np.inf, ">=50bn")]


def tick(p: float) -> float:
    return 1 if p < 200 else 2 if p < 500 else 5 if p < 2000 else 10 if p < 5000 else 25


def one(path) -> dict | None:
    d = pd.read_csv(path, parse_dates=["timestamp"])
    d = d[(d["open"] > 0) & (d["high"] > 0) & (d["low"] > 0) & (d["close"] > 0)]
    if len(d) < 5000:
        return None
    d = d.set_index("timestamp").sort_index()
    day = d.index.normalize()
    val = (d["close"] * d["volume"]).groupby(day).sum()
    med_val = float(val.median())
    if med_val < 5e9:
        return None
    px = float(d["close"].median())
    rt = FEES + 200 * tick(px) / px          # % round trip: fees + one tick each side
    out = {"code": path.stem, "value": med_val, "price": px, "rt": rt}
    for m in RES:
        g = d.groupby(pd.Grouper(freq=f"{m}min", label="left", closed="left")).agg(
            {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        out[f"rng{m}"] = float((100 * (g["high"] - g["low"]) / g["open"]).median())
        out[f"mv{m}"] = float((100 * (g["close"] - g["open"]).abs() / g["open"]).median())
    return out


def main() -> None:
    files = sorted(MIN.glob("*.csv"))
    with ProcessPoolExecutor(4) as ex:
        rows = [r for r in ex.map(one, files, chunksize=8) if r]
    t = pd.DataFrame(rows)
    p = K.C.panel()
    dl = []
    for s, x in p.items():
        x = x[x.index >= "2023-01-01"]
        if len(x) < 200:
            continue
        v = float((x["close"] * x["volume"]).median())
        if v < 5e9:
            continue
        px = float(x["close"].median())
        dl.append({"code": s, "value": v, "price": px, "rt": FEES + 200 * tick(px) / px,
                   "rngD": float((100 * (x["high"] - x["low"]) / x["close"].shift(1)).median()),
                   "mvD": float((100 * x["close"].pct_change().abs()).median())})
    dd = pd.DataFrame(dl)
    lines = ["# Part D: IDX round trip against the move, by tick band (liquid stocks, median value >= Rp 5 bn a day)",
             f"Kaggle 1m 2021-11..2023-01: {len(t)} stocks; daily panel 2023-2026: {len(dd)} stocks. Round trip = 0.40% fees"
             " + one tick each side at the stock's median price. Cells: median over stocks of RT / median bar range "
             "(RT / median |close-open|).", "",
             "| tick band | stocks | RT % | " + " | ".join(f"{m}m" for m in RES) + " | 1d |",
             "|---|---|---|" + "---|" * (len(RES) + 1)]
    res = {}
    for lo, hi, name in TB:
        x = t[(t["price"] >= lo) & (t["price"] < hi)]
        y = dd[(dd["price"] >= lo) & (dd["price"] < hi)]
        if not len(x):
            continue
        cells = [f"{(x['rt'] / x[f'rng{m}']).median():.2f} ({(x['rt'] / x[f'mv{m}'].replace(0, np.nan)).median():.1f})" for m in RES]
        dcell = f"{(y['rt'] / y['rngD']).median():.2f} ({(y['rt'] / y['mvD']).median():.2f})" if len(y) else "-"
        lines.append(f"| {name} | {len(x)} | {x['rt'].median():.2f} | " + " | ".join(cells) + f" | {dcell} |")
        res[name] = {"n": len(x), "rt": x["rt"].median(), **{f"rng{m}": x[f"rng{m}"].median() for m in RES},
                     **{f"mv{m}": x[f"mv{m}"].median() for m in RES}, "rngD": y["rngD"].median() if len(y) else None}
    lines += ["", "| liquidity tier | stocks | RT % | median range 1m / 5m / 15m / 30m / 60m % | share with RT < 25% of 60m range |",
              "|---|---|---|---|---|"]
    for lo, hi, name in TIER:
        x = t[(t["value"] >= lo) & (t["value"] < hi)]
        if not len(x):
            continue
        lines.append(f"| {name} | {len(x)} | {x['rt'].median():.2f} | " + " / ".join(f"{x[f'rng{m}'].median():.2f}" for m in RES)
                     + f" | {(x['rt'] < 0.25 * x['rng60']).mean():.0%} |")
    lines.append(f"\nStocks where RT < 25% of the median 60m range: {int((t['rt'] < 0.25 * t['rng60']).sum())} of {len(t)}; "
                 f"of the 15m range: {int((t['rt'] < 0.25 * t['rng15']).sum())}; of the daily range (2023-26): "
                 f"{int((dd['rt'] < 0.25 * dd['rngD']).sum())} of {len(dd)}.")
    (K.OUT / "d_arith.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (K.OUT / "d_arith.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    t.to_csv(K.OUT / "d_arith_stocks.csv", index=False)
    print("\n".join(lines)[:3500])


if __name__ == "__main__":
    main()
