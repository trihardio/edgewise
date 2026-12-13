"""Round 14.5 A task 4: the hourly IDX book (8 idx-intraday-*-v3) before and after W1's hourly calls (PREREG.md
versions 25-26). Round 13 W1 engine trades, universe A, W1's drops; regime = label of the last session dated before
the signal's day. One account per window (Kaggle 2020-04..2023-01 = validation, never tuned; app 2024-12..2026-11 =
tuned), entry and exit at their hour stamps (epoch seconds).

  .venv/bin/python scripts/research/round14_5/a_idx/hourly.py   -> out/hourly.json, out/hourly.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import book as B  # noqa: E402

C = B.C
SRC = C.ROOT / "data/results/research/idx_round13/w1_replay"
RULES = ["abcd-reversal", "gap-down-reversal", "opening-range-break", "prior-day-high-break", "rsi2-snapback",
         "squeeze-release", "sweep-reclaim", "vwap-reclaim"]
# W1 out/regime_table.json hourly verdicts: (bull, mixed, bear)
W1 = {"abcd-reversal": ("OFF", "OFF", "OFF"), "gap-down-reversal": ("OFF", "OFF", "OFF"),
      "opening-range-break": ("OFF", "OFF", "RED"), "prior-day-high-break": ("OFF", "RED", "OFF"),
      "rsi2-snapback": ("OFF", "OFF", "OFF"), "squeeze-release": ("OFF", "RED", "RED"),
      "sweep-reclaim": ("OFF", "RED", "OFF"), "vwap-reclaim": ("OFF", "RED", "OFF")}
IDX = {"bull": 0, "mixed": 1, "bear": 2}
EPOCH = pd.Timestamp("1970-01-01", tz="UTC")


def trades() -> pd.DataFrame:
    lab = C.regimes()["regime"]
    frames = []
    for f, window in (("trades_replay.pkl", "kaggle_2020_2023"), ("trades_design.pkl", "app_2024_2026")):
        t = pd.read_pickle(SRC / f)
        t = t[(t["uni"] == "A") & ~t["jump_span"] & ~t["lock_entry"]].copy()
        sig_day = t["sig_time"].dt.tz_convert("Asia/Jakarta").dt.tz_localize(None).dt.normalize()
        pos = lab.index.searchsorted(sig_day, side="left") - 1
        t["regime"] = np.where(pos >= 0, lab.to_numpy()[np.maximum(pos, 0)], "none")
        t["window"] = window
        t["e"] = ((t["entry_time"] - EPOCH) // pd.Timedelta(seconds=1)).astype("int64")
        t["x"] = ((t["exit_time"] - EPOCH) // pd.Timedelta(seconds=1)).astype("int64")
        frames.append(t)
    t = pd.concat(frames, ignore_index=True).rename(columns={"code": "sym", "strat": "strategy"})
    t["ord"] = t["strategy"].map({s: i for i, s in enumerate(RULES)})
    t["sig_day"] = t["sig_time"]
    return t


def mult(version: str, s: str, rg: str) -> float:
    if version == "BASE" or rg not in IDX:
        return 1.0
    call = W1[s][IDX[rg]]
    if call == "OFF":
        return 0.0
    return 1.0 if version == "H-OFF" else 0.25


def main() -> None:
    T = trades()
    res, L = {}, ["# Hourly IDX book (round 14.5 A, task 4)", "",
                  "Rp 100 m, 1% risk x multiplier, config/risk.yaml limits, one position a stock; one account per window. "
                  "H-OFF = W1's OFF cells off, REDUCED cells full size; H-Q = REDUCED cells at 0.25x. W1's calls were "
                  "made from these same cells (in-sample). D-187: Rassam chose to keep the 8 hourly rules scanning.", "",
                  "| window | version | ret 1x / 2x | maxDD 1x | taken | mean R taken | sum R all | P&L bull / mixed / bear (1x) |",
                  "|---|---|---|---|---|---|---|---|"]
    for w in ("kaggle_2020_2023", "app_2024_2026"):
        for v in ("BASE", "H-OFF", "H-Q"):
            row = {}
            for k in (1.0, 2.0):
                t = T[(T["window"] == w) & (T["k"] == k)].copy()
                t["mult"] = [mult(v, s, rg) for s, rg in zip(t["strategy"], t["regime"], strict=True)]
                t = t.sort_values(["e", "sym", "ord"], kind="stable").reset_index(drop=True)
                row[f"{k:g}x"] = B.summarize(t, B.account(t)) if (t["mult"] > 0).any() else None
                if row[f"{k:g}x"]:
                    row[f"{k:g}x"].pop("pnl_by_rule", None)
                    g = pd.Series(B.account(t)["_pnl"], index=t.index)
                    row[f"{k:g}x"]["pnl_by_rule"] = {s: round(float(100 * g[t["strategy"] == s].sum() / B.EQ0), 2)
                                                     for s in RULES}
            res[f"{w}|{v}"] = row
            a, b = row["1x"], row["2x"]
            if a is None:
                L.append(f"| {w} | {v} | 0 (cash) | 0 | 0 | - | 0 | - |")
                continue
            L.append(f"| {w} | {v} | {a['ret']:+.1f} / {b['ret']:+.1f} | {a['dd']:.1f} | {a['taken']} | "
                     f"{a['mean_r_taken']:+.3f} | {a['sum_r_all']:+.1f} | " +
                     " / ".join(f"{a['pnl_by_regime'][rg]:+.1f}" for rg in ("bull", "mixed", "bear")) + " |")
    L += ["", "Literal 'REDUCED read as off' (PREREG deviation 1): all 8 rules off in every regime = cash, 0%.", "",
          "## P&L by rule inside each account (1x, %)", "", "| window | version | " + " | ".join(RULES) + " |",
          "|---|---|" + "---|" * len(RULES)]
    for key, row in res.items():
        if row["1x"]:
            L.append(f"| {key.replace('|', ' | ')} | " + " | ".join(f"{row['1x']['pnl_by_rule'][s]:+.1f}" for s in RULES)
                     + " |")
    (B.OUT / "hourly.json").write_text(json.dumps(res, indent=1, default=str))
    (B.OUT / "hourly.md").write_text("\n".join(L))
    print("\n".join(L[4:12]))


if __name__ == "__main__":
    main()
