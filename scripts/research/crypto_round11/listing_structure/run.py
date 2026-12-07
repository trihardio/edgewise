"""Crypto round 11, family `listing_structure`: engine runs of the parent and the rule versions (V07 to V10), the leak
twin, and the control pools, through round 10's `existing_exec` loaders (same bars, hooks, costs, funding as the app's
engine path). Listing filters (V02 to V06) need no run: they keep or drop whole listings of the parent's trades.

  .venv/bin/python -I scripts/research/crypto_round11/listing_structure/run.py design [--workers 4]
  LS_PART=holdout .venv/bin/python -I scripts/research/crypto_round11/listing_structure/run.py holdout --jobs parent,V07

Holdout guard: the part comes from the environment (LS_PART) so every worker process sets round 10's CUT the same way
BEFORE any file is read. design: bars before 2024-07-01 (round 10's own guard). holdout: bars before 2026-11-01, signals
from 2024-06-30 on, trades kept when entered from 2024-07-01; refused for a version without its frozen file in looks.json.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "research" / "crypto_round10" / "existing_exec"))
import lib as r10  # noqa: E402  (round 10 loaders; re-points the DSL hooks at cut files)

PART = os.environ.get("LS_PART", "design")
DESIGN_CUT = pd.Timestamp("2024-07-01", tz="UTC")
HOLD_END = pd.Timestamp("2026-11-01", tz="UTC")       # cached perp bars end 2026-10-31 23:00
if PART == "holdout":
    r10.CUT = HOLD_END                                 # read at call time by every round 10 loader and assert
else:
    assert PART == "design" and r10.CUT == DESIGN_CUT
LO = DESIGN_CUT if PART == "holdout" else None         # first entry day kept
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "listing_structure"
SPECS = HERE / "specs"
GUARD = 0.00274                                        # shorts paid >= 0.274% over 24 h = 100% a year

from edgewise.backtest import batch, engine  # noqa: E402
from edgewise.strategies import spec as specmod  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

_REAL_BUILD = specmod.build_signals
PARENT = ROOT / "strategies" / "crypto-listing-decay-short.yaml"


def write_specs() -> dict[str, Path]:
    """Version and control files from the parent YAML (only the named keys change)."""
    SPECS.mkdir(exist_ok=True)
    base = yaml.safe_load(PARENT.read_text())
    nomgmt = {"time_stop_bars": 60, "stop": base["exit"]["stop"], "target": {"type": "none"}}
    hi10 = {"type": "expr", "value": "max(highest(high, 10) - close, 0.05 * close)"}
    exits = {"parent": base["exit"], "V08": nomgmt, "V09": {**nomgmt, "stop": hi10},
             "V10": {**nomgmt, "stop": hi10, "time_stop_bars": 90}}
    out = {}
    for vid, ex in exits.items():
        for kind, rules in (("main", base["short"]["rules"]),
                            ("ctrl_young", ["listing_age() >= 10", "listing_age() <= 24"]),
                            ("ctrl_any", ["close > 0"])):
            d = {**base, "exit": ex, "short": {"rules": rules}, "long": None}
            p = SPECS / f"{vid}-{kind}.yaml"
            txt = yaml.safe_dump(d, sort_keys=False)
            if not p.exists() or p.read_text() != txt:
                p.write_text(txt)
            out[f"{vid}-{kind}"] = p
    return out


def guard_mask(sym: str, idx: pd.DatetimeIndex) -> np.ndarray:
    """True on a daily bar whose close (bar open + 1 day) follows 24 h in which the shorts paid >= GUARD in funding."""
    f = r10.funding(sym)
    if f is None:
        return np.zeros(len(idx), bool)
    t = f.index.as_unit("ns").asi8
    cs = np.concatenate([[0.0], np.cumsum(f.to_numpy(float))])
    close = (idx + pd.Timedelta(days=1)).as_unit("ns").asi8
    a = np.searchsorted(t, close - 86_400 * 10**9, side="right")  # settlements in (close - 24 h, close]
    b = np.searchsorted(t, close, side="right")
    return -(cs[b] - cs[a]) >= GUARD


def signals(s, seg, mod: str | None) -> pd.DataFrame:
    sig = _REAL_BUILD(s, seg)
    ok = seg.index < r10.CUT
    if LO is not None:
        ok &= seg.index >= LO - pd.Timedelta(days=1)   # a signal on 2024-06-30 enters on 2024-07-01
    sig["short_entry"] = sig["short_entry"].astype(bool) & ok
    sig["long_entry"] = False
    if mod == "guard":
        g = guard_mask(seg.attrs["symbol"].split(":")[1].removesuffix(".P"), seg.index)
        sig["short_entry"] = sig["short_entry"].to_numpy(bool) & ~g
        sig["exit_short"] = np.asarray(sig["exit_short"], bool) | g
    if mod == "leak":  # one future bar: the signal of bar i+1 acted on at bar i+1's own open
        for col in ("short_entry", "stop_dist", "stop_dist_short", "short_score"):
            if col in sig:
                sig[col] = sig[col].shift(-1)
        sig["short_entry"] = sig["short_entry"].fillna(False).astype(bool) & ok
    return sig


def run_engine(s, seg, name, sig, cst) -> pd.DataFrame:
    engine.build_signals = lambda _s, _d, g=sig: g
    try:
        return engine.run(s, seg, name, costs=cst).trades
    finally:
        engine.build_signals = _REAL_BUILD


# job -> (spec key, signal modifier, run the 2x twin)
JOBS = {"parent": ("parent-main", None, True), "V07": ("parent-main", "guard", True),
        "V08": ("V08-main", None, True), "V09": ("V09-main", None, True), "V10": ("V10-main", None, True),
        "leak": ("parent-main", "leak", False)}
CTRL = {"parent": ("parent-ctrl_young", "parent-ctrl_any"), "V08": ("V08-ctrl_young", "V08-ctrl_any"),
        "V09": ("V09-ctrl_young", "V09-ctrl_any"), "V10": ("V10-ctrl_young", "V10-ctrl_any")}


def run_coin(args) -> pd.DataFrame:
    sym, jobs, controls = args
    name = f"BINANCE:{sym}.P"
    df = r10.bars(sym, "1d")
    if df is None:
        return pd.DataFrame()
    cst = r10.costs(name)
    paths = write_specs.cache
    out = []
    for job in jobs:
        key, mod, x2 = JOBS[job]
        runs = [("main", key, mod, x2)]
        if controls and job in CTRL:  # holdout: young pool only (its universe is young coins, an any-age pool would be biased)
            runs += [("ctrl_young", CTRL[job][0], None, False)]
            if controls == "all":
                runs += [("ctrl_any", CTRL[job][1], None, False)]
        for kind, k, m, two in runs:
            spec = load_spec(str(paths[k]))
            for n, seg in enumerate(r10.segments(df, "1d", 8)):
                seg = seg.copy()
                seg.attrs["symbol"] = name
                s = batch.stock_spec(spec, "swing", name, 126, None, 105)
                sig = signals(s, seg, m)
                if not sig["short_entry"].any():
                    continue
                for dbl in ((False, True) if two else (False,)):
                    t = run_engine(s, seg, name, sig, cst.scaled(2.0) if dbl else cst)
                    if t.empty:
                        continue
                    t = t.copy()
                    man = s.exit.get("manage") or {}
                    t["fund_r"] = r10.funding_r(t, sym, seg, man.get("partials") or [])
                    t["job"], t["kind"], t["symbol"], t["seg"], t["x2"] = job, kind, sym, n, dbl
                    cols = ["entry_time", "exit_time", "side", "entry", "exit", "stop", "target", "r", "fund_r", "bars",
                            "reason", "partials", "mfe_r", "mae_r", "job", "kind", "symbol", "seg", "x2"]
                    if kind != "main":
                        cols = ["entry_time", "side", "r", "fund_r", "bars", "job", "kind", "symbol", "x2"]
                    out.append(t[cols])
    t = pd.concat(out, ignore_index=True) if out else pd.DataFrame()
    if len(t) and LO is not None:
        t = t[t["entry_time"] >= LO]
    return t


def _init():
    write_specs.cache = write_specs()


def universe() -> list[str]:
    syms = r10.all_perps_before_cut()
    if PART == "holdout":  # only coins whose spot listing can put ages 10-24 inside the window
        L = pd.read_parquet(OUT / "listings_holdout.parquet")
        young = set(L.loc[L["first"] >= LO - pd.Timedelta(days=30), "perp"].dropna())
        syms = [s for s in syms if s in young]
    return syms


def check_looks(jobs: list[str]) -> None:
    looks = json.loads((OUT / "looks.json").read_text())["looks"]
    looked = {x["version"] for x in looks}
    for j in jobs:
        if j == "parent":
            assert (OUT / "design_results.json").exists(), "parent holdout runs only after the design verdict"
        else:
            assert j in looked and (OUT / f"frozen-{j}.json").exists(), f"no frozen file / looks entry for {j}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=["design", "holdout"])
    ap.add_argument("--jobs", default="parent,V07,V08,V09,V10,leak")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    assert a.part == PART, "set LS_PART to the part (workers read it at import)"
    jobs = a.jobs.split(",")
    if PART == "holdout":
        check_looks(jobs)
    _init()
    t0 = time.time()
    u = universe()[: a.limit]
    controls = "all" if PART == "design" else "young"
    parts = []
    with ProcessPoolExecutor(a.workers, initializer=_init) as ex:
        for t in ex.map(run_coin, [(s, jobs, controls) for s in u], chunksize=4):
            if len(t):
                parts.append(t)
    t = pd.concat(parts, ignore_index=True)
    for c in ("side", "reason", "job", "kind", "symbol"):
        if c in t:
            t[c] = t[c].astype(str)
    assert t["entry_time"].max() < r10.CUT
    if PART == "design":
        assert t["entry_time"].max() < DESIGN_CUT
    tag = f"-limit{a.limit}" if a.limit else ""
    f = OUT / f"trades-{PART}-{'-'.join(jobs)}{tag}.parquet"
    t.to_parquet(f)
    print(f"{PART}: {len(u)} coins, {len(t)} rows, {time.time() - t0:.0f}s -> {f.name}", flush=True)


if __name__ == "__main__":
    main()
