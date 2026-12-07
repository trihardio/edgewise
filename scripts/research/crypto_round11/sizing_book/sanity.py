"""Bar sanity on the Binance spot 1h bars this family used for the Listing Decay 1h re-walk (a source new to it): by
year, bars, flat bars (high == low), zero or negative opens, and zero-volume bars, over the coins in the trade lists.

  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/sanity.py     # writes OUT/sanity_spot_1h.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402


def main() -> None:
    coins = sorted(set(pd.read_parquet(lib.OUT / "lds_design.parquet")["coin"]) | set(pd.read_parquet(lib.OUT / "lds_holdout.parquet")["coin"]))
    rows = []
    for c in coins:
        x = pd.read_parquet(lib.CACHE / "spot_1h" / f"{c}.parquet", columns=["open", "high", "low", "volume"])
        x = x[x.index < pd.Timestamp("2026-11-28", tz="UTC")]
        rows.append(pd.DataFrame({"year": x.index.year, "flat": x["high"] == x["low"], "zero_open": x["open"] <= 0,
                                  "zero_volume": x["volume"] <= 0}))
    a = pd.concat(rows)
    out = {"coins": len(coins), "by_year": {int(y): {"bars": int(len(g)), "flat": int(g["flat"].sum()), "zero_open": int(g["zero_open"].sum()),
                                                      "zero_volume": int(g["zero_volume"].sum())} for y, g in a.groupby("year")}}
    (lib.OUT / "sanity_spot_1h.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
