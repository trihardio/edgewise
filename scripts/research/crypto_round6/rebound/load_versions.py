from __future__ import annotations
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib

def load(name="versions_stage1.jsonl", key="train") -> pd.DataFrame:
    rows = []
    with (lib.OUT / name).open() as f:
        for ln in f:
            d = json.loads(ln)
            v, s = d["v"], d.get(key) or {}
            rows.append({"managed": d["managed"], "fam": v["fam"], "uni": v["uni"], "nconf": len(v["conf"]), "min": v["min"],
                         "stopk": v["stop"][0], "stopv": v["stop"][1], "xr": str(v["xr"]), "ts": v["ts"], "tgt": str(v["tgt"]),
                         "floor": next((c[2] for c in v["trig"] if c[0] == "dvol30"), 0.0), "spec": ln, **s})
    return pd.DataFrame(rows)
