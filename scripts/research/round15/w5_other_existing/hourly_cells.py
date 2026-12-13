"""Hourly: regime cells per rule and window, the mechanical gate selection (PREREG), the 8 versions.
Reads out/hourly_replay.pkl (K) and out/hourly_design.pkl (A). Writes out/hourly_cells.json, out/hourly_cells.md,
out/hourly_versions.json and out/hourly_trades.parquet (cleaned, labelled)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

YEARS = {"K": 2.72, "A": 1.98}
FILES = {"K": "hourly_replay.pkl", "A": "hourly_design.pkl"}
ORDER = ["bull", "mixed", "bear"]
MIN_TRADES = 15
RULES = ["abcd-reversal", "gap-down-reversal", "opening-range-break", "prior-day-high-break", "rsi2-snapback",
         "squeeze-release", "sweep-reclaim", "vwap-reclaim"]


def load() -> pd.DataFrame:
    frames = []
    for w, f in FILES.items():
        t = pd.read_pickle(C.OUT / f)
        t = t[~t["jump_span"] & ~t["lock_entry"]].copy()  # W1's drops
        t["window"] = w
        t["sig_day"] = t["sig_time"].dt.tz_convert("Asia/Jakarta").dt.tz_localize(None).dt.normalize()
        t["sym"] = t["code"]
        frames.append(t)
    return pd.concat(frames, ignore_index=True)


def cell(t: pd.DataFrame, rule: str, w: str, gate: str) -> dict:
    a = t[(t.strat == rule) & (t.window == w) & (t.gate == gate)]
    a1, a2 = a[a.k == 1.0], a[a.k == 2.0]
    s = C.summary(a1, YEARS[w], r2=a2["r"].to_numpy(float) if len(a2) else None)
    s["trades_2x"] = len(a2)
    return s


def select(cells: dict) -> dict:
    """PREREG: S = {r : K trades >= 15, K mean R > 0 at 1x and 2x}; gate expression from S."""
    out = {}
    for rule in RULES:
        S = [r for r in ORDER if (c := cells[rule]["K"][r]).get("trades", 0) >= MIN_TRADES
             and c.get("mean_r", -9) > 0 and c.get("mean_r_2x", -9) > 0]
        key = "+".join(S)
        expr = {"": None, "bull": 'regime("idx") > 0', "mixed": 'regime("idx") == 0', "bear": 'regime("idx") < 0',
                "bull+mixed": 'regime("idx") >= 0', "mixed+bear": 'regime("idx") <= 0', "bull+bear": 'regime("idx") != 0',
                "bull+mixed+bear": ""}[key]
        out[rule] = {"S": S, "gate": key or "OFF", "yaml_rule": expr}
    return out


def main() -> None:
    t = load()
    t.to_parquet(C.OUT / "hourly_trades.parquet", index=False)
    gates = ["all", *ORDER, "bull+mixed", "bull+bear", "mixed+bear", "bull+mixed+bear"]
    cells = {r: {w: {g: cell(t, r, w, g) for g in gates} for w in ("K", "A")} for r in RULES}
    sel = select(cells)
    json.dump({"cells": cells, "selection": sel}, open(C.OUT / "hourly_cells.json", "w"), indent=1, default=str)
    L = ["# Hourly regime cells (1x; mean R 2x in brackets). trades | win (BE) | mean R [2x] | PF | mean % | p5", ""]
    for r in RULES:
        L.append(f"## {r}   -> gate {sel[r]['gate']}  {sel[r]['yaml_rule']}")
        L += ["| window | gate | trades | /yr | win (BE) | mean R [2x] | PF | mean % | p5 | w/o top5% sym |", "|---|---|---|---|---|---|---|---|---|---|"]
        for w in ("K", "A"):
            for g in gates:
                c = cells[r][w][g]
                if not c.get("trades"):
                    L.append(f"| {w} | {g} | 0 | | | | | | | |")
                    continue
                L.append(f"| {w} | {g} | {c['trades']} | {c['per_year']} | {c['win']:.0%} ({c['be_win']:.0%}) | "
                         f"{c['mean_r']:+.3f} [{c.get('mean_r_2x', float('nan')):+.3f}] | {c['pf']} | {c['mean_pct']:+.2f} | "
                         f"{c['p5']:+.3f} | {c.get('mean_r_wo_top5pct_sym')} |")
        L.append("")
    (C.OUT / "hourly_cells.md").write_text("\n".join(L))
    print({r: sel[r]["gate"] for r in RULES})


if __name__ == "__main__":
    main()
