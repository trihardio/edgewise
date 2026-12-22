"""Regrade with every patch in: runs made with run_batch.py --src src, one out-of-sample date, 2x costs read out of sample, month cap.
Writes final_<stage>.csv (saved grade, rerun today without patches, with patches)."""
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
H = Path(__file__).resolve().parent; STAGE = sys.argv[1] if len(sys.argv) > 1 else "src"  # src | src_dd | src_mc
import analyze as A                      # helpers (imports the original package)
for m in [m for m in sys.modules if m.startswith("edgewise")]: del sys.modules[m]
sys.path.insert(0, str(H / "cache/repo" / STAGE))
import numpy as np, pandas as pd
from edgewise.backtest import batch, grade, metrics
A.batch, A.grade, A.metrics = batch, grade, metrics
base = pd.read_csv(H / "regrade.csv").set_index(["slug", "tag"]); out = []
for f in sorted((H / "cache/runs").glob("*_src*.parquet")):
    slug, tag = f.stem.split("__"); df = pd.read_parquet(f); sym = df.symbol.iloc[0]; mk = batch.market_of(sym)
    mode = "intraday" if "intraday" in slug else "swing"; tf = df.tf.iloc[0]
    s, e = ("2024-12-08", "2026-11-28") if mode == "intraday" else ("2018-01-01", "2026-11-27") if mk == "crypto" else ("2009-01-01" if mk == "idx" and "foreign" not in slug else "2018-01-01", "2026-11-28")
    cut = metrics.common_cut(s, e, 0.3); rows, ps = A.pools(df, cut)
    if STAGE != "src":  # the marks run_one would have saved
        for sy, v in ps.items():
            c = A.closes(sy, tf, s, e); q = df[(df.symbol == sy) & (df.x == 1) & (df.entry_time >= pd.Timestamp(cut, tz="UTC"))]
            v["trades"] = batch.trade_records(q.assign(reason=q.reason.astype(str)), sy, None, c)
    for v in ps.values(): v["x2_oos"] = v.pop("x2o")
    info, tr, _ = batch.detail(rows, ps, mode, mk, 1.0, 100 if mk == "idx" else 1)
    if not tr: continue
    sr, mr = {}, {}
    for t in tr:
        sr.setdefault(t["symbol"], []).append(t["r"]); mr.setdefault(str(pd.Timestamp(t["entry_time"], unit="s"))[:7], []).append(t["r"])
    w = [t["pct"] for t in tr if t["pct"] > 0]; o = info["stats"]["oos"]
    g = grade.grade_result({"batch": True, "mode": mode, "gates": info["gates"], "verdict": info["verdict"], "stock_r": sr, "month_r": mr, "summary": {"pooled_avg_win_pct": np.mean(w) if w else None},
                            "stats": {"oos": o, "is": info["stats"]["is"], "x2": {"expectancy_r": info["stats"]["x2_expectancy_r"]}}})
    b = base.loc[(slug, tag.replace("_src", ""))]; sv = base.loc[(slug, "bps10_old")] if (slug, "bps10_old") in base.index else base.loc[(slug, "bps10_2024-12-08")] if (slug, "bps10_2024-12-08") in base.index else b
    m = [A.mtm(tr, tf, s, e, mk, 0 if mk == "crypto" else 100 if mk == "idx" else 1, k) for k in range(5)]
    y = (max(t["exit_time"] for t in tr) - min(t["entry_time"] for t in tr)) / 86400 / 365.25; ret = float(np.median([x[0] for x in m]))
    out.append({"slug": slug, "saved_n": sv["n"], "saved_exp": sv.exp, "saved": sv.grade, "today": b.grade, "patched": g["grade"], "score": g["score"], "n": o["trades"], "exp": o["expectancy_r"], "pf": o["profit_factor"],
                "x2_oos": info["gates"]["must_survive_2x_costs"]["value"], "ratio": info["gates"]["min_oos_to_is_ratio"]["value"], "dd_pool": o["max_drawdown_pct"], "dd_gate": info["gates"]["max_drawdown_pct"]["value"], "mc95": (info["gates"].get("monte_carlo_dd95_max_pct") or {}).get("value"), "dd_mtm": round(float(np.median([x[1] for x in m])), 1), "trades_yr": round(o["trades"] / y, 1),
                "total_r_yr": round(o["trades"] * o["expectancy_r"] / y, 1), "taken_yr": round(np.median([x[2] for x in m]) / y, 1), "ret_yr": round(100 * ((1 + ret / 100) ** (1 / y) - 1), 1) if y > .5 else None, "why": g["reasons"][0][:120]})
r = pd.DataFrame(out).sort_values(["patched", "score"], ascending=[True, False]); r.to_csv(H / f"final_{STAGE}.csv", index=False); print(r.drop(columns="why").to_string(index=False))
