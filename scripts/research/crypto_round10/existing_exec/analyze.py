"""Design verdicts from run.py output: each version against its parent on the same coins, bars and costs, train
(entries to 2022-06-30) and validation (2022-08-01 to 2024-06-30) apart, real funding in R, the gate of the brief.

Gate (fixed before any design number was read, 2026-12-07):
  1. validation: version minus parent >= +0.10R a trade (stop-order versions: per order placed, unfilled = 0R), and
     the same difference > 0 in train;
  2. validation average >= +0.15R at 1x costs and > 0 at 2x costs (per trade = per fill);
  3. >= 100 validation trades (50 for Listing Decay Short, which fires rarely);
  4. t-statistic of per-entry-day mean R >= 2.5 (validation);
  5. beats >= 95% of 200 same-day random draws (another coin, same UTC day, same side, same exits and entry mode).
2x costs: fees and slippage doubled in the engine; real funding doubled when paid, kept when received.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

YEARS = {"train": (lib.TRAIN_END - pd.Timestamp("2020-01-01", tz="UTC")).days / 365.25,
         "val": (lib.CUT - lib.VAL_START).days / 365.25}


def windows(t: pd.DataFrame, col: str = "entry_time") -> dict[str, pd.DataFrame]:
    return {"train": t[t[col] < lib.TRAIN_END], "val": t[(t[col] >= lib.VAL_START) & (t[col] < lib.CUT)]}


def add_r(t: pd.DataFrame) -> pd.DataFrame:
    t = t.copy()
    for c in ("side", "reason", "job", "kind", "symbol", "tf"):
        if c in t:
            t[c] = t[c].astype(str)
    f = t["fund_r"].fillna(0.0)
    t["R"] = t["r"] + np.where(t["x2"], np.where(f < 0, 2 * f, f), f)
    return t


def add_r_light(t: pd.DataFrame) -> pd.DataFrame:
    """add_r for the (large) control pools: categories kept, 1x only."""
    t = t[~t["x2"]].copy()
    t["R"] = t["r"] + t["fund_r"].fillna(0.0)
    return t


def random_checks(sig: pd.DataFrame, base: pd.DataFrame, n: int = 200, seed: int = 7) -> dict:
    """lib.random_checks with the pools split by side (a two-sided rule draws a long for a long)."""
    rng = np.random.default_rng(seed)
    base = base.assign(day=base["entry_time"].dt.normalize())
    coin = {k: g["R"].to_numpy() for k, g in base.groupby(["side", "symbol"], observed=True)}
    day = {k: g for k, g in base.groupby(["side", "day"], observed=True)}
    pools, apools = [], []
    for c, d, s in zip(sig["symbol"], sig["entry_time"].dt.normalize(), sig["side"]):
        g = day.get((s, d))
        pools.append(g[g["symbol"] != c]["R"].to_numpy() if g is not None else np.array([]))
        apools.append(coin.get((s, c), np.array([])))
    cover = sum(len(p) > 0 for p in pools)
    anyd, same = [], []
    for _ in range(n):
        anyd.append(np.mean([rng.choice(p) for p in apools if len(p)]))
        same.append(np.mean([rng.choice(p) for p in pools if len(p)]))
    a = float(sig["R"].mean())
    return {"any_day_mean": round(float(np.mean(anyd)), 4), "any_day_beats": round(float(np.mean(np.array(anyd) < a)), 3),
            "same_day_mean": round(float(np.mean(same)), 4), "same_day_beats": round(float(np.mean(np.array(same) < a)), 3),
            "same_day_covered": f"{cover}/{len(sig)}"}


def per_signal(pl: pd.DataFrame, main1: pd.DataFrame, job: str) -> dict[str, dict]:
    """Stop-order versions: every order placed; a fill carries its trade's R (with real funding), unfilled = 0R."""
    p = pl[(pl["job"] == job) & (~pl["x2"])].copy()
    m = main1[main1["job"] == job][["symbol", "seg", "entry_time", "R"]]
    p = p.merge(m, on=["symbol", "seg", "entry_time"], how="left")
    assert p.loc[p["filled"], "R"].notna().all()
    p["R"] = p["R"].fillna(0.0)
    p["entry_time"] = p["time"]
    out = {}
    for w, x in windows(p).items():
        tt, days = lib.t_by_day(x)
        out[w] = {"orders": int(len(x)), "filled": int(x["filled"].sum()),
                  "fill_pct": round(100 * float(x["filled"].mean()), 1) if len(x) else None,
                  "r_per_order": round(float(x["R"].mean()), 4) if len(x) else None, "t_day_per_order": round(tt, 2)}
    return out


