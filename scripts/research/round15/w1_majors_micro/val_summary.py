"""Compact print of out/validation.json for the report."""
import json

import lib

for r in json.loads((lib.OUT / "validation.json").read_text()):
    s, s2, c = r["s1"], r["s2"], r["cells"]
    print(r["v"]["id"], "n", s["n"], "days", s["days"], "win", round(s["win"], 3), "bewin", round(s["be_win"], 3),
          "mR", round(s["meanR"], 3), "2x", round(s2["meanR"], 3), "pf", round(s["pf"], 2), "net%", round(s["net_pct"], 3),
          "boot5", round(s["boot5"], 3), "noTop10d", round(s["noTop10d"], 3), "BTC", round(s["by_sym"].get("BTC", 9), 3),
          "ETH", round(s["by_sym"].get("ETH", 9), 3), "peryr", round(s["per_year"]), "why", s["why"])
    print("  yr", {k: (v["n"], v["meanR"]) for k, v in c["year"].items()}, "reg", {k: (v["n"], v["meanR"]) for k, v in c["regime"].items()},
          "fast", {k: (v["n"], v["meanR"]) for k, v in c["fast"].items()})
    print("  ctrl a", [round(x, 3) for x in r["ctrl_a_mean_p95"]], "ctrl b", [round(x, 3) for x in r["ctrl_b_mean_p95"]],
          "fails", [k for k, x in r["check"].items() if k not in ("PASS", "years") and not x])
    for k in ("mc_design", "mc_validation"):
        m = r[k]
        print("  ", k, "meanR", m["meanR_5_50_95"], "totR", m["totalR_5_50_95"], "dd0.25", m["maxDD_pct_0.25_5_50_95"],
              "dd1", m["maxDD_pct_1_5_50_95"], "P-5", round(m["P(-5R before +5R)"], 3), "P+5", round(m["P(+5R before -5R)"], 3))
    for k, d in r["demo"].items():
        print("  ", k, {kk: d[kk] for kk in ("trades", "total_pct", "max_dd_pct", "trades_per_year", "drawdown_halt_15pct_hit",
                                             "share_trades_leverage_gt_3x") if kk in d}, d.get("max_dd_pct_sameday_shuffle_p5_worst", ""))
