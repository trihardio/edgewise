"""Design run (rebalances before 2024-07-01): the 12 pre-declared versions, their single legs, and the controls.

Versions and every rule: data/results/research/crypto_round10/xs_portfolio/predeclared.md (written before this ran).
Writes design.json, weekly_design.csv (weekly net returns at 1x and 2x per version and leg).

  .venv/bin/python -I scripts/research/crypto_round10/xs_portfolio/run_design.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xs  # noqa: E402

BASE = {
    "P1-7d-top30": {"kind": "P1", "top": 30, "days": 7},
    "P1-3d-top30": {"kind": "P1", "top": 30, "days": 3},
    "P1-14d-top30": {"kind": "P1", "top": 30, "days": 14},
    "P1-7d-top50": {"kind": "P1", "top": 50, "days": 7},
    "P2-14d-top30": {"kind": "P2", "top": 30, "days": 14},
    "P2-14d-top50": {"kind": "P2", "top": 50, "days": 14},
    "P2-7d-top30": {"kind": "P2", "top": 30, "days": 7},
    "P2-28d-top30": {"kind": "P2", "top": 30, "days": 28},
    "P2-14d-skip1-top30": {"kind": "P2", "top": 30, "days": 14, "skip": 1},
}
DRAWS, SEED = 200, 7
KEEP = ("sharpe", "sharpe_daily", "mean_week_pct", "t_weeks", "total_pct", "cagr_pct", "max_dd_pct", "half1_pct",
        "half2_pct", "worst_week_pct", "worst_month_pct", "without_best5w_total_pct", "avg_gross", "avg_turnover")


def n_leg(v: dict) -> int:
    return v["top"] // 3 if v["kind"] == "P1" else v["top"] // 5


def random_W(D, pools, nl, rng) -> np.ndarray:
    W = np.zeros((len(pools), D.M))
    for i, cols in enumerate(pools):
        if len(cols) < 2 * nl:
            continue
        pick = rng.choice(cols, 2 * nl, replace=False)
        W[i, pick[:nl]] = 0.5 / nl
        W[i, pick[nl:]] = -0.5 / nl
    return W


def anyweek_W(D, reb, W, rng) -> np.ndarray:
    Wp = W[rng.permutation(len(reb))]
    ok = np.isfinite(D.O[reb]) & np.isfinite(D.C[reb - 1])
    return np.where(ok, Wp, 0.0)


def pct_rank(x: float, a: np.ndarray) -> float:
    return float((a < x).mean() * 100)


def evaluate(D, reb, name, W, post, rand_W, extra=None) -> tuple[dict, pd.DataFrame]:
    """post: unscaled weights -> traded weights (identity, or the vol overlay). rand_W(rng) -> unscaled random W."""
    Wf = post(W)
    r1 = xs.simulate(D, reb, Wf, 1.0, track=True)
    r2 = xs.simulate(D, reb, Wf, 2.0, track=True)
    m1, m2 = xs.metrics(D, r1), xs.metrics(D, r2)
    btc = D.syms.index("BTCUSDT")
    bw = np.append(D.O[reb[1:], btc], D.C[-1, btc]) / D.O[reb, btc] - 1
    m1["corr_btc_week"] = float(np.corrcoef(r1["wr"], bw)[0, 1])
    res = {"name": name, "1x": m1, "2x": {k: m2[k] for k in KEEP + ("sum_price_pct", "sum_funding_pct", "sum_cost_pct")},
           "gate": xs.gate(m1, m2)}
    res["pass"] = all(res["gate"].values())
    weekly = {f"{name}|1x": r1["wr"], f"{name}|2x": r2["wr"]}
    res["legs"] = {}
    for side, lab in ((1, "long"), (-1, "short")):
        WL = post(xs.leg(W, side)) if extra is None else xs.leg(Wf, side)
        a1 = xs.simulate(D, reb, WL, 1.0, track=True)
        a2 = xs.simulate(D, reb, WL, 2.0)
        l1, l2 = xs.metrics(D, a1), xs.metrics(D, a2)
        res["legs"][lab] = {"1x": {k: l1[k] for k in KEEP + ("sum_price_pct", "sum_funding_pct", "sum_cost_pct")},
                            "2x": {k: l2[k] for k in KEEP}, "gate": xs.gate(l1, l2),
                            "by_year_1x": l1["by_year"], "legs": l1["legs"]}
        weekly[f"{name}|{lab}|1x"], weekly[f"{name}|{lab}|2x"] = a1["wr"], a2["wr"]
    rng = np.random.default_rng(SEED)
    rs = np.array([xs.sharpe_w(xs.simulate(D, reb, post(rand_W(rng)), 1.0)["wr"]) for _ in range(DRAWS)])
    rng = np.random.default_rng(SEED)
    aw = np.array([xs.sharpe_w(xs.simulate(D, reb, anyweek_W(D, reb, Wf, rng), 1.0)["wr"]) for _ in range(DRAWS)])
    res["control"] = {"random_sharpe_p50": float(np.median(rs)), "random_sharpe_p95": float(np.percentile(rs, 95)),
                      "real_pct_random": pct_rank(m1["sharpe"], rs),
                      "anyweek_sharpe_p50": float(np.median(aw)), "anyweek_sharpe_p95": float(np.percentile(aw, 95)),
                      "real_pct_anyweek": pct_rank(m1["sharpe"], aw)}
    if extra:
        res.update(extra)
    return res, pd.DataFrame(weekly, index=D.days[reb])


def main() -> None:
    t0 = time.time()
    D = xs.Data()
    reb = D.mondays(xs.FIRST_REB, xs.CUT)
    assert D.days[reb[-1]] < xs.CUT and D.days.max() < xs.CUT
    ident = lambda W: W  # noqa: E731
    out, frames, Ws, pools = {}, [], {}, {}
    for name, v in BASE.items():
        W, pl = xs.targets(D, reb, v)
        Ws[name], pools[name] = W, pl
        nl = n_leg(v)
        res, wf = evaluate(D, reb, name, W, ident, lambda rng, pl=pl, nl=nl: random_W(D, pl, nl, rng),
                           None)
        res["spec"] = v
        res["n_leg"] = nl
        out[name] = res
        frames.append(wf)
        print(name, round(res["1x"]["sharpe"], 2), round(res["2x"]["sharpe"], 2), res["pass"],
              f"{time.time() - t0:.0f}s", flush=True)
    best1 = max((n for n in BASE if n.startswith("P1")), key=lambda n: out[n]["1x"]["sharpe"])
    best2 = max((n for n in BASE if n.startswith("P2")), key=lambda n: out[n]["1x"]["sharpe"])
    for best in (best1, best2):
        v = BASE[best]
        nl = n_leg(v)
        post = lambda W: xs.vol_scale(D, reb, W)[0]  # noqa: E731
        _, s = xs.vol_scale(D, reb, Ws[best])
        res, wf = evaluate(D, reb, f"VM({best})", Ws[best], post,
                           lambda rng, pl=pools[best], nl=nl: random_W(D, pl, nl, rng),
                           None)
        res["spec"] = {"overlay_of": best}
        res["avg_scale"] = float(s.mean())
        out[res["name"]] = res
        frames.append(wf)
        print(res["name"], round(res["1x"]["sharpe"], 2), round(res["2x"]["sharpe"], 2), res["pass"],
              f"{time.time() - t0:.0f}s", flush=True)
    Wc, a = xs.equal_risk(D, reb, Ws[best1], Ws[best2])
    n1, n2 = n_leg(BASE[best1]), n_leg(BASE[best2])

    def rand_comb(rng):
        return xs.equal_risk(D, reb, random_W(D, pools[best1], n1, rng), random_W(D, pools[best2], n2, rng))[0]

    name = f"P1+P2 equal risk ({best1} + {best2})"
    res, wf = evaluate(D, reb, name, Wc, ident, rand_comb, {"avg_weight_p1": float(a.mean())})
    res["spec"] = {"sleeves": [best1, best2]}
    out[name] = res
    frames.append(wf)
    print(name, round(res["1x"]["sharpe"], 2), round(res["2x"]["sharpe"], 2), res["pass"], f"{time.time() - t0:.0f}s")
    out["_meta"] = {"rebalances": int(len(reb)), "first": str(D.days[reb[0]].date()), "last": str(D.days[reb[-1]].date()),
                    "best_p1": best1, "best_p2": best2, "versions_counted": 12, "legs_evaluated": 24,
                    "control_draws": DRAWS, "seed": SEED, "seconds": round(time.time() - t0)}
    xs.dump(out, "design.json")
    pd.concat(frames, axis=1).to_csv(xs.OUT / "weekly_design.csv")


if __name__ == "__main__":
    main()
