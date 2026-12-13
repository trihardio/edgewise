"""Run F1/F2 versions over every universe coin (15m; V06 on 1h): signals, 1x and 2x costs, one position per coin.

  .venv/bin/python scripts/research/round15/w2_alts_ltf/run15.py V01,V02,... out_name
Writes out/<out_name>.parquet (one row per kept trade or placed order)."""
from __future__ import annotations

import json
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import common as C
import fam15 as F
import sim
from versions import V

RANKS: dict[str, dict[str, int]] = {}


def ranks() -> dict[str, dict[str, int]]:
    if not RANKS:
        m = json.loads((C.BV / "perp_members_100.json").read_text())
        RANKS.update({k: {s: i + 1 for i, s in enumerate(v)} for k, v in m.items()})
    return RANKS


def signals(ver: dict, d: pd.DataFrame, f: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    if ver["fam"] == "F1":
        idx, side, dist = F.f1_signals(f, d, ver["k"], ver["gmin"])
        return idx, side, dist, 0.25 * dist
    return F.f2_signals(f, d, ver["kind"], ver.get("vz", 4))


def dedup(t: np.ndarray, ok: np.ndarray, filled: np.ndarray, x: np.ndarray, live: int, etype: str = "E1") -> np.ndarray:
    """One position or live order per coin (engine order of events): an unfilled limit blocks signals to t+live, an
    unfilled stop entry to t+live-1 (it expires at the end of bar t+live)."""
    keep = np.zeros(len(t), bool)
    hold = live + 1 if etype == "E2" else live
    busy = -1
    for i in np.argsort(t, kind="stable"):
        if not ok[i] or t[i] < busy:
            continue
        keep[i] = True
        busy = x[i] if filled[i] else t[i] + hold
    return keep


def gate_mask(ver: dict, lab: pd.DataFrame, rk: np.ndarray, side: np.ndarray | None = None) -> np.ndarray:
    m = np.ones(len(lab), bool)
    if "shared_in" in ver:
        m &= lab["shared"].isin(ver["shared_in"]).to_numpy()
    if "fast_in" in ver:
        m &= lab["fast"].isin(ver["fast_in"]).to_numpy()
    if "vol_in" in ver:
        m &= lab["vol"].isin(ver["vol_in"]).to_numpy()
    if "rank_min" in ver:
        m &= rk >= ver["rank_min"]
    if "side_in" in ver and side is not None:
        m &= np.isin(side, ver["side_in"])
    return m


def one(args: tuple[str, list[str]]) -> pd.DataFrame | None:
    sym, vids = args
    rows = []
    for tf in sorted({V[v]["tf"] for v in vids}):
        p = F.prepare(sym, tf)
        if p is None:
            continue
        d, f, bars = p
        rk_month = ranks()
        for vid in [v for v in vids if V[v]["tf"] == tf]:
            ver = V[vid]
            idx, side, dist, lim_off = signals(ver, d, f)
            if not len(idx):
                continue
            times = d.index[idx]
            lab = C.labels_at(times)
            rk = np.array([rk_month.get(m, {}).get(sym, 999) for m in times.strftime("%Y-%m")])
            g = gate_mask(ver, lab, rk, side)
            idx, side, dist, lim_off, times, rk = idx[g], side[g], dist[g], lim_off[g], times[g], rk[g]
            lab = lab[g]
            if not len(idx):
                continue
            kw = dict(etype=ver["etype"], H=ver["H"], live=ver["live"], lim_off=lim_off,
                      be=ver.get("be", False), partial=ver.get("partial", False))
            r1 = sim.walk(bars, sym, idx, side, dist, **kw)
            r2 = sim.walk(bars, sym, idx, side, dist, cost_mult=2.0, **kw)
            keep = dedup(idx, r1["ok"], r1["filled"], r1["x"], ver["live"], ver["etype"])
            if not keep.any():
                continue
            k = keep
            xt = d.index[np.maximum(r1["x"][k], 0)]
            rows.append(pd.DataFrame({
                "ver": vid, "sym": sym, "time": times[k], "side": side[k], "filled": r1["filled"][k],
                "R1": r1["R"][k], "R2": r2["R"][k], "net1": r1["net_pct"][k], "net2": r2["net_pct"][k],
                "d_pct": r1["d_pct"][k], "reason": r1["reason"][k], "x_time": xt,
                "flat_funding": r1["flat_funding"][k], "rank": rk[k],
                "shared": lab["shared"].to_numpy()[k], "fast": lab["fast"].to_numpy()[k], "vol": lab["vol"].to_numpy()[k],
                "bar": idx[k]}))
    return pd.concat(rows) if rows else None


def run(vids: list[str], name: str, procs: int = int(__import__("os").environ.get("W2_PROCS", 6))) -> pd.DataFrame:
    syms = C.universe()
    with Pool(procs) as pool:
        parts = [p for p in pool.imap_unordered(one, [(s, vids) for s in syms], chunksize=4) if p is not None]
    out = pd.concat(parts, ignore_index=True)
    out["split"] = np.where(out["time"] < C.DESIGN_END, "design", "validation")
    out.to_parquet(C.OUT / f"{name}.parquet")
    return out


if __name__ == "__main__":
    v = sys.argv[1].split(",")
    o = run(v, sys.argv[2])
    print(o.groupby(["ver", "split"]).size().unstack().to_string())
