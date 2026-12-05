"""Basis search, stage 1: every version on TRAINING only (entries 2020-01-01 .. 2022-06-30; the premium archive starts
2020-01). Each version is logged (failures included) to OUT/train_log.csv.gz with its training stats and the fast
random-entry z-scores (normal approximation of the 200-draw checks, from the exit maps):
  z_any : same coin, random signal-able day of the training window inside the rule's BTC filter
  z_same: random other coin signal-able on the same day
A version survives training when n >= 30, mean R > 0.05, t by entry day >= 2.0, z_any >= 1.645 and z_same >= 1.645.

Families (sides L/S): P = premium extreme or level (contrarian and momentum readings), T = trend entry with a premium
gate (T0 = the same trend entry without the gate, a reference), G = perp-spot gap, FR = funding-extreme reference rules
(the prior evidence; never finalists). Second condition: price stretch / trend / none; third: BTC market filter / none.

  .venv/bin/python -I scripts/research/crypto_round7/basis/search.py
"""

from __future__ import annotations

import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import sim  # noqa: E402
import versions as V  # noqa: E402

UNIS = ("top100", "top250")
P_LONG_C = [("zb90", "<", t) for t in (-1.5, -2.0, -2.5, -3.0)] + [("zb30", "<", t) for t in (-2.0, -2.5)] + \
    [("rb180", "<", t) for t in (2.0, 5.0, 10.0)] + [("bas1", "<", t) for t in (-0.05, -0.1, -0.2)] + \
    [("bas3", "<", t) for t in (-0.03, -0.1)] + [("bas_h", "<", t) for t in (-0.1, -0.3)] + \
    [("db7", "<", t) for t in (-0.05, -0.15)] + [("zdb7_90", "<", t) for t in (-2.0, -3.0)]
P_LONG_M = [("zb90", ">", 1.5), ("zb90", ">", 2.0), ("rb180", ">", 90.0), ("rb180", ">", 98.0), ("bas1", ">", 0.05), ("bas1", ">", 0.1)]
FLIP = {"<": ">", ">": "<"}


def _mirror(c):
    f, op, t = c
    if f.startswith("rb"):
        return (f, FLIP[op], 100.0 - t)
    return (f, FLIP[op], -t)


P_SHORT_C = [_mirror(c) for c in P_LONG_C]
P_SHORT_M = [_mirror(c) for c in P_LONG_M]
PX_L = [None, ("roc7", "<", -10.0), ("roc7", "<", -20.0), ("roc3", "<", -8.0), ("z20", "<", -2.0), ("rsi14", "<", 30.0),
        ("dd30", "<", -0.3), ("cl", ">", 0.6), ("roc7", ">", 10.0), ("hi20", "==", 1), ("sma50r", ">", 0.0), ("z20", ">", 1.5)]
PX_S = [None, ("roc7", ">", 15.0), ("roc7", ">", 30.0), ("roc3", ">", 10.0), ("z20", ">", 2.0), ("rsi14", ">", 70.0),
        ("up30", ">", 0.5), ("cl", "<", 0.4), ("roc7", "<", -10.0), ("lo20", "==", 1), ("sma50r", "<", 0.0), ("z20", "<", -1.5)]
MK_L = [None, ("b_up200", "==", 1), ("b_up50", "==", 1), ("b_up50", "==", 0), ("b_zb90", "<", -1.5), ("b_zb90", ">", 1.5)]
MK_S = [None, ("b_up200", "==", 0), ("b_up50", "==", 0), ("b_up50", "==", 1), ("b_zb90", ">", 1.5), ("b_zb90", "<", -1.5)]
T_GATE_L = [None, ("zb90", "<", 0.0), ("zb90", "<", 1.0), ("rb180", "<", 50.0), ("rb180", "<", 80.0), ("bas1", "<", 0.0), ("bas1", "<", 0.02)]
T_GATE_S = [None, ("zb90", ">", 0.0), ("zb90", ">", -1.0), ("rb180", ">", 50.0), ("rb180", ">", 20.0), ("bas1", ">", 0.0), ("bas1", ">", -0.02)]
T_ENT_L = [("hi20", "==", 1), ("hi55", "==", 1), ("z20", ">", 1.5)]
T_ENT_S = [("lo20", "==", 1), ("lo55", "==", 1), ("z20", "<", -1.5)]
G_L = [("zgap30", "<", -2.0), ("zgap30", "<", -3.0), ("gap", "<", -0.2), ("gap", "<", -0.5)]
FR_L = [("zf90", "<", -2.0), ("rf180", "<", 5.0), ("f1", "<", -0.01), ("f1", "<", -0.03), ("f3", "<", 0.0)]
FR_S = [("zf90", ">", 2.0), ("rf180", ">", 95.0), ("f1", ">", 0.03), ("f1", ">", 0.05), ("f3", ">", 0.03)]


