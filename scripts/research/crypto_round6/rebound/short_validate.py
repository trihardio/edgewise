"""The short versions that pass the training screens (list from versions_short.jsonl): one validation look, stats only."""
from __future__ import annotations
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, checks, search2, versions as V, load_versions as LV

d = LV.load("versions_short.jsonl")
g = d[(d.n >= 100) & (d.days >= 40) & (d.r >= 0.10) & (d.r_x2 > 0.05) & (d.t >= 2.0) & (d.r_wo3cm > 0.03) & (d.yrs_pos >= d.yrs - 1)]
P = V.panel()
out = []
for spec in g["spec"]:
    v = search2.as_tuples(json.loads(spec)["v"])
    s = checks.val_stats(P, v)
    row = {"fam": v["fam"], "uni": v["uni"], "managed": bool(v.get("man")), "trig": [list(c) for c in v["trig"]], "train_r": float(g[g.spec == spec].r.iloc[0]),
           "val": {k: s.get(k) for k in ("n", "days", "r", "r_x2", "win", "be", "pf", "t", "by_year")}}
    out.append(row)
    print(row["fam"], row["uni"], "man" if row["managed"] else "plain", "train r", row["train_r"], "val n", s.get("n"), "r", round(s.get("r", float("nan")), 3), "x2", round(s.get("r_x2", float("nan")), 3), "t", round(s.get("t", float("nan")), 2))
(lib.OUT / "short_validation.json").write_text(json.dumps(out, default=float, indent=1))
