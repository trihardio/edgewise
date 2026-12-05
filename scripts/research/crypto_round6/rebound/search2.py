"""Rebound search, stage 2 (TRAINING only): plateau score of the stage-1 passers = their one-step neighbours' training
results, then an evolutionary round (mutations of the best plateau versions). Every version evaluated is logged."""
from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import neighbors as NB, search1, versions as V  # noqa: E402


def as_tuples(v: dict) -> dict:
    """JSON lists back to tuples (conditions, stop, xr, tgt)."""
    w = dict(v)
    w["trig"] = [tuple(c) for c in v["trig"]]
    w["conf"] = [tuple(c) for c in v["conf"]]
    w["stop"] = tuple(v["stop"])
    w["xr"] = tuple(v["xr"]) if v["xr"] else None
    w["tgt"] = tuple(v["tgt"]) if v["tgt"] else None
    man = v.get("man")
    if man and man.get("take_early"):
        man = dict(man, take_early=dict(man["take_early"], rule=tuple(man["take_early"]["rule"])))
    w["man"] = man
    return w


def plateau_work(args):
    """args: list of versions (dicts). Returns per version: own stats, neighbour stats list (training)."""
    P = V.panel()
    out = []
    for v in args:
        vt = as_tuples(v)
        own = search1.train_stats(P, vt)
        nb = [search1.train_stats(P, as_tuples(w), quick=True) for w in NB.neighbors(v)]
        out.append({"v": v, "train": own, "nb": [{k: x[k] for k in ("n", "r", "t", "days") if k in x} for x in nb]})
    return out


if __name__ == "__main__":
    import load_versions as LV
    d = LV.load()
    g = d[(d.n >= 100) & (d.days >= 40) & (d.r >= 0.10) & (d.r_x2 > 0.05) & (d.t >= 2.0) & (d.r_wo3cm > 0.03) & (d.yrs_pos >= d.yrs - 1)]
    vs = [json.loads(s)["v"] for s in g["spec"]]
    print(len(vs), "stage-1 passers get a plateau test", flush=True)
    chunks = [vs[k:k + 20] for k in range(0, len(vs), 20)]
    t0 = time.time()
    res = []
    with mp.get_context("fork").Pool(3) as pool:
        for k, part in enumerate(pool.imap_unordered(plateau_work, chunks)):
            res += part
            if k % 20 == 0:
                print(k, len(chunks), f"{time.time() - t0:.0f}s", flush=True)
    with (lib.OUT / "plateau_stage2.jsonl").open("w") as f:
        for r in res:
            f.write(json.dumps(r) + "\n")
    print("done", len(res), f"{time.time() - t0:.0f}s")
