from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib
from summarize_val import load

eng = {}
for r in json.load(open(lib.OUT / "engine_survivors.json")):
    if not r.get("needs_new_dsl"):
        eng[(r["id"], r["man"])] = r
for r in json.load(open(lib.OUT / "engine_survivors2.json")):
    if r["file"] != "validation.jsonl" and not r.get("needs_new_dsl"):
        eng[(r["id"], r["man"])] = r
rows = []
for name in ("validation.jsonl", "validation2.jsonl", "validation_base.jsonl"):
    d = load(name)
    for _, r in d.iterrows():
        raw = [json.loads(l) for l in open(lib.OUT / name)]
    raws = {(x["id"], x["managed"]): x for x in raw}
    for _, r in d.iterrows():
        x = raws[(r.id, r.man)]
        e = eng.get((r.id, r.man), {})
        by = x["val"].get("by_year", {})
        rows.append({"file": name, "id": r.id, "man": r.man, "ok": r.ok, "uni": r.uni, "fam": r.fam, "n": r.n, "days": r.days, "ev": r.ev, "py": round(r.py, 1), "win": round(r.win, 1), "be": round(r.be, 1),
                     "r": round(r.r, 3), "r2": round(r.r2, 3), "pf": round(x["val"]["pf"], 2), "t": round(r.t, 2), "t_ev": round(r.t_ev, 2), "dd95": round(r.dd95, 2),
                     "any": r.get("any"), "same": r.get("same"), "w3c": round(r.w3c, 3), "w3m": round(r.w3m, 3), "yrs": {k: round(v[1], 2) for k, v in by.items()}, "nb_min": round(r.nb_min, 3),
                     "demo": e.get("demo_pct"), "demo_dd": e.get("demo_dd"), "grade": e.get("grade"), "needs_new_dsl": any(c[0].startswith("br_") for c in x["v"]["trig"] + x["v"]["conf"]), "n_tr": r.n_tr, "r_tr": round(r.r_tr, 3)})
t = pd.DataFrame(rows)
t = t.drop_duplicates(subset=["id", "man"]).sort_values(["ok", "demo"], ascending=[False, False])
t.to_json(lib.OUT / "survivor_table.json", orient="records", indent=1)
s = t[t.ok & ~t.needs_new_dsl]
print(len(t), "versions on validation;", int(t.ok.sum()), "pass every finalist check;", int((t.ok & t.needs_new_dsl).sum()), "of those need a breadth DSL function")
print(s[["id", "man", "uni", "n", "days", "py", "win", "be", "r", "r2", "pf", "t", "demo", "demo_dd", "grade"]].head(40).to_string(index=False))
