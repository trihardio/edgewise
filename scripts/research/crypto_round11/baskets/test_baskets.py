"""Self-test for the baskets family (run before any holdout read).

1. Synthetic, by hand: a long and a short with fees, funding (paid, received, missing) and a liquidation of the short
   at +100% of its fill; liq=False must equal round 10's xs.simulate on the same data.
2. Design data: simulate(liq=False) equals xs.simulate for both Part A books, and round 10's design numbers are
   reproduced (Sharpe 1x and 2x from design.json; the ten best coins and the Sharpe without them from coin_check.json).
3. Leak: P1-7d-top30 handed 1 day of future funding scores higher than the honest book (liquidation on).
4. Listing age spot checks and weekly marks against per-rebalance returns for a weekly book.

  .venv/bin/python -I scripts/research/crypto_round11/baskets/test_baskets.py
"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

xs = lib.xs
R10 = lib.ROOT / "data" / "results" / "research" / "crypto_round10" / "xs_portfolio"


def synthetic() -> None:
    N = 17
    OA = np.full(N, 100.0)
    CA = np.full(N, 100.0)
    OB = np.full(N, 50.0)
    CB = np.full(N, 50.0)
    HB = np.full(N, 50.0)
    OB[7], CB[7], HB[7] = 50.0, 60.0, 60.0
    OB[8], CB[8], HB[8] = 60.0, 80.0, 85.0
    OB[9], CB[9], HB[9] = 80.0, 90.0, 101.0                     # high 101 >= 2 x 50: liquidated at 100
    OB[10:], CB[10:], HB[10:] = 90.0, 90.0, 90.0
    FB = np.full(N, np.nan)
    FB[7], FB[8], FB[9] = 0.002, -0.003, 0.004
    O = np.column_stack([OA, OB])
    C = np.column_stack([CA, CB])
    F = np.column_stack([np.full(N, 0.001), FB])
    cost = np.array([0.0007, 0.0015])
    D = xs.Data(arrays={"O": O, "C": C, "F": F, "QV": np.ones((N, 2)), "cost": cost})
    D.H = np.column_stack([CA, HB])
    reb = np.array([7, 14])
    W = np.array([[0.5, -0.5], [0.5, 0.0]])
    run = lib.simulate(D, reb, W, 1.0, track=True)

    E = 1.0 - (0.5 * 0.0007 + 0.5 * 0.0015)
    efill = E
    qa, qb = 0.5 / 100, -0.5 / 50
    E += qb * (60 - 50) - 0.001 * 0.5 + 0.002 * 0.5              # day 7: B -0.1; A pays; B (short) receives
    E += qb * (80 - 60) - 0.001 * 0.5 + (-0.003) * 0.6            # day 8: B pays 0.3% on 0.6 notional
    e_before9 = E
    E += qb * (100 - 80) - 0.001 * 0.5                            # day 9: liquidated at 100, the 0.4% receipt dropped
    E -= abs(qb * 100) * 0.0015                                    # exit cost at the liquidation price
    for _ in range(10, 14):
        E -= 0.001 * 0.5                                           # A alone pays funding
    e_open1 = E
    assert abs(run["wr"][0] - (e_open1 - 1)) < 1e-12, (run["wr"][0], e_open1 - 1)
    na = 0.5 * E
    E -= abs(na - qa * 100) * 0.0007
    for _ in range(14, 17):
        E -= 0.001 * na                                            # notional = q x open = na
    assert abs(run["eq"][16] - E) < 1e-12, (run["eq"][16], E)
    assert len(run["liq"]) == 1 and run["liq"][0][:2] == (9, 1), run["liq"]
    assert abs(run["liq"][0][2] - 0.5 / efill) < 1e-12 and abs(run["liq"][0][3] - 0.5 / e_before9) < 1e-12
    # liq=False is round 10's simulator
    a = lib.simulate(D, reb, W, 1.0, liq=False)
    b = xs.simulate(D, reb, W, 1.0)
    assert np.allclose(a["eq"], b["eq"], rtol=0, atol=1e-13, equal_nan=True) and not a["liq"]
    a2, b2 = lib.simulate(D, reb, W, 2.0, liq=False), xs.simulate(D, reb, W, 2.0)
    assert np.allclose(a2["eq"], b2["eq"], rtol=0, atol=1e-13, equal_nan=True)
    print("synthetic ok: liquidation by hand, liq=False == xs.simulate")


def design_reproduction() -> dict:
    D = lib.load(lib.CUT)
    reb = D.mondays(lib.FIRST_REB, lib.CUT)
    assert len(reb) == 230
    design = json.loads((R10 / "design.json").read_text())
    cc = json.loads((R10 / "coin_check.json").read_text())
    comb = "P1+P2 equal risk (P1-3d-top30 + P2-7d-top30)"
    assert design[comb]["spec"] == {"sleeves": ["P1-3d-top30", "P2-7d-top30"]}
    out = {}

    def book(Dx, name):
        if name == comb:
            a, b = design[name]["spec"]["sleeves"]
            return xs.equal_risk(Dx, reb, xs.targets(Dx, reb, design[a]["spec"])[0], xs.targets(Dx, reb, design[b]["spec"])[0])[0]
        return xs.targets(Dx, reb, design[name]["spec"])[0]

    for name in ("P1-7d-top30", comb):
        W = book(D, name)
        mine = lib.simulate(D, reb, W, 1.0, track=True, liq=False)
        ref = xs.simulate(D, reb, W, 1.0)
        assert np.allclose(mine["eq"], ref["eq"], rtol=0, atol=1e-12, equal_nan=True)
        m1 = xs.metrics(D, mine)
        m2 = xs.metrics(D, lib.simulate(D, reb, W, 2.0, liq=False))
        assert abs(m1["sharpe"] - design[name]["1x"]["sharpe"]) < 1e-9, (name, m1["sharpe"])
        assert abs(m2["sharpe"] - design[name]["2x"]["sharpe"]) < 1e-9, (name, m2["sharpe"])
        top = lib.best_coins(D, mine, 10)
        names = [D.syms[c] for c in top]
        assert names == cc[name]["excluded_coins"], (names, cc[name]["excluded_coins"])
        D2 = lib.without(D, top)
        s_ex = xs.metrics(D2, lib.simulate(D2, reb, book(D2, name), 1.0, liq=False))["sharpe"]
        assert abs(s_ex - cc[name]["rerun_without_them_1x"]["sharpe"]) < 1e-3, (s_ex, cc[name]["rerun_without_them_1x"])
        out[name] = {"sharpe_1x": round(m1["sharpe"], 4), "sharpe_2x": round(m2["sharpe"], 4),
                     "round10_1x": design[name]["1x"]["sharpe"], "round10_2x": design[name]["2x"]["sharpe"],
                     "without_10_best_sharpe": round(s_ex, 4),
                     "round10_without_10_best": cc[name]["rerun_without_them_1x"]["sharpe"], "ten_best": names}
        # weekly marks vs per-rebalance returns on a weekly book
        wk = lib.weekly(D, mine)
        assert len(wk["wr"]) == len(mine["wr"])
        out[name]["sharpe_weekly_marks"] = round(xs.sharpe_w(wk["wr"]), 4)
        assert abs(out[name]["sharpe_weekly_marks"] - m1["sharpe"]) < 0.05
    # leak: 1 day of future funding must score higher (liquidation on)
    v = design["P1-7d-top30"]["spec"]
    s = {lk: xs.sharpe_w(lib.simulate(D, reb, xs.targets(D, reb, v, leak=lk)[0])["wr"]) for lk in (0, 1)}
    assert s[1] > s[0], s
    out["leak_P1-7d-top30_liq"] = {"honest": round(s[0], 3), "leak_1d": round(s[1], 3)}
    # listing age spot checks
    first = lib.first_day(D)
    day = lambda x: int(np.datetime64(x, "D").astype(np.int64))  # noqa: E731
    assert first[D.syms.index("ETHUSDT")] == day("2017-08-17")     # spot archive start
    assert first[D.syms.index("SOLUSDT")] == day("2020-08-11")     # spot listing day
    print(json.dumps(out))
    return out


if __name__ == "__main__":
    synthetic()
    r = design_reproduction()
    lib.dump(r, "test_reproduction.json")
    print("all ok")
