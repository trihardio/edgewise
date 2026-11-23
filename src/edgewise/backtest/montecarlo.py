"""Monte Carlo on a backtest's trades.

The trade R list is resampled with replacement (bootstrap); equity compounds `risk_pct` per 1R. That is the
method behind the `monte_carlo_dd95_max_pct` gate (config/risk.yaml). `monte_carlo` returns the gate figures
(improve, CLI); `visual` returns what the Strategy Tester draws. Same seed and runs give the same numbers in both.

Limit: R × risk_pct ignores the engine's position cap, so trades that were capped swing less in the real run than
here. That makes the simulated drawdowns slightly pessimistic, never optimistic.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

RUNS, SEED = 2000, 11


def simulate(vals: np.ndarray, risk_pct: float, runs: int = RUNS, seed: int = SEED) -> np.ndarray:
    """(runs, n + 1) equity multiples; column 0 is the starting 1.0."""
    rng = np.random.default_rng(seed)
    sims = rng.choice(vals, size=(runs, len(vals)), replace=True)
    eq = np.cumprod(1 + sims * risk_pct / 100, axis=1)
    return np.concatenate([np.ones((runs, 1)), eq], axis=1)


def max_drawdown_pct(eq: np.ndarray) -> np.ndarray:
    """Max peak-to-trough drop in % along the last axis."""
    return (1 - eq / np.maximum.accumulate(eq, axis=-1)).max(axis=-1) * 100


def monte_carlo(r: pd.Series, risk_pct: float, runs: int = RUNS, seed: int = SEED) -> dict[str, float]:
    """Drawdown percentiles and chance of a loss across the resampled runs."""
    vals = r.to_numpy(float)
    if len(vals) < 2:
        return {"dd50_pct": float("nan"), "dd95_pct": float("nan"), "p_loss_pct": float("nan")}
    eq = simulate(vals, risk_pct, runs, seed)
    dd = max_drawdown_pct(eq)
    return {"dd50_pct": float(np.percentile(dd, 50)), "dd95_pct": float(np.percentile(dd, 95)),
            "p_loss_pct": float((eq[:, -1] < 1).mean() * 100)}


def visual(r: list[float], risk_pct: float, dd_limit: float, runs: int = RUNS, seed: int = SEED,
           paths: int = 120, levels: list[tuple[str, float]] = ()) -> dict[str, Any]:
    """Everything the Monte Carlo tab draws. `r` is in the order the trades happened (that order is the real path).
    `levels` are named drawdown limits (%); each gets the share of runs whose drawdown reached it."""
    vals = np.asarray(r, float)
    n = len(vals)
    if n < 2:
        return {"trades": n, "runs": 0}
    eq = simulate(vals, risk_pct, runs, seed)
    ret = (eq - 1) * 100
    dd = max_drawdown_pct(eq)
    final = ret[:, -1]
    real = np.concatenate([[1.0], np.cumprod(1 + vals * risk_pct / 100)])
    real_final, real_dd = (real[-1] - 1) * 100, float(max_drawdown_pct(real))
    bands = np.percentile(ret, [5, 25, 50, 75, 95], axis=0).round(3)
    dd95 = float(np.percentile(dd, 95))
    return {
        "trades": n, "runs": runs, "seed": seed, "risk_pct": risk_pct,
        "dd": {"p50": float(np.percentile(dd, 50)), "p95": dd95, "limit": dd_limit, "pass": dd95 <= dd_limit},
        "final": {"p5": float(np.percentile(final, 5)), "p50": float(np.percentile(final, 50)),
                  "p95": float(np.percentile(final, 95))},
        "p_loss_pct": float((final < 0).mean() * 100),
        # share of reshuffles with a smaller drawdown than the real order: high = the real order was unlucky.
        # (No rank for the final return: a bootstrap centres on it by construction, so it says nothing.)
        "real": {"final": float(real_final), "dd": real_dd,
                 "dd_rank_pct": float((dd < real_dd).mean() * 100),
                 "path": ((real - 1) * 100).round(3).tolist()},
        "bands": {k: bands[i].tolist() for i, k in enumerate(("p5", "p25", "p50", "p75", "p95"))},
        "levels": [{"label": k, "pct": v, "hit_pct": float((dd >= v).mean() * 100)} for k, v in levels],
        "paths": ret[:paths].round(3).tolist(),  # runs are random draws, so the first N are a fair sample
        "points": np.stack([final, dd], axis=1).round(3).tolist(),  # one [final %, max drawdown %] per run
    }
