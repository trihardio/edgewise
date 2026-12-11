"""IDX round 12, part 2 (2026-12-10): the meta-labeling walk-forward, exactly as PREREG.md part 2 fixes it. One run.

Reads data/results/research/idx_round12/{trades.parquet, panel.pkl} (collect.py). The plain (X0) trades of the six
strategies, minus trades still open at the end of the data, are the samples; y = 1 when net R > 0. Two features need
every stock and are added here from the panel, with the live scan's definitions: relative strength (the stock's
20-session return above the median of the liquid stocks that day, hunt.confirmations' `relative_strength`) and the
sector rank (edgewise.quant.metalabel.sector_ranks on 126-session returns of stocks trading Rp 1 bn a day on a
20-session average).

  .venv/bin/python scripts/research/idx_round12/meta.py wf        # the walk-forward (refuses to run twice)
  .venv/bin/python scripts/research/idx_round12/meta.py final     # only after a pass: fit on all trades, save the file

Writes data/results/research/idx_round12/meta_wf.json (and meta_oos.parquet); `final` writes config/metalabel/idx.json.
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from collect import OUT, ROOT, STRATS

from edgewise.backtest import batch, montecarlo
from edgewise.quant import metalabel as ml
from edgewise.quant.sectors import sector_map

TZ = "Asia/Jakarta"
EMB = 14 * 86_400                  # 10 sessions ~ 14 calendar days
YEARS = range(2013, 2027)
KEEP = 0.6
PERIODS = {"2013-2017": (2013, 2017), "2018-2021": (2018, 2021), "2022-2026": (2022, 2026)}
COST_RT = 0.006                    # one more IDX round trip: 0.15% + 0.25% fees + 2 x 10 bps slippage (2x costs)
MODEL = ROOT / "config" / "metalabel" / "idx.json"


def ts(y: int) -> float:
    return pd.Timestamp(f"{y}-01-01", tz=TZ).timestamp()


def _wide(panel: dict[str, dict[str, np.ndarray]]) -> dict[str, pd.DataFrame]:
    c, roc20, val20, ret126 = {}, {}, {}, {}
    for s, p in panel.items():
        idx = pd.to_datetime(p["day"].astype("datetime64[D]"))
        cl = pd.Series(p["close"].astype(float), index=idx)
        v = pd.Series(p["volume"].astype(float), index=idx)
        c[s] = cl
        roc20[s] = cl / cl.shift(20) - 1          # own sessions, as the scan's frames
        ret126[s] = cl / cl.shift(126) - 1
        val20[s] = (cl * v).rolling(20, min_periods=20).mean()
    return {k: pd.DataFrame(d).sort_index() for k, d in (("close", c), ("roc20", roc20), ("val20", val20),
                                                         ("ret126", ret126))}


def samples() -> pd.DataFrame:
    t = pd.read_parquet(OUT / "trades.parquet")
    x = t[(t["x"] == "X0") & (t["reason"] != "end_of_data")].copy()
    with open(OUT / "panel.pkl", "rb") as f:
        w = _wide(pickle.load(f))
    liquid = w["val20"] >= 1e9
    med = w["roc20"].where(liquid).median(axis=1)
    ranks = ml.sector_ranks(w["ret126"], liquid, sector_map())
    day = ml.days(pd.DatetimeIndex(pd.to_datetime(x["sig_time"], unit="s", utc=True)), TZ)
    x["sig_day"] = day
    m = med.reindex(day).to_numpy()
    x["f_relative_strength"] = np.where(np.isfinite(m), (x["roc20"].to_numpy() > m).astype(float), 0.0)
    rk = ranks.stack()
    x["sector_rank"] = rk.reindex(list(zip(day, x["symbol"], strict=True))).to_numpy()
    x["y"] = ml.labels_from_r(x["r"])
    return x.sort_values("sig_time").reset_index(drop=True)


def stats(r: np.ndarray, pct: np.ndarray | None = None) -> dict[str, Any]:
    r = np.asarray(r, dtype=float)
    if not len(r):
        return {"n": 0}
    w, lo = r[r > 0], r[r <= 0]
    be = float(-lo.mean() / (w.mean() - lo.mean())) if len(w) and len(lo) else None
    return {"n": len(r), "win": round(100 * len(w) / len(r), 1), "exp": round(float(r.mean()), 3),
            "sum": round(float(r.sum()), 1), "pf": round(float(w.sum() / -lo.sum()), 2) if lo.sum() < 0 else None,
            "be_win": None if be is None else round(100 * be, 1)}


def gates(tr: pd.DataFrame) -> dict[str, Any]:
    """backtest_gates on a trade list (exit order): trades, PF, expectancy, compounded 1% drawdown, 2x costs, MC DD95."""
    tr = tr.sort_values("exit_time")
    r = tr["r"].to_numpy(float)
    if len(r) < 2:
        return {"n": len(r)}
    p = batch.pooled_stats(list(r))
    r2 = r - COST_RT * tr["entry"].to_numpy(float) / (tr["entry"] - tr["stop"]).to_numpy(float)
    mc = montecarlo.monte_carlo(pd.Series(r), 1.0)
    out = {"n": len(r), "pf": p["profit_factor"], "exp": p["expectancy_r"], "dd": -p["max_drawdown_pct"],
           "exp_2x": round(float(r2.mean()), 3), "mc_dd95": round(mc["dd95_pct"], 1)}
    out["pass"] = bool(out["n"] >= 100 and (out["pf"] or 0) >= 1.3 and out["exp"] >= 0.15 and out["dd"] <= 25
                       and out["exp_2x"] > 0 and out["mc_dd95"] <= 35)
    return out


def demo(tr: pd.DataFrame) -> dict[str, Any]:
    d = batch.demo_account(tr[["symbol", "entry_time", "exit_time", "entry", "stop", "pct"]].to_dict("records"),
                           batch.IDX_EQUITY, 100, "idx") or {}
    return {"ret": d.get("return_pct"), "dd": d.get("max_drawdown_pct"), "taken": d.get("taken")}


def boot(oos: pd.DataFrame, draws: int = 2000, seed: int = 12) -> dict[str, float]:
    """Block bootstrap by signal month of exp(taken) - exp(all)."""
    m = oos["sig_day"].dt.to_period("M").astype(str).to_numpy()
    months = np.unique(m)
    by = {k: np.flatnonzero(m == k) for k in months}
    r, tk = oos["r"].to_numpy(float), oos["take"].to_numpy(bool)
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(draws):
        ix = np.concatenate([by[k] for k in rng.choice(months, len(months))])
        if tk[ix].any():
            out.append(r[ix][tk[ix]].mean() - r[ix].mean())
    a = np.asarray(out)
    return {"p05": round(float(np.percentile(a, 5)), 4), "median": round(float(np.median(a)), 4),
            "p95": round(float(np.percentile(a, 95)), 4)}


def wf(force: bool) -> None:
    dest = OUT / "meta_wf.json"
    if dest.exists() and not force:
        sys.exit(f"{dest} exists: the walk-forward runs once (PREREG part 2)")
    x = samples()
    X, S = x[list(ml.FEATURES)].to_numpy(float), x["strategy"].to_numpy()
    y, t0, t1 = x["y"].to_numpy(int), x["sig_time"].to_numpy(float), x["exit_time"].to_numpy(float)
    bounds = [ts(yy) for yy in [*YEARS, YEARS[-1] + 1]]
    x["p"] = x["tau"] = x["lam"] = x["base"] = np.nan
    curve_tau: dict[int, dict[float, float]] = {}
    folds = []
    for start, tr, te in ml.walk_forward(t0, t1, bounds, EMB):
        if not len(te):
            continue
        lam, oof, losses = ml.choose_lambda(X[tr], y[tr], S[tr], t0[tr], t1[tr], STRATS, ml.GRID, 5, EMB)
        ok = oof[np.isfinite(oof)]
        tau = float(np.quantile(ok, 1 - KEEP))
        p = ml.fit_predict(X[tr], y[tr], S[tr], X[te], S[te], STRATS, lam)
        yr = pd.Timestamp(start, unit="s", tz=TZ).year
        x.loc[te, ["p", "tau", "lam", "base"]] = np.column_stack([p, np.full(len(te), tau), np.full(len(te), lam),
                                                                  np.full(len(te), y[tr].mean())])
        curve_tau[yr] = {q: float(np.quantile(ok, 1 - q)) for q in (0.4, 0.5, 0.6, 0.7, 0.8, 0.9)}
        folds.append({"year": yr, "train": len(tr), "test": len(te), "lambda": lam, "tau": round(tau, 4),
                      "cv_loss": {str(k): round(v, 4) for k, v in losses.items()}})
        print(f"{yr}: train {len(tr)} test {len(te)} lambda {lam} tau {tau:.3f}", flush=True)
    oos = x[np.isfinite(x["p"])].copy()
    oos["take"] = oos["p"] >= oos["tau"]
    oos["year"] = oos["sig_day"].dt.year
    r, tk = oos["r"].to_numpy(float), oos["take"].to_numpy(bool)
    a, k_ = stats(r), stats(r[tk])
    per = {}
    for name, (y0, y1) in PERIODS.items():
        m = oos["year"].between(y0, y1).to_numpy()
        per[name] = {"all": stats(r[m]), "taken": stats(r[m & tk]),
                     "diff": round(float(r[m & tk].mean() - r[m].mean()), 3) if (m & tk).any() else None}
    strat = {}
    for s in STRATS:
        m = (oos["strategy"] == s).to_numpy()
        yrs = max(1e-9, (oos.loc[m, "sig_time"].max() - oos.loc[m, "sig_time"].min()) / (365.25 * 86_400))
        strat[s] = {"all": stats(r[m]) | {"per_year": round(m.sum() / yrs, 1)},
                    "taken": stats(r[m & tk]) | {"per_year": round((m & tk).sum() / yrs, 1)},
                    "demo_all": demo(oos[m]), "demo_taken": demo(oos[m & tk]),
                    "gates_all": gates(oos[m]), "gates_taken": gates(oos[m & tk])}
    curve = {}
    for q in (0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        thr = oos["year"].map(lambda yy, q=q: curve_tau[yy][q] if q < 1 else -1.0).to_numpy()
        kk = oos["p"].to_numpy() >= thr
        curve[str(q)] = stats(r[kk]) | {"share": round(float(kk.mean()), 3)}
    yv = oos["y"].to_numpy(int)
    bs = boot(oos)
    res = {
        "samples": len(x), "oos": len(oos), "positives": round(float(yv.mean()), 3), "folds": folds,
        "all": a, "taken": k_, "share": round(float(tk.mean()), 3), "bootstrap_diff": bs, "periods": per,
        "strategies": strat, "keep_curve": curve,
        "brier": round(ml.brier(oos["p"].to_numpy(), yv), 5), "brier_base": round(ml.brier(oos["base"].to_numpy(), yv), 5),
        "calibration": ml.calibration(oos["p"].to_numpy(), yv, 10),
        "tb_vs_y": pd.crosstab(oos["tb"], oos["y"]).to_dict(),
        "missing_share": {f: round(float(oos[f].isna().mean()), 3) for f in ml.FEATURES},
    }
    d = k_["exp"] - a["exp"]
    res["pass"] = {"P1": bool(d >= 0.05 and bs["p05"] > 0), "P2": bool(k_["win"] > a["win"]),
                   "P3": bool(res["share"] >= 0.5), "P4": bool(k_["sum"] >= 0.9 * a["sum"]),
                   "P5": bool(sum((v["diff"] or 0) > 0 for v in per.values()) >= 2),
                   "P6": bool(sum(v["taken"]["exp"] > v["all"]["exp"] for v in strat.values() if v["taken"]["n"]) >= 4),
                   "P7": bool(res["brier"] < res["brier_base"])}
    res["verdict"] = "pass" if all(res["pass"].values()) else "fail"
    dest.write_text(json.dumps(res, indent=1, default=str))
    oos.to_parquet(OUT / "meta_oos.parquet")
    print(json.dumps({k: res[k] for k in ("samples", "oos", "all", "taken", "share", "bootstrap_diff", "brier",
                                          "brier_base", "pass", "verdict")}, default=str))


def final() -> None:
    res = json.loads((OUT / "meta_wf.json").read_text())
    if res["verdict"] != "pass":
        sys.exit("the walk-forward failed: no model file (PREREG part 2)")
    x = samples()
    X, S = x[list(ml.FEATURES)].to_numpy(float), x["strategy"].to_numpy()
    y, t0, t1 = x["y"].to_numpy(int), x["sig_time"].to_numpy(float), x["exit_time"].to_numpy(float)
    model, _oof = ml.train(X, y, S, t0, t1, STRATS, ml.FEATURES, KEEP, ml.GRID, 5, EMB)
    today = date.today().isoformat()
    first, last = x["sig_day"].min().date().isoformat(), x["sig_day"].max().date().isoformat()
    model = {"version": f"idx-{today}", "market": "idx", "created": today,
             "label": "1 = the strategy's own exits closed the trade above 0R net of costs",
             "design": {"from": first, "to": last, "trades": len(x), "positives": int(y.sum())}, **model,
             "evidence": "vault/30-Research/2026-12-10 IDX strategies round 12.md (walk-forward 2013-2026)"}
    ml.save(model, MODEL)
    print(f"saved {MODEL.relative_to(ROOT)}: lambda {model['lambda']}, threshold {model['threshold']:.4f}, "
          f"keep {model['keep_share']:.3f}, {len(x)} trades")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["wf", "final"])
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    wf(a.force) if a.cmd == "wf" else final()
