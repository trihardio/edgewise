"""Per-cell statistics (PREREG.md 'Reported per cell')."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from data import WINDOWS
from edgewise.backtest.batch import demo_account

YEARS = {w: (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25 for w, (a, b) in WINDOWS.items()}


def boot_p5(df: pd.DataFrame, n: int = 2000, seed: int = 7) -> float:
    """5th percentile of the per-signal mean R, resampling whole signal days."""
    if df.empty:
        return float("nan")
    g = df.groupby(df["sig_time"].dt.tz_convert("Asia/Jakarta").dt.date)["R"].agg(["sum", "count"])
    s, c = g["sum"].to_numpy(), g["count"].to_numpy()
    rng = np.random.default_rng(seed)
    k = rng.integers(0, len(g), size=(n, len(g)))
    return float(np.percentile(s[k].sum(1) / c[k].sum(1), 5))


def half(t: pd.Series) -> pd.Series:
    loc = t.dt.tz_convert("Asia/Jakarta")
    h = loc.dt.year.astype(str) + np.where(loc.dt.month <= 6, "H1", "H2")
    return pd.Series(np.where(h == "2023H1", "2022H2", h), index=t.index)  # Jan 2023 joins 2022H2 (PREREG rule 6)


def summary(rows: pd.DataFrame, window: str, rows2: pd.DataFrame | None = None) -> dict:
    out: dict = {"signals": int(len(rows))}
    if rows.empty:
        return out
    f = rows[rows["filled"]]
    yrs = YEARS[window]
    out.update({"fills": int(len(f)), "fill_rate": round(len(f) / len(rows), 3), "trades_yr": round(len(f) / yrs, 1),
                "signal_days": int(rows["sig_time"].dt.tz_convert("Asia/Jakarta").dt.date.nunique()),
                "stocks": int(rows["symbol"].nunique()),
                "meanR_signal": round(float(rows["R"].mean()), 4)})
    if f.empty:
        return out
    w, lo = f[f["R"] > 0], f[f["R"] <= 0]
    aw, al = (float(w["R"].mean()) if len(w) else 0.0), (float(-lo["R"].mean()) if len(lo) else 0.0)
    pf = float(w["R"].sum() / -lo["R"].sum()) if len(lo) and lo["R"].sum() < 0 else float("inf")
    tot = rows.groupby("symbol")["R"].sum().sort_values(ascending=False)
    drop = set(tot.index[: math.ceil(0.05 * len(tot))])
    out.update({
        "win_rate": round(100 * len(w) / len(f), 1), "be_win_rate": round(100 * al / (aw + al), 1) if aw + al else None,
        "meanR_fill": round(float(f["R"].mean()), 4), "mean_pct": round(float(f["pct"].mean()), 3),
        "median_pct": round(float(f["pct"].median()), 3), "share_ge3pct": round(100 * float((f["pct"] >= 3).mean()), 1),
        "plan_rr": round(float(f["plan_rr"].replace(np.inf, np.nan).median()), 2) if f["plan_rr"].notna().any() else None,
        "pf": round(pf, 3), "boot_p5": round(boot_p5(rows), 4),
        "meanR_wo_best5pct_stocks": round(float(rows[~rows["symbol"].isin(drop)]["R"].mean()), 4),
        "hold_days_median": float(f["days"].median()), "reasons": f["reason"].value_counts().to_dict(),
        "size_flag_share": round(100 * float(f["size_flag"].mean()), 1),
    })
    yr = rows["sig_time"].dt.tz_convert("Asia/Jakarta").dt.year
    out["by_year"] = {int(y): {"n": int((yr == y).sum()), "fills": int(f[yr[f.index] == y].shape[0]),
                               "meanR_signal": round(float(rows[yr == y]["R"].mean()), 4)} for y in sorted(yr.unique())}
    hv = half(rows["sig_time"])
    sums = rows.groupby(hv)["R"].sum()
    out["by_half"] = {k: {"n": int((hv == k).sum()), "sumR": round(float(v), 2)} for k, v in sums.items()}
    best = sums.idxmax()
    out["meanR_wo_best_half"] = round(float(rows[hv != best]["R"].mean()), 4) if (hv != best).any() else None
    tr = [{"symbol": r.symbol, "entry_time": r.entry_time, "exit_time": r.exit_time, "entry": r.entry, "stop": r.stop,
           "pct": r.pct} for r in f.itertuples()]
    d = demo_account(tr, 100_000_000, 100, "idx")
    if d:
        out["demo"] = {k: d[k] for k in ("return_pct", "max_drawdown_pct", "taken", "skipped")}
    if rows2 is not None and not rows2.empty:
        out["meanR_signal_2x"] = round(float(rows2["R"].mean()), 4)
        f2 = rows2[rows2["filled"]]
        out["mean_pct_2x"] = round(float(f2["pct"].mean()), 3) if len(f2) else None
    return out
