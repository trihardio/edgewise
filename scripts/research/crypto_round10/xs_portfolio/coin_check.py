"""Context for the coin-concentration check (descriptive; the pre-declared gate verdict does not change).

Design rows only. For the versions closest to the gate it reports:
  - the same "without the best 5% of coins" number for 200 random baskets (seed 7), to show where the real book sits;
  - a re-run with the best 5% of coins removed from the universe (other coins take their places);
  - equal-weight long and short of the whole top-30 universe (benchmarks for the single legs).
Writes coin_check.json.

  .venv/bin/python -I scripts/research/crypto_round10/xs_portfolio/coin_check.py
"""

import copy
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_design as rd  # noqa: E402
import xs  # noqa: E402

D = xs.Data()
reb = D.mondays(xs.FIRST_REB, xs.CUT)
design = json.loads((xs.OUT / "design.json").read_text())
b1, b2 = design["_meta"]["best_p1"], design["_meta"]["best_p2"]
COMB = f"P1+P2 equal risk ({b1} + {b2})"


def book(Dx, name):
    if name == COMB:
        return xs.equal_risk(Dx, reb, xs.targets(Dx, reb, rd.BASE[b1])[0], xs.targets(Dx, reb, rd.BASE[b2])[0])[0]
    return xs.targets(Dx, reb, rd.BASE[name])[0]


def short(m):
    return {k: round(m[k], 3) for k in ("sharpe", "total_pct", "max_dd_pct", "half1_pct", "half2_pct",
                                        "without_best5pct_coins_sum_pct", "net_sum_pct") if k in m}


out = {}
for name in (b1, "P1-7d-top30", COMB):
    run = xs.simulate(D, reb, book(D, name), 1.0, track=True)
    m = xs.metrics(D, run)
    net = run["cp"] + run["cf"] - run["cc"]
    used = np.where((run["wn"] != 0).any(axis=0))[0]
    kx = max(1, int(np.ceil(0.05 * len(used))))
    excl = used[np.argsort(-net[used])[:kx]]
    D2 = copy.copy(D)
    D2.QV = D.QV.copy()
    D2.QV[:, excl] = 0.0                                   # never in the universe
    W2 = book(D2, name)
    m1x = xs.metrics(D2, xs.simulate(D2, reb, W2, 1.0, track=True))
    m2x = xs.metrics(D2, xs.simulate(D2, reb, W2, 2.0))
    rng = np.random.default_rng(rd.SEED)
    pools = [xs.targets(D, reb, rd.BASE[n])[1] for n in (b1, b2)]
    vals = []
    for _ in range(rd.DRAWS):
        if name == COMB:
            Wr = xs.equal_risk(D, reb, rd.random_W(D, pools[0], rd.n_leg(rd.BASE[b1]), rng),
                               rd.random_W(D, pools[1], rd.n_leg(rd.BASE[b2]), rng))[0]
        else:
            Wr = rd.random_W(D, xs.targets(D, reb, rd.BASE[name])[1] if name != b1 else pools[0],
                             rd.n_leg(rd.BASE[name]), rng)
        vals.append(xs.metrics(D, xs.simulate(D, reb, Wr, 1.0, track=True))["without_best5pct_coins_sum_pct"])
    vals = np.array(vals)
    out[name] = {"real": short(m), "excluded_coins": [D.syms[c] for c in excl],
                 "rerun_without_them_1x": short(m1x), "rerun_without_them_2x_sharpe": round(m2x["sharpe"], 3),
                 "random_without_best5pct_p50": float(np.median(vals)), "random_without_best5pct_p95": float(np.percentile(vals, 95)),
                 "real_pct_vs_random": float((vals < m["without_best5pct_coins_sum_pct"]).mean() * 100)}
    print(name, json.dumps(out[name])[:600], flush=True)
for side, lab in ((1, "long"), (-1, "short")):
    W = np.zeros((len(reb), D.M))
    for i, t in enumerate(reb):
        u = xs.universe(D, int(t), 30)
        W[i, u] = side / len(u)
    out[f"benchmark_equal_weight_{lab}_top30"] = {"1x": short(xs.metrics(D, xs.simulate(D, reb, W, 1.0, track=True))),
                                                  "2x_sharpe": round(xs.metrics(D, xs.simulate(D, reb, W, 2.0))["sharpe"], 3)}
    print(lab, out[f"benchmark_equal_weight_{lab}_top30"])
xs.dump(out, "coin_check.json")
