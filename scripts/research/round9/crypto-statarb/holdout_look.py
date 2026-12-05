"""Round 9 crypto stat arb: the ONE holdout look of a frozen model. Main session only.

Holdout = entries filled from 2024-07-01 to the end of the cache (2026-10-31). Rule (fixed in the task brief before any
design run): at least 30 trades, mean net return per trade > 0 and daily-P&L Sharpe >= 0.5, at 1x costs.
The model is exactly the frozen design code (s1_pairs.py / s2_resid.py, unchanged); this script only lifts the data
cut. It first fetches whole missing days of the holdout period (gapfill.py), builds the full panel, then runs the model
on the whole history and keeps the trades whose entry fill is on or after 2024-07-01 (trades entered before the cut
are design trades and are not counted). The control (200 draws, seed 7) is reported beside it, not part of the rule.
A second look is refused: the result file is the look.

  .venv/bin/python -I scripts/research/round9/crypto-statarb/holdout_look.py --i-am-the-main-session --model s1
  .venv/bin/python -I scripts/research/round9/crypto-statarb/holdout_look.py --i-am-the-main-session --model s2
  .venv/bin/python -I scripts/research/round9/crypto-statarb/holdout_look.py --i-am-the-main-session --model s3
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--i-am-the-main-session", action="store_true", dest="main_session")
    ap.add_argument("--model", choices=["s1", "s2", "s3"], required=True)
    a = ap.parse_args()
    if not a.main_session:
        print("Refused: the holdout look is run once, by the main session, with --i-am-the-main-session.")
        sys.exit(2)
    import lib
    out = lib.OUT / "holdout" / f"{a.model}_look.json"
    if out.exists():
        print(f"Refused: {out} exists, the one look was taken.\n{out.read_text()[:1500]}")
        sys.exit(1)
    import gapfill
    gapfill.run(lib.FULL_END)
    if a.model == "s1":
        import s1_pairs as m
    elif a.model == "s2":
        import s2_resid as m
    else:
        import s3_mirror as m
    P = lib.Panel(lib.FULL_END, "full")
    cov = {s: str(P.days[P.last[P.col[s]]].date()) for s in ("BTCUSDT", "ETHUSDT")}
    res = m.run("full", lib.FULL_END, lib.CUT)
    checks = lib.holdout_checks(res)
    res.update({"model": a.model, "window": f"entries {lib.CUT.date()} .. {lib.FULL_END.date()} (exclusive)",
                "last_bar": cov, "checks": checks, "pass": all(checks.values())})
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=1, default=str))
    o = res["1x"]
    print(json.dumps({"model": a.model, "pass": res["pass"], "checks": checks,
                      **{k: o.get(k) for k in ("trades", "entry_days", "win_rate", "mean_net_bps", "sharpe",
                                               "max_dd_pct")},
                      "mean_net_2x_bps": res["2x"].get("mean_net_bps"),
                      "control_pct_mean": res["control"]["real_pct_mean"]}))


if __name__ == "__main__":
    main()
