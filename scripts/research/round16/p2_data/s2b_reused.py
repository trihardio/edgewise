"""Symbols the archive reuses: ANTUSDT, NUUSDT, MDTUSDT are crypto coins (Aragon, NuCypher, Measurable Data) up to a delisting
and TradFi equity perps (Nu Holdings, Medtronic, ...) afterwards, in the same archive folder. This fetches them, finds the
break (largest time gap, or price step when the contract was re-listed with no gap), keeps only the crypto era in
binance/{1h,15m}/ and moves the TradFi era to binance/_tradfi_era/. Writes reused_symbols.csv.

  .venv/bin/python -I scripts/research/round16/p2_data/s2b_reused.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
import s2_fetch_binance as s2  # noqa: E402

SYMS = ["ANTUSDT", "NUUSDT", "MDTUSDT"]


def main() -> None:
    rows = []
    for sym in SYMS:
        for iv in ("1h", "15m"):
            months = [m for m, _ in s2.inv[sym][iv] if m <= c.LAST_MONTH]
            print(sym, iv, s2.kl_one((sym, iv, months)).get("rows"), flush=True)
        df = pd.read_parquet(c.HERE / "binance" / "1h" / f"{sym}.parquet")
        traded = df[(df.volume > 0) & (df.high > df.low)]
        gaps = traded.index.to_series().diff()
        k = gaps.idxmax()
        steps = traded["close"].pct_change().abs()
        rows.append({"symbol": sym, "bars": len(df), "traded_bars": len(traded), "largest_gap": gaps.max(),
                     "gap_ends_at": k, "gap_starts_at": traded.index[traded.index.get_loc(k) - 1],
                     "price_before_gap": float(traded.loc[:k].iloc[-2]["close"]), "price_after_gap": float(traded.loc[k:].iloc[0]["close"]),
                     "biggest_step_at": steps.idxmax(), "biggest_step": float(steps.max())})
    pd.DataFrame(rows).to_csv(c.HERE / "reused_symbols.csv", index=False)
    print(pd.DataFrame(rows).T.to_string()[:1800])


if __name__ == "__main__":
    main()
