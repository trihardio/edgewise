"""Listing search, stage 1: random versions of young-coin shorts and longs, scored on TRAINING entries only
(2017-08 .. 2022-06, minus the version's longest hold before 2022-08-01). Every version, plain and managed, is logged.

  .venv/bin/python -I scripts/research/crypto_round7/listing/search.py <side -1|1> <n_versions> <seed> [workers]
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import sim  # noqa: E402
import space  # noqa: E402

EPOCH = pd.Timestamp("1970-01-01", tz="UTC")
TR_END = pd.Timestamp("2022-07-01", tz="UTC")
VAL0 = pd.Timestamp("2022-08-01", tz="UTC")
_P = None


def train_end_day(hold: int) -> int:
    return (min(TR_END, VAL0 - pd.Timedelta(days=max(30, hold))) - EPOCH).days


def _init():
    global _P
    _P = sim.Panel()


def t_stat(P, idx, r):
    g = pd.Series(r).groupby(P.day[idx]).mean()
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))) if len(g) >= 3 and g.std(ddof=1) > 0 else float("nan")


def score(P, v: dict, window: str = "train") -> dict:
    sig, dist = space.signals(P, v)
    if window == "train":
        sig = sig[P.day[sig] < train_end_day(v["hold"])]
    out = {"n_sig": int(len(sig))}
    if len(sig) < 12:
        return out
    tg = tuple(v["tgt"]) if v.get("tgt") else None
    kw = dict(d=v["side"], dist=dist, tstop=v["hold"], target=tg, man=v.get("man"))
    r1 = sim.simulate(P, sig, **kw)
    n = len(r1["r"])
    if n < 12:
        return {"n_sig": out["n_sig"], "n": n}
    r2x = sim.simulate(P, sig, cost_mult=2.0, **kw)["r"]
    rf = sim.simulate(P, sig, real_funding=True, **kw)["r"]
    r = r1["r"]
    yrs = P.year[r1["i"]]
    py = {int(y): round(float(r[yrs == y].mean()), 3) for y in np.unique(yrs) if (yrs == y).sum() >= 5}
    w, lo = r[r > 0], r[r <= 0]
    return {"n_sig": out["n_sig"], "n": n, "coins": int(len(set(P.sym[r1["i"]]))), "avg_r": round(float(r.mean()), 4),
            "win": round(100 * len(w) / n, 1), "be_win": round(100 * -lo.mean() / (w.mean() - lo.mean()), 1) if len(w) and len(lo) and w.mean() > lo.mean() else None,
            "t": round(t_stat(P, r1["i"], r), 3), "r2x": round(float(r2x.mean()), 4), "r_fund": round(float(rf.mean()), 4),
            "pct": round(float(np.mean(r * dist[r1["i"] - 1] / np.asarray(P.o)[r1["i"]]) * 100), 2), "by_year": py}


def work(args):
    side, seed, k = args
    rng = np.random.default_rng([seed, k])
    v = space.sample(rng, side)
    rows = []
    for mi in range(len(space.MANAGED)):
        if mi and (rng.random() > 0.34):       # plain always; managed variants beside it (about 2 per version)
            continue
        vv = space.with_man(v, space.MANAGED[mi])
        res = score(_P, vv)
        rows.append({"id": f"{side}-{seed}-{k}-{mi}", "v": vv, **res})
    return rows


if __name__ == "__main__":
    side, n, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    out = lib.OUT / f"search1_{'S' if side == -1 else 'L'}_{seed}.jsonl"
    cnt = 0
    with ProcessPoolExecutor(workers, initializer=_init) as ex, open(out, "w") as fh:
        for rows in ex.map(work, [(side, seed, k) for k in range(n)], chunksize=50):
            for r in rows:
                fh.write(json.dumps(r, default=str) + "\n")
                cnt += 1
    print(out.name, cnt, "versions logged")
