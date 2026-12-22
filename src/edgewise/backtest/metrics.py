"""Performance statistics, in-sample/out-of-sample split and pass/fail gates."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[3]
BARS_PER_YEAR = {"1m": 525_600, "3m": 175_200, "5m": 105_120, "15m": 35_040, "30m": 17_520, "1h": 8_760, "2h": 4_380, "3h": 2_920,
                 "4h": 2_190, "8h": 1_095, "12h": 730, "1d": 365, "1w": 52}


def underwater_days(equity: pd.Series) -> float:
    """Longest spell below a prior peak, from the peak to the recovery (or the last bar), in days; bars without dates."""
    n = len(equity)
    if n < 2:
        return 0.0
    peaks = np.flatnonzero((equity >= equity.cummax()).to_numpy())  # bar 0 is always a peak
    ends = np.append(peaks[1:], n - 1)
    under = np.append(np.diff(peaks) > 1, peaks[-1] < n - 1)  # a spell needs at least one bar below the peak
    if not under.any():
        return 0.0
    idx = equity.index
    t = (np.asarray((idx - idx[0]) / pd.Timedelta(days=1), dtype=float) if isinstance(idx, pd.DatetimeIndex)
         else np.arange(n, dtype=float))
    return float((t[ends] - t[peaks])[under].max())


def bars_per_year(equity: pd.Series, timeframe: str) -> float:
    """Bars a year measured from the dates: BARS_PER_YEAR is the 24/7 crypto count, and a stock has about 245 daily
    bars, not 365. Under 90 days of data, or without dates, the table is used."""
    idx = equity.index
    days = (idx[-1] - idx[0]) / pd.Timedelta(days=1) if isinstance(idx, pd.DatetimeIndex) and len(idx) > 1 else 0
    return (len(idx) - 1) / days * 365.25 if days >= 90 else BARS_PER_YEAR.get(timeframe, 2190)


def stats(trades: pd.DataFrame, equity: pd.Series, timeframe: str, equity0: float) -> dict[str, Any]:
    n = len(trades)
    out: dict[str, Any] = {"trades": n}
    if equity is not None and len(equity):
        ret = equity.iloc[-1] / equity0 - 1
        dd = equity / equity.cummax() - 1
        r = equity.pct_change().dropna()
        bpy = bars_per_year(equity, timeframe)
        years = max(len(equity) / bpy, 1e-9)
        out.update({
            "return_pct": 100 * ret,
            "cagr_pct": 100 * ((1 + ret) ** (1 / years) - 1) if ret > -1 else -100.0,
            "max_drawdown_pct": 100 * float(dd.min()) if len(dd) else 0.0,
            "sharpe": float(r.mean() / r.std() * np.sqrt(bpy)) if r.std() > 0 else 0.0,
            "sortino": float(r.mean() / r[r < 0].std() * np.sqrt(bpy)) if (r < 0).sum() > 1 else 0.0,
            # tail risk of one bar of the account (historical, no normal assumption), as positive loss %
            "var95_pct": -100 * float(r.quantile(0.05)) if len(r) else 0.0,
            "es975_pct": -100 * float(r[r <= r.quantile(0.025)].mean()) if len(r) else 0.0,
            "max_underwater_days": underwater_days(equity),
        })
    if n == 0:
        return out
    rr = trades["r"]
    wins, losses = trades[trades["pnl"] > 0], trades[trades["pnl"] <= 0]
    gross_win, gross_loss = wins["pnl"].sum(), -losses["pnl"].sum()
    streak = longest = 0
    for p in trades["pnl"]:
        streak = streak + 1 if p <= 0 else 0
        longest = max(longest, streak)
    out.update({
        "win_rate_pct": 100 * len(wins) / n,
        "avg_win_r": float(wins["r"].mean()) if len(wins) else 0.0,
        "avg_loss_r": float(losses["r"].mean()) if len(losses) else 0.0,
        "expectancy_r": float(rr.mean()),
        "profit_factor": float(gross_win / gross_loss) if gross_loss > 0 else float("inf"),
        "tail5_r": float(rr.nsmallest(max(1, int(np.ceil(0.05 * n)))).mean()),  # expected shortfall of trades: worst 5%
        "avg_bars_held": float(trades["bars"].mean()),
        "longest_losing_streak": int(longest),
        "exposure_pct": 100 * float(trades["bars"].sum()) / max(len(equity), 1) if equity is not None else None,
        "exits": trades["reason"].value_counts().to_dict(),
    })
    return out


def split_is_oos(trades: pd.DataFrame, equity: pd.Series, oos_frac: float | str):
    # oos_frac: the last share of the bars, or a date (YYYY-MM-DD): every trade entered from it is out of sample. The
    # date serves rules whose trades sit at the start of a coin's history (listing age), which a share puts in-sample.
    if isinstance(oos_frac, str):
        cut = pd.Timestamp(oos_frac, tz=equity.index.tz) if len(equity) else None
    else:
        cut = equity.index[int(len(equity) * (1 - oos_frac))] if len(equity) else None
    if cut is None or trades.empty:
        return (trades, equity), (trades.iloc[0:0], equity.iloc[0:0]), cut
    t_is, t_oos = trades[trades["entry_time"] < cut], trades[trades["entry_time"] >= cut]
    # Trades belong to the half they entered in. A trade entered before the cut and still open after it would put its
    # gain into the out-of-sample return and drawdown, so the OOS equity starts once it has closed (one position at a
    # time, so no OOS trade opens before that).
    spill = t_is.loc[t_is["exit_time"] > cut, "exit_time"]
    eq_cut = max(cut, spill.max()) if len(spill) else cut
    return (t_is, equity[equity.index < eq_cut]), (t_oos, equity[equity.index >= eq_cut]), cut


def common_cut(start: Any, end: Any, oos_frac: float) -> str:
    """One out-of-sample date for every stock of a batch: the last `oos_frac` of the calendar window. A share of each
    stock's own bars puts 2022 in-sample for a young stock and out of sample for an old one."""
    a, b = pd.Timestamp(start), pd.Timestamp(end) if end else pd.Timestamp.now().normalize()
    return f"{a + (b - a) * (1 - oos_frac):%Y-%m-%d}"


