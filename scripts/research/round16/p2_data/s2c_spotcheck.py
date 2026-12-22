"""Spot check of the bars that were already in the project caches: re-download 40 random symbol-months from the archive
(1h and 15m, checksum verified) and compare with what the panel holds. Writes spotcheck.csv.

  .venv/bin/python -I scripts/research/round16/p2_data/s2c_spotcheck.py
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
from s2_fetch_binance import month_zip  # noqa: E402


def main() -> None:
    inv = pd.read_csv(c.HERE / "inventory.csv")
    plan = json.loads((c.HERE / "plan.json").read_text())
    coins = inv.loc[(inv["kind"] == "usdt_perp") & (inv["class"] == "coin") & ~inv.reused_symbol, "symbol"].tolist()
    rnd = random.Random(16)
    rows = []
    for iv in ("1h", "15m"):
        picks = 0
        while picks < 20:
            sym = rnd.choice(coins)
            f = c.HERE / "binance" / iv / f"{sym}.parquet"
            if not f.exists():
                continue
            df = pd.read_parquet(f)
            months = sorted(set(df.index.strftime("%Y-%m")) - set(plan.get(sym, {}).get(iv, [])))
            if not months:
                continue
            m = rnd.choice(months)
            raw, state = month_zip("klines", sym, iv, m)
            if raw is None:
                rows.append({"symbol": sym, "interval": iv, "month": m, "state": state})
                picks += 1
                continue
            new = c.parse_zip(raw)
            new.index = new.index.as_unit("us")
            mine = df.loc[df.index.strftime("%Y-%m") == m]
            both = new.index.intersection(mine.index)
            diff = (new.loc[both, ["open", "high", "low", "close", "volume"]] - mine.loc[both, ["open", "high", "low", "close", "volume"]]).abs()
            rows.append({"symbol": sym, "interval": iv, "month": m, "state": state, "archive_bars": len(new), "panel_bars": len(mine),
                         "common": len(both), "only_archive": len(new.index.difference(mine.index)),
                         "only_panel": len(mine.index.difference(new.index)), "max_abs_diff": float(np.nanmax(diff.to_numpy())) if len(both) else np.nan})
            picks += 1
    out = pd.DataFrame(rows)
    out.to_csv(c.HERE / "spotcheck.csv", index=False)
    ok = out[out.state.isin(["ok", "nosidecar"])]
    print(len(out), "symbol-months;", int((ok.only_archive.fillna(0) + ok.only_panel.fillna(0) > 0).sum()), "with bar-set differences;",
          "max abs diff", float(ok.max_abs_diff.max()), "; states", out.state.value_counts().to_dict())


if __name__ == "__main__":
    main()