def entries() -> list[dict]:
    out = []
    for side, pc, pm, px, mk, tg, te, g, fr in (
            ("L", P_LONG_C, P_LONG_M, PX_L, MK_L, T_GATE_L, T_ENT_L, G_L, FR_L),
            ("S", P_SHORT_C, P_SHORT_M, PX_S, MK_S, T_GATE_S, T_ENT_S, [_mirror(c) for c in G_L], FR_S)):
        for fam, first in (("P", pc + pm), ("G", g), ("FR", fr)):
            for c1 in first:
                for c2 in px:
                    for c3 in mk:
                        out.append({"side": side, "fam": fam, "conds": [list(c) for c in (c1, c2, c3) if c]})
        for gate in tg:
            for e in te:
                for c3 in mk[:3]:
                    out.append({"side": side, "fam": "T" if gate else "T0", "conds": [list(c) for c in (e, gate, c3) if c]})
    for k, e in enumerate(out):
        e["eid"] = k
    return out


# ── stats ───────────────────────────────────────────────────────────────────────────────────────────────────────
def t_by_day(r: np.ndarray, day: np.ndarray) -> float:
    if len(r) < 3:
        return float("nan")
    s = pd.Series(r).groupby(day).mean().to_numpy()
    if len(s) < 3 or s.std(ddof=1) == 0:
        return float("nan")
    return float(s.mean() / (s.std(ddof=1) / np.sqrt(len(s))))


class Ctx:
    """Per exit map: eligibility and per-day pools for the fast random z-scores."""

    def __init__(self, P: sim.Panel, R: np.ndarray, which: str):
        self.P, self.R = P, R
        win = np.r_[P.window(which)[1:], False]
        self.elig = {}
        self.day_pool = {}
        for u in UNIS:
            e = P.can & np.r_[P.X[u][1:], False] & win & np.isfinite(R)
            self.elig[u] = e
            ix = np.flatnonzero(e)
            dd = P.day[ix]
            r = R[ix]
            days, inv = np.unique(dd, return_inverse=True)
            self.day_pool[u] = (days, np.bincount(inv, r), np.bincount(inv, r * r), np.bincount(inv).astype(float))


def stats(cx: Ctx, tk: np.ndarray, u: str, mkt: np.ndarray, years: tuple) -> dict:
    P, R = cx.P, cx.R
    tk = tk[cx.elig[u][tk]]
    n = len(tk)
    out = {"n": n}
    if n == 0:
        return out
    r = R[tk]
    out["r"] = float(r.mean())
    out["win"] = float((r > 0).mean())
    pos, neg = r[r > 0].sum(), -r[r < 0].sum()
    out["pf"] = float(pos / neg) if neg > 0 else float("inf")
    out["t"] = t_by_day(r, P.day[tk])
    out["days"] = int(len(np.unique(P.day[tk])))
    yr = P.year[tk + 1]
    for y in years:
        m = yr == y
        out[f"r{y}"] = float(r[m].mean()) if m.any() else float("nan")
        out[f"n{y}"] = int(m.sum())
    # same day: other eligible coins on the signal day
    days, S, Q, N = cx.day_pool[u]
    k = np.searchsorted(days, P.day[tk])
    Sd, Qd, Nd = S[k] - r, Q[k] - r * r, N[k] - 1
    ok = Nd > 0
    if ok.sum() >= 3:
        mu = Sd[ok] / Nd[ok]
        var = np.maximum(Qd[ok] / Nd[ok] - mu * mu, 0)
        out["same_mu"] = float(mu.mean())
        out["z_same"] = float((r[ok].mean() - mu.mean()) / np.sqrt(var.sum() / ok.sum() ** 2 + 1e-18))
    # any day: the same coin, random eligible day inside the BTC filter
    pool = cx.elig[u] & mkt
    ix = np.flatnonzero(pool)
    sc = P.symcode[ix]
    nb = P.symcode.max() + 1
    cS, cQ, cN = np.bincount(sc, R[ix], nb), np.bincount(sc, R[ix] ** 2, nb), np.bincount(sc, minlength=nb).astype(float)
    s = P.symcode[tk]
    ok = cN[s] > 1
    if ok.sum() >= 3:
        mu = cS[s][ok] / cN[s][ok]
        var = np.maximum(cQ[s][ok] / cN[s][ok] - mu * mu, 0)
        out["any_mu"] = float(mu.mean())
        out["z_any"] = float((r[ok].mean() - mu.mean()) / np.sqrt(var.sum() / ok.sum() ** 2 + 1e-18))
    return out


