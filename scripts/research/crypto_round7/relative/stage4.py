"""Stage 4: random checks (200 draws, any day / same day), one-step neighbours and concentration for the validation
survivors. Reads validation.jsonl, filters on the protocol bar (validation numbers only), writes stage4.jsonl."""
from __future__ import annotations
import json, multiprocessing as mp, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, checks, versions as V

def survivors(path="validation.jsonl", min_n=100, min_t=2.5):
    out = []
    for ln in open(lib.OUT / path):
        d = json.loads(ln)
        s = d.get("val") or {}
        if s.get("n", 0) < min_n or "by_year" not in s:
            continue
        by = s["by_year"]
        ok = (s["t"] >= min_t and s["r"] > 0 and all(x[1] > 0 for x in by.values()) and s.get("r_x2", -1) > 0
              and s.get("r_wo3c", -1) > 0 and s.get("r_wo3m", -1) > 0)
        if ok:
            out.append(d)
    return out

def work(d):
    P = V.panel()
    v = d["v"]
    t0 = time.time()
    out = {"id": d["id"], "v": v, "val": d["val"], "regime": d.get("regime")}
    try:
        out["rand"] = checks.random_checks(P, v, 200, 7)
        out["nb"] = checks.neighbour_check(P, v)
    except Exception as e:  # noqa: BLE001
        out["error"] = repr(e)
    out["secs"] = round(time.time() - t0, 1)
    return json.dumps(out, default=lambda x: x.item() if hasattr(x, "item") else list(x))

if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "validation.jsonl"
    dst = sys.argv[2] if len(sys.argv) > 2 else "stage4.jsonl"
    cs = survivors(src)
    print("survivors", len(cs), flush=True)
    V.panel()
    with mp.get_context("fork").Pool(3) as pool, (lib.OUT / dst).open("w") as f:
        for k, line in enumerate(pool.imap_unordered(work, cs)):
            f.write(line + "\n"); f.flush()
            print(k + 1, len(cs), flush=True)
