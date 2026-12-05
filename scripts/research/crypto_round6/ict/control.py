"""Training-only control: how much of a version's mean R is its trigger, and how much is the market filter + exits?

For each version the control draws, per coin and side, as many random entry bars as the version had trades there, from
the bars that pass the version's hard filters (the market filter) in the same window and months, and runs the same stop,
target, time stop and exit plan through the engine. `excess` = version mean R - mean of the control draws (3 draws).

  .venv/bin/python -I scripts/research/crypto_round6/ict/control.py --src random-1h-1 ... --top 400 --tag a
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import data as D  # noqa: E402
import search as S  # noqa: E402
import select_train as ST  # noqa: E402
import validate as VA  # noqa: E402
import versions as V  # noqa: E402


def control_mean(v: dict, universe: dict[str, set[str]], lo: pd.Timestamp, hi: pd.Timestamp, real: pd.DataFrame, draws: int = 3,
                 seed: int = 11) -> tuple[float, float]:
    """(mean, sd) of the mean R of `draws` random-entry sets with the version's counts per coin and side."""
    rng = np.random.default_rng(seed)
    tf = v["tf"]
    step = pd.Timedelta(tf)
    cnt = real.groupby(["symbol", "side"]).size().to_dict()
    pools = {}
    for sym, months in universe.items():
        fr = V.frame(sym, tf)
        if fr is None:
            continue
        F, mc = fr
        base = (F.index >= lo) & (F.index < hi) & np.isin(mc, V.mcodes(months))
        for side in ("long", "short"):
            if (sym, side) not in cnt:
                continue
            ok = base.copy()
            for a in v.get("filters") or []:
                ok &= V.atom(F, a if side == "long" else V.mirror_atom(a))
            sd = V.stop_dist(F, v, side)
            pools[(sym, side)] = np.flatnonzero(ok & np.isfinite(sd) & (sd > 0))
    out = []
    for _ in range(draws):
        picks: dict[str, list] = {}
        for (sym, side), n in cnt.items():
            pool = pools.get((sym, side))
            if pool is None or len(pool) == 0:
                continue
            k = min(len(pool), n)
            for i in rng.choice(pool, size=k, replace=False):
                picks.setdefault(sym, []).append((int(i), side))
        t = VA._entries_from(v, universe, picks)
        if not t.empty:
            out.append(float(t["r"].mean()))
    return (float(np.mean(out)), float(np.std(out))) if out else (float("nan"), float("nan"))


def work(r: dict) -> dict:
    v = r["v"]
    t0 = time.time()
    try:
        u = D.universe(v.get("u", "top10"))
        t = V.trades(v, u, D.START, D.TRAIN_END)
        cm, cs = control_mean(v, u, D.START, D.TRAIN_END, t)
        m = r["m"]
        return {"id": r["id"], "v": v, "m": {**m, "ctl": round(cm, 4), "ctl_sd": round(cs, 4),
                                             "excess": round(m["mean_r"] - cm, 4)}, "phase": "control", "sec": round(time.time() - t0, 2)}
    except Exception as e:   # noqa: BLE001
        return {"id": r["id"], "v": v, "m": {**r["m"], "error": f"{type(e).__name__}: {e}"[:200]}, "phase": "control"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=400)
    ap.add_argument("--tag", default="a")
    ap.add_argument("--min-n", type=int, default=120)
    a = ap.parse_args()
    rows = {r["id"]: r for r in ST.load_all() if "control" not in r.get("phase", "")}
    done = {r["id"] for r in ST.load_all() if r.get("phase") == "control"}
    ps = [r for r in rows.values() if r["m"].get("n", 0) >= a.min_n and r["m"].get("days", 0) >= 80 and ST.passes(r["m"])
          and r["id"] not in done]
    ps = [r for r in ps if "t_cl" in r["m"]]
    ps.sort(key=lambda r: -r["m"]["t_cl"])
    ps = ps[:a.top]
    print(len(ps), "versions to control", flush=True)
    f = core.OUT / f"versions-control-{a.tag}.jsonl"
    with Pool(2) as pool, f.open("a") as fh:
        for i, r in enumerate(pool.imap_unordered(work, ps, chunksize=2), 1):
            fh.write(json.dumps(r) + "\n")
            if i % 100 == 0:
                fh.flush()
                print(i, flush=True)
