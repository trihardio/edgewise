"""Rebound search: version -> signals -> trades -> stats. Versions are plain dicts (see `build`)."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import sim  # noqa: E402


def t_by_day(r: np.ndarray, day: np.ndarray) -> float:
    """Cluster-robust t of mean R, trades grouped by entry day (crypto_round4_model.stats)."""
    n = len(r)
    if n < 3:
        return float("nan")
    u, inv = np.unique(day, return_inverse=True)
    cnt = np.bincount(inv)
    sm = np.bincount(inv, weights=r)
    dev = sm - r.mean() * cnt
    se = float(np.sqrt((dev ** 2).sum())) / n
    return float(r.mean() / se) if se > 0 else float("nan")


def basic(r: np.ndarray, day: np.ndarray) -> dict[str, Any]:
    n = len(r)
    if n == 0:
        return {"n": 0}
    w, lo = r[r > 0], r[r <= 0]
    be = float(-lo.mean() / (w.mean() - lo.mean())) if len(w) and len(lo) else float("nan")
    pf = float(w.sum() / -lo.sum()) if len(lo) and lo.sum() < 0 else float("inf")
    return {"n": n, "r": float(r.mean()), "win": float(100 * len(w) / n), "be": 100 * be, "pf": pf,
            "days": int(len(np.unique(day))), "t": t_by_day(r, day)}


def window_mask(P: sim.Panel, win: str) -> np.ndarray:
    return {"train": P.in_train, "val": P.in_val, "all": P.in_train | P.in_val}[win]


def full_stats(P: sim.Panel, tr: dict, mask: np.ndarray, years: float) -> dict[str, Any]:
    """Training-style stats of the trades `tr` selected by `mask` (a boolean over the trade list)."""
    i, r = tr["i"][mask], tr["r"][mask]
    b = basic(r, P.day[i])
    if b["n"] == 0:
        return b
    sc, mc = P.symcode[i], P.monthcode[i]
    sums = np.bincount(sc, weights=r)
    top_s = np.argsort(-sums)[:3]
    msum = np.bincount(mc, weights=r)
    top_m = np.argsort(-msum)[:3]
    keep_s = ~np.isin(sc, top_s)
    keep_m = ~np.isin(mc, top_m)
    yr = P.year[i]
    ys = {int(y): float(r[yr == y].mean()) for y in np.unique(yr)}
    b.update({"per_yr": b["n"] / years, "coins": int(len(np.unique(sc))),
              "r_wo3c": float(r[keep_s].mean()) if keep_s.any() else float("nan"),
              "r_wo3m": float(r[keep_m].mean()) if keep_m.any() else float("nan"),
              "r_wo3cm": float(r[keep_s & keep_m].mean()) if (keep_s & keep_m).any() else float("nan"),
              "yrs_pos": int(sum(1 for x in ys.values() if x > 0)), "yrs": len(ys),
              "stop_pct": float(100 * (tr["why"][mask] == 0).mean())})
    b.update(event_stats(r, P.day[i]))
    return b


def event_ids(day: np.ndarray, gap: int = 10) -> np.ndarray:
    """Crash-event id per trade: entry days no more than `gap` days apart are one event (crypto round 4's crash count)."""
    u = np.unique(day)
    ev = np.r_[0, np.cumsum(np.diff(u) > gap)]
    return ev[np.searchsorted(u, day)]


def event_stats(r: np.ndarray, day: np.ndarray) -> dict[str, Any]:
    if len(r) < 3:
        return {}
    ev = event_ids(day)
    n_ev = int(ev.max()) + 1
    sums = np.bincount(ev, weights=r)
    cnt = np.bincount(ev)
    dev = sums - r.mean() * cnt
    se = float(np.sqrt((dev ** 2).sum())) / len(r)
    top = np.argsort(-sums)[:3]
    keep = ~np.isin(ev, top)
    return {"ev_n": n_ev, "t_ev": float(r.mean() / se) if se > 0 else float("nan"),
            "ev_pos": float(np.mean(sums / cnt > 0)),
            "r_wo3ev": float(r[keep].mean()) if keep.any() else float("nan")}
