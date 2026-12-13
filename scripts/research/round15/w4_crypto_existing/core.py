"""W4 round 15: run a retired crypto strategy through the official engine, per coin, for a list of versions.

A version is a plain dict (JSON-able):
  {"id": "I1", "gate": {"reg": {"long": [...], "short": [...]}, "fast": {...}, "vol": true, "tod": {...}},
   "exit": {...overrides of spec.exit...}, "ctrl": [["rand", seed], ["shift", seed], ...]}
The gates mask the signal arrays BEFORE the engine runs (so one-position-at-a-time interplay is exact). Controls take the
version's own masked signals and move them (same side, same coin, same UTC hour and same shared label for "rand";
shifted 1-7 whole days for "shift"), then run the same exits.

  .venv/bin/python scripts/research/round15/w4_crypto_existing/core.py ICT I0 [--workers 4] [--versions versions_x.json]
Writes out/trades-<FAM>-<tag>.parquet.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h  # noqa: E402
from h import OUT, STRAT, batch, engine, lib, specmod  # noqa: E402

FAM = {
    "ICT": dict(spec="ict-sweep-cisd-poi-v2", mode="intraday", tf="1h", src="perp", members="perp_members_100.json", min_seg=50),
    "ICT3": dict(spec="ict-sweep-cisd-poi-v3", mode="intraday", tf="1h", src="perp", members="perp_members_100.json", min_seg=50),
    "ICT4": dict(spec="ict-sweep-cisd-poi-v4", mode="intraday", tf="1h", src="perp", members="perp_members_100.json", min_seg=50),
    "ICT5": dict(spec="ict-sweep-cisd-poi-v5", mode="intraday", tf="1h", src="perp", members="perp_members_100.json", min_seg=50),
    "DON1": dict(spec="crypto-trend-donchian", mode="swing", tf="1d", src="spot", members="pit_top100.json", min_seg=60),
    "DON3": dict(spec="crypto-trend-donchian-v3", mode="swing", tf="1d", src="spot", members="pit_top100.json", min_seg=60),
    "CR": dict(spec="crypto-crash-rebound-v2", mode="swing", tf="1d", src="spot", members="pit_top100.json", min_seg=40),
    "SQZ": dict(spec="crypto-squeeze-breakout", mode="swing", tf="1d", src="spot", members="pit_top100.json", min_seg=60),
}
LAST_BAR = pd.Timestamp("2026-10-31 23:00", tz="UTC")
BLOCKS = [(0, 6), (6, 12), (12, 18), (18, 24)]
_FIRST_FUND: dict[str, pd.Timestamp | None] = {}


def members(fam: str) -> dict[str, set[str]]:
    m = json.loads((h.BV / FAM[fam]["members"]).read_text())
    out: dict[str, set[str]] = {}
    for month, coins in m.items():
        for c in coins:
            out.setdefault(c, set()).add(month)
    return out


def bars(fam: str, sym: str) -> pd.DataFrame | None:
    f = FAM[fam]
    d = lib.bars(sym, "1h") if f["src"] == "perp" else lib.spot(sym, "1d")
    if d is None:
        return None
    d = d[["open", "high", "low", "close", "volume"]]
    d = d[d.index <= LAST_BAR]
    if f["src"] == "spot":
        d = d[d["volume"] > 0]
    return d if len(d) else None


def atr_pct(seg: pd.DataFrame, n: int = 14) -> np.ndarray:
    c1 = seg["close"].shift(1)
    tr = pd.concat([seg["high"] - seg["low"], (seg["high"] - c1).abs(), (seg["low"] - c1).abs()], axis=1).max(axis=1)
    return (tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean() / seg["close"] * 100).to_numpy()


def fund_r(t: pd.DataFrame, sym: str, seg: pd.DataFrame, partials: list[dict]) -> np.ndarray:
    """Real funding in R (round 10 rule); trades that start before the coin's first funding stamp pay the flat 0.01% / 8h."""
    out = lib.funding_r(t, sym, seg, partials)
    if sym not in _FIRST_FUND:
        f = lib.funding(sym)
        _FIRST_FUND[sym] = None if f is None else f.index.min()
    ff = _FIRST_FUND[sym]
    if ff is None or t.empty:
        return out
    early = pd.to_datetime(t["entry_time"], utc=True) < ff
    if early.any():
        hours = (pd.to_datetime(t["exit_time"], utc=True) - pd.to_datetime(t["entry_time"], utc=True)).dt.total_seconds() / 3600
        dist = (t["entry"] - t["stop"]).abs()
        out = np.where(early.to_numpy(), -0.0001 * hours.to_numpy() / 8 * (t["entry"] / dist).to_numpy(), out)
    return out


def gate_masks(seg: pd.DataFrame, tf: str, months: set[str], gate: dict, atrp: np.ndarray, lab, fast, hour) -> dict[str, np.ndarray]:
    ok = np.asarray(seg.index.strftime("%Y-%m").isin(months))
    out = {}
    for side in ("long", "short"):
        m = ok.copy()
        if gate.get("reg") is not None:
            m &= np.isin(lab, gate["reg"].get(side, []))
        if gate.get("fast") is not None:
            m &= np.isin(fast, gate["fast"].get(side, []))
        if gate.get("vol"):
            rt = h.RT_COST[h.tier(seg.attrs["sym"])]
            mult = 3.0 if gate["vol"] is True else float(gate["vol"])
            m &= np.nan_to_num(atrp, nan=-1.0) >= mult * rt
        if gate.get("tod") is not None:
            blk = np.zeros(len(seg), bool)
            for b in gate["tod"].get(side, []):
                a, z = BLOCKS[int(b)]
                blk |= (hour >= a) & (hour < z)
            m &= blk
        out[side] = m
    return out


