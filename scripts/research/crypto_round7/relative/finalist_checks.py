"""Extra validation checks of a version: other random seeds, concentration, half-years, coins, months."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, checks, evalr, versions as V

def run(cid, src="validation.jsonl"):
    P = V.panel()
    v = next(json.loads(ln)["v"] for ln in open(lib.OUT / src) if json.loads(ln)["id"] == cid)
    out = {"id": cid, "spec": v}
    out["seeds"] = {s: {k: round(x, 3) for k, x in checks.random_checks(P, v, 200, s).items()} for s in (11, 13, 17)}
    tr, m = checks.trades_in(P, v, "val")
    i, r = tr["i"][m], tr["r"][m]
    mon = {}
    for mm, x in zip(P.month[i], r):
        mon[mm] = mon.get(mm, 0) + x
    out["total_R"] = float(r.sum())
    out["months_pos"] = [int(sum(1 for x in mon.values() if x > 0)), len(mon)]
    out["top3_month_R"] = {a: round(b, 1) for a, b in sorted(mon.items(), key=lambda z: -z[1])[:3]}
    h = np.array([f"{y}H{1 if int(mm[5:]) <= 6 else 2}" for y, mm in zip(P.year[i], P.month[i])])
    out["half_year"] = {x: [int((h == x).sum()), round(float(r[h == x].mean()), 3)] for x in sorted(set(h))}
    sc = {}
    for s_, x in zip(P.sym[i], r):
        sc[s_] = sc.get(s_, 0) + x
    out["top3_coins"] = {a: round(b, 1) for a, b in sorted(sc.items(), key=lambda z: -z[1])[:3]}
    out["win"] = float(100 * (r > 0).mean())
    out["avg_win_R"], out["avg_loss_R"] = float(r[r > 0].mean()), float(r[r <= 0].mean())
    out["stop_pct"] = float(100 * (tr["why"][m] == 0).mean()); out["target_pct"] = float(100 * (tr["why"][m] == 5).mean())
    out["time_pct"] = float(100 * (tr["why"][m] == 2).mean()); out["rule_pct"] = float(100 * (tr["why"][m] == 1).mean())
    s = evalr.full_stats(P, tr, m, checks.VAL_YEARS)
    out["stats"] = {k: (round(x, 3) if isinstance(x, float) else x) for k, x in s.items()}
    # trades by entry year of the signal, number of concurrent positions
    ent_day = P.day[i]; ex_day = P.day[tr["k"][m]]
    days = np.arange(ent_day.min(), ex_day.max() + 1)
    conc = np.array([((ent_day <= d) & (ex_day >= d)).sum() for d in days])
    out["concurrent_max"], out["concurrent_mean"] = int(conc.max()), float(conc.mean())
    return out

if __name__ == "__main__":
    cid = int(sys.argv[1])
    o = run(cid, sys.argv[2] if len(sys.argv) > 2 else "validation.jsonl")
    (lib.OUT / f"finalist_checks_{cid}.json").write_text(json.dumps(o, indent=1, default=float))
    print(json.dumps({k: v for k, v in o.items() if k != "spec"}, default=float))
