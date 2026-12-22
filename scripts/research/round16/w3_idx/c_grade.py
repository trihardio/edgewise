"""Official grade (src/edgewise/backtest/grade.py, `grade_result`, stock-clustered robustness) for the Part C finalists,
with gates from config/risk.yaml -> backtest_gates computed here: OOS = validation 2018-26, IS = design.
max_drawdown = the demo account's median drawdown (1% risk, 1x); MC dd95 = the day-clustered bootstrap's 5th
percentile drawdown in R at 1% a trade (no portfolio limits, so harsher than the account).

  .venv/bin/python scripts/research/round16/w3_idx/c_grade.py C2-5,C2-5+R2,C2-1
"""
from __future__ import annotations

import json
import sys

import yaml

import c_analyze as A
import w3common as K
from edgewise.backtest import grade as gr


def main(vs: list[str]) -> None:
    gates_cfg = yaml.safe_load((K.ROOT / "config/risk.yaml").read_text(encoding="utf-8"))["backtest_gates"]
    fin = json.loads((K.OUT / "c_final.json").read_text())
    des = json.loads((K.OUT / "c_design.json").read_text())
    t = A.load()
    out = {}
    for v in vs:
        f, d = fin[v], des[v]
        x = t[(t["version"] == v) & (t["period"] == "validation") & (t["kind"] == "REAL") & (t["k"] == 1.0)]
        stock_r = {s: g["r"].tolist() for s, g in x.groupby("sym")}
        dd = f["demo_0.01_1x"]["dd"]
        mc_dd = -f["mc"]["maxddR_p5_p50"][0]
        ratio = f["mean"] / d["mean"] if d["mean"] > 0 else 0
        gates = {"min_trades": {"pass": f["n"] >= gates_cfg["min_trades"], "value": f["n"], "threshold": gates_cfg["min_trades"]},
                 "min_profit_factor": {"pass": f["pf"] >= gates_cfg["min_profit_factor"], "value": f["pf"], "threshold": gates_cfg["min_profit_factor"]},
                 "max_drawdown_pct": {"pass": abs(dd) <= gates_cfg["max_drawdown_pct"], "value": dd, "threshold": gates_cfg["max_drawdown_pct"]},
                 "min_expectancy_r": {"pass": f["mean"] >= gates_cfg["min_expectancy_r"], "value": f["mean"], "threshold": gates_cfg["min_expectancy_r"]},
                 "min_oos_to_is_ratio": {"pass": ratio >= gates_cfg["min_oos_to_is_ratio"], "value": round(ratio, 2), "threshold": gates_cfg["min_oos_to_is_ratio"]},
                 "must_survive_2x_costs": {"pass": f["mean_2x"] > 0, "value": f["mean_2x"], "threshold": 0},
                 "monte_carlo_dd95_max_pct": {"pass": mc_dd <= gates_cfg["monte_carlo_dd95_max_pct"], "value": mc_dd, "threshold": gates_cfg["monte_carlo_dd95_max_pct"]}}
        full = {"batch": True, "mode": "swing", "stock_r": stock_r, "gates": gates,
                "summary": {"pooled_avg_win_pct": float(x.loc[x["pct"] > 0, "pct"].mean())},
                "stats": {"oos": {"expectancy_r": f["mean"], "profit_factor": f["pf"], "max_drawdown_pct": dd, "trades": f["n"]},
                          "x2": {"expectancy_r": f["mean_2x"]}, "is": {"expectancy_r": d["mean"]}}}
        g = gr.grade_result(full, "swing")
        out[v] = {"gates": {k: (g_["pass"], g_["value"]) for k, g_ in gates.items()}, "grade": g["grade"], "score": g["score"],
                  "reasons": g["reasons"], "clustered": gr.clustered(stock_r)}
        print(v, g["grade"], g["score"], [k for k, g_ in gates.items() if not g_["pass"]], out[v]["clustered"])
    (K.OUT / "c_grade.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1].split(","))
