"""Which listing class the KNOWN result's design trades come from: the 194 real-engine trades before 2024-07-01 of the
frozen rule (repro.py run, cached in r7_engine_repro/) mapped to binance_events.py's classes (spot_first / sim /
spot_later / no_spot) through the coin's spot pair.

  .venv/bin/python -I scripts/research/round8/listing-coverage/known_split.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402


def main():
    d = next((C.OUT / "r7_engine_repro" / "trades").glob("listing-short-1-*"))
    t = pd.concat([x for f in sorted(d.glob("*.parquet")) if not (x := pd.read_parquet(f)).empty and "entry_time" in x])
    t = t[~t.x2]
    assert t.entry_time.max() < C.CUT
    E = pd.read_parquet(C.OUT / "binance_events.parquet")
    m = {s: r.sub for r in E.itertuples() for s in r.spot_syms.split(",") if s}
    t["cls"] = t.symbol.map(m).fillna("unmapped")
    g = t.groupby("cls").agg(trades=("r", "size"), coins=("symbol", "nunique"), avg_r=("r", "mean"))
    g["avg_r"] = g.avg_r.round(4)
    print("known result, design trades (real engine, 1x) by listing class:\n" + g.to_string())
    print("unmapped symbols:", sorted(t[t.cls == "unmapped"].symbol.unique())[:20], "| total", len(t), round(float(t.r.mean()), 4))
    # spot-later coins: the spot clock fires long after the perp listing
    E2 = E[E["sub"] == "spot_later"]
    print("spot_later coins (perp first, spot > 3 days later):", [(r.perp, r.perp_first.date(), r.spot_start.date()) for r in E2.itertuples()])
    _ = np


if __name__ == "__main__":
    main()
