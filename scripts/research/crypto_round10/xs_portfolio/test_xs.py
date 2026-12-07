"""Hand-built check of xs.simulate, plus the leak test on design data.

  .venv/bin/python -I scripts/research/crypto_round10/xs_portfolio/test_xs.py
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xs  # noqa: E402


def synthetic() -> None:
    N = 17
    CA = np.full(N, 100.0)
    CA[7:14] = 102 + 2 * np.arange(7)                 # 102 .. 114 on days 7..13
    CA[14:] = 110.0
    OA = np.concatenate([[100.0], CA[:-1]])            # open = previous close
    OB = np.full(N, 50.0)
    CB = np.full(N, 50.0)
    CB[14] = 52.0
    OB[16] = CB[16] = np.nan                           # B stops trading on day 16 (no bar)
    O = np.column_stack([OA, OB])
    C = np.column_stack([CA, CB])
    F = np.column_stack([np.full(N, 0.001), np.full(N, np.nan)])
    D = xs.Data(arrays={"O": O, "C": C, "F": F, "QV": np.ones((N, 2)), "cost": np.array([0.0015, 0.0007])})
    reb = np.array([7, 14])
    W = np.array([[0.5, -0.5], [-0.5, 0.5]])
    run = xs.simulate(D, reb, W, 1.0, track=True)

    # by hand, plain scalars
    E = 1.0 - (0.5 * 0.0015 + 0.5 * 0.0007)
    qa, qb = 0.5 / 100, -0.5 / 50
    for d in range(7, 14):
        E += qa * (CA[d] - OA[d]) - 0.001 * qa * OA[d] - abs(qb * 50) * 0.0003
    e_open1 = E                                        # day 14 open: A opens at 114 = close of day 13, B at 50
    assert abs(run["wr"][0] - (e_open1 - 1)) < 1e-12, (run["wr"][0], e_open1 - 1)
    na, nb = -0.5 * E, 0.5 * E
    cost = abs(na - qa * 114) * 0.0015 + abs(nb - qb * 50) * 0.0007
    E -= cost
    qa, qb = na / 114, nb / 50
    E += qa * (CA[14] - 114) + qb * (CB[14] - 50)                       # day 14 open -> close
    E += 0.001 * abs(qa) * 114 - abs(qb) * 50 * 0.0003                    # short A receives, B default against
    E += qa * (CA[15] - CA[14]) + qb * (CB[15] - CB[14])                  # day 15
    E += 0.001 * abs(qa) * OA[15] - abs(qb) * OB[15] * 0.0003
    E -= abs(qb * CB[15]) * 0.0007                                         # day 16: B has no bar, closed at day 15 close
    E += qa * (CA[16] - CA[15]) + 0.001 * abs(qa) * OA[16]
    assert abs(run["eq"][16] - E) < 1e-12, (run["eq"][16], E)
    assert abs(run["wr"][1] - (E / e_open1 - 1)) < 1e-12
    # contributions add up to the equity path (approximately: return units)
    tot = run["cp"].sum() + run["cf"].sum() - run["cc"].sum()
    assert abs(tot - np.log(E)) < 2e-3, (tot, np.log(E))
    # 2x costs: paid funding and fees doubled, received funding unchanged
    run2 = xs.simulate(D, reb, W, 2.0)
    assert run2["eq"][16] < run["eq"][16]
    assert xs.median_hold(np.array([[1], [1], [0], [1], [-1], [-1]], float)) == 2.0   # runs 2, 1, 2
    print("synthetic ok", round(run["wr"][0], 6), round(run["wr"][1], 6))


def leak() -> dict:
    D = xs.Data()
    reb = D.mondays(xs.FIRST_REB, xs.CUT)
    v = {"kind": "P2", "top": 30, "days": 14}
    res = {}
    for lk in (0, 1, 7):
        W, _ = xs.targets(D, reb, v, leak=lk)
        res[f"P2-14d-top30 leak {lk}d"] = round(xs.sharpe_w(xs.simulate(D, reb, W)["wr"]), 2)
    v = {"kind": "P1", "top": 30, "days": 7}
    for lk in (0, 1, 7):
        W, _ = xs.targets(D, reb, v, leak=lk)
        res[f"P1-7d-top30 leak {lk}d"] = round(xs.sharpe_w(xs.simulate(D, reb, W)["wr"]), 2)
    return res


if __name__ == "__main__":
    synthetic()
    r = leak()
    xs.dump(r, "leak_test.json")
    print(r)
