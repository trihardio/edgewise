"""Initial state.json: v0 of each strategy with its choose / check scores (from v0.py's design trades)."""
import json
import os
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import pandas as pd
import lib
import passrun

st = json.loads(passrun.STATE.read_text()) if passrun.STATE.exists() else {}
for s in ("x1", "x2"):
    f = lib.HERE / "out" / f"v0_{s}_design.parquet"
    if not f.exists() or s in st:
        continue
    t = pd.read_parquet(f)
    spec = {"name": f"{s.upper()}-v0"}
    st[s] = {"current": spec, "choose": passrun.score_slice(s, t, "choose"), "check": passrun.score_slice(s, t, "check")}
    for sl in ("choose", "check"):
        passrun.log_version(s, spec, sl, st[s][sl], 0, "v0")
    print(s, {k: st[s]["choose"][k] for k in ("ret_yr", "dd", "n_yr", "meanR")}, {k: st[s]["check"][k] for k in ("ret_yr", "dd", "n_yr", "meanR")})
passrun.STATE.write_text(json.dumps(st, indent=1, default=str))
