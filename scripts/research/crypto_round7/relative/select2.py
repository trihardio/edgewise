"""Stage 2 selection from TRAINING numbers only: filter the stage-1 log, keep the best per cluster, write cands.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib

MIN_N, MIN_DAYS, MIN_T = int(sys.argv[1]) if len(sys.argv) > 1 else 200, 100, float(sys.argv[2]) if len(sys.argv) > 2 else 2.5
rows = []
for ln in open(lib.OUT / (sys.argv[3] if len(sys.argv) > 3 else "versions_stage1.jsonl")):
    d = json.loads(ln)
    s = d["train"]
    v = d["v"]
    rows.append({"id": d["id"], "fam": v["fam"], "side": v["side"], "uni": v["uni"], "n": s.get("n", -1), "r": s.get("r"), "win": s.get("win"),
                 "t": s.get("t"), "t_ev": s.get("t_ev"), "days": s.get("days"), "yrs_pos": s.get("yrs_pos"), "yrs": s.get("yrs"),
                 "r_wo3c": s.get("r_wo3c"), "r_wo3m": s.get("r_wo3m"), "trig": "+".join(c[0] for c in v["trig"]),
                 "stop": v["stop"][0], "man": json.dumps(v["man"]) if v["man"] else "", "tgt": str(v["tgt"]), "spec": json.dumps(v)})
d = pd.DataFrame(rows)
print("versions", len(d))
print(d.groupby(["fam", "side"]).apply(lambda g: pd.Series({"n_versions": len(g), "traded>=100": int((g.n >= 100).sum()), "r>0": int(((g.n >= 100) & (g.r > 0)).sum()),
       "t>=2.5": int(((g.n >= MIN_N) & (g.t >= 2.5)).sum()), "t>=3": int(((g.n >= MIN_N) & (g.t >= 3)).sum())}), include_groups=False).to_string())
ok = d[(d.n >= MIN_N) & (d.days >= MIN_DAYS) & (d.r > 0) & (d.t >= MIN_T) & (d.r_wo3c > 0) & (d.r_wo3m > 0) & (d.yrs_pos >= np.ceil(0.6 * d.yrs))].copy()
print("pass training filter:", len(ok))
ok = ok.sort_values("t", ascending=False)
# cluster key: family, side, universe, the trigger feature set; keep the best 6 of each cluster, then at most 700 overall
ok["cl"] = ok.fam + "|" + ok.side + "|" + ok.trig
keep = ok.groupby("cl").head(6)
print("after cluster cap:", len(keep), "clusters:", ok.cl.nunique())
keep = keep.head(int(sys.argv[5]) if len(sys.argv) > 5 else 700)
print(keep.groupby(["fam", "side"]).size().to_string())
(lib.OUT / (sys.argv[4] if len(sys.argv) > 4 else "cands.json")).write_text(json.dumps([json.loads(s) for s in keep.spec], default=float))
keep.drop(columns="spec").to_csv(lib.OUT / ((sys.argv[4] if len(sys.argv) > 4 else "cands.json") + ".train.csv"), index=False)
print(keep.head(15)[["id", "fam", "side", "uni", "trig", "n", "r", "win", "t", "yrs_pos", "yrs", "stop", "man"]].round(3).to_string())
