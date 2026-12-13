"""Round 14.5 C, task 3: odds of the paper forward test of V36, by week-clustered bootstrap of existing trades.
Reads out/plateau_*_trades.csv.gz (written by run_plateau.py) and round 14's fin_trades_V36.csv.
Run: ../../../../.venv/bin/python -I forward.py   ->  out/forward_table.csv, out/forward_table.md
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
W3 = HERE.parents[1] / "round14" / "w3_options" / "out"
SPLIT = pd.Timestamp("2023-01-01", tz="UTC")
N, MAXW, H2 = 20_000, 260, 100  # simulated tests, weeks drawn per test, longest horizon in trades (60 and 100 reported)
KILL_R, KILL_N, PROMO = -5.0, 30, 0.15


def weekly(trades: pd.DataFrame, first: str, last: str) -> np.ndarray:
    """(weeks, 2) array of trade R by Friday, columns BTC, ETH; NaN = no trade (F2 off or skipped)."""
    fr = pd.date_range(first, last, freq="7D", tz="UTC")
    a = np.full((len(fr), 2), np.nan)
    d = (trades.entry.dt.normalize() - fr[0]).dt.days // 7
    for coin, col in (("BTC", 0), ("ETH", 1)):
        g = trades[trades.coin == coin]
        assert g.entry.dt.normalize().is_unique
        a[d[g.index].to_numpy(), col] = g.R.to_numpy()
    assert int(np.sum(~np.isnan(a))) == len(trades)
    return a


def draws(W: int, n: int, m: int, mode: str, rng) -> np.ndarray:
    if mode == "iid":
        return rng.integers(0, W, (n, m))
    if mode == "block8":  # 8 consecutive Fridays at a time (F2 on/off runs and crash weeks stay together)
        s = rng.integers(0, W - 7, (n, -(-m // 8)))
        return (s[:, :, None] + np.arange(8)).reshape(n, -1)[:, :m]
    if mode == "nested":  # parameter uncertainty: each test draws its own history first, then its future from it
        hist = rng.integers(0, W, (n, W))
        return np.take_along_axis(hist, rng.integers(0, W, (n, m)), 1)
    raise ValueError(mode)


def forward(wk: np.ndarray, mode: str, seed: int, n: int = N, m: int = MAXW) -> dict:
    rng = np.random.default_rng(seed)
    idx = draws(len(wk), n, m, mode, rng)
    vals = wk[idx].reshape(n, -1)
    order = np.argsort(np.isnan(vals), axis=1, kind="stable")  # real trades first, in time order
    seq = np.take_along_axis(vals, order, 1)[:, :H2]
    wkno = order[:, :H2] // 2 + 1  # week number in which the k-th trade was entered
    ok = ~np.isnan(seq)
    assert ok[:, H2 - 1].mean() > 0.999, "too few trades in the weeks drawn"
    cum = np.cumsum(np.nan_to_num(seq, nan=0.0), axis=1)
    k = np.arange(1, H2 + 1)
    kill5 = (cum <= KILL_R) & ok
    killavg = (k >= KILL_N) & (cum / k < 0) & ok
    promo = (k >= KILL_N) & (cum / k >= PROMO) & ok
    # horizon 30: the -5R stop any time up to trade 30, then the test at trade 30
    k5_30 = kill5[:, :KILL_N].any(1)
    avg30 = cum[:, KILL_N - 1] / KILL_N
    p_k5 = k5_30.mean()
    p_kavg = (~k5_30 & (avg30 < 0)).mean()
    p_pro = (~k5_30 & (avg30 >= PROMO)).mean()
    p_run = (~k5_30 & (avg30 >= 0) & (avg30 < PROMO)).mean()
    # horizon 60: first event at any trade (stop at -5R any time, avg < 0 or avg >= 0.15 from trade 30 on)
    big = H2 + 1
    f_kill = np.where((kill5 | killavg).any(1), np.argmax(kill5 | killavg, 1), big)
    f_pro = np.where(promo.any(1), np.argmax(promo, 1), big)
    hz = {}
    for h in (60, 100):  # first event within h trades; the config rule reads "30+ closed trades", so it is checked at every trade
        ek, ep = (f_kill < f_pro) & (f_kill < h), (f_pro < f_kill) & (f_pro < h)
        hz.update({f"P_stop_by_{h}": ek.mean(), f"P_promo_by_{h}": ep.mean(), f"P_running_at_{h}": (~ek & ~ep).mean(),
                   f"weeks_to_{h}_med": float(np.percentile(wkno[:, h - 1], 50))})
    wk30 = wkno[:, KILL_N - 1]
    q = lambda x, p: float(np.percentile(x, p))  # noqa: E731
    tot = cum[:, KILL_N - 1]
    return {"P_stop_-5R_by_30": p_k5, "P_stop_avg<0_at_30": p_kavg, "P_stopped_30": p_k5 + p_kavg, "P_promo_at_30": p_pro,
            "P_running_at_30": p_run, "weeks_to_30_med": q(wk30, 50), "weeks_to_30_p5": q(wk30, 5), "weeks_to_30_p95": q(wk30, 95),
            "R30_p5": q(tot, 5), "R30_p50": q(tot, 50), "R30_p95": q(tot, 95), "avg30_p50": q(avg30, 50),
            **hz}


def selftest() -> None:
    """Deterministic sources: constant R must give a certain outcome."""
    for r, key, want in ((0.2, "P_promo_at_30", 1.0), (-1.0, "P_stop_-5R_by_30", 1.0), (0.05, "P_running_at_30", 1.0),
                         (-0.01, "P_stop_avg<0_at_30", 1.0)):
        wk = np.full((50, 2), r)
        res = forward(wk, "iid", 1, n=500)
        assert res[key] == want, (r, key, res[key])
    wk = np.full((50, 2), np.nan)
    wk[::2, 0] = 0.1  # one trade every second week: 30th trade in week 59
    assert forward(wk, "block8", 2, n=300)["weeks_to_30_med"] > 50


def main() -> None:
    selftest()
    f = pd.read_csv(W3 / "fin_trades_V36.csv", parse_dates=["entry", "exit"])
    s1 = f[(f.entry >= SPLIT)].reset_index(drop=True)
    m = pd.read_csv(OUT / "plateau_m_trades.csv.gz", parse_dates=["entry", "exit"])
    p = pd.read_csv(OUT / "plateau_p_trades.csv.gz", parse_dates=["entry", "exit"])
    base = lambda d, v: d[(d.ds == 0.30) & (d.dw == 0.10) & (d["var"] == v) & d.pct_ok].reset_index(drop=True)  # noqa: E731
    mv = {v: base(m, v) for v in ("base", "x2", "combo")}
    mv = {k: x[x.entry >= SPLIT].reset_index(drop=True) for k, x in mv.items()}
    pv = {v: base(p, v) for v in ("base", "x2")}
    assert len(mv["base"]) == len(s1) == 167 and abs(mv["base"].R.mean() - s1.R.mean()) < 1e-9, "round 14 V36 not reproduced"
    srcs = {
        "S1 engine M validation 2023-2026, 1x costs": weekly(s1, "2023-01-06", "2026-12-04"),
        "S2 engine P prints 2024-11..2026-12, 1x costs": weekly(pv["base"], "2024-11-22", "2026-12-04"),
        "S3 engine M validation, 2x costs": weekly(mv["x2"], "2023-01-06", "2026-12-04"),
        "S4 engine M validation, combo fee (E1)": weekly(mv["combo"], "2023-01-06", "2026-12-04"),
        "S5 engine P prints, 2x costs": weekly(pv["x2"], "2024-11-22", "2026-12-04"),
    }
    rows, desc = [], []
    for si, (name, wk) in enumerate(srcs.items()):
        tr = wk[~np.isnan(wk)]
        sums = np.nansum(wk, 1)
        cnt = (~np.isnan(wk)).sum(1)
        rng = np.random.default_rng(99)
        bi = rng.integers(0, len(wk), (5000, len(wk)))
        bm = sums[bi].sum(1) / cnt[bi].sum(1)
        desc.append({"source": name, "fridays": len(wk), "trades": len(tr), "trades_per_week": round(len(tr) / len(wk), 3),
                     "meanR": round(tr.mean(), 4), "sd": round(tr.std(ddof=1), 3), "win%": round(100 * (tr > 0).mean(), 1),
                     "boot_p5": round(float(np.percentile(bm, 5)), 4), "boot_p95": round(float(np.percentile(bm, 95)), 4),
                     "worst": round(tr.min(), 3)})
        for mi, mode in enumerate(("iid", "block8", "nested")):
            rows.append({"source": name, "mode": mode, **forward(wk, mode, 1000 * si + mi)})
    pd.DataFrame(desc).to_csv(OUT / "forward_sources.csv", index=False)
    r = pd.DataFrame(rows)
    r.to_csv(OUT / "forward_table.csv", index=False)
    pd.set_option("display.width", 250)
    print(pd.DataFrame(desc).to_string(index=False))
    c = ["source", "mode", "P_stop_-5R_by_30", "P_stop_avg<0_at_30", "P_promo_at_30", "P_running_at_30", "weeks_to_30_med"]
    print(r[c].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
