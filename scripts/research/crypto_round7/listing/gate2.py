"""Family G: age as a gate on the parents' real-engine trades. TRAINING grid (all logged); survivors go to gate3.py.
  gate = clock (spot age in bars / perp age in days), op (ge: age >= N | lt: age < N), N; optional perp-exists mask.
A gate on trades ignores that dropping a signal can let a later one be taken (one trade at a time); finalists are re-run
in the real engine from a YAML spec with the gate written as `sma(close, N) > 0`."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, engine_runs, sim

EPOCH = pd.Timestamp("1970-01-01", tz="UTC")
PARENTS = {"v2": ("strategies/crypto-crash-rebound-v2.yaml", 20), "v3": ("strategies/crypto-trend-donchian-v3.yaml", 126)}
NS = [10, 20, 30, 45, 60, 90, 120, 150, 180, 240, 300, 365, 420, 480]


def trades_with_age(P, path):
    key = {k: i for i, k in enumerate(zip(P.sym, P.day))}
    t = engine_runs.all_trades(path, sorted(lib.listings()["sym"]))
    t["day"] = (t.entry_time.dt.floor("D") - EPOCH).dt.days
    ix = np.array([key.get((s, d), -1) for s, d in zip(t.symbol, t.day)])
    assert (ix >= 0).all()
    t["age"], t["age_p"] = P.age[ix], P.age_p[ix]
    return t


def stats(t1, t2):
    r = t1.r.to_numpy()
    g = t1.groupby("day").r.mean()
    ts = float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))) if len(g) >= 3 and g.std(ddof=1) > 0 else float("nan")
    return {"n": len(r), "days": int(len(g)), "avg_r": round(float(r.mean()), 4), "win": round(100 * (r > 0).mean(), 1), "t": round(ts, 3),
            "r2x": round(float(t2.r.mean()), 4) if len(t2) else None}


def gate_mask(t, g):
    age = t.age if g["clock"] == "spot" else t.age_p
    m = (age >= g["N"]) if g["op"] == "ge" else (age < g["N"])
    if g.get("perp"):
        m &= t.age_p >= 0
    return m


if __name__ == "__main__":
    P = sim.Panel()
    n = 0
    with open(lib.OUT / "gate_train.jsonl", "w") as fh:
        for pk, (path, hold) in PARENTS.items():
            t = trades_with_age(P, path)
            end = (min(pd.Timestamp("2022-07-01", tz="UTC"), pd.Timestamp("2022-08-01", tz="UTC") - pd.Timedelta(days=max(30, hold))) - EPOCH).days
            t = t[t.day < end]
            t1, t2 = t[~t.x2], t[t.x2]
            base = stats(t1, t2)
            fh.write(json.dumps({"id": f"G-{pk}-base", "parent": pk, "gate": None, **base}) + "\n"); n += 1
            for clock in ("spot", "perp"):
                for op in ("ge", "lt"):
                    for N in NS:
                        for perp in (False, True):
                            g = {"clock": clock, "op": op, "N": N, "perp": perp}
                            m1, m2 = gate_mask(t1, g), gate_mask(t2, g)
                            if m1.sum() < 20:
                                continue
                            fh.write(json.dumps({"id": f"G-{pk}-{clock}-{op}-{N}-{int(perp)}", "parent": pk, "gate": g, **stats(t1[m1], t2[m2])}) + "\n"); n += 1
    print(n, "gate versions logged")
