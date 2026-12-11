"""Part B: why the live scan fires nothing. App hourly cache (design window to the latest cached bar), universe A.
Signals per month / week, per-rule blockers over the last 30 sessions, data-quirk counts. -> OUT/partb.json
(no live scan CLI; build_signals on the cached bars in this process)."""
from __future__ import annotations

import json
import pickle
import sys

import numpy as np
import pandas as pd

import w1_common as w

LAST_N = 30


def collect(strat: str, U: dict, codes: list[str]) -> dict:
    spec = w.spec_of(strat)
    nr = len(spec.long.rules)
    rows = []
    for c in codes:
        df = w.bars("design", c)
        if len(df) < w.batch.MIN_BARS:
            continue
        ss, _ = w.stock_run_spec(spec, df, c)
        sig = w.base_signals(ss, df)
        mem = w.member_mask(df, U["top60"][c])
        M = np.column_stack([sig[f"long_rule::{k}"].to_numpy(bool) for k in range(nr)]
                            + [(sig["long_score"].to_numpy(float) >= spec.long.min_score)])
        loc = df.index.tz_convert(w.TZ)
        rows.append(pd.DataFrame(M, columns=[*(f"r{k}" for k in range(nr)), "conf"]).assign(
            code=c, time=df.index, day=loc.normalize().tz_localize(None), hour=loc.hour, mem=mem, entry=sig["long_entry"].to_numpy(bool),
            score=sig["long_score"].to_numpy(float)))
    return {"df": pd.concat(rows, ignore_index=True), "rules": list(spec.long.rules), "min_score": spec.long.min_score}


def main() -> None:
    U = pickle.load(open(w.OUT / "universe.pkl", "rb"))["design"]
    codes = [c for c in U["top60"].columns[U["top60"].any()]]
    out: dict = {}
    for s in w.STRATS:
        d = collect(s, U, codes)
        df, rules = d["df"], d["rules"]
        cond_cols = [c for c in df.columns if c.startswith("r") and c[1:].isdigit()] + ["conf"]
        names = [*rules, f"confluence score >= {d['min_score']} of 6"]
        m = df[df.mem]
        # signals per month and per week (all member bars where the full entry fires)
        sig = m[m.entry]
        by_month = sig.groupby(sig.day.dt.to_period("M")).size()
        wk = sig[sig.day >= "2026-10-01"].groupby(sig.day.dt.to_period("W-SUN")).size()
        days_all = sorted(m.day.unique())
        last = days_all[-LAST_N:]
        L = m[m.day.isin(last)]
        M = L[cond_cols].to_numpy(bool)
        nb = len(L)
        share = M.mean(0)
        sole = []
        for j in range(M.shape[1]):
            others = np.delete(M, j, axis=1).all(1)
            sole.append(int((others & ~M[:, j]).sum()))
        fun = np.cumprod(M, axis=1).sum(0)
        out[s] = {"signals_total": int(len(sig)), "member_bars_all": int(len(m)),
                  "by_month": {str(k): int(v) for k, v in by_month.items()},
                  "by_week_from_2026_10": {str(k): int(v) for k, v in wk.items()},
                  "last_n_sessions": [str(pd.Timestamp(last[0]).date()), str(pd.Timestamp(last[-1]).date())],
                  "last_bars": nb, "last_signals": int(L.entry.sum()), "last_signal_days": int(L[L.entry].day.nunique()),
                  "cond": [{"name": nm, "share_true_pct": round(100 * float(sh), 1), "sole_blocker_bars": sb, "funnel_left": int(fn)}
                           for nm, sh, sb, fn in zip(names, share, sole, fun)]}
        print(s, "signals", len(sig), "last30 bars", nb, "last30 signals", int(L.entry.sum()), flush=True)
    json.dump(out, open(w.OUT / "partb.json", "w"), indent=1)


if __name__ == "__main__":
    main()
