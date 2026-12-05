"""Wave 4 (training only until the last step): local search around the versions with the largest training excess over the
random-entry control, then control on the new training survivors, then pick the unvalidated clusters with excess >= 0.15.

  .venv/bin/python -I scripts/research/crypto_round6/ict/wave4.py
"""

from __future__ import annotations

import json
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import control as C  # noqa: E402
import core  # noqa: E402
import search as S  # noqa: E402
import select_train as ST  # noqa: E402

if __name__ == "__main__":
    allrows = {}
    for r in ST.load_all():
        if r["id"] not in allrows or "excess" not in allrows[r["id"]]["m"]:   # keep the row that carries the control
            allrows[r["id"]] = r
    seeds = [r for r in allrows.values() if r["m"].get("excess") is not None and r["m"]["excess"] >= 0.15 and r["m"]["mean_r"] > 0]
    seeds.sort(key=lambda r: -r["m"]["excess"])
    cl = {}
    for r in seeds:
        cl.setdefault(ST.sig_key(r["v"]), []).append(r)
    seeds = [x for l in cl.values() for x in l[:2]][:60]
    seen = set(allrows)
    vs = []
    for r in seeds:
        for w in S.neighbours(r["v"]):
            if S.vid(w) not in seen:
                seen.add(S.vid(w))
                vs.append(w)
    print(len(seeds), "seeds;", len(vs), "neighbours", flush=True)
    res = S.run_batch(vs, "wave4-neigh")
    ps = [r for r in res if r["m"].get("n", 0) >= 120 and r["m"].get("days", 0) >= 80 and ST.passes(r["m"])]
    print(len(ps), "pass the training rule; running the control", flush=True)
    out = core.OUT / "versions-control-w4.jsonl"
    with Pool(2) as pool, out.open("a") as fh:
        for r in pool.imap_unordered(C.work, ps, chunksize=2):
            fh.write(json.dumps(r) + "\n")
    print("done", flush=True)
