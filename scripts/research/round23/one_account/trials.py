"""every version tried, one line each, from the result tables"""
import pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; o = []
for f, k in (("r1_1", ["rule", "f"]), ("r2", ["stash", "pays", "f"]), ("r3", ["rule", "f"]), ("r4", ["on", "rule", "f"]), ("r6", ["rule"]), ("r8", ["share", "size"]), ("r9", ["rule", "f"]), ("r10", ["rule", "f"]), ("r12", ["rule", "cut", "back", "size"]), ("r15", ["rule"]), ("r16", ["account", "outside"])):
    d = pd.read_csv(D / f"{f}.csv"); c = "case" if "case" in d else "edge" if "edge" in d else "p" if "p" in d else None
    if c: d = d[d[c].isin(["plan", "plan, crashes too", 0.0])]
    g = d.groupby(k, sort=False)[["yr", "bad", "half"]].mean().round(2).reset_index(); o += [dict(script=f, version=" | ".join(str(r[a]) for a in k), planned_yr=r.yr, bad_case=r.bad, half=r.half) for _, r in g.iterrows()]
for f in ("r5", "r13"): o += [dict(script=f + " real days", version=l[:46].strip()) for l in (D / f"{f}.txt").read_text(encoding="utf-8").splitlines() if (f == "r5" and "  " in l[:47] and l[:1].islower() and ("." in l[47:]) and "picked" not in l) or (f == "r13" and "{'yr'" in l)]
o += [dict(script="r11 real days", version=f"{a}: {v}") for a in ("steady", "aggressive") for v in ("now", "20% outside", "+ interest", "+ cut", "band 30% monthly", "band + 20% outside", "band + interest", "band + cut")]
t = pd.DataFrame(o); t.to_csv(D.parent / "trials.csv", index=False); print(len(t)); print(t.script.value_counts(sort=False).to_dict())
