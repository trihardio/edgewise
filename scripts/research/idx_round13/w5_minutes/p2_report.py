"""W5 Part 2 figures (PREREG.md). `design` reads entries to 2022-06-30 only and names at most 2 finalists; `look` is the
one holdout look (needs the finalists' controls from `part2.py controls`; refused once looks.json records it).

  .venv/bin/python scripts/research/idx_round13/w5_minutes/p2_report.py design
  .venv/bin/python scripts/research/idx_round13/w5_minutes/p2_report.py look
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stats as st  # noqa: E402

ROOT = HERE.parents[3]
OUT = ROOT / "data" / "results" / "research" / "idx_round13" / "w5_minutes"
SPLIT = pd.Timestamp("2022-07-01")
MONTHS = {"design": 8.0, "holdout": 6.2}  # 2021-11-01..2022-06-30, 2022-07-01..2023-01-06


def load() -> pd.DataFrame:
    t = pd.read_parquet(OUT / "p2_trades.parquet")
    t["date"] = pd.to_datetime(t["date"])
    t["symbol"] = t["code"]
    return t.reset_index().rename(columns={"index": "tid"})


def figures(g: pd.DataFrame, months: float) -> dict:
    g = g.sort_values(["date", "kind"])
    r, pct = g["R"].to_numpy(float), g["pct"].to_numpy(float)
    lo, hi = st.boot_mean(r, g["date"].to_numpy())
    ret, dd = st.demo_dd(r)
    return {"trades": len(g), "per_month": round(len(g) / months, 1), "days": int(g["date"].nunique()),
            "symbols": int(g["symbol"].nunique()), "win_rate": round(float(100 * (r > 0).mean()), 1),
            "breakeven_wr": round(st.breakeven_wr(r), 1), "mean_R": round(float(r.mean()), 3),
            "p05": round(lo, 3), "p95": round(hi, 3), "pf": round(st.pf(r), 2),
            "mean_net_pct": round(float(pct.mean()), 2), "share_ge_3pct": round(float(100 * (pct >= 3).mean()), 1),
            "rr_plan": round(float(g["rr_plan"].mean()), 2), "mean_R_2x": round(float(g["R2x"].mean()), 3),
            "mean_net_pct_2x": round(float(g["pct2x"].mean()), 2),
            "wo_best5pct_symbols": round(st.without_best_symbols(g, "R"), 3),
            "wo_best_month": round(st.without_best_month(g, "R", "date"), 3),
            "demo_return_pct": round(ret, 1), "demo_maxdd_pct": round(dd, 1),
            "exits": g["why"].value_counts().to_dict(),
            "by_month": {str(k): [int(len(x)), round(float(x["R"].mean()), 3)]
                         for k, x in g.groupby(g["date"].dt.to_period("M"))},
            "by_year": {int(k): [int(len(x)), round(float(x["R"].mean()), 3)] for k, x in g.groupby(g["date"].dt.year)}}


COLS = ["cell", "trades", "per_month", "days", "win_rate", "breakeven_wr", "mean_R", "p05", "p95", "pf", "mean_net_pct",
        "share_ge_3pct", "rr_plan", "mean_R_2x", "wo_best5pct_symbols", "wo_best_month", "demo_return_pct",
        "demo_maxdd_pct"]


def table(rows: list[dict], extra: list[str] = ()) -> str:
    cols = COLS + list(extra)
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(str(r.get(c)) for c in cols) + " |" for r in rows]
    return "\n".join(out)


def design() -> None:
    t = load()
    d = t[t["date"] < SPLIT]
    rows = [{"cell": c, **figures(g, MONTHS["design"])} for c, g in d.groupby("cell")]
    elig = sorted([r for r in rows if r["mean_R"] > 0 and r["p05"] > 0 and r["pf"] >= 1.3 and r["trades"] >= 60],
                  key=lambda r: -r["p05"])[:2]
    if not (OUT / "finalists_p2.json").exists():
        (OUT / "finalists_p2.json").write_text(json.dumps(
            {"finalists": [r["cell"] for r in elig],
             "rule": "design mean R > 0, day-clustered p05 > 0, PF >= 1.3, >= 60 trades; top 2 by p05",
             "written": datetime.now(UTC).isoformat()}, indent=1))
    md = ["# W5 Part 2, design (entries 2021-11-01 to 2022-06-30)", "",
          "Universe: 20-session mean value traded >= Rp 10 bn, prior close >= Rp 100. R = net of 0.15% + 0.25% fees "
          "and one tick on market/stop fills.", "", table(rows), "",
          "Eligible (finalists): " + ", ".join(r["cell"] for r in elig) if elig else "No cell eligible.", ""]
    for r in rows:
        md.append(f"- {r['cell']}: exits {r['exits']}; by month {r['by_month']}")
    (OUT / "p2_design.md").write_text("\n".join(md))
    (OUT / "p2_design.json").write_text(json.dumps(rows, indent=1, default=str))
    print("finalists:", [r["cell"] for r in elig])


def ctrl_fig(cell: str, tids: set[int]) -> dict:
    c = pd.read_parquet(OUT / f"p2_ctrl_{cell}.parquet")
    c = c[c["trade"].isin(tids)]
    res = {}
    for k, name in ((0, "ctrl_a_same_symbol_random_day"), (1, "ctrl_b_same_day_random_symbol")):
        m = c[c["ctl"] == k].groupby("draw")["R"].mean()
        res[name] = {"mean": round(float(m.mean()), 3), "p95": round(float(np.percentile(m, 95)), 3),
                     "trades_per_draw": round(float(c[c["ctl"] == k].groupby("draw").size().mean()), 1)}
    return res


def look() -> None:
    lf = OUT / "looks.json"
    looks = json.loads(lf.read_text()) if lf.exists() else {}
    if "p2" in looks:
        raise SystemExit("Part 2 holdout already looked at: " + json.dumps(looks["p2"]))
    fin_b = (OUT / "finalists_p2.json").read_bytes()
    fin = json.loads(fin_b)["finalists"]
    looks["p2"] = {"finalists": fin, "sha256": hashlib.sha256(fin_b).hexdigest(), "at": datetime.now(UTC).isoformat()}
    if not fin:
        lf.write_text(json.dumps(looks, indent=1))
        print("no finalist: no holdout look taken")
        return
    for c in fin:
        if not (OUT / f"p2_ctrl_{c}.parquet").exists():
            raise SystemExit(f"run controls for {c} first")
    lf.write_text(json.dumps(looks, indent=1))
    t = load()
    rows, md = [], ["# W5 Part 2, holdout look (entries 2022-07-01 to 2023-01-06)", ""]
    for c in fin:
        for part, sel in (("design", t["date"] < SPLIT), ("holdout", t["date"] >= SPLIT)):
            g = t[sel & (t["cell"] == c)]
            f = {"cell": c, "part": part, **figures(g, MONTHS[part]), **ctrl_fig(c, set(g["tid"]))}
            if part == "holdout":
                f["pass"] = {"mean_R>0_and_p05>0": f["mean_R"] > 0 and f["p05"] > 0, "pf>=1.3": f["pf"] >= 1.3,
                             ">=100_trades": f["trades"] >= 100, "2x_costs>0": f["mean_R_2x"] > 0,
                             "wo_best_symbols>0": f["wo_best5pct_symbols"] > 0, "wo_best_month>0": f["wo_best_month"] > 0,
                             "beats_ctrl_a_p95": f["mean_R"] > f["ctrl_a_same_symbol_random_day"]["p95"],
                             "beats_ctrl_b_p95": f["mean_R"] > f["ctrl_b_same_day_random_symbol"]["p95"]}
                f["verdict"] = "PASS" if all(f["pass"].values()) else "FAIL"
            rows.append(f)
    md.append(table(rows, ["part"]))
    md += ["", *[f"- {r['cell']} {r['part']}: controls {json.dumps({k: r[k] for k in r if k.startswith('ctrl')})}; "
                 f"pass {json.dumps(r.get('pass'))}; verdict {r.get('verdict', '-')}; by month {r['by_month']}"
                 for r in rows]]
    (OUT / "p2_holdout.md").write_text("\n".join(md))
    (OUT / "p2_holdout.json").write_text(json.dumps(rows, indent=1, default=str))
    print(json.dumps([{k: r.get(k) for k in ("cell", "part", "trades", "mean_R", "p05", "pf", "verdict")}
                      for r in rows]))


if __name__ == "__main__":
    {"design": design, "look": look}[sys.argv[1]]()
