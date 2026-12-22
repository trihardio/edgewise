"""Task 3c: find Bybit "only" perps that are really a Binance coin under another ticker (MATIC/POL, RNDR/RENDER ...).
For each fetched Bybit-only series, daily close returns are correlated with every Binance coin series over their overlap
(at least 60 days). A match needs correlation >= 0.985 AND a median price ratio near a power of ten (within 12%), or correlation >= 0.95 with the ratio within 0.5% and 60+ overlap days.
Writes bybit/rename_candidates.csv (every candidate with its best Binance match) and bybit/renamed.csv (accepted).

  .venv/bin/python -I scripts/research/round16/p2_data/s3c_rename.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402


def daily_close(path: Path) -> pd.Series:
    d = pd.read_parquet(path, columns=["close", "volume"])
    d = d[d.volume > 0]
    return d["close"].resample("1D").last().dropna()


def main() -> None:
    inv = pd.read_csv(c.HERE / "inventory.csv")
    bsyms = [s for s in inv.loc[(inv["kind"] == "usdt_perp") & (inv["class"] == "coin"), "symbol"]
             if (c.HERE / "binance" / "1h" / f"{s}.parquet").exists()]
    B = pd.DataFrame({s: daily_close(c.HERE / "binance" / "1h" / f"{s}.parquet") for s in bsyms})
    BR = np.log(B).diff()
    rows = []
    for f in sorted((c.HERE / "bybit" / "1h").glob("*.parquet")):
        y = daily_close(f)
        yr = np.log(y).diff()
        cor = BR.corrwith(yr, min_periods=60)  # NaN where overlap is under 60 days
        n = BR.notna().mul(yr.notna(), axis=0).sum()
        if cor.dropna().empty:
            rows.append({"bybit_symbol": f.stem, "best_binance": "", "corr": np.nan, "overlap_days": 0, "price_ratio": np.nan})
            continue
        best = cor.idxmax()
        ratio = float((y / B[best]).dropna().median())
        rows.append({"bybit_symbol": f.stem, "best_binance": best, "corr": float(cor[best]), "overlap_days": int(n[best]),
                     "price_ratio": ratio})
    df = pd.DataFrame(rows)
    lg = np.log10(df.price_ratio.where(df.price_ratio > 0))
    df["ratio_ok"] = (lg - lg.round()).abs() < 0.05  # 1, 10, 100, 1000 ... within 12%
    tight = (lg - lg.round()).abs() < 0.002  # within 0.5% of a power of ten
    df["renamed"] = ((df["corr"] >= 0.985) & df.ratio_ok) | ((df["corr"] >= 0.95) & tight & (df.overlap_days >= 60))
    df.to_csv(c.HERE / "bybit" / "rename_candidates.csv", index=False)
    df[df.renamed].to_csv(c.HERE / "bybit" / "renamed.csv", index=False)
    print(len(df), "bybit-only series;", int(df.renamed.sum()), "renamed Binance coins;",
          int(((df["corr"] >= 0.95) & ~df.renamed).sum()), "near misses (corr >= 0.95)")


if __name__ == "__main__":
    main()
