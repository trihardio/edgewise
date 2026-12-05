"""Round 8, listing coverage, step 1: reproduce the frozen Listing Decay Short on its own design set (before 2024-07-01).

Uses the round-7 harness unchanged (scripts/research/crypto_round7/listing/: lib.py guard, panel.py, sim.py, val.py,
engine_runs.py). Checks, all on bars < 2024-07-01:
  1. the cached panel.parquet equals a fresh rebuild from the cut bar files;
  2. fast simulator, frozen version -1-11-12967-3: training (entries before search.train_end_day(60)) and validation
     (2022-08-01 .. 2024-06-30) against the values logged in search1_S_11.jsonl / valS_stage.jsonl;
  3. real engine (LISTING_TRIM_PERP=1 LISTING_AGE=1, fresh run, trades cached in this folder, not round 7's) against
     the note: validation 120 trades, +0.246R, 63.3% wins, PF 1.65, t 2.63, 60 coins, 2x +0.191R; training 74, +0.142R.

  LISTING_TRIM_PERP=1 LISTING_AGE=1 .venv/bin/python -I scripts/research/round8/listing-coverage/repro.py
"""
import json
import os
import sys
from pathlib import Path

assert os.environ.get("LISTING_TRIM_PERP") == "1" and os.environ.get("LISTING_AGE") == "1"
R7 = Path(__file__).resolve().parents[2] / "crypto_round7" / "listing"
sys.path.insert(0, str(R7))
import lib  # noqa: E402  (holdout guard first)
import engine_runs  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import panel as pn  # noqa: E402
import search  # noqa: E402
import sim  # noqa: E402
import val  # noqa: E402

OUT = lib.ROOT / "data" / "results" / "research" / "round8" / "listing-coverage"
VID = "-1-11-12967-3"
SPEC = R7 / "finalists" / "listing-short-1.yaml"


def stats(r, day, sym):
    r = np.asarray(r, float)
    w, lo = r[r > 0], r[r <= 0]
    g = pd.Series(r).groupby(np.asarray(day)).mean()
    return {"n": len(r), "avg_r": round(float(r.mean()), 4), "win": round(100 * len(w) / len(r), 1),
            "pf": round(float(w.sum() / -lo.sum()), 3), "t_day": round(float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))), 3),
            "days": int(len(g)), "coins": int(len(set(sym)))}


def main():
    rep = {}
    # 1. panel rebuild
    fresh = pn.build()
    cached = pn.load_panel()
    same_shape = fresh.shape == cached.shape and (fresh.index == cached.index).all()
    num = [c for c in cached.columns if cached[c].dtype.kind in "fiu"]
    diff = max(float(np.nanmax(np.abs(fresh[c].to_numpy(float) - cached[c].to_numpy(float)))) if len(cached) else 0.0 for c in num)
    rep["panel"] = {"shape": list(cached.shape), "same_index": bool(same_shape), "max_abs_diff": diff,
                    "max_date": str(cached.index.max())}
    print("panel", rep["panel"])
    # 2. fast simulator
    v = next(r for r in map(json.loads, open(lib.OUT / "valS_stage.jsonl")) if r["id"] == VID)["v"]
    P = sim.Panel()
    tr = search.score(P, v, "train")
    va = val.summary(P, v)
    rep["sim_train"] = {k: tr[k] for k in ("n", "coins", "avg_r", "win", "t", "r2x", "r_fund")}
    rep["sim_val"] = {k: va[k] for k in ("n", "coins", "days", "avg_r", "win", "t", "r2x", "r_fund", "by_year")}
    print("sim train", rep["sim_train"], "| logged n 77 avg 0.3002 win 67.5 t 2.138 r2x 0.2687 rf 0.3334")
    print("sim val  ", rep["sim_val"], "| logged n 121 coins 60 days 97 avg 0.2475 win 63.6 t 2.676 r2x 0.1932 rf 0.2823")
    # 3. real engine, fresh trades cached in this folder
    lib.r2.OUT = OUT / "r7_engine_repro"
    L = lib.listings()
    coins = sorted(L[L.perp.notna()].sym)
    t = engine_runs.all_trades(str(SPEC), coins, workers=3, tag="r8repro")
    assert t.entry_time.max() < lib.CUT
    ep = pd.Timestamp("1970-01-01", tz="UTC")
    t["day"] = (t.entry_time.dt.floor("D") - ep).dt.days
    e1 = t[~t.x2]
    e2 = t[t.x2]
    for name, lo_, hi_ in (("val", val.V0, val.V1), ("train_tr_end", -10**9, search.train_end_day(60) - 1),
                           ("train_to_2022-06-30", -10**9, (pd.Timestamp("2022-06-30", tz="UTC") - ep).days),
                           ("design_all_pre_cut", -10**9, 10**9)):
        a = e1[(e1.day >= lo_) & (e1.day <= hi_)]
        b = e2[(e2.day >= lo_) & (e2.day <= hi_)]
        s = stats(a.r, a.day, a.symbol)
        s["r2x"] = round(float(b.r.mean()), 4)
        s["by_year"] = {int(y): [int((a.entry_time.dt.year == y).sum()), round(float(a.r[a.entry_time.dt.year == y].mean()), 3)]
                        for y in sorted(set(a.entry_time.dt.year))}
        rep[f"engine_{name}"] = s
        print("engine", name, s)
    print("note: val 120 trades +0.246R 63.3% PF 1.65 t 2.63 60 coins 2x +0.191R; train 74 +0.142R t 0.95")
    print("max entry date", str(t.entry_time.max()))
    (OUT / "repro.json").write_text(json.dumps(rep, indent=1, default=str))


if __name__ == "__main__":
    main()
