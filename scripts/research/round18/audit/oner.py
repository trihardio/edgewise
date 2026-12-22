"""The 1R question: mean R beside trades and total R a year and account return, for every strategy with a saved graded test
(the tests behind vault/40-Backtests). Writes one_r.csv. Costs are the ones each saved test ran with."""
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
H = Path(__file__).resolve().parent; REPO = H / "cache/repo"; sys.path.insert(0, str(REPO / "src_orig"))
import pandas as pd
from edgewise.backtest import batch, grade
rows = []; best = {}
for g in grade.strategy_grades():
    rid = g["results"][0]["id"]; j = batch.get_job(rid) if batch.JOB_ID_RE.fullmatch(rid) else None
    r = {"slug": g["slug"], "grade": g["grade"]}
    if j:
        o, d = j["detail"]["stats"]["oos"], j["detail"].get("demo") or {}
        t = batch.get_trades(rid)["trades"]; y = (max(x["exit_time"] for x in t) - min(x["entry_time"] for x in t)) / 86400 / 365.25
        wins = [x["r"] for x in t if x["r"] > 0]
        r |= {"years": y, "n": o["trades"], "mean_r": o["expectancy_r"], "median_r": o["median_r"], "win_pct": o["win_rate_pct"], "avg_win_r": o["avg_win_r"], "bars": o.get("avg_bars"),
              "taken_yr": d.get("taken", 0) / y, "ret_yr_pct": 100 * ((1 + (d.get("return_pct") or 0) / 100) ** (1 / y) - 1) if y >= .5 else None, "dd_closed": d.get("max_drawdown_pct")}
    else:
        import json
        f = json.loads((REPO / "data/results/api" / f"{rid}.json").read_text()); o = f["stats"]["oos"]
        t = [x for x in f["trades"] if x["entry_time"] >= f["cut"]]; y = (t[-1]["exit_time"] - t[0]["entry_time"]) / 86400 / 365.25
        r |= {"years": y, "n": o["trades"], "mean_r": o["expectancy_r"], "median_r": pd.Series([x["r"] for x in t]).median(), "win_pct": o["win_rate_pct"], "avg_win_r": o["avg_win_r"], "bars": o["avg_bars_held"],
              "taken_yr": o["trades"] / y, "ret_yr_pct": 100 * ((1 + o["return_pct"] / 100) ** (1 / y) - 1), "dd_closed": o["max_drawdown_pct"]}
    r["trades_yr"] = r["n"] / r["years"]; r["total_r_yr"] = r["mean_r"] * r["trades_yr"]; r["account_r_yr"] = r["mean_r"] * r["taken_yr"]
    rows.append(r)
d = pd.DataFrame(rows).sort_values("mean_r", ascending=False).round(2)
d = d[["slug", "grade", "n", "years", "mean_r", "median_r", "win_pct", "avg_win_r", "bars", "trades_yr", "total_r_yr", "taken_yr", "account_r_yr", "ret_yr_pct", "dd_closed"]]
d.to_csv(H / "one_r.csv", index=False); print(d.to_string(index=False)); print(d[["mean_r", "total_r_yr", "account_r_yr", "ret_yr_pct"]].corr("spearman").round(2).to_string())
