"""Real-engine check of a frozen finalist against the fast simulator, trade by trade (validation entries).
Env LISTING_TRIM_PERP=1 (the coin's bars start at its first perp candle: what the live scan loads) and LISTING_AGE=1 (the
harness-only listing_age() DSL input) must be set. Usage: engine_check.py <spec.yaml> <version id> <stage file>"""
import sys, json, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
assert os.environ.get("LISTING_TRIM_PERP") == "1" and os.environ.get("LISTING_AGE") == "1"
import numpy as np, pandas as pd
import lib, engine_runs, sim, val, space
def main():
    spec, vid, stage = sys.argv[1], sys.argv[2], sys.argv[3]
    v = next(r for r in map(json.loads, open(lib.OUT / stage)) if r["id"] == vid)["v"]
    L = lib.listings()
    coins = sorted(L[L.perp.notna()].sym)
    t = engine_runs.all_trades(spec, coins, workers=2)
    t["day"] = (t.entry_time.dt.floor("D") - lib.pd.Timestamp("1970-01-01", tz="UTC")).dt.days
    w = t[(t.day >= val.V0) & (t.day <= val.V1)]
    e1, e2 = w[~w.x2].copy(), w[w.x2]
    P = sim.Panel()
    a = val.run(P, v)
    s = pd.DataFrame({"symbol": P.sym[a["i"]], "day": P.day[a["i"]], "r_sim": a["r"], "exit_day": P.day[a["k"]]})
    m = s.merge(e1[["symbol", "day", "r", "bars", "reason"]], on=["symbol", "day"], how="outer", indicator=True)
    print("engine trades", len(e1), "sim trades", len(s), "matched", int((m._merge == "both").sum()), "engine only", int((m._merge == "right_only").sum()), "sim only", int((m._merge == "left_only").sum()))
    b = m[m._merge == "both"]
    print("max |R diff| on matched", float((b.r - b.r_sim).abs().max()), " mean R engine", round(float(e1.r.mean()), 4), "sim", round(float(s.r_sim.mean()), 4), "engine 2x", round(float(e2.r.mean()), 4))
    print(m[m._merge != "both"].head(12).to_string())


if __name__ == "__main__":
    main()
