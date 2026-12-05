"""Validation look at the cells that passed the pre-registered training rule (+ the one descriptive monitoring cell)."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evlib as L
import score as S

if __name__ == "__main__":
    T = pd.read_csv(L.OUT / "cells_train.csv")
    adv = T[(T.n >= 8) & (T.avg_r >= 0.10) & (T.r_x2 > 0)]
    todo = [{k: r[k] for k in ("id", "set", "side", "d", "H", "S", "E")} for _, r in adv.iterrows()]
    todo.append({"id": "N1_mon_s_d0_H72_S12_E1", "set": "N1_mon", "side": "short", "d": 0, "H": 72, "S": 12, "E": "E1"})
    t0 = time.time()
    with ProcessPoolExecutor(3) as ex:
        res = list(ex.map(S.run_cell, [(c, "valid") for c in todo], chunksize=2))
    rows = [S.summarize(df, c) for df, c in zip(res, todo)]
    with open(L.OUT / "versions.jsonl", "a") as fh:
        for r in rows:
            fh.write(json.dumps({"split": "valid", "prereg_sha": S.SHA, **r}, default=str) + "\n")
    R = pd.DataFrame(rows); R.to_csv(L.OUT / "cells_valid.csv", index=False)
    print("valid cells", len(R), "secs", round(time.time() - t0))
