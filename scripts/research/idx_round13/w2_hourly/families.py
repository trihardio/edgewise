"""New families N1-N5 (PREREG.md). Each version: eligible(a) = the regime and session role a control may be drawn
from; trigger(a) = the signal condition; make(a, i) = the order at bar i (None if it cannot be placed)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from data import ceil_tick, floor_tick

VERSIONS = {
    "N1a": {"fam": "N1", "a": 1.0, "b": 1.5, "s": 0.75, "dx": 2},
    "N1b": {"fam": "N1", "a": 1.0, "b": 2.0, "s": 1.0, "dx": 2},
    "N1c": {"fam": "N1", "a": 0.5, "b": 1.0, "s": 0.5, "dx": 2},
    "N1d": {"fam": "N1", "a": 1.0, "b": 2.0, "s": 1.0, "dx": 5},
    "N2a": {"fam": "N2", "mcond": True, "entry": "mkt", "rr": 2},
    "N2b": {"fam": "N2", "mcond": True, "entry": "limit", "rr": 2},
    "N2c": {"fam": "N2", "mcond": False, "entry": "mkt", "rr": 2},
    "N2d": {"fam": "N2", "mcond": True, "entry": "mkt", "rr": 3},
    "N3a": {"fam": "N3", "uni": "u20", "mcond": True, "tg": 2.0},
    "N3b": {"fam": "N3", "uni": "u60", "mcond": True, "tg": 2.0},
    "N3c": {"fam": "N3", "uni": "u20", "mcond": False, "tg": 2.0},
    "N3d": {"fam": "N3", "uni": "u20", "mcond": True, "tg": 3.0},
    "N4a": {"fam": "N4", "e": 0.03},
    "N4b": {"fam": "N4", "e": 0.05},
    "N4c": {"fam": "N4", "e": None},
    "N5a": {"fam": "N5", "exit": "open", "px": None, "thr": "4pct"},
    "N5b": {"fam": "N5", "exit": "tgt", "px": None, "thr": "4pct"},
    "N5c": {"fam": "N5", "exit": "open", "px": 1000, "thr": "4pct"},
    "N5d": {"fam": "N5", "exit": "tgt", "px": None, "thr": "atr"},
}


def prep(a: pd.DataFrame) -> pd.DataFrame:
    """Per-stock features known at each bar's close."""
    a = a.copy()
    g = a.groupby("dayn")
    a["dhi"] = g["high"].cummax()
    a["dlo"] = g["low"].cummin()
    a["d"] = a["datr"] / 100
    a["ret"] = a["close"] / a["pc"] - 1
    rng = (a["dhi"] - a["dlo"]).replace(0, np.nan)
    a["rpos"] = (a["close"] - a["dlo"]) / rng
    pos = a["pos"].to_numpy()
    dn = a["dayn"].to_numpy()
    n = len(a)
    # index of the day's s1end, lastc and last bar, for every bar of that day (-1 when the day has none)
    for col, flag in (("i_s1end", "s1end"), ("i_lastc", "lastc")):
        idx = pd.Series(np.where(a[flag].to_numpy(), np.arange(n), -1), index=a.index)
        a[col] = idx.groupby(dn).transform("max").to_numpy()
    a["i_dlast"] = pd.Series(np.arange(n)).groupby(dn).transform("max").to_numpy()
    nxt = np.r_[np.arange(1, n), n - 1]
    a["next_same_day"] = (dn[nxt] == dn) & (np.arange(n) < n - 1)
    a["next_is_lastc"] = a["next_same_day"] & a["lastc"].to_numpy()[nxt]
    a["next_is_s2first"] = a["next_same_day"] & a["s2first"].to_numpy()[nxt]
    bv = a["close"] * a["volume"]
    med = bv.groupby(dn).median()
    prev_med = pd.Series(dn).map(med.shift(1)).to_numpy()
    a["sigval"] = np.where(bv > 0, bv, prev_med)
    ok = np.isfinite(a["pc"]) & np.isfinite(a["d"]) & (a["d"] > 0)
    a["ok"] = ok
    _ = pos
    return a


def _uni(a, v):
    return a[v.get("uni", "u60")].to_numpy(bool)


