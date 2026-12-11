"""Score run_walk.py's output against PREREG.md.

Usage: analyse.py <intraday|swing> design        -> verdict_<kind>_design.json (frozen before any holdout read)
       analyse.py <intraday|swing> holdout       -> holdout_<kind>.json, the design candidate only
       analyse.py <intraday|swing> combo         -> walks the COMBO on the design (when 2+ rules pass), then re-scores
"""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[3] / "data" / "results" / "research" / "early_exits"
SEED, DRAWS = 7, 2000
VERS = ("A1", "A2", "B1", "B2", "C1", "C2", "E1", "F1", "F2", "G1")


def load(kind: str, part: str) -> pd.DataFrame:
    fs = sorted((OUT / f"{kind}_{part}").glob("*.parquet"))
    d = pd.concat([pd.read_parquet(f) for f in fs if f.stat().st_size > 0], ignore_index=True)
    d["day"] = d["fill_ts"] // 86400
    # design plans of 2024 were all made before the cut (lib.CUT), some filled after it: one group, 2024-H1. The frozen
    # verdicts were scored with those late fills as a sixth group; merged (checked 2026-12-10) no pass or fail changes.
    d["half"] = np.where((d["year"] == 2024) & (d["t_dec"] < 1719792000), "2024H1", d["year"].astype(str))
    return d


def stats(r: np.ndarray, x: np.ndarray, years: float) -> dict:
    """Win rate, break-even win rate, avg and total R, max drawdown (fills in exit order, 1R each), fills a year."""
    w, lo = r[r > 0], r[r <= 0]
    be = (-lo.mean() / (w.mean() - lo.mean())) if len(w) and len(lo) else None
    cum = np.cumsum(r[np.argsort(x, kind="stable")])
    dd = float((np.maximum.accumulate(np.concatenate([[0.0], cum]))[1:] - cum).max()) if len(cum) else 0.0
    return {"n": len(r), "per_year": round(len(r) / years, 1), "win": round(float((r > 0).mean()), 4),
            "be_win": None if be is None else round(float(be), 4), "avg_r": round(float(r.mean()), 4),
            "total_r": round(float(r.sum()), 1), "max_dd_r": round(dd, 1)}


def boot(dr: np.ndarray, day: np.ndarray) -> tuple[float, float, float]:
    """Day-clustered bootstrap 95% CI of the mean dR, and the t of the day means."""
    u, inv = np.unique(day, return_inverse=True)
    s, n = np.bincount(inv, dr), np.bincount(inv)
    rng = np.random.default_rng(SEED)
    k = rng.integers(0, len(u), size=(DRAWS, len(u)))
    m = s[k].sum(1) / n[k].sum(1)
    dm = s / n
    t = float(dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm)))) if len(dm) > 1 and dm.std() > 0 else 0.0
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5)), t


def score(d: pd.DataFrame, v: str, years: float) -> dict:
    out = {"version": v, "fired": round(float(d[f"{v}_f"].mean()), 4) if f"{v}_f" in d else None}
    for k in (1, 2):
        dr = (d[f"{v}_r{k}"] - d[f"base_r{k}"]).to_numpy()
        out[f"dr{k}"] = round(float(dr.mean()), 4)
    dr = (d[f"{v}_r1"] - d["base_r1"]).to_numpy()
    lo, hi, t = boot(dr, d["day"].to_numpy())
    out |= {"ci": [round(lo, 4), round(hi, 4)], "t_day": round(t, 2)}
    out["by_year"] = {y: round(float(g[f"{v}_r1"].mean() - g["base_r1"].mean()), 4) for y, g in d.groupby("half")}
    out["by_side"] = {s: round(float(g[f"{v}_r1"].mean() - g["base_r1"].mean()), 4) for s, g in d.groupby("side")}
    out["base"] = stats(d["base_r1"].to_numpy(), d["base_x"].to_numpy(), years)
    out["rule"] = stats(d[f"{v}_r1"].to_numpy(), d[f"{v}_x"].to_numpy(), years)
    out["base_by_side"] = {s: stats(g["base_r1"].to_numpy(), g["base_x"].to_numpy(), years) for s, g in d.groupby("side")}
    out["rule_by_side"] = {s: stats(g[f"{v}_r1"].to_numpy(), g[f"{v}_x"].to_numpy(), years) for s, g in d.groupby("side")}
    return out


def design_pass(s: dict) -> list[str]:
    fails = []
    if not (s["dr1"] >= 0.010 and s["dr2"] > 0):
        fails.append("P1")
    if not s["ci"][0] > 0:
        fails.append("P2")
    if sum(x > 0 for x in s["by_year"].values()) < 4:
        fails.append("P3")
    if min(s["by_side"].values()) < -0.005:
        fails.append("P4")
    if s["rule"]["max_dd_r"] > 1.05 * s["base"]["max_dd_r"]:
        fails.append("P5")
    return fails


def years_of(d: pd.DataFrame) -> float:
    return max((d["fill_ts"].max() - d["fill_ts"].min()) / (365.25 * 86400), 1e-9)


def main() -> None:
    kind, what = sys.argv[1], sys.argv[2]
    if what == "design":
        d = load(kind, "design")
        yrs = years_of(d)
        res = []
        for v in VERS:
            s = score(d, v, yrs)
            s["fails"] = design_pass(s)
            res.append(s)
        passed = [s for s in res if not s["fails"]]
        best = max(passed, key=lambda s: s["dr1"], default=None)
        out = {"frozen_utc": datetime.now(UTC).isoformat(), "kind": kind, "fills": len(d), "years": round(yrs, 2),
               "self_check": json.loads((OUT / f"check_{kind}_design.json").read_text()),
               "passed": [s["version"] for s in passed], "best_single": best and best["version"], "versions": res,
               "candidate": best and best["version"], "combo": None}
        (OUT / f"verdict_{kind}_design.json").write_text(json.dumps(out, indent=1))
        print(json.dumps({k: out[k] for k in ("kind", "fills", "years", "passed", "candidate")}))
        for s in res:
            print(s["version"], s["dr1"], s["dr2"], s["ci"], s["by_side"], s["fired"], s["fails"])
    elif what == "holdout":
        v = json.loads((OUT / f"verdict_{kind}_design.json").read_text())["candidate"]
        assert v, "no design candidate: the holdout is not read"
        d = load(kind, "holdout")
        s = score(d, v, years_of(d))
        s["fails"] = [f for f, ok in (("H1", s["dr1"] > 0 and s["dr2"] > 0), ("H2", s["ci"][0] > 0),
                                      ("H3", min(s["by_side"].values()) >= -0.005)) if not ok]
        (OUT / f"holdout_{kind}.json").write_text(json.dumps(s, indent=1))
        print(json.dumps(s))


if __name__ == "__main__":
    main()
