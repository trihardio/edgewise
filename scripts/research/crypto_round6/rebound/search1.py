"""Rebound search, stage 1: random versions by sub-family, TRAINING window only (entries 2017-09 .. 2022-06-30).
Every sampled entry/exit rule is run plain and with a sampled exit.manage; each run is one line in versions.jsonl."""
from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import evalr, sampler, versions as V  # noqa: E402

T0_UNI = {"perp": 2.4}   # perp membership starts 2020-02 -> 2.4 training years; the rank lists have 4.8
TRAIN_YEARS = 4.83


def train_stats(P, v: dict, quick: bool = False) -> dict:
    tr = V.run(P, v, "train")
    n = len(tr["i"])
    years = T0_UNI.get(v["uni"], TRAIN_YEARS)
    if n < 20:
        return {"n": n}
    s = evalr.full_stats(P, tr, np.ones(n, bool), years)
    if s["n"] >= 60 and s["r"] > 0 and not quick:
        t2 = V.run(P, v, "train", 2.0)
        s["r_x2"] = float(t2["r"].mean())
    return {k: (round(x, 4) if isinstance(x, float) else x) for k, x in s.items()}


def jsonable(v: dict) -> dict:
    return json.loads(json.dumps({k: x for k, x in v.items() if not k.startswith("_")}))


def work(args):
    seed, n_each, fams = args
    P = V.panel()
    rng = np.random.default_rng(seed)
    lines = []
    for _ in range(n_each):
        base = sampler.sample(rng, fams[int(rng.integers(len(fams)))] if fams else None)
        mv = base.pop("_man")
        for plain in (True, False):
            if not plain and mv is None:
                continue
            v = dict(base, man=None if plain else mv)
            st = train_stats(P, v)
            lines.append(json.dumps({"stage": 1, "seed": seed, "managed": not plain, "v": jsonable(v), "train": st}))
    return lines


if __name__ == "__main__":
    total, workers = int(sys.argv[1]), 3
    seed0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    chunk = 250
    jobs = [(seed0 + k, chunk, None) for k in range(total // chunk)]
    out = lib.OUT / "versions_stage1.jsonl"
    t0, done, cnt = time.time(), 0, 0
    with mp.get_context("fork").Pool(workers) as pool, out.open("a") as f:
        for lines in pool.imap_unordered(work, jobs):
            f.write("\n".join(lines) + "\n")
            f.flush()
            done += 1
            cnt += len(lines)
            if done % 10 == 0:
                print(f"{done}/{len(jobs)} chunks, {cnt} versions, {time.time() - t0:.0f}s", flush=True)
    print(f"done {cnt} versions in {time.time() - t0:.0f}s")