def eligible(a: pd.DataFrame, v: dict, uni: str | None = None) -> np.ndarray:
    u = a[uni].to_numpy(bool) if uni else _uni(a, v)
    ok = a["ok"].to_numpy(bool) & u
    f = v["fam"]
    if f == "N1":
        return ok & a["first"].to_numpy(bool) & (a["i_s1end"].to_numpy() > np.arange(len(a)))
    if f == "N2":
        e = ok & a["s1end"].to_numpy(bool) & a["next_is_s2first"].to_numpy(bool)
        return e & (a["M"].to_numpy() <= -0.01) if v["mcond"] else e
    if f == "N3":
        e = ok & (a["pos"].to_numpy() >= 1) & ~a["auction"].to_numpy(bool) & (a["i_lastc"].to_numpy() > np.arange(len(a)))
        return e & (a["M"].to_numpy() <= -0.01) if v["mcond"] else e
    if f == "N4":
        n = len(a)
        nxt = np.r_[np.arange(1, n), n - 1]
        return ok & (a["i_dlast"].to_numpy() == np.arange(n)) & (np.arange(n) < n - 1) & (a["dayn"].to_numpy()[nxt] == a["dayn"].to_numpy() + 1)
    if f == "N5":
        e = ok & a["next_is_lastc"].to_numpy(bool)
        return e & (a["close"].to_numpy() < v["px"]) if v["px"] else e
    raise ValueError(f)


def trigger(a: pd.DataFrame, v: dict) -> np.ndarray:
    f, c, pc, d = v["fam"], a["close"].to_numpy(), a["pc"].to_numpy(), a["d"].to_numpy()
    with np.errstate(invalid="ignore"):
        if f == "N1":
            return c <= pc * (1 - v["a"] * d)
        if f == "N2":
            return (c <= pc * (1 - 1.5 * d)) & (a["rpos"].to_numpy() <= 0.30)
        if f == "N3":
            t = (c <= pc * (1 - 1.25 * d)) & (a["pos"].to_numpy() >= 1) & ~a["auction"].to_numpy(bool)
            if v["mcond"]:
                t = t & (a["M"].to_numpy() <= -0.01)
            first = pd.Series(t).groupby(a["dayn"].to_numpy()).cumsum().to_numpy() == 1  # first such bar of the day
            return t & first
        if f == "N4":
            return c <= pc * (1 - 0.065)
        if f == "N5":
            r = a["ret"].to_numpy()
            thr = 0.04 if v["thr"] == "4pct" else 2.5 * d
            return (r >= thr) & (c >= 0.995 * a["dhi"].to_numpy())
    raise ValueError(f)


def make(a: pd.DataFrame, i: int, v: dict, arr: dict) -> dict | None:
    """arr: numpy columns of `a` (dict) for speed."""
    f = v["fam"]
    c, pc, d = arr["close"][i], arr["pc"][i], arr["d"][i]
    base = {"i": i, "cap_days": 15, "sigval": arr["sigval"][i]}
    if f == "N1":
        lim = float(floor_tick(pc * (1 - v["b"] * d)))
        return {**base, "kind": "limit", "lim": lim, "until": int(arr["i_s1end"][i]),
                "stop": float(floor_tick(lim * (1 - v["s"] * d))), "target": float(ceil_tick(pc)), "day_exit": v["dx"]}
    if f == "N2":
        stop = float(floor_tick(arr["dlo"][i] * (1 - 0.5 * d)))
        o = {**base, "stop": stop, "tgt_r": v["rr"], "day_exit": 3}
        if v["entry"] == "mkt":
            return {**o, "kind": "at", "at": i + 1}
        lim = float(floor_tick(c * (1 - 0.5 * d)))
        if not lim > stop:
            return None
        return {**o, "kind": "limit", "lim": lim, "until": int(arr["i_lastc"][i])}
    if f == "N3":
        lim = float(floor_tick(pc * (1 - 2.0 * d)))
        return {**base, "kind": "limit", "lim": lim, "until": int(arr["i_lastc"][i]),
                "stop": float(floor_tick(lim * (1 - d))), "target": float(ceil_tick(lim * (1 + v["tg"] * d))), "day_exit": 3}
    if f == "N4":
        if v["e"] is None:
            return {**base, "kind": "open", "stop_pct": d, "tgt_r": 2, "day_exit": 3}
        lim = float(floor_tick(c * (1 - v["e"])))
        j = i + 1
        return {**base, "kind": "limit", "lim": lim, "until": int(arr["i_s1end"][j]) if arr["i_s1end"][j] >= j else j,
                "stop": float(floor_tick(lim * (1 - d))), "target": float(ceil_tick(lim * (1 + 2 * d))), "day_exit": 3}
    if f == "N5":
        j = i + 1  # lastc
        o = {**base, "kind": "at", "at": j, "stop_pct": 0.03}
        nd = arr["dayn"][j] + 1
        k = j + 1
        while k < len(arr["dayn"]) and arr["dayn"][k] < nd:
            k += 1
        if k >= len(arr["dayn"]) or arr["dayn"][k] != nd:
            return None
        if v["exit"] == "open":
            return {**o, "x_open": k}
        s1 = int(arr["i_s1end"][k])
        return {**o, "tgt_pct": 0.03, "x_close": s1 if s1 >= k else k}
    raise ValueError(f)
