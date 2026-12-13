"""Both controls for an F3 version (beta-hedged, 1h), 200 draws each, one split (PREREG.md): (a) random eligible hour
of the same coin, same UTC hour, same shared label, same split; (b) the real decision hour shifted by 1-7 whole days
(redrawn up to 10 times). Same side, hedge beta, stop unit, limit offset (% of the close), entry type and hold.

  .venv/bin/python scripts/research/round15/w2_alts_ltf/controls3.py <trades.parquet> <ver> <split>
"""
from __future__ import annotations

import json
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import common as C
import fam3
import sim
from versions import V

DRAWS = 200


def worker(args: tuple) -> tuple[np.ndarray, np.ndarray] | None:
    sym, vid, rows, elig, seed = args
    ver = V[vid]
    a = fam3.coin_arrays(sym)
    if a is None:
        return None
    G = fam3.grid()
    btc = C.btc1h().reindex(G)
    bb = {"o": btc["open"].to_numpy(), "c": btc["close"].to_numpy()}
    lab = C.labels_at(G)["shared"].to_numpy()
    hour = G.hour.to_numpy()
    sp = np.where(G < C.DESIGN_END, "design", "validation")
    rng = np.random.default_rng(seed)
    t, s, beta, unit = rows["bar"], rows["side"], rows["beta"], rows["d_pct"]
    lim_pct = 0.5 * a["sd1h"][t]
    n = len(t)
    ra = np.full((n, DRAWS), -1, np.int64)
    for i in range(n):
        pool = np.flatnonzero(elig & (hour == hour[t[i]]) & (lab == lab[t[i]]) & (sp == sp[t[i]]))
        pool = pool[pool != t[i]]
        if len(pool):
            ra[i] = rng.choice(pool, DRAWS)
    rb = np.full((n, DRAWS), -1, np.int64)
    for _ in range(10):
        need = rb < 0
        cand = t[:, None] + 24 * rng.integers(1, 8, size=(n, DRAWS))
        ok = cand < len(elig)
        ok[ok] &= elig[cand[ok]]
        rb[need & ok] = cand[need & ok]
    out = []
    for r in (ra, rb):
        m = r >= 0
        ri, ci = np.nonzero(m)
        tt = r[m]
        w = sim.walk_hedged(a, bb, sym, tt, s[ri], beta[ri], unit[ri], ver["etype"], ver["H"],
                            lim_off=lim_pct[ri] * a["c"][tt])
        R = np.full((n, DRAWS), np.nan)
        R[ri, ci] = np.where(w["ok"], w["R"], np.nan)
        out.append(R)
    return out[0], out[1]


def run(trades: str, vid: str, split: str) -> dict:
    syms, P = fam3.panel()
    pos = {s: i for i, s in enumerate(syms)}
    df = pd.read_parquet(C.OUT / trades)
    df = df[(df["ver"] == vid) & (df["split"] == split)]
    args = []
    for k, (sym, g) in enumerate(df.groupby("sym")):
        rows = {c: g[c].to_numpy() for c in ("bar", "side", "beta", "d_pct")}
        args.append((sym, vid, rows, P["elig"][pos[sym]], 2000 + k))
    del P
    A, B = [], []
    with Pool(int(os.environ.get("W2_PROCS", 6))) as pool:
        for res in pool.imap_unordered(worker, args):
            if res is not None:
                A.append(res[0])
                B.append(res[1])
    A, B = np.vstack(A), np.vstack(B)
    real = df["R1"].mean()
    ma, mb = np.nanmean(A, axis=0), np.nanmean(B, axis=0)
    res = {"ver": vid, "split": split, "real": real, "n": len(df),
           "a_mean": float(ma.mean()), "a_p95": float(np.percentile(ma, 95)), "a_beaten": bool(real > np.percentile(ma, 95)),
           "a_coverage": float(np.isfinite(A).mean()),
           "b_mean": float(mb.mean()), "b_p95": float(np.percentile(mb, 95)), "b_beaten": bool(real > np.percentile(mb, 95)),
           "b_coverage": float(np.isfinite(B).mean())}
    (C.OUT / f"ctrl_{vid}_{split}.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], sys.argv[2], sys.argv[3])))
