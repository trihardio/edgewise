"""Monte Carlo and demo account for the finalist V33 (design, validation, both), 1x and 2x costs. out/final_V33.json"""
import json

import pandas as pd

import common as C
import mc_demo as M

df = pd.read_parquet(C.OUT / "r2b_15.parquet")
df = df[df.ver == "V33"]
out = {}
for name, part in (("design", df[df.split == "design"]), ("validation", df[df.split == "validation"]), ("all", df)):
    o = {}
    for col in ("R1", "R2"):
        o[f"mc_{col}"] = M.monte_carlo(part, col)
        for risk in (0.25, 1.0):
            o[f"demo_{col}_{risk}"] = M.demo(part, risk, col)
    out[name] = o
(C.OUT / "final_V33.json").write_text(json.dumps(out, indent=1, default=str))
for k, v in out.items():
    print(k, "MC R1", {a: [round(x, 3) for x in b] if isinstance(b, list) else round(b, 3) for a, b in v["mc_R1"].items()})
    for r in (0.25, 1.0):
        for col in ("R1", "R2"):
            d = v[f"demo_{col}_{r}"]
            print(f"  demo {col} {r}%: total {d['total%']:.2f}% maxDD {d['maxdd%']:.2f}% taken {d['taken']} tr/yr {d['trades/yr']:.1f} "
                  f"skip_risk {d['skipped_open_risk']} skip_day {d['skipped_day_loss']} halt {d['halt_date']} shuffles {[round(x,1) for x in d['total%_p5_p50_p95']]} dd {[round(x,1) for x in d['maxdd%_p5_p50_p95']]} notional {d['notional%_mean']:.0f}%")
