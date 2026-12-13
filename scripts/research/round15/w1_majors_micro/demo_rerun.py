"""Recompute the demo-account block of out/validation.json from the saved trade files (no new simulation; fixes the
same-day shuffle, which let an exit be booked before its own entry)."""
import json

import pandas as pd
import yaml

import evalx
import lib

LIM = yaml.safe_load((lib.ROOT / "config" / "risk.yaml").read_text())["account"]
TR = lib.OUT / "trades"
res = json.loads((lib.OUT / "validation.json").read_text())
for r in res:
    vid = r["v"]["id"]
    demo = {}
    for name in ("design", "validation"):
        for k in (1, 2):
            t = pd.read_parquet(TR / f"{vid}_{name}_k{k}.parquet")
            for rp in (0.25, 1.0):
                demo[f"{name}_k{k}_risk{rp}"] = evalx.demo(t, rp, LIM, shuffle=500 if k == 1 else 0)
    r["demo"] = demo
(lib.OUT / "validation.json").write_text(json.dumps(res, indent=1, default=str))
print("ok", [r["v"]["id"] for r in res])
