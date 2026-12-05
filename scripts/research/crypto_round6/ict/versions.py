"""A version = a dict. `entries()` turns it into signal arrays from the cached DSL features; `trades()` runs the engine.

Every atom below is one DSL expression the app already runs (core.feature_exprs): `swl3` = `sweep_low(3)`, `cb2` =
`cisd_bull(2)`, the zone flags are in_ob_bull(3) / in_fvg_bull(20) / in_demand(), ... A version therefore translates 1:1 into
a strategy YAML (`to_yaml` in freeze.py). Short = the mirror image of the long form (`MIRROR`).
"""

from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd

import core
import data as D

FLIP = {"swl": "swh", "cb": "cs", "ob_bull": "ob_bear", "fvg_bull": "fvg_bear", "dem": "sup", "disc": "prem",
        "fib_up": "fib_dn", "sw_pdl": "sw_pdh"}
FLIP.update({v: k for k, v in list(FLIP.items())})
SIGNED = {"e50", "e200", "e200_slope", "btc_e200", "btc_d50", "btc_d200", "btc_roc"}   # value -> -value
UNIT = {"taker1", "taker3", "taker6", "rpos50", "rpos100"}                           # value -> 1 - value
HUN = {"rsi14", "btc_rsi"}                                                           # value -> 100 - value
OPS = {">=": "<=", "<=": ">=", ">": "<", "<": ">"}
ATOM = re.compile(r"^(!?)([a-z_0-9]+)(>=|<=|>|<)?(-?[0-9.]+)?$")


def mirror_atom(a: str) -> str:
    if "|" in a:
        return "|".join(mirror_atom(x) for x in a.split("|"))
    neg, name, op, val = ATOM.match(a).groups()
    if op is None:   # a flag
        m = re.match(r"^(swl|swh|cb|cs)(\d)$", name)
        if m:
            return f"{neg}{FLIP[m.group(1)]}{m.group(2)}"
        if name.startswith("ses_"):
            return a
        return neg + FLIP.get(name, name)
    v = float(val)
    if name in SIGNED:
        return f"{neg}{name}{OPS[op]}{-v:g}"
    if name in UNIT:
        return f"{neg}{name}{OPS[op]}{1 - v:g}"
    if name in HUN:
        return f"{neg}{name}{OPS[op]}{100 - v:g}"
    return f"{neg}{FLIP.get(name, name)}{op}{val}"   # fib_up>=0.5 <-> fib_dn>=0.5, rvol unchanged


def atom(F: pd.DataFrame, a: str) -> np.ndarray:
    if "|" in a:
        out = atom(F, a.split("|")[0])
        for x in a.split("|")[1:]:
            out = out | atom(F, x)
        return out
    neg, name, op, val = ATOM.match(a).groups()
    col = F[name].to_numpy()
    if op is None:
        r = col.astype(bool)
        return ~r if neg else r
    v = float(val)
    with np.errstate(invalid="ignore"):
        r = {">=": col >= v, "<=": col <= v, ">": col > v, "<": col < v}[op]
    return r & ~np.isnan(col)


def recent(x: np.ndarray, lb: int) -> np.ndarray:
    """True when `x` was true on any of the last `lb` bars (this one included): `highest(flag, lb) > 0`."""
    c = np.cumsum(x.astype(np.int32))
    prev = np.concatenate([np.zeros(lb, np.int32), c[:-lb]]) if lb < len(c) else np.zeros(len(c), np.int32)
    return (c - prev) > 0


def side_atoms(v: dict, side: str) -> dict:
    """The version's long-form atoms, mirrored for a short."""
    if side == "long":
        return v
    f = lambda xs: [mirror_atom(a) for a in xs]  # noqa: E731
    w = dict(v)
    for k in ("sweep", "cisd"):
        if v.get(k):
            w[k] = {**v[k], "flags": [mirror_atom(a) for a in v[k]["flags"]]}
    w["poi"] = [FLIP.get(p, p) for p in v.get("poi") or []] or None
    w["filters"], w["conf"] = f(v.get("filters") or []), f(v.get("conf") or [])
    return w


def entry_array(F: pd.DataFrame, v: dict, side: str) -> np.ndarray:
    """Long (or short) entry flags on closed bars; the engine enters at the next open."""
    w = side_atoms(v, side)
    n = len(F)
    ok = np.ones(n, bool)
    for k in ("sweep", "cisd"):   # a flag (any of `flags`) seen on one of the last `lb` bars
        if w.get(k):
            x = np.zeros(n, bool)
            for a in w[k]["flags"]:
                x |= atom(F, a)
            ok &= recent(x, w[k]["lb"])
    if w.get("poi"):
        z = np.zeros(n, bool)
        for p in w["poi"]:
            z |= atom(F, p)
        if v.get("poi_lb", 0) > 1:
            z = recent(z, v["poi_lb"])
        ok &= z
    for a in w.get("filters") or []:
        ok &= atom(F, a)
    conf = w.get("conf") or []
    if conf:
        sc = np.zeros(n, np.int32)
        for a in conf:
            sc += atom(F, a)
        ok &= sc >= int(v.get("min_conf", 1))
    return ok


def stop_dist(F: pd.DataFrame, v: dict, side: str) -> np.ndarray:
    s = v["stop"]
    c, atr = F["close"].to_numpy(float), F["atr"].to_numpy(float)
    if s["kind"] == "atr":
        d = s["m"] * atr
    else:   # "swept" / "nbar": beyond the extreme of the last L bars, plus k ATR (v2 uses L=12, v3 L=4)
        d = (c - F[f"lo{s['L']}"].to_numpy(float) if side == "long" else F[f"hi{s['L']}"].to_numpy(float) - c) + s["k"] * atr
    return np.where(np.isfinite(d), d, np.nan)


_FR: dict[tuple[str, str], tuple[pd.DataFrame, np.ndarray] | None] = {}


def frame(sym: str, tf: str):
    """(features, month code per bar) for one coin, cached per process."""
    k = (sym, tf)
    if k not in _FR:
        F = core.load_features(sym, tf)
        _FR[k] = None if F is None else (F, (F.index.year * 12 + F.index.month).to_numpy())
    return _FR[k]


def mcodes(months: set[str]) -> np.ndarray:
    return np.array([int(m[:4]) * 12 + int(m[5:]) for m in months])


def trades(v: dict, syms: dict[str, set[str]], lo: pd.Timestamp, hi: pd.Timestamp, x2: bool = False, compress: bool = True) -> pd.DataFrame:
    """Trades of one version over a universe (sym -> months it may enter in), entries in [lo, hi)."""
    tf = v["tf"]
    sides = ["long", "short"] if v["side"] == "both" else [v["side"]]
    ex = core.exit_dict(v["rr"], v["tstop"], v.get("manage"))
    out = []
    for sym, months in syms.items():
        fr = frame(sym, tf)
        if fr is None:
            continue
        F, mc = fr
        ix = F.index
        win = (ix >= lo) & (ix < hi) & np.isin(mc, mcodes(months))
        le = entry_array(F, v, "long") & win if "long" in sides else np.zeros(len(F), bool)
        se = entry_array(F, v, "short") & win if "short" in sides else np.zeros(len(F), bool)
        if not (le.any() or se.any()):
            continue
        sdl, sds = stop_dist(F, v, "long"), stop_dist(F, v, "short")
        t = core.run_trades(sym, tf, F, le, se, np.where(np.isfinite(sdl), sdl, 0.0), np.where(np.isfinite(sds), sds, 0.0), ex,
                            x2=x2, compress=compress, risk_pct=v.get("risk", 0.5))
        if not t.empty:
            out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()
