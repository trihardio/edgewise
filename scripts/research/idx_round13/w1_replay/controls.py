"""Part A step 4 controls (prereg): for strategies whose replay mean R on universe A is > 0.
(a) same stock, random bars inside the rule's own regime (all non-trigger rules + confluence score + universe A);
(b) the same signal timestamp on a random OTHER universe-A stock whose own regime holds at that bar.
Forced-entry runs of the official engine, 100 seeds. -> OUT/controls_<strat>.json"""
from __future__ import annotations

import json
import pickle
import sys

import numpy as np
import pandas as pd

import w1_common as w
from analyze import clean, pf

TRIGGERS = {"abcd-reversal": {1, 2}, "gap-down-reversal": {1, 2}, "opening-range-break": {2, 4}, "prior-day-high-break": {0},
            "rsi2-snapback": {1}, "squeeze-release": {0, 1, 2, 3}, "sweep-reclaim": {0, 1}, "vwap-reclaim": {1, 2}}
SEEDS = 100


def prep(strat: str, window: str = "replay") -> tuple[dict, pd.DataFrame]:
    U = pickle.load(open(w.OUT / "universe.pkl", "rb"))[window]
    spec = w.spec_of(strat)
    ever = [c for c in U["top60"].columns[U["top60"].any()]]
    real = pd.read_pickle(w.OUT / f"trades_{window}.pkl")
    real = real[(real.strat == strat) & (real.uni == "A") & (real.k == 1.0)]
    real, _ = clean(real)
    S = {}
    for c in ever:
        df = w.bars(window, c)
        if len(df) < w.batch.MIN_BARS:
            continue
        ss, _ = w.stock_run_spec(spec, df, c)
        sig = w.base_signals(ss, df)
        n_rules = len(spec.long.rules)
        reg = np.ones(len(df), bool)
        for k in range(n_rules):
            if k not in TRIGGERS[strat]:
                reg &= sig[f"long_rule::{k}"].to_numpy(bool)
        reg &= sig["long_score"].to_numpy(float) >= spec.long.min_score
        mem = w.member_mask(df, U["top60"][c])
        jd = {pd.Timestamp(d).tz_localize(None) if pd.Timestamp(d).tzinfo else pd.Timestamp(d) for d in w.jump_days(df)}
        S[c] = {"df": df, "ss": ss, "sig": sig, "reg": reg & mem, "mem": mem, "jd": jd, "days": w.local_day(df.index)}
    return S, real


def run_forced(S: dict, c: str, idx: list[int]) -> pd.DataFrame:
    d = S[c]
    forced = np.zeros(len(d["df"]), bool)
    forced[idx] = True
    t = w.trades_frame(w.run_gated(d["ss"], d["df"], c, d["sig"], None, forced=forced), c)
    if t.empty:
        return t
    gi = d["df"].index.get_indexer(t["entry_time"])
    xi = d["df"].index.get_indexer(t["exit_time"])
    ed, xd = d["days"][gi], d["days"][xi]
    keep = np.array([not any(a <= j <= b for j in d["jd"]) for a, b in zip(ed, xd)], bool)
    return t[keep]


def summarize(ts: list[pd.DataFrame]) -> dict:
    t = pd.concat([x for x in ts if len(x)], ignore_index=True) if any(len(x) for x in ts) else pd.DataFrame()
    return {"n": len(t), "mean_r": float(t["r"].mean()) if len(t) else float("nan"),
            "pf": pf(t["r"].to_numpy(float)) if len(t) else float("nan")}


def main(strat: str) -> None:
    S, real = prep(strat)
    real_mean = float(real["r"].mean())
    per_stock = real.groupby("code").size().to_dict()
    sig_idx = {}  # real trade -> (code, signal bar position)
    for r in real.itertuples():
        d = S[r.code]["df"]
        sig_idx[(r.code, r.sig_time)] = int(d.index.get_loc(r.sig_time))
    # candidates by time for (b)
    by_time: dict = {}
    for c, d in S.items():
        for i in np.flatnonzero(d["reg"]):
            by_time.setdefault(d["df"].index[i], []).append(c)
    out = {"strat": strat, "real_n": len(real), "real_mean_r": real_mean, "a": [], "b": [], "b_no_candidate": 0}
    for seed in range(SEEDS):
        rng = np.random.default_rng(1000 + seed)
        ta, tb = [], []
        for c, n in per_stock.items():
            pool = np.flatnonzero(S[c]["reg"])
            if not len(pool):
                continue
            pick = rng.choice(pool, size=min(n, len(pool)), replace=False)
            ta.append(run_forced(S, c, [int(x) for x in pick]))
        picks: dict[str, list[int]] = {}
        for (c, ts), pos in sig_idx.items():
            cand = [x for x in by_time.get(ts, []) if x != c]
            if not cand:
                out["b_no_candidate"] += 1
                continue
            c2 = cand[int(rng.integers(len(cand)))]
            picks.setdefault(c2, []).append(int(S[c2]["df"].index.get_loc(ts)))
        for c2, idx in picks.items():
            tb.append(run_forced(S, c2, idx))
        out["a"].append(summarize(ta))
        out["b"].append(summarize(tb))
    for k in ("a", "b"):
        m = np.array([x["mean_r"] for x in out[k]], float)
        n = np.array([x["n"] for x in out[k]], float)
        out[k + "_summary"] = {"mean_of_means": round(float(np.nanmean(m)), 3), "p5": round(float(np.nanpercentile(m, 5)), 3),
                               "p95": round(float(np.nanpercentile(m, 95)), 3), "mean_n": round(float(n.mean()), 1),
                               "share_seeds_ge_real": round(float((m >= real_mean).mean()), 3)}
    del out["a"], out["b"]
    json.dump(out, open(w.OUT / f"controls_{strat}.json", "w"), indent=1)
    print(strat, out["real_n"], round(real_mean, 3), out["a_summary"], out["b_summary"], out["b_no_candidate"])


if __name__ == "__main__":
    for s in sys.argv[1:]:
        main(s)
