"""W2 crypto bear book (round 14): shared paths, the shared regime label, episodes and the cell statistics.

Read-only on everything outside this folder. Results go to ./out/.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
RES = ROOT / "data" / "results" / "research"
BV = ROOT / "data" / "cache" / "binance_vision"
CUT = pd.Timestamp("2022-01-01", tz="UTC")

EPISODES = [  # (name, first, last, split): ../episodes.csv crypto bear rows + the brief's live one
    ("2018-03..2019-04", "2018-03-31", "2019-04-01", "design"),
    ("2019-11..2020-01", "2019-11-08", "2020-01-27", "design"),
    ("2021-06..2021-08", "2021-06-19", "2021-08-18", "design"),
    ("2022-01..2023-01", "2022-01-14", "2023-01-12", "validation"),
    ("2024-08..2024-10", "2024-08-10", "2024-10-13", "validation"),
    ("2025-11..2026-08", "2025-11-16", "2026-08-18", "validation"),
    ("2026-12 live", "2026-12-04", "2026-12-11", "validation"),
]


def regimes() -> pd.Series:
    """Shared label by UTC day (index = day start, tz UTC): bull / mixed / bear / none."""
    d = pd.read_csv(HERE.parent / "regimes_crypto.csv", parse_dates=["time"])
    s = d.set_index("time")["regime"]
    s.index = pd.DatetimeIndex(s.index).tz_convert("UTC").normalize()
    return s


_LAB = None


def label_of_day(days) -> np.ndarray:
    """Label of the given signal days (decision at that day's close), as an array."""
    global _LAB
    if _LAB is None:
        _LAB = regimes()
    d = pd.DatetimeIndex(pd.to_datetime(days, utc=True)).normalize()
    return pd.Series(_LAB.reindex(d).to_numpy()).fillna("none").to_numpy()


def signal_day_of_ts(ts: pd.Series) -> pd.Series:
    """For a decision at time ts (inside a day), the last CLOSED day = floor(ts) - 1 day."""
    t = pd.to_datetime(ts, utc=True)
    return t.dt.floor("D") - pd.Timedelta("1D")


def episode_of(days: pd.Series) -> pd.Series:
    d = pd.to_datetime(days, utc=True).dt.normalize()
    out = pd.Series("", index=days.index)
    for name, a, b, _ in EPISODES:
        m = (d >= pd.Timestamp(a, tz="UTC")) & (d <= pd.Timestamp(b, tz="UTC"))
        out[m] = name
    return out


def split_of(days: pd.Series) -> pd.Series:
    return np.where(pd.to_datetime(days, utc=True) < CUT, "design", "validation")


def boot_days(r: np.ndarray, day: np.ndarray, n: int = 2000, seed: int = 7) -> tuple[float, float]:
    """Day-clustered bootstrap of the mean R: resample signal days with replacement. Returns (5th, 95th) pct."""
    if len(r) < 2:
        return (np.nan, np.nan)
    codes, uniq = pd.factorize(pd.Series(day))
    sums = np.bincount(codes, weights=r)
    cnts = np.bincount(codes).astype(float)
    rng = np.random.default_rng(seed)
    k = len(sums)
    idx = rng.integers(0, k, size=(n, k))
    means = sums[idx].sum(1) / cnts[idx].sum(1)
    return (float(np.percentile(means, 5)), float(np.percentile(means, 95)))


def be_win(r: np.ndarray) -> float:
    w, l_ = r[r > 0], r[r <= 0]
    if len(w) == 0 or len(l_) == 0:
        return np.nan
    aw, al = w.mean(), -l_.mean()
    return float(al / (aw + al)) if (aw + al) > 0 else np.nan


def pf(r: np.ndarray) -> float:
    g, l_ = r[r > 0].sum(), -r[r < 0].sum()
    return float(g / l_) if l_ > 0 else np.inf


def cell(df: pd.DataFrame, r: str = "r", r2: str = "r2", day: str = "day", coin: str = "coin") -> dict:
    """Statistics of one cell. df needs r, r2 (2x costs), day (signal day), coin."""
    n = len(df)
    if n == 0:
        return {"n": 0}
    x = df[r].to_numpy(float)
    b5, b95 = boot_days(x, df[day].to_numpy())
    out = {"n": n, "days": int(df[day].nunique()), "win": round(float((x > 0).mean()) * 100, 1),
           "be_win": round(be_win(x) * 100, 1) if np.isfinite(be_win(x)) else None,
           "mean": round(float(x.mean()), 3), "mean2": round(float(df[r2].mean()), 3) if r2 in df else None,
           "pf": round(pf(x), 2), "b5": round(b5, 3), "b95": round(b95, 3), "sum": round(float(x.sum()), 1)}
    if coin in df and n >= 10:
        tot = df.groupby(coin)[r].sum().sort_values(ascending=False)
        dtot = df.groupby(day)[r].sum().sort_values(ascending=False)
        keep = ~df[coin].isin(tot.index[:3]) & ~df[day].isin(dtot.index[:10])
        out["ex3c10d"] = round(float(df.loc[keep, r].mean()), 3) if keep.any() else None
    return out


def onoff(v: dict, d: dict) -> str:
    """Pre-registered on/off rule on a validation cell v with its design cell d."""
    nv, nd = v.get("n", 0), d.get("n", 0)
    if nv < 10 and nd < 10:
        return "N/A"
    if nv < 30:
        return "OFF" if (nd >= 30 and d["mean"] <= 0) or nv == 0 or v["mean"] <= 0 else "REDUCED"
    if v["mean"] <= 0:
        return "OFF"
    on = v["mean2"] > 0 and v["b5"] > 0 and (nd < 30 or d["mean"] > 0)
    return "ON" if on else "REDUCED"


def fmt(c: dict) -> str:
    if not c or c.get("n", 0) == 0:
        return "0"
    return (f"{c['n']} ({c['days']}d): {c['win']}/{c['be_win']}% {c['mean']:+.3f} [2x {c['mean2']:+.3f}] "
            f"PF {c['pf']} b5 {c['b5']:+.3f}")


def dump(name: str, obj) -> None:
    (OUT / name).write_text(json.dumps(obj, indent=1, default=str))


def md(df: pd.DataFrame) -> str:
    """A markdown table without the tabulate dependency."""
    cols = list(df.columns)
    rows = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    rows += ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(rows)
