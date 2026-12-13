"""Monte Carlo (day-clustered bootstrap, 5,000 draws) and the demo account (PREREG.md) for one trade list.

Demo: 100,000 USDT, fixed risk of the initial equity per trade, open risk <= 5%, no new entry on a UTC day after
realized losses reach 3%, halt at a 15% drawdown from the peak (date reported; results shown with and without the
halt), one position per coin (already in the trade list), unfilled orders skipped. Entries at the signal close plus one
bar; same-time entries in random order (200 shuffles)."""
from __future__ import annotations

import numpy as np
import pandas as pd

EQ0 = 100_000.0
LIM = {"open": 5.0, "day": 3.0, "halt": 15.0}


def max_dd_pct(r: np.ndarray, risk: float) -> float:
    eq = EQ0 + np.cumsum(r) * risk / 100 * EQ0
    eq = np.concatenate([[EQ0], eq])
    peak = np.maximum.accumulate(eq)
    return float(100 * ((peak - eq) / peak).max())


def first_hit(cum: np.ndarray) -> int:
    """-1 when -5R comes first, +1 when +5R comes first, 0 neither."""
    lo = np.flatnonzero(cum <= -5)
    hi = np.flatnonzero(cum >= 5)
    a = lo[0] if len(lo) else np.inf
    b = hi[0] if len(hi) else np.inf
    return 0 if a == b == np.inf else (-1 if a < b else 1)


def monte_carlo(df: pd.DataFrame, col: str = "R1", draws: int = 5000, seed: int = 15) -> dict:
    d = df.sort_values("time")
    day = d["time"].dt.floor("D")
    groups = [g[col].to_numpy() for _, g in d.groupby(day)]
    rng = np.random.default_rng(seed)
    n = len(groups)
    mean, tot, dd25, dd1, hit = [], [], [], [], []
    for _ in range(draws):
        pick = rng.integers(0, n, n)
        r = np.concatenate([groups[i] for i in pick])
        mean.append(r.mean())
        tot.append(r.sum())
        dd25.append(max_dd_pct(r, 0.25))
        dd1.append(max_dd_pct(r, 1.0))
        hit.append(first_hit(np.cumsum(r)))
    q = lambda x: [float(v) for v in np.percentile(x, [5, 50, 95])]  # noqa: E731
    hit = np.array(hit)
    return {"mean_R": q(mean), "total_R": q(tot), "maxdd_0.25%": q(dd25), "maxdd_1%": q(dd1),
            "p_minus5_first": float((hit == -1).mean()), "p_plus5_first": float((hit == 1).mean())}


def demo(df: pd.DataFrame, risk: float, col: str = "R1", bar: str = "15min", shuffles: int = 200, seed: int = 15) -> dict:
    d = df[df["filled"]].copy()
    d["t_in"] = d["time"] + pd.Timedelta(bar)
    d = d.sort_values("t_in").reset_index(drop=True)
    rng = np.random.default_rng(seed)
    years = max((d["t_in"].max() - d["t_in"].min()).days / 365.25, 1e-9)
    res = []
    for k in range(shuffles):
        key = rng.random(len(d)) if k else np.arange(len(d))
        o = d.assign(_k=key).sort_values(["t_in", "_k"])
        res.append(_walk(o, risk, col))
    base = res[0]
    tot = np.array([r["total%"] for r in res])
    dd = np.array([r["maxdd%"] for r in res])
    base.update({"trades/yr": base["taken"] / years, "total%_p5_p50_p95": [float(x) for x in np.percentile(tot, [5, 50, 95])],
                 "maxdd%_p5_p50_p95": [float(x) for x in np.percentile(dd, [5, 50, 95])],
                 "notional%_mean": float(100 * (risk / 100 / d["d_pct"]).mean())})
    return base


def _walk(o: pd.DataFrame, risk: float, col: str) -> dict:
    tin = o["t_in"].to_numpy()
    tout = o["x_time"].to_numpy()
    R = o[col].to_numpy()
    open_x: list = []  # exit times of open positions
    pnl_events: list = []  # (time, pnl) realized
    day_loss: dict = {}
    taken = skipped_risk = skipped_day = 0
    realized = []
    for i in range(len(o)):
        t = tin[i]
        # realize exits up to t
        still = []
        for x, p in open_x:
            if x <= t:
                realized.append((x, p))
                dkey = pd.Timestamp(x).floor("D")
                day_loss[dkey] = day_loss.get(dkey, 0.0) + p
            else:
                still.append((x, p))
        open_x = still
        if day_loss.get(pd.Timestamp(t).floor("D"), 0.0) <= -LIM["day"] / 100 * EQ0:
            skipped_day += 1
            continue
        if (len(open_x) + 1) * risk > LIM["open"]:
            skipped_risk += 1
            continue
        open_x.append((tout[i], R[i] * risk / 100 * EQ0))
        taken += 1
    realized += open_x
    realized.sort(key=lambda z: z[0])
    pn = np.array([p for _, p in realized]) if realized else np.zeros(1)
    eq = np.concatenate([[EQ0], EQ0 + np.cumsum(pn)])
    peak = np.maximum.accumulate(eq)
    ddp = (peak - eq) / peak
    halt_i = np.flatnonzero(ddp >= LIM["halt"] / 100)
    halt = str(pd.Timestamp(realized[halt_i[0] - 1][0]).date()) if len(halt_i) else None
    tot_halt = float(100 * (eq[halt_i[0]] / EQ0 - 1)) if len(halt_i) else float(100 * (eq[-1] / EQ0 - 1))
    return {"taken": taken, "skipped_open_risk": skipped_risk, "skipped_day_loss": skipped_day,
            "total%": float(100 * (eq[-1] / EQ0 - 1)), "maxdd%": float(100 * ddp.max()), "halt_date": halt,
            "total%_with_halt": tot_halt}


def _selfcheck() -> None:
    t = pd.date_range("2021-01-01", periods=6, freq="D", tz="UTC")
    df = pd.DataFrame({"time": t, "x_time": t + pd.Timedelta("2h"), "filled": True, "R1": [1, -1, 2, -1, 1, 1.0],
                       "d_pct": 0.01})
    r = demo(df, 1.0, shuffles=2)
    assert abs(r["total%"] - 3.0) < 1e-9 and r["taken"] == 6, r
    m = monte_carlo(df, draws=50)
    assert m["mean_R"][0] <= m["mean_R"][2]
    print("mc_demo self-check ok")


if __name__ == "__main__":
    _selfcheck()
