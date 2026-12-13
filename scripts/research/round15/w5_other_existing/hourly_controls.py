"""Hourly controls for a gated version (PREREG): (a) the same stock, random bars where the rule's non-trigger
conditions AND the gate hold (forced entries through the official engine, as many as the real trades); (b) the same
signal timestamp on a random other universe-A stock where its own non-trigger conditions and the gate hold.
Method = idx_round13/w1_replay/controls.py with the gate ANDed in; 40 seeds.
usage: hourly_controls.py RULE GATE [RULE GATE ...]   -> out/hourly_controls.json (merged)"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

sys.path.insert(0, str(C.ROOT / "scripts/research/idx_round13/w1_replay"))
import controls as ctl  # noqa: E402
import w1_common as w  # noqa: E402
from edgewise.data import regime as rg  # noqa: E402

SEEDS = 40
NAMES = {1.0: "bull", 0.0: "mixed", -1.0: "bear"}
WINDOWS = {"K": "replay", "A": "design"}


def prep(strat: str, window: str, gate: str) -> tuple[dict, pd.DataFrame]:
    U = pickle.load(open(w.OUT / "universe.pkl", "rb"))[window]
    spec = w.spec_of(strat)
    ever = [c for c in U["top60"].columns[U["top60"].any()]]
    t = pd.read_parquet(C.OUT / "hourly_trades.parquet")
    wk = "K" if window == "replay" else "A"
    real = t[(t.strat == strat) & (t.window == wk) & (t.gate == gate) & (t.k == 1.0)]
    allowed = gate.split("+")
    S = {}
    for c in ever:
        df = w.bars(window, c)
        if len(df) < w.batch.MIN_BARS:
            continue
        ss, _ = w.stock_run_spec(spec, df, c)
        sig = w.base_signals(ss, df)
        reg = np.ones(len(df), bool)
        for k in range(len(spec.long.rules)):
            if k not in ctl.TRIGGERS[strat]:
                reg &= sig[f"long_rule::{k}"].to_numpy(bool)
        reg &= sig["long_score"].to_numpy(float) >= spec.long.min_score
        lab = np.array([NAMES.get(x, "none") for x in rg.for_bars(df, "idx").to_numpy(float)])
        mem = w.member_mask(df, U["top60"][c])
        jd = {pd.Timestamp(d).tz_localize(None) if pd.Timestamp(d).tzinfo else pd.Timestamp(d) for d in w.jump_days(df)}
        S[c] = {"df": df, "ss": ss, "sig": sig, "reg": reg & mem & np.isin(lab, allowed), "mem": mem, "jd": jd,
                "days": w.local_day(df.index)}
    return S, real


def run(strat: str, wk: str, gate: str) -> dict:
    window = WINDOWS[wk]
    S, real = prep(strat, window, gate)
    out = {"strat": strat, "window": wk, "gate": gate, "real_n": len(real),
           "real_mean_r": float(real["r"].mean()) if len(real) else None}
    if not len(real):
        return out
    real_mean = out["real_mean_r"]
    per_stock = real.groupby("code").size().to_dict()
    sig_idx = {(r.code, r.sig_time): int(S[r.code]["df"].index.get_loc(r.sig_time)) for r in real.itertuples() if r.code in S}
    by_time: dict = {}
    for c, d in S.items():
        for i in np.flatnonzero(d["reg"]):
            by_time.setdefault(d["df"].index[i], []).append(c)
    ma, mb, na, nb = [], [], [], []
    for seed in range(SEEDS):
        rng = np.random.default_rng(1500 + seed)
        ta, tb = [], []
        for c, n in per_stock.items():
            pool = np.flatnonzero(S[c]["reg"])
            if len(pool):
                pick = rng.choice(pool, size=min(n, len(pool)), replace=False)
                ta.append(ctl.run_forced(S, c, [int(x) for x in pick]))
        picks: dict[str, list[int]] = {}
        for (c, ts), pos in sig_idx.items():
            cand = [x for x in by_time.get(ts, []) if x != c]
            if cand:
                c2 = cand[int(rng.integers(len(cand)))]
                picks.setdefault(c2, []).append(int(S[c2]["df"].index.get_loc(ts)))
        for c2, idx in picks.items():
            tb.append(ctl.run_forced(S, c2, idx))
        sa, sb = ctl.summarize(ta), ctl.summarize(tb)
        ma.append(sa["mean_r"]); na.append(sa["n"]); mb.append(sb["mean_r"]); nb.append(sb["n"])
    for key, m, n in (("a", ma, na), ("b", mb, nb)):
        m = np.array(m, float)
        out[key] = {"mean_of_means": round(float(np.nanmean(m)), 3), "p5": round(float(np.nanpercentile(m, 5)), 3),
                    "p95": round(float(np.nanpercentile(m, 95)), 3), "mean_n": round(float(np.mean(n)), 1),
                    "share_seeds_ge_real": round(float(np.nanmean(m >= real_mean)), 3)}
    return out


if __name__ == "__main__":
    C.pin_idx_regime()
    pairs = list(zip(sys.argv[1::2], sys.argv[2::2], strict=True))
    f = C.OUT / "hourly_controls.json"
    res = json.load(open(f)) if f.exists() else {}
    for strat, gate in pairs:
        for wk in ("K", "A"):
            r = run(strat, wk, gate)
            res[f"{strat}|{gate}|{wk}"] = r
            print(strat, gate, wk, r.get("real_n"), r.get("real_mean_r"), r.get("a"), r.get("b"), flush=True)
            json.dump(res, open(f, "w"), indent=1)
