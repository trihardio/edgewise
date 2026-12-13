"""Both controls for F1/F2 versions (PREREG.md), 200 draws each, one split at a time.

(a) random bar of the same coin, same UTC hour, same shared label, same split, coin a member and features valid;
(b) the real signal shifted by a random 1-7 whole days (redrawn up to 10 times when it lands on an invalid bar).
Same side, entry type, stop distance in % of the signal close, limit offset in %, target and time exit.

  .venv/bin/python scripts/research/round15/w2_alts_ltf/controls.py <trades.parquet> <ver> <split>
Writes out/ctrl_<ver>_<split>.json.
"""
from __future__ import annotations

import json
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import common as C
import fam15 as F
import sim
from run15 import signals
from versions import V

DRAWS = 200


def worker(args: tuple) -> tuple[np.ndarray, np.ndarray, int] | None:
    sym, vid, split, bars_real, seed = args
    ver = V[vid]
    p = F.prepare(sym, ver["tf"])
    if p is None:
        return None
    d, f, bars = p
    idx, side, dist, lim_off = signals(ver, d, f)
    pos = {b: i for i, b in enumerate(idx)}
    take = np.array([pos[b] for b in bars_real])
    t, s = idx[take], side[take]
    c = d["close"].to_numpy()
    dpc, lpc = dist[take] / c[t], lim_off[take] / c[t]
    valid = f["valid"].to_numpy()
    lab = C.labels_at(d.index)["shared"].to_numpy()
    hour = d.index.hour.to_numpy()
    sp = np.where(d.index < C.DESIGN_END, "design", "validation")
    rng = np.random.default_rng(seed)
    per_day = 96 if ver["tf"] == "15m" else 24
    n = len(t)
    ra = np.full((n, DRAWS), -1, np.int64)
    for i in range(n):
        pool = np.flatnonzero(valid & (hour == hour[t[i]]) & (lab == lab[t[i]]) & (sp == sp[t[i]]))
        pool = pool[pool != t[i]]
        if len(pool):
            ra[i] = rng.choice(pool, DRAWS)
    rb = np.full((n, DRAWS), -1, np.int64)
    for _ in range(10):
        need = rb < 0
        if not need.any():
            break
        cand = t[:, None] + per_day * rng.integers(1, 8, size=(n, DRAWS))
        ok = (cand < len(valid))
        ok[ok] &= valid[cand[ok]]
        rb[need & ok] = cand[need & ok]
    out = []
    for r in (ra, rb):
        m = r >= 0
        rows, cols = np.nonzero(m)
        tt = r[m]
        dd = dpc[rows] * c[tt]
        ll = lpc[rows] * c[tt]
        w = sim.walk(bars, sym, tt, s[rows], dd, ver["etype"], ver["H"], ver["live"], ll,
                     be=ver.get("be", False), partial=ver.get("partial", False))
        R = np.full((n, DRAWS), np.nan)
        R[rows, cols] = np.where(w["ok"], w["R"], np.nan)
        out.append(R)
    return out[0], out[1], n


def run(trades: str, vid: str, split: str) -> dict:
    df = pd.read_parquet(C.OUT / trades)
    df = df[(df["ver"] == vid) & (df["split"] == split)]
    args = [(sym, vid, split, g["bar"].to_numpy(), 1000 + k) for k, (sym, g) in enumerate(df.groupby("sym"))]
    A, B = [], []
    with Pool(int(__import__('os').environ.get('W2_PROCS', 6))) as pool:
        for res in pool.imap_unordered(worker, args):
            if res is not None:
                A.append(res[0])
                B.append(res[1])
    A, B = np.vstack(A), np.vstack(B)
    real = df["R1"].mean()
    ma, mb = np.nanmean(A, axis=0), np.nanmean(B, axis=0)
    res = {"ver": vid, "split": split, "real": real, "n": len(df),
           "a_mean": float(np.mean(ma)), "a_p95": float(np.percentile(ma, 95)), "a_beaten": bool(real > np.percentile(ma, 95)),
           "a_coverage": float(np.isfinite(A).mean()),
           "b_mean": float(np.mean(mb)), "b_p95": float(np.percentile(mb, 95)), "b_beaten": bool(real > np.percentile(mb, 95)),
           "b_coverage": float(np.isfinite(B).mean())}
    (C.OUT / f"ctrl_{vid}_{split}.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], sys.argv[2], sys.argv[3])))