def stats2(t1: pd.DataFrame, t2: pd.DataFrame, years: float) -> dict:
    s = lib.stats(t1.assign(R2=np.nan), years)
    if s.get("trades"):
        s["avg_r_2x"] = round(float(t2["R"].mean()), 4) if len(t2) else None
    return s


def analyze(group: str) -> dict:
    f = lib.OUT / f"trades-{group}.parquet"
    main = add_r(pd.read_parquet(f, filters=[("kind", "==", "main")]))  # controls read per job below (memory)
    assert main["entry_time"].max() < lib.CUT
    plf = lib.OUT / f"placements-{group}.parquet"
    pl = pd.read_parquet(plf) if plf.exists() else pd.DataFrame()
    m1, m2 = main[~main["x2"]], main[main["x2"]]
    jobs = list(dict.fromkeys(["parent", *sorted(set(main["job"]) - {"parent"})]))
    res = {}
    for job in jobs:
        j1, j2 = m1[m1["job"] == job], m2[m2["job"] == job]
        jc = pd.read_parquet(f, columns=["entry_time", "side", "r", "fund_r", "job", "kind", "symbol", "x2"],
                             filters=[("job", "==", job), ("kind", "!=", "main"), ("entry_time", ">=", lib.VAL_START)])
        jc = add_r_light(jc).astype({"symbol": str, "side": str, "job": str})
        w1, w2, wc = windows(j1), windows(j2), windows(jc)
        r = {w: stats2(w1[w], w2[w], YEARS[w]) for w in ("train", "val")}
        if len(w1["val"]) and len(wc["val"]):
            r["val"]["controls"] = random_checks(w1["val"], wc["val"])
        if len(pl) and job in set(pl["job"]):
            r["per_order"] = per_signal(pl, m1, job)
        res[job] = r
    # gate
    lds = group == "LDS"
    par = res["parent"]
    for job, r in res.items():
        if job == "parent":
            continue
        v, tr = r["val"], r["train"]
        key = "r_per_order" if "per_order" in r else None
        vv = r["per_order"]["val"]["r_per_order"] if key else v.get("avg_r")
        vt = r["per_order"]["train"]["r_per_order"] if key else tr.get("avg_r")
        dv = None if vv is None or par["val"].get("avg_r") is None else round(vv - par["val"]["avg_r"], 4)
        dt = None if vt is None or par["train"].get("avg_r") is None else round(vt - par["train"]["avg_r"], 4)
        g = {"delta_val": dv, "delta_train": dt,
             "1_delta": bool(dv is not None and dt is not None and dv >= 0.10 and dt > 0),
             "2_level": bool(v.get("trades") and v["avg_r"] >= 0.15 and (v.get("avg_r_2x") or -1) > 0),
             "3_count": bool(v.get("trades", 0) >= (50 if lds else 100)),
             "4_t": bool(v.get("trades") and v["t_day"] == v["t_day"] and v["t_day"] >= 2.5),
             "5_random": bool(v.get("controls") and v["controls"]["same_day_beats"] >= 0.95)}
        g["pass"] = all(g[k] for k in ("1_delta", "2_level", "3_count", "4_t", "5_random"))
        wr_up = v.get("trades") and par["val"].get("trades") and v["win_pct"] > par["val"]["win_pct"]
        g["flag_winrate_up_r_down"] = bool(wr_up and (dv is not None and dv < 0))
        r["gate"] = g
    return res


