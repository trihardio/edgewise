"""Rebound search: random version sampler by sub-family (training-only generation)."""
from __future__ import annotations

import math
import numpy as np

UNI = [("top40", .18), ("top100", .24), ("top150", .2), ("top250", .1), ("perp", .28)]
FLOORS = [0, 1e6, 3e6, 1e7, 3e7]

def pick(rng, items):
    return items[rng.choice(len(items), p=[p for _, p in items])][0]

def ch(rng, xs):
    return xs[int(rng.integers(len(xs)))]

TRIG_KINDS = ["roc7z", "dd30", "roc3", "roc14", "zshort", "rsi", "oneday", "dd60", "roc10"]

def trigger(rng, kind):
    c = ch(rng, [None, 0.2, 0.3, 0.4, 0.5])
    t: list = []
    if kind == "roc7z":
        t = [("roc7", "<", -float(ch(rng, [8, 10, 12, 15, 18, 20, 25, 30]))), ("z20", "<", -float(ch(rng, [0.5, 1.0, 1.5, 2.0, 2.5, 3.0])))]
    elif kind == "dd30":
        t = [("dd30", "<", -float(ch(rng, [.15, .2, .25, .3, .4, .5])))]
        if rng.random() < .6:
            t.append(("z20", "<", -float(ch(rng, [1.0, 1.5, 2.0, 2.5]))))
    elif kind == "roc3":
        t = [("roc3", "<", -float(ch(rng, [8, 10, 12, 15, 20]))), ("z20", "<", -float(ch(rng, [1.0, 1.5, 2.0, 2.5])))]
    elif kind == "roc14":
        t = [("roc14", "<", -float(ch(rng, [15, 20, 25, 30, 40]))), ("z20", "<", -float(ch(rng, [1.0, 1.5, 2.0, 2.5])))]
    elif kind == "roc10":
        t = [("roc10", "<", -float(ch(rng, [12, 15, 20, 25, 30]))), ("z20", "<", -float(ch(rng, [1.0, 1.5, 2.0, 2.5])))]
    elif kind == "zshort":
        f = ch(rng, ["z10", "z30", "z50"])
        t = [(f, "<", -float(ch(rng, [1.5, 2.0, 2.5, 3.0]))), ("roc7", "<", -float(ch(rng, [8, 12, 15, 20])))]
    elif kind == "rsi":
        t = [("rsi14", "<", float(ch(rng, [20, 25, 30, 35]))), ("roc7", "<", -float(ch(rng, [10, 15, 20])))]
    elif kind == "oneday":
        t = [("roc1", "<", -float(ch(rng, [8, 10, 12, 15, 20]))), ("dd30", "<", -float(ch(rng, [.15, .2, .3])))]
    elif kind == "dd60":
        t = [("dd60", "<", -float(ch(rng, [.3, .4, .5, .6]))), ("rsi14", "<", float(ch(rng, [25, 30, 35, 40])))]
    if c is not None:
        t.append(("cl", ">", c))
    if rng.random() < .2:
        t.append(("green", ">", 0.5))
    return t

def conf_pool(rng):
    """One random threshold variant for each confluence idea."""
    return {
        "rvol": ("rvol20", ">", float(ch(rng, [1.2, 1.5, 2.0, 3.0]))),
        "b_roc7": ("b_roc7", "<", -float(ch(rng, [5, 8, 12]))),
        "b_roc3": ("b_roc3", "<", -float(ch(rng, [4, 6, 8]))),
        "rsi14": ("rsi14", "<", float(ch(rng, [25, 30, 35]))),
        "rsi7": ("rsi7", "<", float(ch(rng, [20, 25, 30]))),
        "b_up200": ("b_up200", ">", 0.5), "b_up50": ("b_up50", ">", 0.5),
        "wick": ("wick", ">", float(ch(rng, [0.3, 0.4, 0.5]))),
        "br_crash": ("br_crash15", ">", float(ch(rng, [.1, .2, .3, .45]))),
        "br_below": ("br_below20", ">", float(ch(rng, [.6, .75, .9]))),
        "br_med": ("br_med_roc7", "<", -float(ch(rng, [4, 8, 12]))),
        "b_dd30": ("b_dd30", "<", -float(ch(rng, [.1, .15, .25]))),
        "b_z20": ("b_z20", "<", -float(ch(rng, [1.0, 1.5, 2.0]))),
        "vz": ("vz20", ">", float(ch(rng, [1.5, 2.0, 3.0]))),
        "rng": ("rng_atr", ">", float(ch(rng, [1.5, 2.0, 3.0]))),
        "dd60": ("dd60", "<", -float(ch(rng, [.4, .5, .6]))),
        "green": ("green", ">", 0.5),
        "cl": ("cl", ">", float(ch(rng, [.5, .6, .7]))),
    }

