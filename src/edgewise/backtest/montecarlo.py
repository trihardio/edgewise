"""Monte Carlo on a backtest's trades.

The trade R list is resampled with replacement (bootstrap); equity compounds `risk_pct` per 1R. That is the
method behind the `monte_carlo_dd95_max_pct` gate (config/risk.yaml). `monte_carlo` returns the gate figures
(improve, CLI); `visual` returns what the Strategy Tester draws. Same seed and runs give the same numbers in both.

`scenario` is the refined model (the Strategy Tester's "Scenario" switch). It follows the usual recipe: give the
uncertain inputs a probability distribution, draw random samples, run many iterations, then read the spread. Per run:
the win rate is drawn from a Beta distribution built from the wins and losses seen (few trades = a wide range);
the number of trades is drawn from a Poisson distribution around the number seen; every trade is a win or a loss
by that win rate, and its size is resampled from the strategy's own winning or losing trades; one cost multiplier
is drawn between 1x and 2x today's costs and the extra cost is taken off every trade. Runs with fewer trades than
the longest one stay flat after their last trade. The cost draw can only make results worse, never better: the
backtest already paid today's costs. Limits: trades are treated as independent (streaks and market regimes are not
modelled), and the input ranges are honest about uncertainty, they are not tuned to look better.

`block` is the bootstrap with streaks kept: it copies runs of consecutive trades (circular blocks of about the cube
root of the trade count, at least 3) instead of single trades. Use it when the independence check fails: every
report carries `independence` (Ljung-Box on the R series in trade order, Jarque-Bera on its tails;
quant/diagnostics.trade_series), and when trades come in streaks a single-trade shuffle understates drawdowns.

Limit: R × risk_pct ignores the engine's position cap, so trades that were capped swing less in the real run than
here. That makes the simulated drawdowns slightly pessimistic, never optimistic.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgewise.quant.diagnostics import trade_series

RUNS, SEED = 2000, 11


def simulate(vals: np.ndarray, risk_pct: float, runs: int = RUNS, seed: int = SEED) -> np.ndarray:
    """(runs, n + 1) equity multiples; column 0 is the starting 1.0."""
    rng = np.random.default_rng(seed)
    sims = rng.choice(vals, size=(runs, len(vals)), replace=True)
    eq = np.cumprod(1 + sims * risk_pct / 100, axis=1)
    return np.concatenate([np.ones((runs, 1)), eq], axis=1)


def block_len(n: int) -> int:
    return max(3, round(n ** (1 / 3)))


def simulate_blocks(vals: np.ndarray, risk_pct: float, runs: int = RUNS, seed: int = SEED) -> np.ndarray:
    """`simulate` with circular blocks of consecutive trades, so streaks in the real order survive the shuffle."""
    n, size = len(vals), block_len(len(vals))
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n, (runs, -(-n // size)))
    idx = ((starts[:, :, None] + np.arange(size)) % n).reshape(runs, -1)[:, :n]
    eq = np.cumprod(1 + vals[idx] * risk_pct / 100, axis=1)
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
           paths: int = 120, levels: list[tuple[str, float]] = (), block: bool = False) -> dict[str, Any]:
    """Everything the Monte Carlo tab draws. `r` is in the order the trades happened (that order is the real path).
    `levels` are named drawdown limits (%); each gets the share of runs whose drawdown reached it."""
    vals = np.asarray(r, float)
    n = len(vals)
    if n < 2:
        return {"trades": n, "runs": 0}
    if block:
        return _report(simulate_blocks(vals, risk_pct, runs, seed), vals, risk_pct, dd_limit, seed, paths, levels,
                       {"model": "block", "block": block_len(n)})
    return _report(simulate(vals, risk_pct, runs, seed), vals, risk_pct, dd_limit, seed, paths, levels,
                   {"model": "bootstrap"})


def scenario(r: list[float], risk_pct: float, dd_limit: float, cost_r: float = 0.0, runs: int = RUNS,
             seed: int = SEED, paths: int = 120, levels: list[tuple[str, float]] = ()) -> dict[str, Any]:
    """`visual`'s output from the refined model (see the module docstring). `cost_r` is the average cost of one trade
    in R at today's costs; 0 means unknown and the cost draw is not applied. Bands and paths are W + 1 points long,
    W = the 99.5th percentile of the drawn trade counts (the rarer, longer runs stop at W)."""
    vals = np.asarray(r, float)
    n = len(vals)
    if n < 2:
        return {"trades": n, "runs": 0}
    rng = np.random.default_rng(seed)
    wins, losses = vals[vals > 0], vals[vals <= 0]
    p = rng.beta(len(wins) + 1, len(losses) + 1, runs)
    count = np.maximum(rng.poisson(n, runs), 2)
    width = int(np.ceil(np.percentile(count, 99.5)))
    count = np.minimum(count, width)
    if len(wins) and len(losses):
        win = rng.random((runs, width)) < p[:, None]
        sims = np.where(win, rng.choice(wins, (runs, width)), rng.choice(losses, (runs, width)))
    else:  # one side never happened: nothing to split, plain bootstrap
        sims = rng.choice(vals, (runs, width))
    mult = rng.triangular(1.0, 1.0, 2.0, runs)
    sims = sims - ((mult - 1) * cost_r)[:, None]
    sims = np.where(np.arange(width)[None, :] < count[:, None], sims, 0.0)  # finished runs hold their equity
    eq = np.concatenate([np.ones((runs, 1)), np.cumprod(1 + sims * risk_pct / 100, axis=1)], axis=1)
    wp, wm = (np.percentile(x, [5, 50, 95]).round(2).tolist() for x in (p * 100, count))
    inputs = {"model": "scenario",
              "win_rate": {"dist": "Beta", "a": len(wins) + 1, "b": len(losses) + 1,
                           "p5": wp[0], "p50": wp[1], "p95": wp[2]},
              "trades": {"dist": "Poisson", "mean": n, "p5": wm[0], "p95": wm[2]},
              "cost": {"dist": "Triangular", "low": 1.0, "mode": 1.0, "high": 2.0, "cost_r": cost_r,
                       "applied": cost_r > 0},
              "outcomes": "resampled from the strategy's own winning and losing trades"}
    return _report(eq, vals, risk_pct, dd_limit, seed, paths, levels, inputs)


def _report(eq: np.ndarray, vals: np.ndarray, risk_pct: float, dd_limit: float, seed: int, paths: int,
            levels: list[tuple[str, float]], inputs: dict[str, Any]) -> dict[str, Any]:
    """The figures `visual` and `scenario` share, from a (runs, points) equity matrix."""
    n, runs = len(vals), len(eq)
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
        "inputs": inputs,
        "independence": trade_series(vals),
    }