def control_signals(kind: str, seed: int, base: np.ndarray, side: str, ok: np.ndarray, lab, hour, per_day: int, n: int) -> np.ndarray:
    """Control entry array for one side: `base` = the version's signal bars (bool)."""
    rng = np.random.default_rng(seed * 100003 + (1 if side == "long" else 2))
    idx = np.flatnonzero(base)
    new = np.zeros(n, bool)
    if not len(idx):
        return new
    if kind == "shift":
        k = rng.integers(1, 8, len(idx)) * per_day
        j = idx + k
        j = j[j < n]
        j = j[ok[j]]
        new[j] = True
        return new
    key = pd.Series(lab).astype(str) + "|" + pd.Series(hour).astype(str)
    key = key.to_numpy()
    pool = pd.Series(np.flatnonzero(ok)).groupby(key[ok]).apply(np.asarray).to_dict()
    for i in idx:
        p = pool.get(key[i])
        if p is not None and len(p):
            new[p[rng.integers(0, len(p))]] = True
    return new


def run_coin(args):
    fam, sym, months, versions = args
    f = FAM[fam]
    daily = f["tf"] == "1d"
    name = f"BINANCE:{sym}.P"
    cst = lib.costs(name)
    spec = specmod.load_spec(str(STRAT / f"{f['spec']}.yaml"))
    df = bars(fam, sym)
    if df is None:
        return pd.DataFrame()
    rows = []
    for k, seg in enumerate(lib.segments(df, f["tf"], f["min_seg"])):
        seg = seg.copy()
        seg.attrs["symbol"] = name
        seg.attrs["sym"] = sym
        per_day = 1 if daily else batch.bars_per_day(seg, "UTC")
        cap, soft = ((int(batch.MODES[f["mode"]][x]) * per_day if batch.MODES[f["mode"]][x] else None) for x in ("cap_days", "soft_days"))
        s0 = batch.stock_spec(spec, f["mode"], name, cap, None, soft)
        sig0 = h._REAL_BUILD(s0, seg)
        atrp = atr_pct(seg)
        lab, fast = h.label_arrays(seg.index, daily)
        hour = np.asarray(seg.index.hour)
        idx_ns = seg.index
        for v in versions:
            gate = v.get("gate") or {}
            s = s0 if not v.get("exit") else dataclasses.replace(s0, exit={**s0.exit, **v["exit"]})
            man = s.exit.get("manage") or {}
            masks = gate_masks(seg, f["tf"], months, gate, atrp, lab, fast, hour)
            variants = [("main", 0)] + [tuple(c) for c in v.get("ctrl", [])]
            for kind, seed in variants:
                sig = sig0.copy()
                n = len(seg)
                for side in ("long", "short"):
                    col = f"{side}_entry"
                    base = sig0[col].to_numpy(bool) & masks[side]
                    if kind == "main":
                        sig[col] = base
                    else:
                        sig[col] = control_signals(kind, seed, base, side, masks[side] if kind == "rand" else masks[side], lab, hour, per_day, n)
                if not (sig["long_entry"].any() or sig["short_entry"].any()):
                    continue
                for x2 in ((False, True) if kind == "main" else (False,)):
                    c = cst.scaled(2.0) if x2 else cst
                    res = h.run_engine(s, seg, name, sig, c, None)
                    t = res.trades
                    if t.empty:
                        continue
                    t = t.copy()
                    t["fund_r"] = fund_r(t, sym, seg, man.get("partials") or [])
                    pos = idx_ns.get_indexer(pd.DatetimeIndex(t["entry_time"])) - 1
                    pos = np.clip(pos, 0, len(seg) - 1)
                    t["sig_atrp"], t["lab"], t["fast"], t["hour"] = atrp[pos], lab[pos], fast[pos], hour[pos]
                    t["version"], t["ctrl"], t["seed"], t["x2"], t["symbol"], t["seg"] = v["id"], kind, seed, x2, sym, k
                    keep = ["entry_time", "exit_time", "side", "entry", "stop", "r", "fund_r", "bars", "reason", "partials",
                            "sig_atrp", "lab", "fast", "hour", "version", "ctrl", "seed", "x2", "symbol", "seg"]
                    rows.append(t[[c_ for c_ in keep if c_ in t]])
    if not rows:
        return pd.DataFrame()
    out = pd.concat(rows, ignore_index=True)
    for c in ("side", "reason", "version", "ctrl", "symbol", "lab"):
        out[c] = out[c].astype(str)
    return out


def run(fam: str, versions: list[dict], tag: str, workers: int = 4, limit: int | None = None) -> Path:
    mem = members(fam)
    jobs = [(fam, s, mem[s], versions) for s in sorted(mem)]
    if limit:
        jobs = jobs[:limit]
    t0 = time.time()
    parts = []
    with ProcessPoolExecutor(workers) as ex:
        for i, d in enumerate(ex.map(run_coin, jobs, chunksize=2), 1):
            if len(d):
                parts.append(d)
            if i % 25 == 0:
                print(f"  {fam} {tag}: {i}/{len(jobs)} coins {time.time() - t0:.0f}s", flush=True)
    d = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    p = OUT / f"trades-{fam}-{tag}.parquet"
    d.to_parquet(p)
    print(f"{fam} {tag}: {len(jobs)} coins, {len(d)} rows, {time.time() - t0:.0f}s -> {p.name}", flush=True)
    return p


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("fam")
    ap.add_argument("tag")
    ap.add_argument("--versions", help="json file with the version list (default: parent only)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    vs = json.loads(Path(a.versions).read_text()) if a.versions else [{"id": "P0", "gate": {}, "ctrl": []}]
    run(a.fam, vs, a.tag, a.workers, a.limit)
