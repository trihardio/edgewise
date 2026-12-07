"""Compact tables from design.json (prints only; nothing written).

  .venv/bin/python -I scripts/research/crypto_round10/xs_portfolio/summarize.py [main|legs|gate|ctrl|year|prac]
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xs  # noqa: E402

d = json.loads((xs.OUT / "design.json").read_text())
what = sys.argv[1] if len(sys.argv) > 1 else "main"
f = lambda x: "-" if x is None else f"{x:.2f}"  # noqa: E731
for n, r in d.items():
    if n.startswith("_"):
        continue
    a, b = r["1x"], r["2x"]
    if what == "main":
        print(n[:44].ljust(44), "S", f(a["sharpe"]), f(b["sharpe"]), "Sd", f(a["sharpe_daily"]), "wk%", f(a["mean_week_pct"]),
              "tot", f(a["total_pct"]), f(b["total_pct"]), "dd", f(a["max_dd_pct"]), "h1", f(a["half1_pct"]),
              "h2", f(a["half2_pct"]), "PASS" if r["pass"] else "fail")
    elif what == "gate":
        print(n[:44].ljust(44), "".join("1" if v else "0" for v in r["gate"].values()), "-5w", f(a["without_best5w_total_pct"]),
              "-5%c", f(a["without_best5pct_coins_sum_pct"]), "px", f(a["sum_price_pct"]), "fund", f(a["sum_funding_pct"]),
              "cost", f(a["sum_cost_pct"]), "t", f(a["t_weeks"]))
    elif what == "ctrl":
        c = r["control"]
        print(n[:44].ljust(44), "rand p50/p95", f(c["random_sharpe_p50"]), f(c["random_sharpe_p95"]), "pct", f(c["real_pct_random"]),
              "anyweek p50/p95", f(c["anyweek_sharpe_p50"]), f(c["anyweek_sharpe_p95"]), "pct", f(c["real_pct_anyweek"]),
              "btc", f(a["corr_btc_week"]))
    elif what == "legs":
        for lab in ("long", "short"):
            L = r["legs"][lab]
            print(n[:36].ljust(36), lab[:1], "S", f(L["1x"]["sharpe"]), f(L["2x"]["sharpe"]), "tot", f(L["1x"]["total_pct"]),
                  f(L["2x"]["total_pct"]), "dd", f(L["1x"]["max_dd_pct"]), "h1", f(L["1x"]["half1_pct"]), "h2",
                  f(L["1x"]["half2_pct"]), "fund", f(L["1x"]["sum_funding_pct"]), "PASS" if all(L["gate"].values()) else "fail")
    elif what == "year":
        print(n[:44].ljust(44), " ".join(f"{y}:{v['ret_pct']:+.1f}/{v['sharpe']:+.2f}" for y, v in a["by_year"].items()))
    elif what == "prac":
        lg = a["legs"]
        print(n[:44].ljust(44), "pos", f(a["positions_avg"]), "turn", f(a["avg_turnover"]), "gross", f(a["avg_gross"]),
              "wwk", f(a["worst_week_pct"]), "wmo", f(a["worst_month_pct"]), "coins", a["coins"], "legs", lg["n"],
              "win", f(lg["win_rate"]), "be", f(lg["be_win_rate"]), "leg%", f(lg["mean_pct"]), "L", f(lg["long_mean_pct"]),
              "S", f(lg["short_mean_pct"]), "hold", f(lg["median_hold_days"]), "avgwin", f(lg["avg_win_pct"]))
