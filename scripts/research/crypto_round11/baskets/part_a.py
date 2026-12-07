"""Part A: the replication look on round 10's weekly funding tilt (A1 = P1-7d-top30, A2 = P1+P2 equal risk).

Steps (one run, one look):
  1. design context with the liquidation model (design data only), written to design_results.json["part_a"];
  2. frozen-A1.json and frozen-A2.json (rule, pass rule, reason, design numbers) and their looks.json entries,
     written BEFORE any holdout row is read; refuses to run if either frozen file exists (the one look was taken);
  3. the holdout (rebalances 2024-07-01..2026-10-26, from cash, signals built from 2020 on the full panel):
     1x and 2x with liquidation, the no-liquidation twin, without the ten best coins, 200 random baskets.
Writes holdout-A1.json, holdout-A2.json.

  .venv/bin/python -I scripts/research/crypto_round11/baskets/part_a.py --i-am-sure
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

xs = lib.xs
R10 = lib.ROOT / "data" / "results" / "research" / "crypto_round10" / "xs_portfolio"
DESIGN10 = json.loads((R10 / "design.json").read_text())
COMB = "P1+P2 equal risk (P1-3d-top30 + P2-7d-top30)"
VERS = {"A1": "P1-7d-top30", "A2": COMB}
KEEP = ("weeks", "sharpe", "sharpe_daily", "mean_week_pct", "t_weeks", "total_pct", "cagr_pct", "max_dd_pct",
        "worst_week_pct", "best_week_pct", "worst_month_pct", "win_weeks", "pf_weeks", "avg_gross", "avg_turnover",
        "sum_price_pct", "sum_funding_pct", "sum_cost_pct", "by_year", "best_coins", "coins")
PASS_RULE = {"sharpe_1x_ge_1.0": "weekly Sharpe at 1x >= 1.0", "sharpe_2x_ge_0.5": "weekly Sharpe at 2x >= 0.5",
             "max_dd_ge_-25": "max drawdown at 1x no deeper than -25%",
             "sharpe_without_10_best_ge_0.5": "Sharpe at 1x >= 0.5 with the ten best coins (by net contribution in "
                                              "the holdout run) removed from every universe",
             "positive_years_ge_60pct": "a positive calendar year in >= 60% of years (2024 H2, 2025, 2026 to Oct)",
             "t_ge_2.5": "t >= 2.5 on the weekly returns"}


def book(D, reb, name):
    spec = DESIGN10[name]["spec"]
    if "sleeves" in spec:
        a, b = spec["sleeves"]
        return xs.equal_risk(D, reb, xs.targets(D, reb, DESIGN10[a]["spec"])[0], xs.targets(D, reb, DESIGN10[b]["spec"])[0])[0]
    return xs.targets(D, reb, spec)[0]


def random_book(D, reb, name, rng):
    """round 10 run_design.random_W: same universe pools, same leg sizes, random coins (sleeves for the combined)."""
    def rw(spec):
        pools = xs.targets(D, reb, spec)[1]
        nl = spec["top"] // 3 if spec["kind"] == "P1" else spec["top"] // 5
        W = np.zeros((len(reb), D.M))
        for i, cols in enumerate(pools):
            if len(cols) < 2 * nl:
                continue
            pick = rng.choice(cols, 2 * nl, replace=False)
            W[i, pick[:nl]] = 0.5 / nl
            W[i, pick[nl:]] = -0.5 / nl
        return W
    spec = DESIGN10[name]["spec"]
    if "sleeves" in spec:
        a, b = spec["sleeves"]
        return xs.equal_risk(D, reb, rw(DESIGN10[a]["spec"]), rw(DESIGN10[b]["spec"]))[0]
    return rw(spec)


def pick(m: dict) -> dict:
    out = {k: m[k] for k in KEEP if k in m}
    pf = m.get("sum_price_pct", 0) + m.get("sum_funding_pct", 0)
    out["funding_share_of_gross"] = round(m["sum_funding_pct"] / pf, 3) if "sum_funding_pct" in m and pf else None
    return out


def design_context(D) -> dict:
    reb = D.mondays(lib.FIRST_REB, lib.CUT)
    res = {}
    for v, name in VERS.items():
        W = book(D, reb, name)
        r1 = lib.simulate(D, reb, W, 1.0, track=True)
        r2 = lib.simulate(D, reb, W, 2.0)
        m1, m2 = xs.metrics(D, r1), xs.metrics(D, r2)
        top = lib.best_coins(D, r1, 10)
        D2 = lib.without(D, top)
        mex = xs.metrics(D2, lib.simulate(D2, reb, book(D2, reb, name), 1.0))
        res[v] = {"name": name, "liquidation": "on", "1x": pick(m1), "2x": {k: m2[k] for k in ("sharpe", "total_pct", "max_dd_pct")},
                  "without_10_best": {"coins": [D.syms[c] for c in top], "sharpe": mex["sharpe"], "total_pct": mex["total_pct"]},
                  "liq": lib.liq_summary(D, r1),
                  "no_liq_1x_sharpe": DESIGN10[name]["1x"]["sharpe"], "no_liq_2x_sharpe": DESIGN10[name]["2x"]["sharpe"]}
        res[v]["gate"] = lib.basket_gate(m1, m2, mex["sharpe"])
        res[v]["pass"] = all(res[v]["gate"].values())
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--i-am-sure", action="store_true")
    if not ap.parse_args().i_am_sure:
        raise SystemExit("--i-am-sure missing")
    for v in VERS:
        if (lib.OUT / f"frozen-{v}.json").exists():
            raise SystemExit(f"frozen-{v}.json exists: the one look was taken")
    # 1. design context (design data only)
    Dd = lib.load(lib.CUT)
    ctx = design_context(Dd)
    f = lib.OUT / "design_results.json"
    dr = json.loads(f.read_text()) if f.exists() else {}
    dr["part_a"] = ctx
    f.write_text(json.dumps(dr, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    print({v: (round(c["1x"]["sharpe"], 3), round(c["2x"]["sharpe"], 3), round(c["without_10_best"]["sharpe"], 3), c["liq"]["n"]) for v, c in ctx.items()}, flush=True)
    # 2. frozen files and looks.json, before any holdout row is read
    looks = json.loads((lib.OUT / "looks.json").read_text())
    for v, name in VERS.items():
        fr = {"version": v, "round10_name": name, "spec": DESIGN10[name]["spec"],
              "sleeve_specs": {s: DESIGN10[s]["spec"] for s in DESIGN10[name]["spec"].get("sleeves", [])},
              "rule_source": "crypto_round10/xs_portfolio/predeclared.md + design.json spec, unchanged",
              "added": "protocol liquidation of short legs at +100% of the last rebalance fill (lib.simulate)",
              "reason": "protocol replication look: round 10's window after 2024-06 is unread for this rule; published "
                        "sources disagree (OOS Sharpe 1.13 for a funding tilt vs carry decayed to 1.9% and negative after liquidations)",
              "window": "rebalances 2024-07-01..2026-10-26, marked to the 2026-10-31 close, from cash",
              "design_round10_no_liq": {"1x": DESIGN10[name]["1x"]["sharpe"], "2x": DESIGN10[name]["2x"]["sharpe"]},
              "design_with_liq": {"1x": ctx[v]["1x"]["sharpe"], "2x": ctx[v]["2x"]["sharpe"],
                                  "without_10_best": ctx[v]["without_10_best"]["sharpe"]},
              "holdout_pass_rule": PASS_RULE, "predeclared_sha256": looks["predeclared_sha256"],
              "frozen_utc": datetime.now(timezone.utc).isoformat()}
        p = lib.OUT / f"frozen-{v}.json"
        p.write_text(json.dumps(fr, indent=1))
        looks["looks"].append({"version": v, "frozen_file": p.name, "frozen_sha256": lib.sha256(p),
                               "kind": "replication look (Part A)", "utc": fr["frozen_utc"]})
    (lib.OUT / "looks.json").write_text(json.dumps(looks, indent=1))
    # 3. the holdout look
    lib.build_full()
    D = lib.load(lib.FULL_END)
    reb = D.mondays(lib.FIRST_REB, lib.FULL_END)
    dmask = D.days[reb] < lib.CUT
    h = ~dmask
    for v, name in VERS.items():
        W = book(D, reb, name)
        nd = int(dmask.sum())                                          # design weeks on the full panel (round 10 check),
        Wd = np.vstack([W[:nd], np.zeros((1, D.M))])                   # flat at the first holdout Monday open
        rep = xs.simulate(D, reb[:nd + 1], Wd, 1.0)
        rep["wr"] = rep["wr"][:-1]
        r1 = lib.simulate(D, reb[h], W[h], 1.0, track=True)
        r2 = lib.simulate(D, reb[h], W[h], 2.0, track=True)
        r0 = lib.simulate(D, reb[h], W[h], 1.0, track=True, liq=False)
        m1, m2, m0 = xs.metrics(D, r1), xs.metrics(D, r2), xs.metrics(D, r0)
        top = lib.best_coins(D, r1, 10)
        D2 = lib.without(D, top)
        W2 = book(D2, reb, name)
        e1 = xs.metrics(D2, lib.simulate(D2, reb[h], W2[h], 1.0, track=True))
        e2 = xs.metrics(D2, lib.simulate(D2, reb[h], W2[h], 2.0))
        rng = np.random.default_rng(7)
        rs = np.array([xs.sharpe_w(lib.simulate(D, reb[h], random_book(D, reb, name, rng)[h], 1.0)["wr"]) for _ in range(200)])
        out = {"version": v, "round10_name": name, "holdout_from": str(D.days[reb[h][0]].date()),
               "last_rebalance": str(D.days[reb[-1]].date()), "last_day": str(D.days[-1].date()),
               "design_sharpe_rerun_full_panel_no_liq": xs.sharpe_w(rep["wr"]),
               "design_sharpe_round10": DESIGN10[name]["1x"]["sharpe"],
               "1x": pick(m1), "2x": pick(m2), "no_liquidation_twin_1x": pick(m0),
               "liq_1x": lib.liq_summary(D, r1), "liq_2x_n": len(r2["liq"]),
               "without_10_best": {"coins": [D.syms[c] for c in top], "1x": pick(e1),
                                   "2x": {k: e2[k] for k in ("sharpe", "total_pct", "max_dd_pct")}},
               "random_baskets_200": {"p50": float(np.median(rs)), "p95": float(np.percentile(rs, 95)),
                                      "real_pct": float((rs < m1["sharpe"]).mean() * 100)},
               "legs_as_trades_1x": m1.get("legs"), "positions_avg": m1.get("positions_avg")}
        out["checks"] = lib.basket_gate(m1, m2, e1["sharpe"], holdout=True)
        out["pass"] = all(out["checks"].values())
        lib.dump(out, f"holdout-{v}.json")
        print(v, json.dumps({k: out[k] for k in ("checks", "pass")}), round(m1["sharpe"], 3), round(m2["sharpe"], 3),
              round(e1["sharpe"], 3), round(m1["t_weeks"], 2), flush=True)


if __name__ == "__main__":
    main()