def lds_anatomy() -> dict:
    t = add_r(pd.read_parquet(lib.OUT / "trades-LDS.parquet"))
    p = t[(t["job"] == "parent") & (t["kind"] == "main") & (~t["x2"])]
    p = p[(p["entry_time"] < lib.TRAIN_END) | (p["entry_time"] >= lib.VAL_START)]
    out = {"trades": int(len(p))}
    for name, g in (("winners", p[p["R"] > 0]), ("losers", p[p["R"] <= 0])):
        out[name] = {
            "n": int(len(g)), "hold_days_median": float(g["bars"].median()), "hold_days_p25_p75":
            [float(g["bars"].quantile(.25)), float(g["bars"].quantile(.75))],
            "mfe_r_median": round(float(g["mfe_r"].median()), 3), "mae_r_median": round(float(g["mae_r"].median()), 3),
            "share_mfe_ge_0.5R": round(float((g["mfe_r"] >= 0.5).mean()), 3),
            "share_mfe_ge_1R": round(float((g["mfe_r"] >= 1).mean()), 3),
            "share_mae_le_-0.5R": round(float((g["mae_r"] <= -0.5).mean()), 3),
            "avg_R": round(float(g["R"].mean()), 3),
            "exit_reasons": {str(k): int(v) for k, v in g["reason"].value_counts().items() if v}}
    full = p[p["reason"].isin(["stop", "stop_gap"]) & (p["partials"] == 0)]
    out["full_stop_losses"] = {"n": int(len(full)), "days_to_stop_median": float(full["bars"].median()) if len(full) else None,
                               "share_stopped_within_3_days": round(float((full["bars"] <= 3).mean()), 3) if len(full) else None,
                               "mfe_r_median": round(float(full["mfe_r"].median()), 3) if len(full) else None}
    out["by_hold_bucket"] = {b: [int(len(g)), round(float(g["R"].mean()), 3)] for b, g in
                             p.groupby(pd.cut(p["bars"], [0, 2, 5, 10, 20, 61]), observed=True)}
    out["by_hold_bucket"] = {str(k): v for k, v in out["by_hold_bucket"].items()}
    return out


if __name__ == "__main__":
    groups = sys.argv[1:] or ["LDS", "DON", "CR", "SQZ", "ICT"]
    allres = {}
    for g in groups:
        if (lib.OUT / f"trades-{g}.parquet").exists():
            allres[g] = analyze(g)
    if "LDS" in groups and (lib.OUT / "trades-LDS.parquet").exists():
        allres["LDS_anatomy"] = lds_anatomy()
    f = lib.OUT / f"design-{'-'.join(groups)}.json"
    f.write_text(json.dumps(allres, indent=1, default=str))
    for g, res in allres.items():
        if g.endswith("anatomy"):
            continue
        for job, r in res.items():
            v, tr = r["val"], r["train"]
            po = r.get("per_order", {}).get("val", {})
            gate = r.get("gate", {})
            print(f"{g:3s} {job:18s} tr n{tr.get('trades', 0):5d} R{tr.get('avg_r', float('nan')):+.3f} | "
                  f"val n{v.get('trades', 0):5d} R{v.get('avg_r', float('nan')):+.3f} 2x{v.get('avg_r_2x') or float('nan'):+.3f} "
                  f"t{v.get('t_day', float('nan')):+.2f} win{v.get('win_pct', float('nan')):.0f}/{v.get('be_win_pct') or float('nan'):.0f} "
                  f"sd{(v.get('controls') or {}).get('same_day_beats', float('nan')):.2f} "
                  f"{('ord ' + str(po.get('r_per_order')) + ' fill ' + str(po.get('fill_pct'))) if po else ''} "
                  f"{'d' + str(gate.get('delta_val')) + '/' + str(gate.get('delta_train')) + (' PASS' if gate.get('pass') else '') if gate else ''}")
    print("wrote", f)
