"""ONE holdout look (rebalances 2024-07-01 .. last cached Monday) for a frozen version that passed the design gate.

Refuses to run when the version did not pass in design.json, or when frozen-<name>.json already exists (one look).
Writes frozen-<name>.json (rule, design numbers, holdout pass rule, UTC time) BEFORE any holdout row is read, then
builds the full panel into this family's results folder (round 9's daily builder, end 2026-11-01; the 2022 archive
holes are filled from round 9's gapfill files, later holes are not), runs the version from 2020-02-03 so every
signal, overlay and sleeve weight has its history, and scores only the rebalances on or after 2024-07-01, started
from cash.

  .venv/bin/python -I scripts/research/crypto_round10/xs_portfolio/holdout.py --version "<name>" --i-am-sure
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_design as rd  # noqa: E402
import xs  # noqa: E402

HOLD_RULE = {"sharpe_1x_ge_0.5": "weekly Sharpe at 1x >= 0.5", "total_1x_gt_0": "net total at 1x > 0",
             "sharpe_2x_gt_0": "weekly Sharpe at 2x > 0", "dd_ge_-25": "max drawdown at 1x no worse than -25%"}


def build_full() -> None:
    f = xs.OUT / "panel_full.parquet"
    if f.exists():
        return
    syms = json.loads((xs.CACHE / "perp_coin_symbols.json").read_text())
    end = xs.FULL_END
    with ThreadPoolExecutor(3) as ex:
        dd = dict(zip(syms, ex.map(lambda s: xs.r9._daily(s, end), syms)))
        ff = dict(zip(syms, ex.map(lambda s: xs.r9._funding_daily(s, end), syms)))
    dd = {s: d for s, d in dd.items() if d is not None}
    p = {k: pd.DataFrame({s: d[k] for s, d in dd.items()}).sort_index() for k in ("open", "close", "qv", "hours", "h0")}
    idx = pd.date_range(p["close"].index[0], end - pd.Timedelta("1D"), freq="D")
    p = {k: v.reindex(idx) for k, v in p.items()}
    p["fund"] = pd.DataFrame({s: ff[s] for s in dd if ff.get(s) is not None}).reindex(index=idx, columns=list(dd))
    pd.concat(p, axis=1).to_parquet(f)


def weights(D, reb, design: dict, name: str) -> np.ndarray:
    spec = design[name]["spec"]
    if "kind" in spec:
        return xs.targets(D, reb, spec)[0]
    if "overlay_of" in spec:
        return xs.vol_scale(D, reb, xs.targets(D, reb, rd.BASE[spec["overlay_of"]])[0])[0]
    a, b = spec["sleeves"]
    return xs.equal_risk(D, reb, xs.targets(D, reb, rd.BASE[a])[0], xs.targets(D, reb, rd.BASE[b])[0])[0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--i-am-sure", action="store_true")
    a = ap.parse_args()
    design = json.loads((xs.OUT / "design.json").read_text())
    res = design[a.version]
    if not res["pass"] or not a.i_am_sure:
        raise SystemExit("not passed in design, or --i-am-sure missing")
    safe = a.version.replace(" ", "_").replace("(", "").replace(")", "").replace("+", "plus")
    frozen = xs.OUT / f"frozen-{safe}.json"
    if frozen.exists():
        raise SystemExit(f"{frozen.name} exists: the one look was taken")
    frozen.write_text(json.dumps({"version": a.version, "spec": res["spec"], "predeclared": "predeclared.md",
                                  "design_1x": res["1x"], "design_2x": res["2x"], "design_gate": res["gate"],
                                  "holdout_pass_rule": HOLD_RULE,
                                  "frozen_utc": datetime.now(timezone.utc).isoformat()}, indent=1, default=str))
    build_full()
    D = xs.Data(end=xs.FULL_END)
    reb = D.mondays(xs.FIRST_REB, xs.FULL_END)
    W = weights(D, reb, design, a.version)
    dmask = D.days[reb] < xs.CUT
    rep = xs.simulate(D, reb[dmask], W[dmask], 1.0)          # design weeks again on the full panel: must match
    h = ~dmask
    r1 = xs.simulate(D, reb[h], W[h], 1.0, track=True)
    r2 = xs.simulate(D, reb[h], W[h], 2.0, track=True)
    m1, m2 = xs.metrics(D, r1), xs.metrics(D, r2)
    out = {"version": a.version, "holdout_from": str(D.days[reb[h][0]].date()), "last_rebalance": str(D.days[reb[-1]].date()),
           "last_day": str(D.days[-1].date()), "design_sharpe_rerun_full_panel": xs.sharpe_w(rep["wr"]),
           "design_sharpe_in_design_json": res["1x"]["sharpe"], "1x": m1, "2x": m2}
    out["checks"] = {"sharpe_1x_ge_0.5": m1["sharpe"] >= 0.5, "total_1x_gt_0": m1["total_pct"] > 0,
                     "sharpe_2x_gt_0": m2["sharpe"] > 0, "dd_ge_-25": m1["max_dd_pct"] >= -25}
    out["pass"] = all(out["checks"].values())
    for side, lab in ((1, "long"), (-1, "short")):
        L = xs.leg(W, side) if "sleeves" in res["spec"] else None
        if L is None:                          # legs as in design: one side renormalised, overlay on its own sigma
            spec = res["spec"]
            base = xs.targets(D, reb, rd.BASE[spec.get("overlay_of", a.version)] if "overlay_of" in spec else spec)[0]
            L = xs.leg(base, side)
            if "overlay_of" in spec:
                L = xs.vol_scale(D, reb, L)[0]
        l1 = xs.metrics(D, xs.simulate(D, reb[h], L[h], 1.0, track=True))
        l2 = xs.metrics(D, xs.simulate(D, reb[h], L[h], 2.0))
        out[f"leg_{lab}"] = {"1x": {k: l1[k] for k in rd.KEEP + ("sum_price_pct", "sum_funding_pct", "sum_cost_pct")},
                             "2x": {k: l2[k] for k in rd.KEEP}, "by_year_1x": l1["by_year"]}
    xs.dump(out, f"holdout-{safe}.json")
    print(json.dumps({k: out[k] for k in ("version", "holdout_from", "last_rebalance", "checks", "pass",
                                          "design_sharpe_rerun_full_panel", "design_sharpe_in_design_json")}))


if __name__ == "__main__":
    main()
