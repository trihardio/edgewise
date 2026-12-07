"""Step 3: the ONE holdout look for the frozen pooled-72h-stop (frozen-pooled-72h-stop.json). Same code path as design.

Refuses to run twice (looks.json). Computes only hold 72 h with the 2 x ATR24 stop.
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import design as D
import lib

O = lib.OUT
V = dict(group="pooled", hold=72, stop=True, name="pooled-72h-stop")


def main():
    fz = json.loads((O / "frozen-pooled-72h-stop.json").read_text())
    assert fz["name"] == V["name"]
    lf = O / "looks.json"
    assert not lf.exists(), "the holdout look was already taken"
    lf.write_text(json.dumps(dict(version=V["name"], started_utc=pd.Timestamp.now(tz="UTC").isoformat())))
    ev = D.load_events(holdout=True)
    assert (ev.t >= lib.CUT).all() and (ev.t < lib.BAR_END_ALL).all()
    anns = sorted(set(ev.t))
    uni = D.universe(anns, holdout=True, holds=[72], stops=[True]); uni.to_parquet(O / "holdout_universe.parquet")
    cc = D.coin_controls(ev, holdout=True, holds=[72], stops=[True]); cc.to_parquet(O / "holdout_coin_controls.parquet")
    tr = D.select(ev, uni, V)
    tr = D.ctrl2(tr, uni, V, D.all_named())
    s = D.stats(tr, V, cc)
    tr["year"] = tr.t.dt.year
    s["by_year"] = {int(y): [int(len(g)), float(g.R.mean()), float(g.R2.mean())] for y, g in tr.groupby("year")}
    s["by_type"] = {k: [int(len(g)), int(g.day.nunique()), float(g.R.mean())] for k, g in tr.groupby("types")}
    s["reasons"] = tr.reason.value_counts().to_dict()
    s["avg_risk_pct"] = 100 * tr.risk.median()
    rule = dict(n=s["trades"] >= 100, days=s["days"] >= 40, avg=s["avg"] >= 0.15, avg2=s["avg2"] > 0, t=s["t"] >= 2.5,
                pf=s["pf"] >= 1.3, c2=s["c2_margin_t"] >= 2.0, no5days=s["no_best5_days"] > 0)
    s["pass"] = all(rule.values()); s["fails"] = [k for k, ok in rule.items() if not ok]
    tr.to_csv(O / "holdout_trades.csv", index=False)
    (O / "holdout_result.json").write_text(json.dumps(s, indent=1, default=str))
    lf.write_text(json.dumps(dict(version=V["name"], started_utc=json.loads(lf.read_text())["started_utc"],
                                  finished_utc=pd.Timestamp.now(tz="UTC").isoformat(), passed=s["pass"])))
    print("done", s["pass"], s["fails"])


if __name__ == "__main__":
    main()