def passes_train(s: dict) -> bool:
    return (s.get("n", 0) >= 30 and s.get("r", -1) > 0.05 and s.get("t", 0) >= 2.0
            and s.get("z_any", 0) >= 1.645 and s.get("z_same", 0) >= 1.645)


# ── workers ──────────────────────────────────────────────────────────────────────────────────────────────────────
_P: sim.Panel | None = None
_E: list[dict] = []
_MASK: dict[str, np.ndarray] = {}


def _mask(P: sim.Panel, c) -> np.ndarray:
    key = repr(c)
    if key not in _MASK:
        _MASK[key] = V.cond_mask(P, c)
    return _MASK[key]


def run_map(a: tuple) -> pd.DataFrame:
    x, d = a
    P = _P
    R, XK = sim.load_map(x, d)
    cx = Ctx(P, R, "train")
    before = np.r_[(P.t < lib.TRAIN_END)[1:], False]   # signals whose entry row is in training
    rows = []
    side = "L" if d == 1 else "S"
    for e in _E:
        if e["side"] != side:
            continue
        m = P.can & before
        mk = np.ones(P.n, bool)
        for c in e["conds"]:
            cm = _mask(P, c)
            m &= cm
            if c[0].startswith("b_"):
                mk &= cm
        tk = sim.sequence(np.flatnonzero(m), R, XK)
        for u in UNIS:
            s = stats(cx, tk, u, mk, (2020, 2021, 2022))
            rows.append({"eid": e["eid"], "xid": sim.xid(x), "uni": u, **s})
    return pd.DataFrame(rows)


def main() -> None:
    global _P, _E
    _P = sim.Panel()
    _E = entries()
    jobs = [(x, d) for x in sim.exit_space() for d in (1, -1)]
    print(f"{len(_E)} entries x {len(sim.exit_space())} exits x {len(UNIS)} universes "
          f"= {len(_E) * len(sim.exit_space()) * len(UNIS)} versions", flush=True)
    t0 = time.time()
    parts = []
    with mp.get_context("fork").Pool(4) as pool:
        for k, df in enumerate(pool.imap_unordered(run_map, jobs)):
            parts.append(df)
            if k % 24 == 0:
                print(f"{k + 1}/{len(jobs)} maps, {time.time() - t0:.0f}s", flush=True)
    log = pd.concat(parts, ignore_index=True)
    ent = pd.DataFrame([{"eid": e["eid"], "side": e["side"], "fam": e["fam"], "conds": repr(e["conds"])} for e in _E])
    log = log.merge(ent, on="eid", how="left")
    log["pass_train"] = [passes_train(r) for r in log.to_dict("records")]
    log.to_csv(lib.OUT / "train_log.csv.gz", index=False)
    print(f"{len(log)} versions logged, {int(log['pass_train'].sum())} pass training, {time.time() - t0:.0f}s", flush=True)
    lib.log({"step": "search_train", "versions": len(log), "pass": int(log["pass_train"].sum()),
             "sec": round(time.time() - t0)}, "steps.jsonl")


if __name__ == "__main__":
    main()
