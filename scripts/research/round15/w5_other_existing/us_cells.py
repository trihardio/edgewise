"""US rules: design cells by SPY label, the mechanical gate and exit selection (PREREG), validation reads of the chosen.
Reads out/us_trades.pkl. Writes out/us_cells.json and out/us_cells.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

SPLIT = pd.Timestamp("2018-01-01")
YEARS = {"design": 8.2, "validation": 8.9}  # 2009-10..2017-12 and 2018-01..2026-11
RULES = ["gap-drift", "oversold-reversal", "harmonic-prz"]
LABELS = ["bull", "mixed", "bear"]


def sub(t: pd.DataFrame, rule: str, var: str, gate: str, period: str | None, k: float, regime: str | None = None):
    a = t[(t.rule == rule) & (t.variant == var) & (t.gate == gate) & (t.k == k)]
    if period == "design":
        a = a[a.sig_day < SPLIT]
    elif period == "validation":
        a = a[a.sig_day >= SPLIT]
    if regime:
        a = a[a.regime == regime]
    return a


def cell(t, rule, var, gate, period, regime=None) -> dict:
    a1, a2 = sub(t, rule, var, gate, period, 1.0, regime), sub(t, rule, var, gate, period, 2.0, regime)
    if not len(a1):
        return {"trades": 0}
    s = C.summary(a1, YEARS.get(period or "", None), r2=a2["r"].to_numpy(float) if len(a2) else None)
    s["mean_pct_2x"] = round(float(a2["pct"].mean()), 3) if len(a2) else None
    return s


def main() -> None:
    t = pd.read_pickle(C.OUT / "us_trades.pkl")
    t["sig_day"] = pd.to_datetime(t["sig_day"])
    out = {"rules": {}}
    for r in RULES:
        o = {"cells": {}, "gate": {}, "exit": {}}
        for per in ("design", "validation"):
            o["cells"][per] = {"all": cell(t, r, "U", "all", per)}
            for lab in LABELS:
                o["cells"][per][lab] = cell(t, r, "U", "all", per, lab)  # post-hoc label of the ungated trades
        # gate: exclude labels with design trades >= 10 and mean R (2x) <= 0
        excl = [lab for lab in LABELS if (c := o["cells"]["design"][lab]).get("trades", 0) >= 10 and c.get("mean_r_2x", 9) <= 0]
        S = [lab for lab in LABELS if lab not in excl]
        o["gate"] = {"excluded": excl, "S": S, "gate_key": "+".join(S) if excl else "none"}
        # exit: best design mean pct net at 2x among U, E1, E2 (gate all)
        d = {v: cell(t, r, v, "all", "design") for v in ("U", "E1", "E2")}
        o["exit"]["design"] = d
        best = max(d, key=lambda v: (d[v].get("mean_pct_2x") if d[v].get("trades") else -99, v == "U"))
        o["exit"]["chosen"] = best
        o["exit"]["validation_all_variants_NOT_READ_FOR_CHOICE"] = None
        # reads (validation, once): unchanged, chosen gate, chosen exit, combination
        reads = {"unchanged": {"design": d["U"], "validation": cell(t, r, "U", "all", "validation")}}
        if excl and S:
            gk = "+".join(S)
            reads["gate"] = {"key": gk, "design": cell(t, r, "U", gk, "design"), "validation": cell(t, r, "U", gk, "validation")}
        if best != "U":
            reads["exit"] = {"variant": best, "design": d[best], "validation": cell(t, r, best, "all", "validation")}
        if excl and S and best != "U":
            gk = "+".join(S)
            reads["combo"] = {"variant": best, "key": gk, "design": cell(t, r, best, gk, "design"),
                              "validation": cell(t, r, best, gk, "validation")}
        o["reads"] = reads
        out["rules"][r] = o
    json.dump(out, open(C.OUT / "us_cells.json", "w"), indent=1, default=str)
    L = ["# US cells (mean R 1x [2x]; mean % net 1x)", ""]
    for r, o in out["rules"].items():
        L.append(f"## {r}: excluded labels {o['gate']['excluded']}, exit chosen {o['exit']['chosen']}")
        L += ["| period | label | trades | /yr | win (BE) | mean R [2x] | PF | mean % | p5 |", "|---|---|---|---|---|---|---|---|---|"]
        for per in ("design", "validation"):
            for lab in ("all", *LABELS):
                c = o["cells"][per][lab]
                if not c.get("trades"):
                    L.append(f"| {per} | {lab} | 0 | | | | | | |")
                    continue
                L.append(f"| {per} | {lab} | {c['trades']} | {c['per_year']} | {c['win']:.0%} ({c['be_win']:.0%}) | "
                         f"{c['mean_r']:+.3f} [{c.get('mean_r_2x', float('nan')):+.3f}] | {c['pf']} | {c['mean_pct']:+.2f} | {c['p5']:+.3f} |")
        L += ["", "design exits (gate all): " + "; ".join(
            f"{v}: n={c.get('trades')} R {c.get('mean_r')} [{c.get('mean_r_2x')}] %2x {c.get('mean_pct_2x')}" for v, c in o["exit"]["design"].items()), ""]
    (C.OUT / "us_cells.md").write_text("\n".join(L))
    print({r: (o["gate"]["excluded"], o["exit"]["chosen"]) for r, o in out["rules"].items()})


if __name__ == "__main__":
    main()
