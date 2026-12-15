"""Scoring for the LIT AMD research: trade-list summaries, gate checks, Monte Carlo and the demo account.

Gates are read from config/risk.yaml → backtest_gates (min_trades, min_profit_factor, max_drawdown_pct,
min_expectancy_r, min_oos_to_is_ratio). Drawdown for the gate is on an account risking `risk_pct` of equity a trade
(compounded, trades in exit order). Monte Carlo resamples whole trading days (day-clustered bootstrap), 5,000 draws.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[3]
GATES = yaml.safe_load((ROOT / "config" / "risk.yaml").read_text())["backtest_gates"]


def summary(tr: pd.DataFrame, risk_pct: float = 1.0) -> dict:
    """Mean R, win rate, profit factor, trades a year, max drawdown at `risk_pct`, fill rate."""
    if tr is None or tr.empty:
        return dict(n=0, orders=0)
    orders = len(tr)
    f = tr[tr.filled].sort_values("exit_t") if "filled" in tr else tr
    n = len(f)
    if n == 0:
        return dict(n=0, orders=orders, fill=0.0)
    r = f.r.to_numpy(float)
    wins, losses = r[r > 0].sum(), -r[r < 0].sum()
    eq = np.r_[1.0, np.cumprod(1 + r * risk_pct / 100)]  # the peak starts at the opening equity
    dd = float((1 - eq / np.maximum.accumulate(eq)).max() * 100)
    yrs = max((f.exit_t.max() - f.entry_t.min()).days / 365.25, 1e-9)
    return dict(n=n, orders=orders, fill=round(n / orders, 3), mean_r=round(float(r.mean()), 4),
                t=round(float(r.mean() / (r.std(ddof=1) / np.sqrt(n))) if n > 2 and r.std() > 0 else 0.0, 2),
                win=round(float((r > 0).mean()), 3), pf=round(float(wins / losses) if losses > 0 else np.inf, 3),
                total_r=round(float(r.sum()), 2), per_year=round(n / yrs, 1), max_dd_pct=round(dd, 2),
                avg_win_r=round(float(r[r > 0].mean()) if (r > 0).any() else 0.0, 3),
                be_win=round(float(-r[r < 0].mean() / (r[r > 0].mean() - r[r < 0].mean()))
                             if (r > 0).any() and (r < 0).any() else np.nan, 3))


def gate(design: dict, valid: dict) -> dict:
    """risk.yaml backtest gates on the validation read, plus OOS/IS ratio of mean R."""
    checks = {
        "trades": valid.get("n", 0) >= GATES["min_trades"],
        "pf": valid.get("pf", 0) >= GATES["min_profit_factor"],
        "dd": valid.get("max_dd_pct", 1e9) <= GATES["max_drawdown_pct"],
        "exp": valid.get("mean_r", -1) >= GATES["min_expectancy_r"],
        "oos_is": (design.get("mean_r", 0) > 0
                   and valid.get("mean_r", -1) >= GATES["min_oos_to_is_ratio"] * design["mean_r"]),
    }
    checks["pass"] = all(checks.values())
    return checks


def monte_carlo(tr: pd.DataFrame, draws: int = 5000, seed: int = 7) -> dict:
    """Day-clustered bootstrap of filled trades: 5/50/95th percentiles of mean R, total R, max DD at 0.25% and 1%,
    and the chance a -5R run comes before a +5R run."""
    f = tr[tr.filled].sort_values("exit_t")
    if len(f) < 10:
        return {}
    day = f.entry_t.dt.floor("D")
    groups = [g.r.to_numpy(float) for _, g in f.groupby(day)]
    rng = np.random.default_rng(seed)
    nd = len(groups)
    means, totals, dd25, dd1, ruin = [], [], [], [], 0
    for _ in range(draws):
        pick = rng.integers(0, nd, nd)
        r = np.concatenate([groups[i] for i in pick])
        means.append(r.mean())
        totals.append(r.sum())
        for rp, acc in ((0.25, dd25), (1.0, dd1)):
            eq = np.r_[1.0, np.cumprod(1 + r * rp / 100)]
            acc.append((1 - eq / np.maximum.accumulate(eq)).max() * 100)
        cum = np.cumsum(r)
        lo, hi = np.argmax(cum <= -5) if (cum <= -5).any() else 10**9, np.argmax(cum >= 5) if (cum >= 5).any() else 10**9
        ruin += lo < hi
    q = lambda a: [round(float(x), 3) for x in np.percentile(a, [5, 50, 95])]  # noqa: E731
    return dict(mean_r=q(means), total_r=q(totals), dd_0_25=q(dd25), dd_1=q(dd1), p_minus5_first=round(ruin / draws, 3))


def by_year(tr: pd.DataFrame) -> pd.DataFrame:
    f = tr[tr.filled]
    if f.empty:
        return pd.DataFrame()
    g = f.groupby(f.entry_t.dt.year).r
    return pd.DataFrame({"n": g.size(), "mean_r": g.mean().round(3), "win": g.apply(lambda x: (x > 0).mean()).round(3),
                         "total_r": g.sum().round(2)})


def _selftest() -> None:
    t0 = pd.Timestamp("2024-01-01", tz="UTC")
    tr = pd.DataFrame({"filled": True, "r": [2.0, -1.0, 2.0, -1.0] * 30,
                       "entry_t": [t0 + pd.Timedelta(days=i) for i in range(120)],
                       "exit_t": [t0 + pd.Timedelta(days=i, hours=1) for i in range(120)]})
    s = summary(tr)
    assert s["n"] == 120 and abs(s["mean_r"] - 0.5) < 1e-9 and abs(s["pf"] - 2.0) < 1e-9 and s["win"] == 0.5, s
    assert gate(s, s)["pass"], gate(s, s)
    m = monte_carlo(tr, draws=200)
    assert m["mean_r"][0] < 0.5 < m["mean_r"][2], m
    print("stats selftest ok")


if __name__ == "__main__":
    _selftest()
