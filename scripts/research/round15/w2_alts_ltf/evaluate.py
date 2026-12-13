"""Per-version statistics on ONE split at a time (validation is read only for finalists, PREREG.md).

  .venv/bin/python scripts/research/round15/w2_alts_ltf/evaluate.py <trades.parquet,...> <split> <out_name> [versions]
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

import common as C


def boot(df: pd.DataFrame, col: str = "R1", draws: int = 5000, seed: int = 15) -> np.ndarray:
    """Day-clustered bootstrap of the mean R: (5th, 50th, 95th)."""
    if df.empty:
        return np.array([np.nan] * 3)
    g = df.groupby(df["time"].dt.floor("D"))[col].agg(["sum", "count"])
    rng = np.random.default_rng(seed)
    w = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), size=draws)
    m = (w @ g["sum"].to_numpy()) / (w @ g["count"].to_numpy())
    return np.percentile(m, [5, 50, 95])


def pf(x: np.ndarray) -> float:
    neg = -x[x < 0].sum()
    return float(x[x > 0].sum() / neg) if neg > 0 else np.inf


def stats(df: pd.DataFrame) -> dict:
    f = df[df["filled"]]
    w, l = f.loc[f["R1"] > 0, "R1"], f.loc[f["R1"] <= 0, "R1"]
    be = (-l.mean()) / (w.mean() - l.mean()) if len(w) and len(l) else np.nan
    yrs = max((df["time"].max() - df["time"].min()).days / 365.25, 1e-9) if len(df) else np.nan
    b = boot(df)
    return {"placed": len(df), "filled": len(f), "fill%": 100 * len(f) / max(len(df), 1),
            "days": df["time"].dt.floor("D").nunique(), "tr/yr": len(f) / yrs if len(df) else np.nan,
            "win%": 100 * (f["R1"] > 0).mean() if len(f) else np.nan, "be_win%": 100 * be,
            "meanR": df["R1"].mean(), "meanR_2x": df["R2"].mean(), "PF": pf(df["R1"].to_numpy()),
            "PF_2x": pf(df["R2"].to_numpy()), "boot5": b[0], "boot50": b[1], "boot95": b[2],
            "net%": 100 * f["net1"].mean() if len(f) else np.nan, "d%": 100 * f["d_pct"].mean() if len(f) else np.nan}


def design_checks(s: dict) -> str:
    fails = []
    if s["filled"] < 30 or s["days"] < 20:
        fails.append("n")
    if not s["meanR"] > 0:
        fails.append("mean")
    if not s["boot5"] > 0:
        fails.append("boot5")
    if not s["PF"] >= 1.2:
        fails.append("PF")
    if not s["meanR_2x"] > 0:
        fails.append("2x")
    return "ok (controls pending)" if not fails else "fail: " + ",".join(fails)


def cells(df: pd.DataFrame) -> pd.DataFrame:
    out = []
    for name, key in (("shared", df["shared"]), ("fast", df["fast"].map({0.0: "no", 1.0: "fast_bear"}).fillna("na")),
                      ("vol", df["vol"].map({0.0: "low", 1.0: "high"}).fillna("na")), ("year", df["time"].dt.year),
                      ("side", df["side"].map({1.0: "long", -1.0: "short"}))):
        for k, g in df.groupby(key):
            out.append({"cut": name, "cell": k, "n": len(g), "meanR": g["R1"].mean(), "meanR_2x": g["R2"].mean()})
    return pd.DataFrame(out)


def main() -> None:
    files, split, name = sys.argv[1].split(","), sys.argv[2], sys.argv[3]
    df = pd.concat([pd.read_parquet(C.OUT / f) for f in files], ignore_index=True)
    if len(sys.argv) > 4:
        df = df[df["ver"].isin(sys.argv[4].split(","))]
    df = df[df["split"] == split]
    rows, cl = [], []
    for v, g in df.groupby("ver"):
        s = stats(g)
        s["ver"] = v
        s["design_check"] = design_checks(s) if split == "design" else ""
        rows.append(s)
        c = cells(g)
        c.insert(0, "ver", v)
        cl.append(c)
    t = pd.DataFrame(rows).set_index("ver")
    c = pd.concat(cl)
    t.round(4).to_csv(C.OUT / f"{name}.csv")
    c.round(4).to_csv(C.OUT / f"{name}_cells.csv", index=False)
    show = ["placed", "fill%", "days", "win%", "be_win%", "meanR", "meanR_2x", "PF", "boot5", "net%", "d%", "design_check"]
    print(t[show].round(3).to_string())


if __name__ == "__main__":
    main()
