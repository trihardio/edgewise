"""One verdict table from design-<GROUP>.json files (analyze.py output). Writes summary.csv beside them."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

rows = []
for g in ("LDS", "DON", "CR", "SQZ", "ICT"):
    f = lib.OUT / f"design-{g}.json"
    if not f.exists():
        continue
    res = json.loads(f.read_text())[g]
    for job, r in res.items():
        v, tr, gate = r["val"], r["train"], r.get("gate", {})
        po = r.get("per_order", {})
        c = v.get("controls", {})
        rows.append({
            "group": g, "job": job, "tr_n": tr.get("trades", 0), "tr_R": tr.get("avg_r"),
            "val_n": v.get("trades", 0), "val_R": v.get("avg_r"), "val_R2x": v.get("avg_r_2x"), "t": v.get("t_day"),
            "days": v.get("entry_days"), "coins": v.get("coins"), "win": v.get("win_pct"), "be": v.get("be_win_pct"),
            "per_yr": v.get("per_year"), "pf": v.get("pf"), "hold": v.get("median_hold_bars"),
            "ord_R_val": po.get("val", {}).get("r_per_order"), "fill_val": po.get("val", {}).get("fill_pct"),
            "ord_R_tr": po.get("train", {}).get("r_per_order"),
            "d_val": gate.get("delta_val"), "d_tr": gate.get("delta_train"),
            "sd_beats": c.get("same_day_beats"), "ad_beats": c.get("any_day_beats"),
            "wo_5pct_coins": v.get("without_best_5pct_coins"), "wo_5_days": v.get("without_best_5_days"),
            "demo": (v.get("demo") or {}).get("final_pct"), "demo_dd": (v.get("demo") or {}).get("max_dd_pct"),
            "worst_m": (v.get("demo") or {}).get("worst_month_pct"),
            "gates": "".join(k[0] for k in ("1_delta", "2_level", "3_count", "4_t", "5_random") if gate.get(k)),
            "PASS": gate.get("pass"), "flag_wr_up_R_down": gate.get("flag_winrate_up_r_down")})
df = pd.DataFrame(rows)
df.to_csv(lib.OUT / "summary.csv", index=False)
pd.set_option("display.width", 250)
cols = sys.argv[1:] or ["group", "job", "tr_n", "tr_R", "val_n", "val_R", "val_R2x", "t", "win", "be", "per_yr",
                        "ord_R_val", "fill_val", "d_val", "d_tr", "sd_beats", "gates", "PASS"]
print(df[cols].to_string(index=False))
