"""W5 Part 1 figures (PREREG.md). `design` reads entries to 2022-06-30 only and names the finalists; `look` is the one
holdout look (refused once looks.json records it).

  .venv/bin/python scripts/research/idx_round13/w5_minutes/p1_report.py design
  .venv/bin/python scripts/research/idx_round13/w5_minutes/p1_report.py look

Writes data/results/research/idx_round13/w5_minutes/p1_{design,holdout}.md and .json, finalists_p1.json, looks.json.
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
VARS = ["V0", "V1", "V2", "V3", "V4", "V5"]
NAMES = {"V0": "baseline fill", "V1": "retest limit at L, to the close", "V2": "retest limit, else the close",
         "V3": "VWAP limit, to the close", "V4": "close entry if it holds L", "V5": "next-morning limit, else 15-min market"}
KEY = ["stem", "symbol", "entry_date"]


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    s = pd.read_parquet(OUT / "p1_signals.parquet")
    s["entry_date"] = pd.to_datetime(s["entry_date"])
    w = s.pivot_table(index=KEY, columns="var", values=["R", "R2x", "pct", "filled", "impr_ticks", "impr_R", "mfe",
                                                       "R_fixed_stop"], aggfunc="first")
    w.columns = [f"{a}_{b}" for a, b in w.columns]
    w = w.reset_index()
    meta = s[s["var"] == "V0"].set_index(KEY)[["val20", "gap_trigger", "stop_entry"]]
    w = w.join(meta, on=KEY)
    for v in VARS:
        w[f"filled_{v}"] = w[f"filled_{v}"].astype(bool)
        w[f"Rs_{v}"] = np.where(w[f"filled_{v}"], w[f"R_{v}"], 0.0)  # per signal: unfilled = 0R
        w[f"R2s_{v}"] = np.where(w[f"filled_{v}"], w[f"R2x_{v}"], 0.0)
    c = np.load(OUT / "p1_ctrl.npz")
    cdf = pd.DataFrame({"stem": c["stem"], "symbol": c["symbol"], "entry_date": pd.to_datetime(c["entry_date"])})
    cm = c["ctrl"]
    cdf["row"] = np.arange(len(cdf))
    w = w.merge(cdf, on=KEY, how="left")
    ctrl = cm[w["row"].to_numpy(int)]
    # a signal with no later minute to draw from keeps its baseline R in the control
    ctrl = np.where(np.isfinite(ctrl), ctrl, w["Rs_V0"].to_numpy()[:, None])
    return w, pd.DataFrame(ctrl)


def figures(w: pd.DataFrame, ctrl: pd.DataFrame, v: str) -> dict:
    f = w[f"filled_{v}"].to_numpy(bool)
    r = w.loc[f, f"R_{v}"].to_numpy(float)
    pct = w.loc[f, f"pct_{v}"].to_numpy(float)
    rs = w[f"Rs_{v}"].to_numpy(float)
    delta = rs - w["Rs_V0"].to_numpy(float)
    d2 = w[f"R2s_{v}"].to_numpy(float) - w["R2s_V0"].to_numpy(float)
    day = w["entry_date"].to_numpy()
    lo, hi = st.boot_mean(delta, day)
    order = np.argsort(w.loc[f, "entry_date"].to_numpy(), kind="stable")
    ret, dd = st.demo_dd(r[order])
    runners = w["mfe_V0"] >= 4
    tmp = w.assign(delta=delta)
    # controls: (a) random-minute fills, (b) the baseline on a random subset with this variant's fill rate
    ca = ctrl.to_numpy().mean(0)
    rng = np.random.default_rng(11)
    n, k = len(w), int(round(f.mean() * len(w)))
    cb = np.array([w["Rs_V0"].to_numpy()[rng.choice(n, k, replace=False)].sum() / n for _ in range(200)])
    yrs = {int(y): {"signals": int(len(g)), "mean_R_per_signal": round(float(g[f"Rs_{v}"].mean()), 3),
                    "delta": round(float((g[f"Rs_{v}"] - g["Rs_V0"]).mean()), 3)}
           for y, g in w.groupby(w["entry_date"].dt.year)}
    return {
        "var": v, "name": NAMES[v], "signals": int(n), "fills": int(f.sum()), "fill_rate": round(float(f.mean()), 3),
        "impr_ticks_mean": round(float(w.loc[f, f"impr_ticks_{v}"].mean()), 2),
        "impr_ticks_median": round(float(w.loc[f, f"impr_ticks_{v}"].median()), 2),
        "impr_R_mean": round(float(w.loc[f, f"impr_R_{v}"].mean()), 3),
        "mean_R_per_signal": round(float(rs.mean()), 3), "mean_R_filled": round(float(r.mean()), 3) if len(r) else None,
        "win_rate": round(float(100 * (r > 0).mean()), 1) if len(r) else None,
        "breakeven_wr": round(st.breakeven_wr(r), 1) if len(r) else None, "pf": round(st.pf(r), 2) if len(r) else None,
        "mean_net_pct": round(float(pct.mean()), 2) if len(r) else None,
        "share_ge_3pct": round(float(100 * (pct >= 3).mean()), 1) if len(r) else None,
        "demo_return_pct": round(ret, 1), "demo_maxdd_pct": round(dd, 1),
        "mean_R_per_signal_2x": round(float(w[f"R2s_{v}"].mean()), 3),
        "delta_mean": round(float(delta.mean()), 3), "delta_p05": round(lo, 3), "delta_p95": round(hi, 3),
        "delta_2x": round(float(d2.mean()), 3),
        "delta_wo_best5pct_symbols": round(st.without_best_symbols(tmp, "delta"), 3),
        "delta_wo_best_month": round(st.without_best_month(tmp, "delta", "entry_date"), 3),
        "ctrl_a_p95": round(float(np.percentile(ca, 95)), 3), "ctrl_a_mean": round(float(ca.mean()), 3),
        "ctrl_b_p95": round(float(np.percentile(cb, 95)), 3), "ctrl_b_mean": round(float(cb.mean()), 3),
        "runners_4R": int(runners.sum()), "runners_missed": int((runners & ~w[f"filled_{v}"]).sum()),
        "mean_R_fixed_stop_filled": round(float(w.loc[f, f"R_fixed_stop_{v}"].mean()), 3) if len(r) else None,
        "by_year": yrs}


def table(rows: list[dict]) -> str:
    cols = ["var", "name", "signals", "fill_rate", "impr_ticks_mean", "impr_R_mean", "mean_R_per_signal",
            "mean_R_filled", "win_rate", "breakeven_wr", "pf", "mean_net_pct", "share_ge_3pct", "demo_return_pct",
            "demo_maxdd_pct", "delta_mean", "delta_p05", "delta_p95", "delta_2x", "delta_wo_best5pct_symbols",
            "delta_wo_best_month", "ctrl_a_p95", "ctrl_b_p95", "runners_4R", "runners_missed",
            "mean_R_fixed_stop_filled"]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c)) for c in cols) + " |")
    return "\n".join(out)


def per_strategy(w: pd.DataFrame) -> str:
    out = ["| strategy | signals | V0 mean R | " + " | ".join(f"{v} fill / delta" for v in VARS[1:]) + " |",
           "|" + "---|" * (3 + len(VARS) - 1)]
    for stem, g in w.groupby("stem"):
        cells = [f"{g[f'filled_{v}'].mean():.2f} / {(g[f'Rs_{v}'] - g['Rs_V0']).mean():+.3f}" for v in VARS[1:]]
        out.append(f"| {stem} | {len(g)} | {g['Rs_V0'].mean():+.3f} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def run(part: str) -> None:
    w, ctrl = load()
    sel = (w["entry_date"] < SPLIT) if part == "design" else (w["entry_date"] >= SPLIT)
    ws, cs = w[sel].reset_index(drop=True), ctrl[sel.to_numpy()].reset_index(drop=True)
    if part == "design":
        rows = [figures(ws, cs, v) for v in VARS]
    else:
        fin = json.loads((OUT / "finalists_p1.json").read_text())["finalists"]
        rows = [figures(ws, cs, v) for v in ["V0", *fin]]
    liq = ws["val20"] >= 5e9
    rows_liq = [figures(ws[liq].reset_index(drop=True), cs[liq.to_numpy()].reset_index(drop=True), r["var"])
                for r in rows]
    md = [f"# W5 Part 1, {part} ({'entries to 2022-06-30' if part == 'design' else 'entries 2022-07-01 to 2023-01-06'})",
          "", "All seven strategies pooled; R in units of the signal's 3 ATR stop distance; unfilled = 0R per signal.",
          "", table(rows), "", "## Live-scan liquidity only (20-session mean value >= Rp 5 bn at the signal)", "",
          table(rows_liq), "", "## Per strategy (fill rate / paired delta R per signal)", "", per_strategy(ws), ""]
    (OUT / f"p1_{part}.md").write_text("\n".join(md))
    (OUT / f"p1_{part}.json").write_text(json.dumps({"rows": rows, "liquid": rows_liq}, indent=1, default=str))
    if part == "design":
        elig = sorted([r for r in rows[1:] if r["delta_mean"] > 0 and r["delta_p05"] > 0],
                      key=lambda r: -r["delta_p05"])[:2]
        if not (OUT / "finalists_p1.json").exists():
            (OUT / "finalists_p1.json").write_text(json.dumps(
                {"finalists": [r["var"] for r in elig], "rule": "design delta > 0 and day-clustered p05 > 0, top 2 by p05",
                 "written": datetime.now(UTC).isoformat()}, indent=1))
    print(f"wrote p1_{part}.md")


def look() -> None:
    lf = OUT / "looks.json"
    looks = json.loads(lf.read_text()) if lf.exists() else {}
    if "p1" in looks:
        raise SystemExit("Part 1 holdout already looked at: " + json.dumps(looks["p1"]))
    fin = (OUT / "finalists_p1.json").read_bytes()
    looks["p1"] = {"finalists": json.loads(fin)["finalists"], "sha256": hashlib.sha256(fin).hexdigest(),
                   "at": datetime.now(UTC).isoformat()}
    lf.write_text(json.dumps(looks, indent=1))
    if not looks["p1"]["finalists"]:
        print("no finalist: no holdout look taken")
        return
    run("holdout")


if __name__ == "__main__":
    {"design": lambda: run("design"), "look": look}[sys.argv[1]]()
