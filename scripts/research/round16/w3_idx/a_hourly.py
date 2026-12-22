"""Part A, hourly: the 8 hourly v3 rules' fired entries, near-misses (all, and the live path's pick), and random
entries, through the official engine on every code with hourly bars (PREREG.md, Part A).

  .venv/bin/python scripts/research/round16/w3_idx/a_hourly.py WINDOW [--workers 4] [--limit N]   WINDOW = replay | design
Universe: round 13 W1's point-in-time value20 (universe.pkl), any value in the 20 sessions before the bar's session
(every stock that traded, D-193). Post-processing as round 15 W5: trades spanning a split-like jump dropped, entry on an
upper-locked bar dropped, an exit on a lower-locked bar moved to the next unlocked open.
"""
from __future__ import annotations

import argparse
import pickle
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import w3common as K

w = K.w
sys.path.insert(0, str(K.R13))
import run_trades as rt  # noqa: E402

P_RANDOM = 0.01
G: dict = {}
KEEP = ["entry_time", "exit_time", "entry", "exit", "stop", "qty", "pnl", "r", "bars", "reason"]


def _init(window: str) -> None:
    K.prime()
    G["window"] = window
    G["U"] = pickle.load(open(w.OUT / "universe.pkl", "rb"))[window]


def job(code: str) -> tuple[list[dict], list[str]]:
    from edgewise.data import regime as rg
    window, U = G["window"], G["U"]
    df = w.bars(window, code)
    if len(df) < w.batch.MIN_BARS or code not in U["value20"].columns:
        return [], []
    v20 = U["value20"][code]
    uni = w.member_mask(df, v20.fillna(0) > 0)
    if not uni.any():
        return [], []
    days = w.local_day(df.index)
    prev = v20.index.searchsorted(days, side="left") - 1
    val = np.where(prev >= 0, v20.to_numpy(float)[np.maximum(prev, 0)], np.nan)
    lab = rg.for_bars(df, "idx").to_numpy(float)
    jd = {pd.Timestamp(d).tz_localize(None) if pd.Timestamp(d).tzinfo else pd.Timestamp(d) for d in w.jump_days(df)}
    pc = rt.prev_close(df)
    up, dn = rt.ara_arb(pc, window)
    flat = ((df["open"] == df["high"]) & (df["high"] == df["low"])).to_numpy()
    opn = df["open"].to_numpy(float)
    lock_up, lock_dn = flat & (opn >= up), flat & (opn <= dn)
    rng = np.random.default_rng(zlib.crc32(f"{window}{code}".encode()) ^ 16)
    n = len(df)
    tabs, runs = {}, {}
    for stem in K.HOURLY:
        ss, _ = w.stock_run_spec(K.spec(stem), df, code)
        sig = w.base_signals(ss, df)
        tabs[stem] = K.bar_table(stem, ss, sig, uni)
        runs[stem] = (ss, sig)
    any_fired = np.zeros(n, bool)
    for t in tabs.values():
        any_fired |= t["fired"]
    best, best_key = np.full(n, -1), np.full(n, np.inf)
    for si, stem in enumerate(K.HOURLY):
        t = tabs[stem]
        key = K.GRADE[stem] * 10 - t["share"] + si * 1e-3
        better = t["nm"] & ~any_fired & (key < best_key)
        best[better], best_key[better] = si, key[better]
    out, errs = [], []
    for si, stem in enumerate(K.HOURLY):
        ss, sig = runs[stem]
        t = tabs[stem]
        rnd = uni & t["valid"] & (rng.random(n) < P_RANDOM)
        for kind, mask, ks in (("F", t["fired"], (1.0, 2.0)), ("NM", t["nm"], (1.0, 2.0)),
                               ("LIVE", best == si, (1.0, 2.0)), ("RND", rnd, (1.0,))):
            if not mask.any():
                continue
            for k in ks:
                try:
                    tr = w.run_gated(ss, df, code, sig, None, cost_k=k, forced=mask)
                except Exception as e:  # noqa: BLE001 - reported
                    errs.append(f"{code} {stem} {kind} k{k}: {type(e).__name__}: {str(e)[:80]}")
                    continue
                if tr.empty:
                    continue
                tr = K.fix_locked_exits(tr[KEEP].copy(), df, lock_dn, ss, k)
                gi = df.index.get_indexer(tr["entry_time"])
                xi = df.index.get_indexer(tr["exit_time"])
                for row, j, xj in zip(tr.itertuples(index=False), gi, xi, strict=True):
                    q = j - 1
                    if q < 0 or not mask[q]:
                        errs.append(f"{code} {stem} {kind}: no signal bar before {row.entry_time}")
                        continue
                    if lock_up[j] or any(days[j] <= jj <= days[xj] for jj in jd):
                        continue
                    miss = [nm for nm, m in zip(t["names"], t["miss_mask"][q], strict=True) if m]
                    out.append({"strat": stem, "kind": kind, "k": k, "sym": f"IDX:{code}", "sig_time": df.index[q],
                                "sig_day": days[q], "entry_time": row.entry_time, "exit_time": row.exit_time,
                                "r": float(row.r), "pct": 100 * float(row.pnl) / abs(float(row.entry) * float(row.qty)),
                                "bars": int(row.bars), "reason": str(row.reason), "share": float(t["share"][q]),
                                "mg": bool(t["mg"][q]), "mt": bool(t["mt"][q]), "mc": int(t["mc"][q]),
                                "gate_only": bool(t["gate_only"][q]), "missing": " | ".join(miss),
                                "value20": float(val[q]), "regime": K.NAMES.get(lab[q], "none"),
                                "hour": int(df.index[q].tz_convert("Asia/Jakarta").hour),
                                "exit_locked": bool(row.exit_locked),
                                "stop_pct": 100 * (float(row.entry) - float(row.stop)) / float(row.entry)})
    return out, errs


def main(window: str, workers: int, limit: int | None) -> None:
    codes = sorted(set(w.replay_codes() if window == "replay" else w.design_codes()))[: limit or None]
    t0 = time.time()
    rows, errs = [], []
    with ProcessPoolExecutor(workers, initializer=_init, initargs=(window,)) as ex:
        for i, (r, e) in enumerate(ex.map(job, codes, chunksize=2)):
            rows += r
            errs += e
            if i % 50 == 0:
                print(f"{i}/{len(codes)} {time.time() - t0:.0f}s", flush=True)
    df = pd.DataFrame(rows)
    df.to_parquet(K.OUT / (f"a_hourly_{window}.parquet" if not limit else f"a_hourly_{window}_test.parquet"), index=False)
    (K.OUT / f"a_hourly_{window}_errors.txt").write_text("\n".join(errs), encoding="utf-8")
    print(f"{window}: {len(codes)} codes, {len(df)} rows, {len(errs)} errors, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("window", choices=["replay", "design"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    main(a.window, a.workers, a.limit)
