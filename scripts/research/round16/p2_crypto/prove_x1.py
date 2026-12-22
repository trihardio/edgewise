"""Proof: X1 v0 (W2 F1 V01) on 15m bars vs W2's own 1m-bar trades (w2_crypto/out/f1/V01_k1.parquet), BTC/ETH/SOL,
design window only (decisions before 2023-01-01; the W2 file's later rows are dropped unread).
Same costs as W2 (taker 0.05%, slippage 2 bps for all three, SOL included), same funding (W2 f1lib.load_funding), same
regime frame. Writes out/prove_x1.json and out/prove_x1_pairs.csv.
"""
from __future__ import annotations

import json
import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import lib  # noqa: E402
import x1  # noqa: E402

sys.path.insert(0, str(lib.ROOT / "scripts" / "research" / "round16" / "w2_crypto"))
import f1lib  # noqa: E402

OUT = lib.HERE / "out"
OUT.mkdir(exist_ok=True)
V01 = x1.Ver(name="V01")


def main() -> None:
    reg = lib.regimes()
    mine = []
    for sym in f1lib.COINS:
        df = lib.bars("binance", sym, "15m")
        cn = x1.Coin(sym, df, 15, 0.0005, 0.0002, f1lib.load_funding(sym), reg)
        t = x1.frame(x1.run_coin(cn, V01), cn)
        mine.append(t)
    m = pd.concat(mine, ignore_index=True)
    m = m[m["time"] < lib.DESIGN_END]
    w = pd.read_parquet(lib.ROOT / "scripts/research/round16/w2_crypto/out/f1/V01_k1.parquet")
    w = w[w["time"] < lib.DESIGN_END].copy()
    w["dec"] = w["time"] - pd.Timedelta(minutes=1)            # W2 fills 1 minute after the decision
    m["dec"] = m["time"]                                       # here the fill is at the decision minute
    key = ["sym", "dec", "side"]
    p = w[key + ["R", "net", "why"]].merge(m[key + ["R", "net", "why"]], on=key, how="outer", suffixes=("_w", "_m"),
                                           indicator=True)
    both = p[p["_merge"] == "both"]
    res = {"w2_trades": int(len(w)), "mine_trades": int(len(m)), "matched": int(len(both)),
           "w2_only": int((p["_merge"] == "left_only").sum()), "mine_only": int((p["_merge"] == "right_only").sum()),
           "w2_meanR": round(float(w["R"].mean()), 4), "mine_meanR": round(float(m["R"].mean()), 4),
           "w2_net_pct": round(float(w["net"].mean() * 100), 4), "mine_net_pct": round(float(m["net"].mean() * 100), 4),
           "matched_meanR_w2": round(float(both["R_w"].mean()), 4), "matched_meanR_mine": round(float(both["R_m"].mean()), 4),
           "matched_same_exit_reason": round(float((both["why_w"] == both["why_m"]).mean()), 4),
           "matched_abs_net_diff_median_pct": round(float((both["net_w"] - both["net_m"]).abs().median() * 100), 4),
           "per_coin": {s: {"w2": int((w.sym == s).sum()), "mine": int((m.sym == s).sum()),
                            "w2_R": round(float(w.loc[w.sym == s, "R"].mean()), 4),
                            "mine_R": round(float(m.loc[m.sym == s, "R"].mean()), 4)} for s in f1lib.COINS}}
    (OUT / "prove_x1.json").write_text(json.dumps(res, indent=1))
    p.to_csv(OUT / "prove_x1_pairs.csv", index=False)
    print(json.dumps(res))


if __name__ == "__main__":
    main()
