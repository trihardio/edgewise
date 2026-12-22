"""Keep the crypto era of ANTUSDT, NUUSDT, MDTUSDT (up to the last traded bar before the break found by s2b_reused.py);
move the TradFi equity era (flat filler plus equity bars) to binance/_tradfi_era/. Safe to rerun: a second run finds nothing to cut.

  .venv/bin/python -I scripts/research/round16/p2_data/s2b2_cut_reused.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402


def main() -> None:
    meta = pd.read_csv(c.HERE / "reused_symbols.csv", parse_dates=["gap_starts_at", "gap_ends_at"])
    for r in meta.itertuples():
        for iv, step in (("1h", pd.Timedelta(hours=1)), ("15m", pd.Timedelta(minutes=15)), ("funding", pd.Timedelta(hours=8))):
            f = c.HERE / "binance" / iv / f"{r.symbol}.parquet"
            if not f.exists():
                continue
            df = pd.read_parquet(f)
            keep = df.index < r.gap_starts_at + pd.Timedelta(hours=1) + (step if iv == "funding" else pd.Timedelta(0))
            if keep.all():
                continue
            c.atomic_parquet(df[~keep], c.HERE / "binance" / "_tradfi_era" / iv / f"{r.symbol}.parquet")
            c.atomic_parquet(df[keep], f)
            print(r.symbol, iv, "kept", int(keep.sum()), "moved", int((~keep).sum()), df[keep].index[-1])


if __name__ == "__main__":
    main()
