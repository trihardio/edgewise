"""Basis search: build every exit map (sim.exit_space x long/short) over every row where a signal can fire.

  .venv/bin/python -I scripts/research/crypto_round7/basis/maps.py
"""

from __future__ import annotations

import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import sim  # noqa: E402

_P: sim.Panel | None = None


def _one(a):
    x, d = a
    f = sim.map_path(x, d)
    if f.exists():
        return 0.0
    t0 = time.time()
    R, XK = sim.build_map(_P, x, d)
    np.savez(f.with_suffix(".tmp.npz"), R=R, XK=XK)
    f.with_suffix(".tmp.npz").replace(f)
    return time.time() - t0


def main() -> None:
    global _P
    _P = sim.Panel()
    jobs = [(x, d) for x in sim.exit_space() for d in (1, -1)]
    t0 = time.time()
    with mp.get_context("fork").Pool(4) as pool:
        secs = pool.map(_one, jobs, chunksize=2)
    print(f"{len(jobs)} maps, {sum(secs):.0f} cpu s, {time.time() - t0:.0f} s", flush=True)
    lib.log({"step": "maps", "n": len(jobs), "sec": round(time.time() - t0)}, "steps.jsonl")


if __name__ == "__main__":
    main()
