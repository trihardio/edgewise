"""Self-test of the walker and the account simulator, every expected number computed by hand below.

  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/selftest.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

T = pd.date_range("2024-01-01", periods=4, freq="D", tz="UTC")
K = lib.Costs(fee=0.0005, slip=0.001)
E = 100 * (1 - 0.001)                   # 99.9 short entry after slippage
FEE_IN = E * 0.0005                     # 0.04995


def close(a: float, b: float, tol: float = 1e-9) -> None:
    assert abs(a - b) < tol, (a, b)


def trade_stop_with_funding() -> dict:
    """Short at 100 open, stop 10 away (109.9). Day 0 funding settlements +0.0001 and -0.0003 (net paid 0.0002 x open
    100 = 0.02). Day 1 high 111 hits the stop: buy back 109.9 x 1.001."""
    o, h, lo, c = map(np.array, ([100, 99, 98, 98], [101, 111, 99, 99], [98, 97, 97, 97], [99, 105, 98, 98]))
    fund = pd.Series([0.0001, -0.0003], index=[T[0], T[0] + pd.Timedelta(hours=8)])
    w = lib.walk(T, o, h, lo, c, 0, 10.0, K, fund, real_funding=True)
    fill = 109.9 * 1.001
    pnl = -(fill - E) - FEE_IN - fill * 0.0005 - 0.02
    close(w["r"], pnl / 10)                                             # -1.023485495
    close(w["marks"][0], (-(99 - E) - FEE_IN - 0.02) / 10)              # 0.083005
    close(w["fund_pct"], 100 * -0.02 / E)
    assert w["reason"] == "stop" and w["exit_i"] == 1 and w["overshoot"] == 0.0
    # 2x paid funding: the paid 0.02 doubles
    w2 = lib.walk(T, o, h, lo, c, 0, 10.0, lib.Costs(0.0005, 0.001, paid_mult=2.0), fund, real_funding=True)
    close(w2["r"], (pnl - 0.02) / 10)
    return w


def trade_gap() -> None:
    """Day 1 opens at 112, above the 109.9 stop: fills at the open."""
    o, h, lo, c = map(np.array, ([100, 112, 98, 98], [101, 113, 99, 99], [98, 108, 97, 97], [99, 110, 98, 98]))
    w = lib.walk(T, o, h, lo, c, 0, 10.0, K)
    fill = 112 * 1.001
    close(w["r"], (-(fill - E) - FEE_IN - fill * 0.0005) / 10)          # -1.2338006
    assert w["reason"] == "stop_gap"
    close(w["overshoot"], (112 - 109.9) / 109.9)
    # the same day on 1h bars: the 09:00 hour opens at 111 above the stop, so the hourly fill is 111, not the stop
    o2, h2, lo2, c2 = map(np.array, ([100, 99, 98, 98], [101, 113, 99, 99], [98, 97, 97, 97], [99, 110, 98, 98]))
    hourly = {1: (np.array([99, 100, 111]), np.array([100, 101, 113]), np.array([97, 99, 108]))}
    wd = lib.walk(T, o2, h2, lo2, c2, 0, 10.0, K)
    wh = lib.walk(T, o2, h2, lo2, c2, 0, 10.0, K, hourly=hourly)
    close(wd["r"], (-(109.9 * 1.001 - E) - FEE_IN - 109.9 * 1.001 * 0.0005) / 10)
    close(wh["r"], (-(111 * 1.001 - E) - FEE_IN - 111 * 1.001 * 0.0005) / 10)
    assert wh["reason"] == "stop_gap" and wd["reason"] == "stop"


def trade_partial_breakeven() -> dict:
    """Day 0 low 88 passes 1R (89.9): half off at 89.9. Day 1 the stop sits at break-even 99.9 x (1 - 0.001 - 0.002)
    = 99.6003 and the high 100 takes it. Flat engine funding 0.01% per 8 h on the half closed at day 1 (24 h)."""
    o, h, lo, c = map(np.array, ([100, 95, 98, 98], [101, 100, 99, 99], [88, 94, 97, 97], [90, 96, 98, 98]))
    k = lib.Costs(0.0005, 0.001, flat8h=0.01)
    w = lib.walk(T, o, h, lo, c, 0, 10.0, k)
    p1 = 89.9 * 1.001
    got1 = (E - p1) * 0.5 - p1 * 0.5 * 0.0005                          # partial on day 0, held 0 h: no funding
    be = E * (1 - 0.001 - 0.002)
    p2 = be * 1.001
    flat = E * 0.5 * 0.01 / 100 * 24 / 8
    pnl = (E - p2) * 0.5 - FEE_IN - p2 * 0.5 * 0.0005 - flat + got1
    close(w["exit_stop"], be)
    close(w["r"], pnl / 10)                                             # +0.4929604...
    close(w["marks"][0], ((E - 90) * 0.5 + got1 - FEE_IN) / 10)
    assert w["partial"] and w["reason"] == "stop" and w["notl"] == [0.5 * 90 / E, 0.0]
    return w


def two_trade_account(wa: dict, wb: dict) -> None:
    """2% risk, 100,000 start. Trade A (marks from trade_partial_breakeven, stop 10% of 100) opens day 0 and closes
    day 1; trade B (trade_stop_with_funding) opens day 2, sized on day 1's close, and closes day 3. A third trade with
    a 5% stop is capped at 20% notional: risk 20% x 5% = 1%."""
    days = pd.date_range("2024-01-01", periods=6, freq="D", tz="UTC")
    tr = pd.DataFrame([
        {"coin": "A", "rule": "LDS", "entry_day": days[0], "marks": wa["marks"], "notl": wa["notl"], "stop_pct": 0.10, "cap": 0.2},
        {"coin": "B", "rule": "LDS", "entry_day": days[2], "marks": wb["marks"], "notl": wb["notl"], "stop_pct": 0.10, "cap": 0.2},
        {"coin": "C", "rule": "LDS", "entry_day": days[4], "marks": [-1.0], "notl": [0.0], "stop_pct": 0.05, "cap": 0.2},
    ])
    acc = lib.account(tr, days, 2.0)
    e = acc["equity"].to_numpy()
    close(e[0], 100_000 + 2000 * wa["marks"][0], 1e-6)
    e1 = 100_000 * (1 + 0.02 * wa["r"])
    close(e[1], e1, 1e-6)
    close(e[2], e1 + 0.02 * e1 * wb["marks"][0], 1e-6)
    e3 = e1 * (1 + 0.02 * wb["r"])
    close(e[3], e3, 1e-6)
    close(e[4], e3 * (1 - 0.01), 1e-6)                                  # capped: 1% risk, R -1
    assert acc["capped"] == 1 and acc["taken"] == 3
    close(acc["notional_pct"][0], 100 * (2000 / 0.10) * wa["notl"][0] / e[0], 1e-9)
    close(acc["notional_entry_pct"][0], 20.0, 1e-9)                    # 2,000 risk / 10% stop = 20,000 at the open
    close(acc["open_risk_entry_pct"][2], 100 * 0.02 * e1 / e1, 1e-9)
    # same-day gap stress: day 0, trade A open (mark m0, stop 10%): loss to stop + 10% overshoot = (m0 + 1 + 0.1 x 1.1 / 0.1)R
    g = lib.account(tr, days, 2.0, gap_g=0.1)
    close(g["gap_stress_pct"][0], 100 * 2000 * (wa["marks"][0] + 1 + 1.1) / e[0], 1e-9)
    # one position a coin: a second trade on coin A while A is open is skipped
    tr2 = pd.concat([tr, pd.DataFrame([{"coin": "A", "rule": "DNS", "entry_day": days[1], "marks": [0.5],
                                        "notl": [0.0], "stop_pct": 0.1, "cap": 0.5}])], ignore_index=True)
    assert lib.account(tr2, days, 2.0)["skipped_coin"] == 1
    s = lib.stats(acc)
    close(s["final_pct"], round(100 * (e[-1] / 100_000 - 1), 2))


def block_mc() -> None:
    """Week-block Monte Carlo: one sample week holding one trade at 1% risk that marks +0.5R on day 0 and closes +1R on
    day 1. Every drawn week is that week, each sized on the equity before it, so after 10 weeks the equity is 1.01^10
    and it never falls (drawdown 0). A held final P&L must stay after the bundle's last day."""
    import analyze as A

    P = np.zeros((1, 10))
    P[0, 0], P[0, 1:] = 0.005, 0.01
    eq = A.mc_block(P, weeks=10, runs=3, seed=1)
    close(float(eq[0, 1]), 1.005)
    close(float(eq[0, 7]), 1.01)                         # day 6 close, before week 1
    close(float(eq[0, 8]), 1.01 + 1.01 * 0.005)
    assert np.allclose(eq[:, -1], 1.01 ** 10) and A.mc_figures(eq)["dd95_pct"] == 0.0
    days = pd.date_range("2024-01-01", periods=14, freq="D", tz="UTC")   # 2024-01-01 is a Monday
    tr = pd.DataFrame([{"rule": "LDS", "entry_day": days[2], "marks": [0.5, 1.0], "stop_pct": 0.02, "cap": 0.2}])
    B = A.bundles(tr, days[0], days[-1], 0.01, True, {"LDS": -0.25})
    assert B.shape[0] == 2 and np.allclose(B[0, :5], [0, 0, 0.004 * 0.5, 0.004 * 0.75, 0.004 * 0.75])  # capped: 20% x 2%


if __name__ == "__main__":
    wb = trade_stop_with_funding()
    trade_gap()
    wa = trade_partial_breakeven()
    two_trade_account(wa, wb)
    block_mc()
    print("selftest OK: walker (stop, gap, hourly gap, partial, break-even, flat and real funding, 2x paid funding) "
          "and account (2% compounding, cap, one position a coin), week-block Monte Carlo")
