"""Rebound search, short side (blow-off spike fade): random versions, TRAINING only, same screens as the long side."""
from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import sampler as S, search1, versions as V  # noqa: E402

ch = S.ch


def short_trigger(rng, kind):
    if kind == "spike7":
        t = [("roc7", ">", float(ch(rng, [20, 30, 40, 60, 80, 100]))), ("z20", ">", float(ch(rng, [1.5, 2.0, 2.5, 3.0])))]
    elif kind == "spike3":
        t = [("roc3", ">", float(ch(rng, [15, 25, 40]))), ("z20", ">", float(ch(rng, [1.5, 2.0, 2.5])))]
    elif kind == "spike1":
        t = [("roc1", ">", float(ch(rng, [10, 15, 20, 30]))), ("z20", ">", float(ch(rng, [1.5, 2.0, 2.5])))]
    else:  # ext14
        t = [("roc14", ">", float(ch(rng, [40, 60, 100, 150]))), ("z30", ">", float(ch(rng, [1.5, 2.0, 2.5])))]
    if rng.random() < .5:
        t.append(("rsi14", ">", float(ch(rng, [60, 70, 75, 80, 85]))))
    r = rng.random()
    if r < .3:
        t.append(("cl", "<", float(ch(rng, [.3, .5, .7]))))
    elif r < .55:
        t.append(("uwick", ">", float(ch(rng, [.2, .3, .5]))))
    return t


def short_conf(rng):
    pool = [("rvol20", ">", float(ch(rng, [1.5, 2.0, 3.0]))), ("uwick", ">", float(ch(rng, [.3, .5]))), ("b_up200", ">", 0.5),
            ("b_roc7", ">", float(ch(rng, [3, 6, 10]))), ("rsi14", ">", float(ch(rng, [70, 75, 80]))), ("rsi7", ">", float(ch(rng, [80, 85, 90]))),
            ("b_dd30", ">", -float(ch(rng, [.03, .06, .1]))), ("vz20", ">", float(ch(rng, [2, 3]))), ("rng_atr", ">", float(ch(rng, [2, 3]))),
            ("cl", "<", float(ch(rng, [.3, .5]))), ("green", "<", 0.5)]
    m = int(ch(rng, [0, 0, 2, 3, 4, 5]))
    if m == 0:
        return [], 0
    sel = [pool[k] for k in rng.choice(len(pool), size=m, replace=False)]
    import math
    return sel, (math.ceil(2 * m / 3) if rng.random() < .6 else int(rng.integers(1, m + 1)))


def sample_short(rng):
    kind = ch(rng, ["spike7", "spike3", "spike1", "ext14"])
    conf, mn = short_conf(rng)
    r = rng.random()
    stop = ("high", float(ch(rng, [0, .25, .5, .75, 1.0, 1.5]))) if r < .5 else (("atr", float(ch(rng, [1.5, 2.0, 3.0, 4.0]))) if r < .85 else ("pct", float(ch(rng, [8, 12, 20]))))
    xr = ("sma", int(ch(rng, [5, 10, 20, 30]))) if rng.random() < .8 else None
    tg = None
    if rng.random() < .35:
        tg = ("atr", float(ch(rng, [1, 1.5, 2, 3]))) if rng.random() < .5 else ("rr", float(ch(rng, [1, 1.5, 2, 3])))
    ts = int(ch(rng, [3, 5, 7, 10, 15, 20]))
    man = S.managed(rng)
    if man and man.get("take_early"):
        te = man["take_early"]
        man["take_early"] = {"rule": ("rsi14", "<", 100.0 - te["rule"][2]), "min_r": te["min_r"]}
    return {"side": "short", "fam": "short_" + kind, "uni": S.pick(rng, S.UNI), "qv": 0.0, "trig": short_trigger(rng, kind), "conf": conf, "min": mn,
            "stop": stop, "xr": xr, "ts": ts, "tgt": tg, "man": None, "_man": man}


def work(args):
    seed, n_each = args
    P = V.panel()
    rng = np.random.default_rng(seed)
    lines = []
    for _ in range(n_each):
        base = sample_short(rng)
        mv = base.pop("_man")
        for plain in (True, False):
            if not plain and mv is None:
                continue
            v = dict(base, man=None if plain else mv)
            lines.append(json.dumps({"stage": "short", "seed": seed, "managed": not plain, "v": search1.jsonable(v), "train": search1.train_stats(P, v)}, default=list))
    return lines


if __name__ == "__main__":
    total = int(sys.argv[1])
    chunk = 250
    jobs = [(5000 + k, chunk) for k in range(total // chunk)]
    out = lib.OUT / "versions_short.jsonl"
    t0, cnt = time.time(), 0
    with mp.get_context("fork").Pool(3) as pool, out.open("w") as f:
        for lines in pool.imap_unordered(work, jobs):
            f.write("\n".join(lines) + "\n"); cnt += len(lines)
    print(f"done {cnt} short versions in {time.time() - t0:.0f}s")
