"""Rebound search: validation look at the stage-3 candidates (selected on training only). Per candidate base: plain and
the training-chosen managed version. Writes validation.jsonl (one line per version)."""
from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import checks, search2, versions as V  # noqa: E402


def conv(v):
    w = search2.as_tuples(v)
    return w


def work(task):
    cid, managed, v = task
    P = V.panel()
    vt = search2.as_tuples(v)
    t0 = time.time()
    out = {"id": cid, "managed": managed, "v": v}
    try:
        out["train_equiv"] = checks.train_stats_equiv(P, vt)
        out["val"] = checks.val_stats(P, vt)
        if out["val"].get("n", 0) >= 20:
            out["rand"] = checks.random_checks(P, vt)
            out["nb"] = checks.neighbour_check(P, vt)
    except Exception as e:  # noqa: BLE001
        out["error"] = repr(e)
    out["secs"] = round(time.time() - t0, 1)
    return json.dumps(out, default=lambda x: x.item() if hasattr(x, "item") else list(x))


if __name__ == "__main__":
    cin = sys.argv[1] if len(sys.argv) > 1 else "cands.json"
    cout = sys.argv[2] if len(sys.argv) > 2 else "validation.jsonl"
    cands = json.loads((lib.OUT / cin).read_text())
    tasks = []
    for c in cands:
        b = dict(c["base"]); b["man"] = None
        tasks.append((c["id"], False, b))
        if c["man"]:
            m = dict(b)
            man = json.loads(json.dumps(c["man"]))
            if man.get("take_early"):
                man["take_early"]["rule"] = list(man["take_early"]["rule"])
            m["man"] = man
            tasks.append((c["id"], True, m))
    V.panel()
    out = lib.OUT / cout
    t0 = time.time()
    with mp.get_context("fork").Pool(3) as pool, out.open("w") as f:
        for k, line in enumerate(pool.imap_unordered(work, tasks)):
            f.write(line + "\n"); f.flush()
            if k % 10 == 0:
                print(k, len(tasks), f"{time.time() - t0:.0f}s", flush=True)
    print("done", len(tasks), f"{time.time() - t0:.0f}s")
