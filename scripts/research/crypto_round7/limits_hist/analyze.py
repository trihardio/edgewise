"""Pass 3: the tables. Reads pass 1 (and pass 2's control 2) and writes summary JSON/CSV into the results folder.

Usage: analyze.py [swing_k] [intraday_k] [swing_frac] [intraday_frac]
Every R is net of fees, slippage on stops/markets and real funding, per unit of the plan's risk; an unfilled plan is 0R.
t = mean / clustered standard error, clusters = the plan's UTC day (plans on one day share the market's moves).
"""
import glob
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import numpy as np
import pandas as pd
from common import OUT
from ctrl import K, T0724, YEARS

LIM = {"limit_hold": "L_hold", "limit_prot": "L_prot", "market_hold": "M_hold", "market_prot": "M_prot"}


def load(kind: str, k: int) -> pd.DataFrame:
    d = pd.concat([x for f in sorted(glob.glob(str(OUT / f"work1_{kind}_k{k}" / "*.parquet"))) if not (x := pd.read_parquet(f)).empty], ignore_index=True)
    d["day"] = (d["t_dec"] // 86400).astype(int)
    d["since2407"] = d["t_dec"] >= T0724
    for a in ("L_hold", "L_prot", "M_hold", "M_prot") + (("D_hold", "D_prot") if kind == "swing" else ()):
        d[f"{a}_f"] = d[f"{a}_filled"].fillna(False).astype(bool)
        d[f"{a}_R"] = np.where(d[f"{a}_f"], d[f"{a}_r"].fillna(0.0), 0.0)
        d[f"{a}_pct"] = np.where(d[f"{a}_f"], d[f"{a}_r"] * d[f"{a}_dist"] / d[f"{a}_fp"] * 100, np.nan)
    return d


def ct(x: np.ndarray, day: np.ndarray) -> tuple[float, float, float]:
    """mean, standard error clustered by day, t."""
    n = len(x)
    if n < 3:
        return float("nan"), float("nan"), float("nan")
    m = x.mean()
    s = pd.Series(x - m).groupby(day).sum().to_numpy()
    se = np.sqrt((s ** 2).sum()) / n
    return float(m), float(se), float(m / se) if se > 0 else float("nan")


def arm_stats(d: pd.DataFrame, a: str, years: float) -> dict:
    f = d[f"{a}_f"].to_numpy()
    R = d[f"{a}_R"].to_numpy()
    m, se, t = ct(R, d["day"].to_numpy())
    rf = d.loc[f, f"{a}_r"].to_numpy()
    w, ls = rf[rf > 0], rf[rf <= 0]
    wr = float((rf > 0).mean()) if len(rf) else float("nan")
    be = float(abs(ls.mean()) / (w.mean() + abs(ls.mean()))) if len(w) and len(ls) else float("nan")
    return {"plans": len(d), "fills": int(f.sum()), "fill%": round(100 * f.mean(), 1) if len(d) else None, "R/plan": round(m, 4), "se": round(se, 4),
            "t": round(t, 2), "R/fill": round(float(rf.mean()), 4) if len(rf) else None,
            "win%": round(100 * wr, 1), "BE win%": round(100 * be, 1),
            "fees R/fill": round(float(d.loc[f, f"{a}_fee_r"].mean()), 4) if f.any() else None,
            "funding R/fill": round(float(d.loc[f, f"{a}_fund_r"].mean()), 4) if f.any() else None, "net%/fill": round(float(d.loc[f, f"{a}_pct"].mean()), 3) if f.any() else None,
            "fills/yr": round(f.sum() / years, 0)}


def diff(d: pd.DataFrame, a: str, b: str) -> dict:
    x = (d[f"{a}_R"] - d[f"{b}_R"]).to_numpy()
    m, se, t = ct(x, d["day"].to_numpy())
    return {"diff": round(m, 4), "se": round(se, 4), "t": round(t, 2)}


def c2_cell(x: pd.DataFrame, c2: pd.DataFrame, draws: dict, side: str, st: str, a: str, gi: int) -> dict:
    """Control 2 against the real plans of one side: the K random-limit R/plan values, and the paired plan-level difference
    (real minus the mean of that plan's K random limits) with its day-clustered t."""
    si = 0 if side == "long" else 1
    m = x.merge(c2[c2["side"] == side], on=["coin", "side", "t_open"], how="inner")
    if m.empty:
        return {}
    n = draws[f"{st}_n"][si, gi]
    rd = draws[f"{st}_r"][si, gi] / n
    fd = draws[f"{st}_fill"][si, gi] / n
    rf = draws[f"{st}_r"][si, gi] / np.maximum(draws[f"{st}_fill"][si, gi], 1e-9)
    actual, ctrl = m[f"{a}_R"].to_numpy(), m[f"c2_{st}_r"].to_numpy()
    mm, se, t = ct(actual - ctrl, m["day"].to_numpy())
    return {"plans": int(len(m)), "real R/plan": round(float(actual.mean()), 4), "ctrl R/plan": round(float(rd.mean()), 4),
            "ctrl sd over draws": round(float(rd.std()), 4), "real fill%": round(100 * float(m[f"{a}_f"].mean()), 1),
            "ctrl fill%": round(100 * float(fd.mean()), 1), "real R/fill": round(float(m.loc[m[f"{a}_f"], f"{a}_r"].mean()), 4),
            "ctrl R/fill": round(float(rf.mean()), 4), "real-ctrl": round(mm, 4), "se": round(se, 4), "t": round(t, 2),
            "draws >= real": int((rd >= actual.mean()).sum()), "of": K}


def main() -> None:
    ks = [int(sys.argv[1]) if len(sys.argv) > 1 else 1, int(sys.argv[2]) if len(sys.argv) > 2 else 24]
    fr = [float(sys.argv[3]) if len(sys.argv) > 3 else 1.0, float(sys.argv[4]) if len(sys.argv) > 4 else 0.1]
    out = {}
    for (kind, k, frac) in (("swing", ks[0], fr[0]), ("intraday", ks[1], fr[1])):
        d = load(kind, k)
        c2f = OUT / f"ctrl2_{kind}_k{k}_plans.parquet"
        c2 = pd.read_parquet(c2f) if c2f.exists() else None
        draws = dict(np.load(OUT / f"ctrl2_{kind}_k{k}_draws.npz")) if c2f.exists() else None
        yrs = (d["t_dec"].max() - d["t_dec"].min()) / (365.25 * 86400)
        for side in ("long", "short"):
            for uni in ("all", "perp"):
                x = d[(d["side"] == side) & ((d["perp"]) if uni == "perp" else True)]
                key = f"{kind}|{side}|{uni}"
                rec = {"sample": f"{kind} k={k}", "span_years": round(yrs, 2)}
                for lab, a in LIM.items():
                    rec[lab] = arm_stats(x, a, yrs)
                if kind == "swing":
                    rec["limit_hold_1dbars"] = arm_stats(x, "D_hold", yrs)
                    rec["limit_prot_1dbars"] = arm_stats(x, "D_prot", yrs)
                rec["prot_minus_hold"] = diff(x, "L_prot", "L_hold")
                rec["limit_minus_market_hold"] = diff(x, "L_hold", "M_hold")
                rec["limit_minus_market_prot"] = diff(x, "L_prot", "M_prot")
                rec["by_year"] = {}
                for y in YEARS:
                    z = x[x["year"] == y]
                    if len(z) >= 30:
                        rec["by_year"][str(y)] = {"hold": arm_stats(z, "L_hold", 1.0), "prot": arm_stats(z, "L_prot", 1.0),
                                                  "prot_minus_hold": diff(z, "L_prot", "L_hold")}
                z = x[x["since2407"]]
                rec["by_year"]["2024-07+"] = {"hold": arm_stats(z, "L_hold", (z["t_dec"].max() - z["t_dec"].min()) / (365.25 * 86400)),
                                              "prot": arm_stats(z, "L_prot", (z["t_dec"].max() - z["t_dec"].min()) / (365.25 * 86400)),
                                              "prot_minus_hold": diff(z, "L_prot", "L_hold")}
                if c2 is not None and uni == "all":
                    rec["control2"] = {gname: {st: c2_cell(sel, c2, draws, side, st, a2, gi) for st, a2 in (("hold", "L_hold"), ("prot", "L_prot"))}
                                       for gname, sel, gi in (("all", x, 0), ("2024-07+", x[x["since2407"]], 8))}
                out[key] = rec
    (OUT / "summary.json").write_text(json.dumps(out, indent=1, default=float))
    print("wrote summary.json", len(out), "cells")


if __name__ == "__main__":
    main()
