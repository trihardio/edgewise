"""Metrics shared by design.py and validate.py (PREREG.md "Statistics")."""
from __future__ import annotations

import numpy as np
import pandas as pd


def boot_p05(t: pd.DataFrame, col: str = "R", n: int = 2000, seed: int = 14) -> tuple[float, float]:
    g = t.groupby("date")[col].agg(["sum", "count"])
    s, c = g["sum"].to_numpy(), g["count"].to_numpy()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(g), (n, len(g)))
    m = s[idx].sum(1) / c[idx].sum(1)
    return float(np.percentile(m, 5)), float(np.percentile(m, 95))


def pf(r: pd.Series) -> float:
    w, l = r[r > 0].sum(), -r[r < 0].sum()
    return float(w / l) if l > 0 else float("inf")


def drawdown(t: pd.DataFrame, risk_pct: float) -> float:
    eq, peak, mdd = 1.0, 1.0, 0.0
    for sp, pct in zip(t["stop_pct"], t["pct"], strict=True):
        size = min(risk_pct / 100 * eq / sp, 0.2 * eq)
        eq += size * pct / 100
        peak = max(peak, eq)
        mdd = max(mdd, 1 - eq / peak)
        if eq <= 0:
            return 1.0
    return float(mdd)


def no_best(t: pd.DataFrame, col: str = "R", share: float = 0.05) -> float:
    tot = t.groupby("code")[col].sum().sort_values(ascending=False)
    k = max(1, int(np.ceil(share * len(tot))))
    return float(t[~t["code"].isin(tot.index[:k])][col].mean()) if len(tot) > k else float("nan")


def metrics(t: pd.DataFrame, months: float, n_all: int | None = None) -> dict:
    t = t.sort_values(["date", "code"])
    n = len(t)
    if n == 0:
        return {"n": 0}
    r = t["R"]
    w, l = r[r > 0], -r[r < 0]
    wr = float((r > 0).mean())
    be = float(l.mean() / (w.mean() + l.mean())) if len(w) and len(l) else float("nan")
    p05, p95 = boot_p05(t)
    return {"n": n, "days": int(t["date"].nunique()), "per_month": n / months, "fill_rate": n / n_all if n_all else float("nan"),
            "win": wr, "be_win": be, "meanR": float(r.mean()), "p05": p05, "p95": p95, "pf": pf(r), "net_pct": float(t["pct"].mean()),
            "gross_pct": float((100 * (t["exit"] - t["fill"]) / t["fill"]).mean()),
            "share3": float((t["pct"] >= 3).mean()), "rr_plan": float(t["rr_plan"].mean()),
            "meanR2x": float(t["R2x"].mean()), "pf2x": pf(t["R2x"]), "net_pct2x": float(t["pct2x"].mean()),
            "meanR_no_best5": no_best(t), "dd25": drawdown(t, 0.25), "dd100": drawdown(t, 1.0),
            "n_symbols": int(t["code"].nunique()), "locked_time_exit": int(t["time_exit_locked"].sum()),
            "why": {k: float(v) for k, v in t["why"].value_counts(normalize=True).round(3).items()}}


def by(t: pd.DataFrame, key: str) -> dict:
    return {str(k): {"n": len(g), "meanR": round(float(g["R"].mean()), 3), "net_pct": round(float(g["pct"].mean()), 3)}
            for k, g in t.groupby(key)}
