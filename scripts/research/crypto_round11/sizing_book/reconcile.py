"""Why round 7 counts 120 Listing Decay validation trades and round 10 counts 110: match the two lists trade by trade.

Round 7 (this family's rebuild, lds_design.parquet): Binance SPOT daily bars trimmed to the perp's first day, every spot
coin with a USDT-M perp, spot fees. Round 10 (`existing_exec/trades-LDS.parquet`, job `parent`, kind `main`): Binance
USDT-M PERP 1h bars aggregated to days, the research perp list, perp fees, real funding.

  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/reconcile.py     # writes OUT/reconcile_110_vs_120.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402


def main() -> None:
    mine = pd.read_parquet(lib.OUT / "lds_design.parquet")
    mine = mine[mine["sample"] == "validation"].copy()
    r10 = pd.read_parquet(lib.ROOT / "data" / "results" / "research" / "crypto_round10" / "existing_exec" / "trades-LDS.parquet")
    r10 = r10[(r10["job"] == "parent") & (r10["kind"] == "main") & ~r10["x2"]]
    r10 = r10[(r10["entry_time"] >= lib.VAL_START) & (r10["entry_time"] < lib.DESIGN_CUT)].copy()
    r10["symbol"] = r10["symbol"].astype(str)
    perps = set(json.loads((lib.CACHE / "perp_coin_symbols.json").read_text()))
    mine["key"] = mine["perp"].fillna(mine["coin"]) + "|" + mine["entry_time"].dt.strftime("%Y-%m-%d")
    r10["key"] = r10["symbol"] + "|" + r10["entry_time"].dt.strftime("%Y-%m-%d")
    both = set(mine["key"]) & set(r10["key"])
    only7 = mine[~mine["key"].isin(both)]
    only10 = r10[~r10["key"].isin(both)]
    r10_coins = set(r10["symbol"])

    def why7(x) -> str:
        if x["halt"]:
            return "halt-reset entry (listing age restarted after a spot gap of more than 2 days)"
        if x["perp"] not in perps:
            return "perp not in round 10's research perp list"
        same_coin = r10[r10["symbol"] == x["perp"]]
        if len(same_coin) and ((same_coin["entry_time"] <= x["entry_time"]) & (same_coin["exit_time"] > x["entry_time"])).any():
            return "round 10 still held an earlier trade on this coin (perp bars gave another exit)"
        return "signal differs on perp bars (down day or 5-day high on perp closes, or perp listing age)"

    only7 = only7.assign(why=only7.apply(why7, axis=1))
    m = mine[mine["key"].isin(both)].set_index("key")
    o = r10[r10["key"].isin(both)].set_index("key")
    out = {"round7_validation_trades": int(len(mine)), "round10_validation_trades": int(len(r10)), "matched": len(both),
           "only_round7": int(len(only7)), "only_round10": int(len(only10)),
           "only_round7_reasons": only7["why"].value_counts().to_dict(),
           "only_round7_list": only7[["coin", "entry_time", "r_engine", "halt", "why"]].astype(str).to_dict("records"),
           "only_round10_list": only10[["symbol", "entry_time", "r"]].astype(str).to_dict("records"),
           "mean_r_round7_all": round(float(mine["r_engine"].mean()), 4), "mean_r_round10_all": round(float(r10["r"].mean()), 4),
           "mean_r_round7_only": round(float(only7["r_engine"].mean()), 4) if len(only7) else None,
           "matched_mean_r_round7_spot": round(float(m["r_engine"].mean()), 4),
           "matched_mean_r_round10_perp": round(float(o.loc[m.index, "r"].mean()), 4),
           "matched_same_exit_day": int((m["exit_time"].dt.normalize() == o.loc[m.index, "exit_time"].dt.normalize()).sum()),
           "round10_coins": len(r10_coins)}
    (lib.OUT / "reconcile_110_vs_120.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if not k.endswith("_list")}))


if __name__ == "__main__":
    main()
