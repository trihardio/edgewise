"""Share of a version's validation trades that Donchian v3 / Crash Rebound v2 (real engine, same cut bars) also take."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, checks, versions as V

def parent_trades(name, uni):
    t = pd.read_parquet(lib.OUT / f"baseline_{name}.parquet")
    t = t[~t["x2"]]
    t = t[lib.r2.member_mask(t, lib.members(uni))]
    return t[(t.entry_time >= lib.VAL_START) & (t.entry_time < lib.CUT)]

def overlap(P, v, win="val"):
    tr, m = checks.trades_in(P, v, win)
    i = tr["i"][m]
    mine = pd.DataFrame({"symbol": P.sym[i], "entry": P.t[i], "exit": P.t[tr["k"][m]]})
    out = {"n": len(mine)}
    for name, key in (("crypto-trend-donchian-v3", "donchian_v3"), ("crypto-crash-rebound-v2", "rebound_v2")):
        p = parent_trades(name, v['uni'])
        same = mine.merge(p[["symbol", "entry_time"]], left_on=["symbol", "entry"], right_on=["symbol", "entry_time"], how="inner")
        # my entry day inside a parent position on the same coin
        pp = p[["symbol", "entry_time", "exit_time"]]
        j = mine.reset_index().merge(pp, on="symbol", how="left")
        inside = j[(j.entry >= j.entry_time) & (j.entry <= j.exit_time)]["index"].nunique()
        near = j[(j.entry >= j.entry_time - pd.Timedelta("3D")) & (j.entry <= j.exit_time)]["index"].nunique()
        flag = np.zeros(len(mine), bool)
        flag[np.unique(j[(j.entry >= j.entry_time) & (j.entry <= j.exit_time)]["index"].to_numpy())] = True
        r = tr["r"][m]
        out[key + "_R"] = {"inside_n": int(flag.sum()), "inside_meanR": float(r[flag].mean()) if flag.any() else None,
                           "outside_n": int((~flag).sum()), "outside_meanR": float(r[~flag].mean()) if (~flag).any() else None}
        out[key] = {"parent_trades": len(p), "same_coin_same_entry_day": int(len(same.drop_duplicates(["symbol", "entry"]))),
                    "same_pct": round(100 * len(same.drop_duplicates(["symbol", "entry"])) / len(mine), 1),
                    "inside_parent_position_pct": round(100 * inside / len(mine), 1), "entry_within_3d_before_or_inside_pct": round(100 * near / len(mine), 1)}
    # any parent
    return out

if __name__ == "__main__":
    P = V.panel()
    cid = int(sys.argv[1]); src = sys.argv[2] if len(sys.argv) > 2 else "validation.jsonl"
    for ln in open(lib.OUT / src):
        d = json.loads(ln)
        if d["id"] == cid:
            print(json.dumps(overlap(P, d["v"]), indent=1)); break
