"""Part B design run (rebalances before 2024-07-01): the 10 pre-declared dilution-book versions, their single legs,
the no-liquidation twins, the ten-best-coins re-runs, the random controls and the leak check.

Rules: data/results/research/crypto_round11/baskets/predeclared.md (written and hashed before this ran).
Writes design_results.json["part_b"] and weekly_design_b.csv.

  .venv/bin/python -I scripts/research/crypto_round11/baskets/run_b.py
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

xs = lib.xs
BASE = {
    "B1-W": {"kind": "btc_vs_alts", "n": 50, "freq": "W"},
    "B1-M": {"kind": "btc_vs_alts", "n": 50, "freq": "M"},
    "B2-W": {"kind": "btc_vs_alts", "n": 50, "freq": "W", "beta": True},
    "B2-M": {"kind": "btc_vs_alts", "n": 50, "freq": "M", "beta": True},
    "B3-W": {"kind": "age_spread", "n": 100, "freq": "W", "min_leg": 5},
    "B3-M": {"kind": "age_spread", "n": 100, "freq": "M", "min_leg": 5},
    "B4-W": {"kind": "btc_vs_young", "n": 100, "freq": "W", "min_leg": 5},
    "B4-M": {"kind": "btc_vs_young", "n": 100, "freq": "M", "min_leg": 5},
}
DRAWS, SEED = 200, 7
KEEP = ("weeks", "sharpe", "t_weeks", "mean_week_pct", "total_pct", "cagr_pct", "max_dd_pct", "worst_week_pct",
        "worst_month_pct", "win_weeks", "pf_weeks", "avg_gross", "sum_price_pct", "sum_funding_pct", "sum_cost_pct",
        "by_year", "positions_avg", "coins", "best_coins")


def wm(D, run) -> dict:
    """xs.metrics on weekly marks."""
    return xs.metrics(D, lib.weekly(D, run))


def short(m: dict) -> dict:
    return {k: m[k] for k in KEEP if k in m}


def years_of(D, reb) -> float:
    return (D.days[-1] - D.days[int(reb[0])]).days / 365.25


def evaluate(D, reb, W, rebuild, first, spec_name: str) -> dict:
    """rebuild(Dx) -> traded weights on data Dx (for the ten-best re-run)."""
    r1 = lib.simulate(D, reb, W, 1.0, track=True)
    r2 = lib.simulate(D, reb, W, 2.0, track=True)
    r0 = lib.simulate(D, reb, W, 1.0, liq=False)
    m1, m2, m0 = wm(D, r1), wm(D, r2), wm(D, r0)
    top = lib.best_coins(D, r1, 10, exclude=(D.btc,))
    D2 = lib.without(D, top)
    W2 = rebuild(D2)
    e1 = wm(D2, lib.simulate(D2, reb, W2, 1.0, track=True))
    e2 = wm(D2, lib.simulate(D2, reb, W2, 2.0))
    spacing = float(np.median(np.diff(reb))) if len(reb) > 1 else 7.0
    nz = np.abs(W[W != 0])
    res = {"name": spec_name, "rebalances": int(len(reb)), "1x": short(m1),
           "2x": {k: m2[k] for k in ("sharpe", "t_weeks", "total_pct", "max_dd_pct", "by_year")},
           "no_liquidation_twin_1x": {k: m0[k] for k in ("sharpe", "total_pct", "max_dd_pct", "worst_week_pct")},
           "liq_1x": lib.liq_summary(D, r1), "liq_2x_n": len(r2["liq"]),
           "without_10_best": {"coins": [D.syms[c] for c in top], "sharpe_1x": e1["sharpe"], "total_pct": e1["total_pct"],
                               "max_dd_pct": e1["max_dd_pct"], "sharpe_2x": e2["sharpe"],
                               "by_year": {y: v["ret_pct"] for y, v in e1["by_year"].items()}},
           "legs_as_trades": m1.get("legs"), "median_hold_days": xs.median_hold(r1["wn"]) * spacing,
           "turnover_per_year": float(r1["turn"].sum() / years_of(D, reb)),
           "turnover_per_rebalance": float(r1["turn"][1:].mean()) if len(reb) > 1 else None,
           "smallest_leg_at_100k_usdt": float(nz.min() * 100_000) if len(nz) else None,
           "median_positions": float(np.median((W != 0).sum(axis=1)))}
    res["gate"] = lib.basket_gate(m1, m2, e1["sharpe"])
    res["pass"] = all(res["gate"].values())
    gw = (m1["sum_price_pct"] + m1["sum_funding_pct"])
    res["funding_share_of_gross"] = round(m1["sum_funding_pct"] / gw, 3) if gw else None
    return res, r1, r2


def legs(D, reb, W, post=None) -> dict:
    out = {}
    for side, lab in ((1, "long"), (-1, "short")):
        L = xs.leg(W, side)
        if post is not None:
            L = post(L)
        a1 = lib.simulate(D, reb, L, 1.0, track=True)
        a2 = lib.simulate(D, reb, L, 2.0)
        l1, l2 = wm(D, a1), wm(D, a2)
        out[lab] = {"1x": {k: l1[k] for k in ("sharpe", "total_pct", "cagr_pct", "max_dd_pct", "worst_month_pct",
                                              "sum_price_pct", "sum_funding_pct", "sum_cost_pct")},
                    "2x_sharpe": l2["sharpe"], "by_year_1x": {y: v["ret_pct"] for y, v in l1["by_year"].items()},
                    "liq": lib.liq_summary(D, a1) if lab == "short" else None}
    return out


def anyperiod(D, reb, W, rng) -> np.ndarray:
    Wp = W[rng.permutation(len(reb))]
    ok = np.isfinite(D.O[reb]) & np.isfinite(D.C[reb - 1])
    return np.where(ok, Wp, 0.0)


def controls(D, reb, W, rand_W, post, real: float) -> dict:
    rng = np.random.default_rng(SEED)
    rs = np.array([xs.sharpe_w(lib.weekly(D, lib.simulate(D, reb, post(rand_W(rng)), 1.0))["wr"]) for _ in range(DRAWS)])
    rng = np.random.default_rng(SEED)
    aw = np.array([xs.sharpe_w(lib.weekly(D, lib.simulate(D, reb, anyperiod(D, reb, W, rng), 1.0))["wr"]) for _ in range(DRAWS)])
    return {"random_cohort_sharpe_p50": float(np.median(rs)), "random_cohort_sharpe_p95": float(np.percentile(rs, 95)),
            "real_pct_random_cohort": float((rs < real).mean() * 100),
            "anyperiod_sharpe_p50": float(np.median(aw)), "anyperiod_sharpe_p95": float(np.percentile(aw, 95)),
            "real_pct_anyperiod": float((aw < real).mean() * 100), "flag_below_p95_random": bool(real < np.percentile(rs, 95))}


def gate_mask(D, reb, leak: int = 0) -> np.ndarray:
    return np.array([lib.squeeze_on(D, int(t), leak=leak) for t in reb])


def main() -> None:
    t0 = time.time()
    D = lib.load(lib.CUT)
    first = lib.first_day(D)
    assert D.days.max() < lib.CUT
    out, frames, Ws, rebs, infos = {}, {}, {}, {}, {}
    ident = lambda W: W  # noqa: E731
    for name, spec in BASE.items():
        reb = lib.rebalances(D, spec["freq"], lib.FIRST_REB, lib.CUT)
        W, info = lib.weights_b(D, reb, spec, first)
        Ws[name], rebs[name], infos[name] = W, reb, info
        res, r1, r2 = evaluate(D, reb, W, lambda Dx, reb=reb, spec=spec: lib.weights_b(Dx, reb, spec, first)[0], first, name)
        res["spec"] = spec
        res["cohorts"] = {"median_long": float(np.median(info["n_long"])), "median_short": float(np.median(info["n_short"])),
                          "rebalances_aside": info["aside"],
                          "beta_median": float(np.median(info["beta"])) if info["beta"] else None}
        res["legs"] = legs(D, reb, W)
        if spec["kind"] != "btc_vs_alts":
            res["control"] = controls(D, reb, W, lambda rng, reb=reb, spec=spec: lib.weights_b(D, reb, spec, first, rng)[0],
                                      ident, res["1x"]["sharpe"])
        out[name] = res
        frames[f"{name}|1x"] = lib.weekly(D, r1)["wr"]
        frames[f"{name}|2x"] = lib.weekly(D, r2)["wr"]
        print(name, round(res["1x"]["sharpe"], 2), round(res["2x"]["sharpe"], 2),
              round(res["without_10_best"]["sharpe_1x"], 2), round(res["1x"]["max_dd_pct"], 1), res["pass"],
              f"{time.time() - t0:.0f}s", flush=True)
    # B5: VM overlay on the best of B3/B4 by design Sharpe at 1x
    b5 = max(("B3-W", "B3-M", "B4-W", "B4-M"), key=lambda n: out[n]["1x"]["sharpe"])
    reb, spec = rebs[b5], BASE[b5]
    post = lambda W, reb=reb: lib.vol_scale(D, reb, W)[0]  # noqa: E731
    Wv, s = lib.vol_scale(D, reb, Ws[b5])
    res, r1, r2 = evaluate(D, reb, Wv, lambda Dx: lib.vol_scale(Dx, reb, lib.weights_b(Dx, reb, spec, first)[0])[0], first, f"B5 = VM({b5})")
    res["spec"] = {"overlay_of": b5}
    res["avg_scale"] = float(s.mean())
    res["legs"] = legs(D, reb, Ws[b5], post)
    res["control"] = controls(D, reb, Wv, lambda rng: lib.weights_b(D, reb, spec, first, rng)[0], post, res["1x"]["sharpe"])
    out["B5"] = res
    frames["B5|1x"], frames["B5|2x"] = lib.weekly(D, r1)["wr"], lib.weekly(D, r2)["wr"]
    print("B5", b5, round(res["1x"]["sharpe"], 2), round(res["2x"]["sharpe"], 2), res["pass"], f"{time.time() - t0:.0f}s", flush=True)
    # B6: squeeze guard on the best of B3-W, B3-M
    b6 = max(("B3-W", "B3-M"), key=lambda n: out[n]["1x"]["sharpe"])
    reb, spec = rebs[b6], BASE[b6]
    g = gate_mask(D, reb)
    guard = lambda W, g=g: np.where(g[:, None], 0.0, W)  # noqa: E731
    Wg = guard(Ws[b6])
    res, r1, r2 = evaluate(D, reb, Wg, lambda Dx: np.where(gate_mask(Dx, reb)[:, None], 0.0, lib.weights_b(Dx, reb, spec, first)[0]),
                           first, f"B6 = guard({b6})")
    res["spec"] = {"guard_of": b6, "index": "top-50 alts / BTC, 50-day average"}
    res["share_aside_by_guard"] = float(g.mean())
    res["legs"] = legs(D, reb, Ws[b6], guard)
    res["control"] = controls(D, reb, Wg, lambda rng: lib.weights_b(D, reb, spec, first, rng)[0], guard, res["1x"]["sharpe"])
    leak = {}
    for lk in (1, 7):
        gl = gate_mask(D, reb, leak=lk)
        leak[f"leak_{lk}d"] = xs.sharpe_w(lib.weekly(D, lib.simulate(D, reb, np.where(gl[:, None], 0.0, Ws[b6]), 1.0))["wr"])
    leak["honest"] = res["1x"]["sharpe"]
    leak["leak_scores_higher"] = bool(min(leak["leak_1d"], leak["leak_7d"]) > leak["honest"])
    res["leak_check"] = leak
    out["B6"] = res
    frames["B6|1x"], frames["B6|2x"] = lib.weekly(D, r1)["wr"], lib.weekly(D, r2)["wr"]
    print("B6", b6, round(res["1x"]["sharpe"], 2), round(res["2x"]["sharpe"], 2), res["pass"], leak, f"{time.time() - t0:.0f}s", flush=True)
    # benchmark: BTC perp alone, long, weekly (context)
    reb = rebs["B1-W"]
    Wb = np.zeros((len(reb), D.M))
    Wb[:, D.btc] = 1.0
    mb = wm(D, lib.simulate(D, reb, Wb, 1.0))
    out["_benchmark_btc_long_1x"] = {k: mb[k] for k in ("sharpe", "total_pct", "max_dd_pct")} | {"by_year": {y: v["ret_pct"] for y, v in mb["by_year"].items()}}
    out["_meta"] = {"b5_base": b5, "b6_base": b6, "versions_counted": 10, "draws": DRAWS, "seed": SEED,
                    "first": str(D.days[rebs["B1-W"][0]].date()), "last_weekly": str(D.days[rebs["B1-W"][-1]].date()),
                    "seconds": round(time.time() - t0)}
    f = lib.OUT / "design_results.json"
    dr = json.loads(f.read_text()) if f.exists() else {}
    dr["part_b"] = out
    f.write_text(json.dumps(dr, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    n = max(len(v) for v in frames.values())
    pd.DataFrame({k: np.pad(v, (0, n - len(v)), constant_values=np.nan) for k, v in frames.items()},
                 index=D.days[D.mondays(lib.FIRST_REB, lib.CUT)][:n]).to_csv(lib.OUT / "weekly_design_b.csv")


if __name__ == "__main__":
    main()
