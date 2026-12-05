"""Training sweep: every pre-registered version of I1 / I2 scored on TRAINING signals (2015-2020) only. Logs all of them.
Usage: .venv/bin/python -I scripts/research/pump_round1/idx/run_sweep.py"""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import core
import prereg as PR
from sim import Cost

G = core.get_G()
yrs = core.years_of(PR.TRAIN)
core.OUT.mkdir(parents=True, exist_ok=True)
(core.OUT / "prereg.sha256").write_text(hashlib.sha256(Path(PR.__file__).read_bytes()).hexdigest() + "  prereg.py\n")
FLAT = '--flat' in sys.argv  # same grid under the app engine's flat 10 bps slippage (sensitivity, not a new search)
cost = Cost(tick=False) if FLAT else Cost()
rows = []
for idea, sg, eg in (("I1", PR.I1_SIGNALS, PR.I1_EXITS), ("I2", PR.I2_SIGNALS, PR.I2_EXITS)):
    cand = core.superset(G, idea)
    sigs = PR.grid(sg)
    masks = [core.sig_mask(G, idea, cand, p) for p in sigs]
    for ep in PR.grid(eg):
        out = core.simulate(G, cand, core.exit_of(ep), cost)
        for si, (p, m) in enumerate(zip(sigs, masks)):
            T = core.trades(G, cand, out, m, PR.TRAIN, p.get("gap", "none"))
            M = core.metrics(T, yrs)
            row = {"idea": idea, "sig": json.dumps(p), "sig_id": si, "exit": json.dumps(ep), "n": M["n"]}
            if M["n"]:
                yr = M["yr"]
                row |= {k: M[k] for k in ("stocks", "days", "mean_r", "win", "be_win", "avg_pct", "t_day", "per_year", "hit10")}
                row["pos_years"] = sum(1 for y, (n_, r_) in yr.items() if y <= 2020 and r_ > 0)
                row["yr"] = json.dumps({int(k): [v[0], round(v[1], 3)] for k, v in yr.items()})
            rows.append(row)
    print(idea, "versions so far", len(rows), flush=True)
keys = sorted({k for r in rows for k in r})
with open(core.OUT / ("versions_train_flat.csv" if FLAT else "versions_train.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, keys)
    w.writeheader()
    w.writerows(rows)
print("total versions scored on training:", len(rows), PR.n_versions())