def confluences(rng, allow_breadth: bool):
    pool = conf_pool(rng)
    names = [k for k in pool if allow_breadth or not k.startswith("br_")]
    m = int(ch(rng, [0, 0, 2, 3, 3, 4, 4, 5, 6, 7]))
    if m == 0:
        return [], 0
    sel = [names[i] for i in rng.choice(len(names), size=min(m, len(names)), replace=False)]
    items = [pool[k] for k in sel]
    mn = math.ceil(2 * len(items) / 3) if rng.random() < .6 else int(rng.integers(1, len(items) + 1))
    return items, mn

def exits(rng):
    kind = rng.random()
    stop = ("low", float(ch(rng, [0, .25, .5, .75, 1.0, 1.5, 2.0]))) if kind < .5 else (
        ("atr", float(ch(rng, [1.5, 2.0, 2.5, 3.0, 4.0]))) if kind < .85 else ("pct", float(ch(rng, [5, 8, 10, 15]))))
    r = rng.random()
    xr = ("sma", int(ch(rng, [5, 10, 20, 30, 50]))) if r < .72 else (("rsi", float(ch(rng, [45, 50, 55, 60, 70]))) if r < .82 else None)
    ts = int(ch(rng, [5, 7, 10, 15, 20, 30, 45]))
    tg = None
    if rng.random() < .3:
        tg = ("atr", float(ch(rng, [1, 1.5, 2, 3, 4]))) if rng.random() < .5 else ("rr", float(ch(rng, [1, 1.5, 2, 3])))
    if xr is None and tg is None:
        ts = min(ts, 20)
    return stop, xr, ts, tg

def managed(rng):
    man: dict = {}
    if rng.random() < .6:
        k = int(ch(rng, [1, 1, 2]))
        ats = sorted(float(x) for x in rng.choice([0.5, 1.0, 1.5, 2.0, 3.0], size=k, replace=False))
        pcts = [float(ch(rng, [25, 30, 40, 50])) for _ in ats]
        while sum(pcts) > 100:
            pcts = [p / 2 for p in pcts]
        man["partials"] = [{"at_r": a, "pct": p} for a, p in zip(ats, pcts)]
    if rng.random() < .5:
        man["breakeven_at_r"] = float(ch(rng, [0.5, 1.0, 1.5]))
    if rng.random() < .4:
        a1 = float(ch(rng, [1.0, 1.5, 2.0]))
        lock = [{"at_r": a1, "to_r": float(ch(rng, [0.0, 0.25, 0.5])) if a1 > 0.5 else 0.0}]
        if rng.random() < .5:
            a2 = a1 + float(ch(rng, [1.0, 1.5, 2.0]))
            lock.append({"at_r": a2, "to_r": a2 - 1.5})
        man["lock"] = lock
    if rng.random() < .3:
        man["take_early"] = {"rule": ("rsi14", ">", float(ch(rng, [55, 60, 65, 70]))), "min_r": float(ch(rng, [0.5, 1.0]))}
    if rng.random() < .2:
        man["trail"] = {"length": 14, "mult": float(ch(rng, [2.0, 3.0, 4.0])), "after_r": float(ch(rng, [1.0, 1.5, 2.0]))}
    return man or None

def sample(rng, fam: str | None = None) -> dict:
    kind = fam or ch(rng, TRIG_KINDS)
    uni = pick(rng, UNI)
    trig = trigger(rng, kind)
    fl = float(ch(rng, FLOORS)) if rng.random() < .4 else 0.0
    if fl:
        trig.append(("dvol30", ">", fl))
    conf, mn = confluences(rng, allow_breadth=rng.random() < .5)
    stop, xr, ts, tg = exits(rng)
    return {"fam": kind, "uni": uni, "qv": 0.0, "trig": trig, "conf": conf, "min": mn, "stop": stop, "xr": xr, "ts": ts,
            "tgt": tg, "man": None, "_man": managed(rng)}
