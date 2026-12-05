"""Training-side numbers for the best training cells (and log the neighbour validation looks that were not in the advanced list)."""
import glob, json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evlib as L
sys.path.insert(0, str(L.ROOT / "scripts" / "research"))
import score as S
import crypto_round2 as r2

# 1) log neighbour looks (cells whose validation trades exist but are not in cells_valid.csv)
V = pd.read_csv(L.OUT / "cells_valid.csv")
have = set(V.id)
cl = {c["id"]: c for c in S.cells()}
rows = []
for f in sorted(glob.glob(str(L.OUT / "trades" / "*_valid.parquet"))):
    cid = Path(f).name[:-len("_valid.parquet")]
    if cid in have or cid not in cl:
        continue
    rows.append(S.summarize(pd.read_parquet(f), cl[cid]))
with open(L.OUT / "versions.jsonl", "a") as fh:
    for r in rows:
        fh.write(json.dumps({"split": "valid_neighbor", "prereg_sha": S.SHA, **r}, default=str) + "\n")
print("neighbour validation looks logged:", len(rows))

# 2) training panel for the best training cells and the validation-picked ones
E = pd.read_parquet(L.OUT / "events.parquet")
out = []
for cid in ["N1_perp_s_d6_H72_S6_E2", "N1_all_s_d6_H72_S6_E2", "N1_perp_s_d0_H24_S12_E1", "N1_all_s_d6_H24_S6_E2",
            "N2_upbit_s_d6_H72_S6_E1", "N2_upbit_s_d6_H72_S6_E2"]:
    c = cl[cid]
    tt = S.run_cell((c, "train")); a = tt[~tt.x2]
    ev = S.event_set(c["set"], "train")
    yrs = max((ev.t_known.max() - ev.t_known.min()).days / 365.25, 1.0)
    t, nd = L.t_by_day(a["entry_time"], a["r"].to_numpy())
    d = {"id": cid, **L.r_stats(a["r"].to_numpy()), "t_day": round(t, 2), "days": nd, "per_year": round(len(a) / yrs, 1),
         "r_x2": round(float(tt[tt.x2]["r"].mean()), 3), "r_real": round(float(a["r_real"].mean()), 3),
         "avg_net_pct": round(float((a.pnl / (a.qty * a.entry)).mean() * 100), 2),
         "wo_best3_coins": round(float(a[~a.symbol.isin(a.groupby("symbol")["r"].sum().nlargest(3).index)]["r"].mean()), 3)}
    ev2 = r2.evaluate(tt, pd.DataFrame(), "intraday", yrs)
    d.update(demo_pct=ev2["demo_pct"], demo_dd=ev2["demo_dd"], app_grade=ev2["grade"])
    out.append(d)
    print(json.dumps(d, default=str))
(L.OUT / "train_panels.json").write_text(json.dumps(out, default=str, indent=1))
