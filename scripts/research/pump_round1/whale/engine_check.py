"""Equivalence check: a version written in the DSL (dsl.py) through the REAL engine (edgewise.backtest.engine.run, the
app's `.P` crypto costs, flat funding) on perp 1 h bars cut at 2024-07-01, against the fast simulator with flat funding
on the same coins. Compares trade entry times and R. Prints match share and mean |dR|.

  .venv/bin/python -I scripts/research/pump_round1/whale/engine_check.py <version id from versions.jsonl> [n_coins]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dsl  # noqa: E402
import dslfuncs  # noqa: E402,F401  (registers whale_ratio(), retail_ratio(), oi())
import lib  # noqa: E402
import search as S  # noqa: E402

from edgewise.backtest import engine  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402


def spec_dict(v: dict, name: str, summary: str = "") -> dict:
    side = {"rules": dsl.entry(v)}
    return {"name": name, "summary": summary, "status": "research", "kind": "swing", "market": "crypto",
            "crypto_tier": "alts", "min_bars": 200, "symbols": ["BINANCE:DOGEUSDT.P"], "timeframe": "1h",
            "start": "2020-01-01", "end": None, "indicators": {},
            "long": side if v["side"] == "L" else None, "short": side if v["side"] == "S" else None,
            "exit": dsl.exit_block(v), "risk": {"initial_equity": 10000, "risk_per_trade_pct": 1.0, "max_position_pct": 20},
            "costs": "market"}


def engine_trades(v: dict, coins: list[str]) -> pd.DataFrame:
    f = lib.OUT / "engine" / f"check-{v['id'].replace('|', '_')}.yaml"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(yaml.safe_dump(spec_dict(v, "check"), sort_keys=False))
    spec = load_spec(f)
    out = []
    for s in coins:
        d = lib.perp_1h(s)
        df = d[["open", "high", "low", "close", "volume"]].copy()
        df.attrs["symbol"] = f"BINANCE:{s}.P"
        res = engine.run(spec, df, f"BINANCE:{s}.P")
        if not res.trades.empty:
            t = res.trades.copy()
            t["sym"] = s
            out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def main() -> None:
    vid = sys.argv[1]
    ncoin = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    v = next(r["v"] for r in map(json.loads, open(lib.OUT / "versions.jsonl")) if r["id"] == vid)
    ctx = S.Ctx()
    T = S.trades(ctx, v, real_funding=False)
    T = T[T["set"] != "gap"]
    coins = list(T["sym"].value_counts().index[:ncoin])
    T = T[T["sym"].isin(coins)].copy()
    T["entry_time"] = ctx.P.time(T["ent"].to_numpy())
    G = engine_trades(v, coins)
    G = G[G["entry_time"] < lib.CUT]
    # engine has no point-in-time member filter: keep engine trades whose signal bar is a member/liquid event bar
    m = T.merge(G[["sym", "entry_time", "r"]], on=["sym", "entry_time"], how="outer", suffixes=("_sim", "_eng"),
                indicator=True)
    both = m[m["_merge"] == "both"]
    print(json.dumps({"version": vid, "coins": len(coins), "sim_trades": len(T), "engine_trades": len(G),
                      "matched": len(both), "sim_only": int((m["_merge"] == "left_only").sum()),
                      "engine_only": int((m["_merge"] == "right_only").sum()),
                      "mean_abs_dR": float((both["r_sim"] - both["r_eng"]).abs().mean()) if len(both) else None,
                      "max_abs_dR": float((both["r_sim"] - both["r_eng"]).abs().max()) if len(both) else None,
                      "mean_r_sim": float(both["r_sim"].mean()) if len(both) else None,
                      "mean_r_eng": float(both["r_eng"].mean()) if len(both) else None}))
    lib.log({"check": vid, "rows": m.drop(columns=["_merge"]).assign(merge=m["_merge"].astype(str)).astype(str)
             .head(60).to_dict("records")}, "engine_check.jsonl")


if __name__ == "__main__":
    main()