def gates(oos: dict[str, Any], is_: dict[str, Any], stress: dict[str, Any] | None) -> dict[str, dict]:
    cfg = yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8")).get("backtest_gates", {})
    out: dict[str, dict] = {}

    def g(name: str, value: Any, ok: bool) -> None:
        out[name] = {"threshold": cfg.get(name), "value": value, "pass": bool(ok)}

    g("min_trades", oos.get("trades", 0), oos.get("trades", 0) >= cfg.get("min_trades", 100))
    pf = oos.get("profit_factor", 0) or 0
    g("min_profit_factor", round(pf, 2), pf >= cfg.get("min_profit_factor", 1.3))
    dd = abs(oos.get("max_drawdown_pct", 0) or 0)
    g("max_drawdown_pct", round(dd, 1), dd <= cfg.get("max_drawdown_pct", 25))
    ex = oos.get("expectancy_r", 0) or 0
    g("min_expectancy_r", round(ex, 3), ex >= cfg.get("min_expectancy_r", 0.15))
    is_ex = is_.get("expectancy_r", 0) or 0
    ratio = (ex / is_ex) if is_ex > 0 else 0.0
    g("min_oos_to_is_ratio", round(ratio, 2), ratio >= cfg.get("min_oos_to_is_ratio", 0.5))
    if stress is not None and cfg.get("must_survive_2x_costs", True):
        sx = stress.get("expectancy_r", 0) or 0
        g("must_survive_2x_costs", round(sx, 3), sx > 0)
    return out


def verdict(gate_results: dict[str, dict]) -> str:
    if all(v["pass"] for v in gate_results.values()):
        return "forward-test"
    if gate_results.get("min_trades", {}).get("pass") is False:
        return "iterate"  # not enough evidence either way
    return "reject" if sum(not v["pass"] for v in gate_results.values()) >= 3 else "iterate"
