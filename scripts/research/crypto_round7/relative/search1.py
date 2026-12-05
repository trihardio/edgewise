"""Round 7 relative search, stage 1: random versions of every relative family on TRAINING rows only (entries to 2022-06-30).
Every version is logged (JSONL, failures included) with its training stats; nothing here reads a validation row for
choosing (the fast simulator runs on rows with `in_train`). Families:
  F1 reversion   laggard long / leader short when a ratio z-score, hedged spread z, hedged residual return z, dynamic
                 pair z (with a cointegration gate), ratio change or ratio drawdown/rally is stretched; reversion exit
  F2 breakout    ratio vs BTC/ETH/basket makes an n-bar high while the coin's own price is below its n-bar high
                 (and mirrored); also the 'both' variant (ratio and coin at highs)
  F3 rs-trend    ratio above its averages with positive ratio momentum (and mirrored): relative-strength trend
  F4 regime      ETH/BTC or alt-basket ratio regime as a signal or a gate on simple own-coin triggers
  .venv/bin/python -I scripts/research/crypto_round7/relative/search1.py --n 40000 --workers 3
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evalr  # noqa: E402
import lib  # noqa: E402
import versions as V  # noqa: E402

TRAIN_YEARS = 4.83
OUTF = lib.OUT / "versions_stage1.jsonl"
ID0 = 0
REFS = {"b": (10, 20, 30, 60, 90, 120, 180), "e": (20, 30, 60, 90), "k": (10, 20, 30, 60, 90), "K": (10, 20, 30, 60, 90)}
HEDGE = {"b": (30, 60, 120, 250), "e": (30, 60, 120, 250), "k": (60, 120), "K": (60, 120)}
RESID = {"b": (3, 5, 7, 10, 14), "e": (3, 5, 7, 10, 14), "k": (3, 5, 7, 14), "K": (3, 5, 7, 14)}
ROCS = {"b": (1, 2, 3, 5, 7, 10, 14, 21, 30, 60, 90), "e": (1, 3, 7, 14, 30, 60), "k": (1, 3, 7, 14, 30, 60), "K": (1, 3, 7, 14, 30, 60)}
DDS = {"b": (10, 20, 30, 50, 100, 200), "e": (20, 50, 100), "k": (20, 50, 100), "K": (20, 50, 100)}
SMAS = {"b": (10, 20, 50, 100, 200), "e": (20, 50, 100), "k": (20, 50, 100), "K": (20, 50, 100)}
UNIS = ("top40", "top100", "top250", "perp")
GATES_LONG = (None, ["b_up200", ">", 0.5], ["b_up50", ">", 0.5], ["b_up100", ">", 0.5], ["eb_sma50", ">", 0], ["eb_sma20", ">", 0],
              ["ab_sma50", ">", 0], ["alt_up50", ">", 0], ["b_roc30", ">", 0])
GATES_SHORT = (None, ["b_up200", "<", 0.5], ["b_up50", "<", 0.5], ["b_up100", "<", 0.5], ["eb_sma50", "<", 0], ["eb_sma20", "<", 0],
               ["ab_sma50", "<", 0], ["alt_up50", "<", 0], ["b_roc30", "<", 0])
OWN_LONG = ([], [["rsi14", "<", 35]], [["rsi14", "<", 30]], [["cl", ">", 0.5]], [["cl", ">", 0.6]], [["rvol20", ">", 1.5]],
            [["z20", "<", -1.5]], [["roc7", "<", -15]], [["hh30", "<", -0.3]], [["rsi14", "<", 40], ["cl", ">", 0.4]])
OWN_SHORT = ([], [["rsi14", ">", 65]], [["rsi14", ">", 70]], [["cl", "<", 0.5]], [["cl", "<", 0.4]], [["rvol20", ">", 1.5]],
             [["z20", ">", 1.5]], [["roc7", ">", 20]], [["ll30", ">", 0.5]], [["rsi14", ">", 60], ["cl", "<", 0.6]])


def pick(rng, seq):
    return seq[int(rng.integers(len(seq)))]


def draw_stop_exit(rng, v: dict, rev_feat: str | None) -> None:
    long = v["side"] == "long"
    v["stop"] = pick(rng, [["atr", 1.5], ["atr", 2.0], ["atr", 3.0], ["atr", 4.0], ["pct", 8], ["pct", 12], ["pct", 16], ["pct", 20],
                           ["low", 0.5], ["low", 1.0]] if long else
                     [["atr", 1.5], ["atr", 2.0], ["atr", 3.0], ["atr", 4.0], ["pct", 8], ["pct", 12], ["pct", 16], ["pct", 20],
                      ["high", 0.5], ["high", 1.0]])
    xs = [None, None, ["sma", 10], ["sma", 20], ["f", "rsi14", ">" if long else "<", 50]]
    if rev_feat:
        m = float(pick(rng, [-1.0, -0.5, 0.0, 0.5]))
        xs += [["f", rev_feat, ">", m]] * 4 if long else [["f", rev_feat, "<", -m]] * 4
    v["xr"] = pick(rng, xs)
    v["ts"] = int(pick(rng, (5, 7, 10, 15, 20, 30)))
    v["tgt"] = pick(rng, [None, None, None, ["rr", 2.0], ["rr", 3.0]])
    v["man"] = pick(rng, [None, None, None, {"breakeven_at_r": 1.0}, {"trail": {"length": 14, "mult": 3.0, "after_r": 2.0}},
                          {"partials": [{"at_r": 1.5, "pct": 30}], "lock": [{"at_r": 1.5, "to_r": 0.25}]}])
    if v["man"] and v["tgt"]:
        v["man"] = None   # a target and managed exits in one version are tested in the finalist step, not here


def f1(rng) -> dict:
    side = pick(rng, ("long", "short"))
    long = side == "long"
    kind = pick(rng, ("z", "z", "z", "hedge", "hedge", "resid", "pair", "roc", "dd", "sma"))
    ref = pick(rng, ("b", "b", "e", "k", "K"))
    trig, rev = [], None
    if kind == "z":
        f = f"z{ref}{pick(rng, REFS[ref])}"
        k = float(pick(rng, (1.5, 2.0, 2.5, 3.0, 3.5)))
        trig, rev = [[f, "<", -k] if long else [f, ">", k]], f
    elif kind == "hedge":
        f = f"h{ref}{pick(rng, HEDGE[ref])}"
        k = float(pick(rng, (1.5, 2.0, 2.5, 3.0, 4.0)))
        trig, rev = [[f, "<", -k] if long else [f, ">", k]], f
    elif kind == "resid":
        f = f"r{ref}{pick(rng, RESID[ref])}"
        k = float(pick(rng, (1.5, 2.0, 2.5, 3.0, 4.0)))
        trig = [[f, "<", -k] if long else [f, ">", k]]
    elif kind == "pair":
        w = int(pick(rng, (60, 120, 250)))
        f = f"zp{w}"
        k = float(pick(rng, (1.5, 2.0, 2.5, 3.0)))
        trig = [[f, "<", -k] if long else [f, ">", k], ["padf%d" % w, "<", float(pick(rng, (-1.5, -2.0, -2.5, -3.0, -3.5)))]]
        if rng.random() < 0.5:
            trig.append(["phl%d" % w, "<", float(pick(rng, (10, 20, 40, 80)))])
        if rng.random() < 0.5:
            trig.append(["pcor%d" % w, ">", float(pick(rng, (0.6, 0.7, 0.8, 0.9)))])
        rev = f
    elif kind == "roc":
        f = f"roc{ref}{pick(rng, ROCS[ref])}"
        p = float(pick(rng, (10, 15, 20, 30, 40)))
        trig = [[f, "<", -p] if long else [f, ">", p * 1.5]]
    elif kind == "dd":
        n = pick(rng, DDS[ref])
        if long:
            trig = [[f"dd{ref}{n}", "<", -float(pick(rng, (0.2, 0.3, 0.4, 0.5, 0.6)))]]
        else:
            trig = [[f"up{ref}{n}", ">", float(pick(rng, (0.3, 0.5, 1.0, 2.0)))]]
    else:
        f = f"sma{ref}{pick(rng, SMAS[ref])}"
        x = float(pick(rng, (0.1, 0.2, 0.3, 0.4)))
        trig = [[f, "<", -x] if long else [f, ">", x * 1.5]]
    v = {"fam": "F1", "side": side, "uni": pick(rng, UNIS), "qv": 0.0, "trig": trig}
    g = pick(rng, GATES_LONG if long else GATES_SHORT)
    conf = [g] if g else []
    own = pick(rng, OWN_LONG if long else OWN_SHORT)
    v["conf"], v["min"] = conf + own, len(conf + own)
    draw_stop_exit(rng, v, rev)
    return v


def f2(rng) -> dict:
    side = pick(rng, ("long", "short"))
    long = side == "long"
    ref = pick(rng, ("b", "b", "e", "k", "K"))
    n = int(pick(rng, DDS[ref]))
    mode = pick(rng, ("lag", "lag", "both"))
    own_n = int(pick(rng, (20, 30, 60, 100)))
    if long:
        trig = [[f"dd{ref}{n}", ">", -0.0005]]
        trig.append([f"hh{own_n}", "<", -float(pick(rng, (0.05, 0.1, 0.2, 0.3)))] if mode == "lag" else [f"hh{own_n}", ">", -0.03])
    else:
        trig = [[f"up{ref}{n}", "<", 0.0005]]
        trig.append([f"ll{own_n}", ">", float(pick(rng, (0.05, 0.1, 0.2, 0.3)))] if mode == "lag" else [f"ll{own_n}", "<", 0.03])
    v = {"fam": "F2", "side": side, "uni": pick(rng, UNIS), "qv": 0.0, "trig": trig}
    g = pick(rng, GATES_LONG if long else GATES_SHORT)
    own = pick(rng, OWN_LONG if long else OWN_SHORT)
    v["conf"] = ([g] if g else []) + own
    v["min"] = len(v["conf"])
    draw_stop_exit(rng, v, None)
    nn = int(pick(rng, DDS[ref]))
    if rng.random() < 0.4:   # exit when the ratio gives back (dd) / rallies (up) from its extreme
        v["xr"] = ["f", f"dd{ref}{nn}", "<", -float(pick(rng, (0.05, 0.1, 0.2)))] if long else ["f", f"up{ref}{nn}", ">", float(pick(rng, (0.05, 0.1, 0.2)))]
    return v


def f3(rng) -> dict:
    side = pick(rng, ("long", "short"))
    long = side == "long"
    ref = pick(rng, ("b", "b", "e", "k", "K"))
    ns = [n for n in SMAS[ref] if n >= 20]
    n1, n2 = int(pick(rng, ns)), int(pick(rng, ns))
    k = int(pick(rng, ROCS[ref][3:]))
    if long:
        trig = [[f"sma{ref}{n1}", ">", 0], [f"roc{ref}{k}", ">", float(pick(rng, (0, 5, 10, 20)))]]
        if n2 != n1:
            trig.append([f"sma{ref}{n2}", ">", 0])
    else:
        trig = [[f"sma{ref}{n1}", "<", 0], [f"roc{ref}{k}", "<", -float(pick(rng, (0, 5, 10, 20)))]]
        if n2 != n1:
            trig.append([f"sma{ref}{n2}", "<", 0])
    v = {"fam": "F3", "side": side, "uni": pick(rng, UNIS), "qv": 0.0, "trig": trig}
    g = pick(rng, GATES_LONG if long else GATES_SHORT)
    v["conf"] = [g] if g else []
    v["min"] = len(v["conf"])
    draw_stop_exit(rng, v, None)
    v["ts"] = int(pick(rng, (10, 20, 30, 60)))
    return v


def f4(rng) -> dict:
    side = pick(rng, ("long", "short"))
    long = side == "long"
    mode = pick(rng, ("signal", "gate"))
    if mode == "signal":
        n = int(pick(rng, (20, 50, 100)))
        trig = [[f"eb_dd{n}", ">", -0.0005]] if long else [[f"eb_up{n}", "<", 0.0005]]
        own = pick(rng, OWN_LONG if long else OWN_SHORT)
        v = {"fam": "F4", "side": side, "uni": pick(rng, ("top40", "top100", "top250")), "qv": 0.0, "trig": trig, "conf": own, "min": len(own)}
    else:
        base = pick(rng, [[["roc7", "<", -20.0], ["cl", ">", 0.4]], [["rsi14", "<", 30.0], ["hh60", "<", -0.5]], [["z20", "<", -2.0], ["cl", ">", 0.5]],
                          [["hh20", ">", -0.01], ["rvol20", ">", 1.0]]]) if long else \
            pick(rng, [[["roc7", ">", 30.0], ["cl", "<", 0.6]], [["rsi14", ">", 75.0]], [["z20", ">", 2.0], ["cl", "<", 0.5]],
                       [["ll20", "<", 0.01], ["rvol20", ">", 1.0]]])
        g = [pick(rng, (["eb_sma50", ">" if long else "<", 0], ["eb_sma20", ">" if long else "<", 0], ["ab_sma50", ">" if long else "<", 0],
                        ["alt_up50", ">" if long else "<", 0], ["eb_roc14", ">" if long else "<", 0], ["ab_roc30", ">" if long else "<", 0]))]
        if rng.random() < 0.4:
            g.append(["b_up200", ">" if long else "<", 0.5])
        v = {"fam": "F4", "side": side, "uni": pick(rng, ("top40", "top100", "top250")), "qv": 0.0, "trig": base + g, "conf": [], "min": 0}
    draw_stop_exit(rng, v, None)
    return v


FAMS = (f1, f1, f1, f1, f2, f2, f3, f4, f4)
FAMS_BY_NAME = {"F1": f1, "F2": f2, "F3": f3, "F4": f4}


def gen(seed: int, n: int, start: int, fams=None) -> list[dict]:
    fams = fams or FAMS
    rng = np.random.default_rng(seed)
    out = []
    for k in range(n):
        v = pick(rng, fams)(rng)
        v["id"] = start + k
        out.append(v)
    return out


def work(args):
    lo, hi, seed, total, mix = args
    P = V.panel()
    vs = gen(seed, total, ID0, [FAMS_BY_NAME[x] for x in mix.split(",")] if mix else None)[lo:hi]
    res = []
    for v in vs:
        try:
            tr = V.run(P, v, "train", 1.0)
            m = np.ones(len(tr["i"]), bool)
            s = evalr.full_stats(P, tr, m, TRAIN_YEARS)
        except Exception as e:  # noqa: BLE001
            s = {"n": -1, "err": str(e)[:200]}
        res.append({"id": v["id"], "v": v, "train": s})
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40000)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--seed", type=int, default=20261204)
    ap.add_argument("--mix", default="")
    ap.add_argument("--out", default="versions_stage1.jsonl")
    ap.add_argument("--id0", type=int, default=0)
    a = ap.parse_args()
    OUTF = lib.OUT / a.out
    ID0 = a.id0
    V.panel()
    chunks = [(i, min(i + 500, a.n), a.seed, a.n, a.mix) for i in range(0, a.n, 500)]
    t0 = time.time()
    done = 0
    with mp.get_context("fork").Pool(a.workers) as pool, open(OUTF, "w") as f:
        for res in pool.imap_unordered(work, chunks):
            for r in res:
                f.write(json.dumps(r, default=float) + "\n")
            done += len(res)
            print(f"{done}/{a.n} {time.time() - t0:.0f}s", flush=True)
    print("done", done)
