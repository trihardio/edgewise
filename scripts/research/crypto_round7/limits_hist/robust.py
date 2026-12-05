"""Robustness lines (information only; no rule is changed): the limit plan's R per plan and t, hold and protect, on (all) the sample,
(no gaps) plans whose candle window and order wait have no missing bar, (no censored) trades that ended by stop or target, and
(gross) R per fill before fees and funding (after stop slippage)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import numpy as np
from analyze import arm_stats, load
from common import OUT

out = {}
for kind, k in (("swing", 1), ("intraday", 24)):
    d = load(kind, k)
    for side in ("long", "short"):
        x = d[d["side"] == side]
        nogap = x[(x["gap_lb"] == 0) & (x["gap_wait"] == 0)]
        cens = x[~((x["L_hold_reason"] == 2) | (x["L_prot_reason"] == 2))]
        for lab, z in (("all", x), ("no gaps", nogap), ("no censored", cens)):
            rec = {a: arm_stats(z, f"L_{a}", 1.0) for a in ("hold", "prot")}
            out[f"{kind}|{side}|{lab}"] = {a: {"plans": r["plans"], "R/plan": r["R/plan"], "t": r["t"]} for a, r in rec.items()}
        f = x["L_hold_filled"].fillna(False).astype(bool)
        out[f"{kind}|{side}|gross"] = {"R/fill": round(float(x.loc[f, "L_hold_r"].mean()), 4), "fees R/fill": round(float(x.loc[f, "L_hold_fee_r"].mean()), 4),
                                       "funding R/fill": round(float(x.loc[f, "L_hold_fund_r"].mean()), 4),
                                       "R/fill before fees+funding": round(float((x.loc[f, "L_hold_r"] + x.loc[f, "L_hold_fee_r"] + x.loc[f, "L_hold_fund_r"]).mean()), 4),
                                       "stop % of price (median)": round(float((x["dist0"] / x["L"]).median() * 100), 2),
                                       "censored fills": int(((x["L_hold_reason"] == 2) & f).sum()), "gap plans %": round(100 * float(((x["gap_lb"] > 0) | (x["gap_wait"] > 0)).mean()), 2)}
        lv = x.groupby("level").apply(lambda z: arm_stats(z, "L_hold", 1.0)["R/plan"]).round(3).to_dict()
        out[f"{kind}|{side}|by level R/plan hold"] = lv
(OUT / "robust.json").write_text(json.dumps(out, indent=1, default=float))
for k_, v in out.items():
    print(k_, v)
