"""S3: the mirror of S2, residual MOMENTUM on Binance USDT-M perps, daily (round 9 follow-up, 2026-12-06).

Fixed before the run (2026-12-06), written here first:
- Hypothesis: S2 (residual reversal) sat below every random draw on the design years, and its losers were shorts
  into breakouts held for weeks. So a coin whose BTC/ETH residual has run away from equilibrium may keep running.
- Rules: S2's frozen code (`s2_resid.py`), the same signal, entry days and exit days, with the traded side flipped.
  Long the coin (short its BTC/ETH hedge) when s > +1.25 and close when s < 0.75. Short it (long the hedge) when
  s < -1.25 and close when s > -0.5. Same sizing (2.5% gross), costs, real funding on every leg, and the same
  control (200 draws, seed 7, random coin and random side on the real entry and exit days).
- Honesty: the design result is NOT independent evidence. S2's design result was seen first, and a same-days mirror
  is close to its sign flip minus a second set of costs. Design gate = lib.design_checks. If it fails, stop. If it
  passes, the model is frozen as this file and gets ONE holdout look (holdout_look.py --model s3, lib.holdout_checks:
  >= 30 trades, mean net > 0 and daily Sharpe >= 0.5 at 1x costs). Only the holdout counts.

  .venv/bin/python -I scripts/research/round9/crypto-statarb/s3_mirror.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib
import s2_resid

s2_resid.SIGN, s2_resid.NAME = -1, "s3"
run = s2_resid.run

if __name__ == "__main__":
    out = run()
    out["checks"] = lib.design_checks(out)
    out["pass"] = all(out["checks"].values())
    (lib.OUT / "s3_design.json").write_text(json.dumps(out, indent=1, default=str))
    o = out["1x"]
    print(json.dumps({k: o.get(k) for k in ("trades", "entry_days", "win_rate", "mean_net_bps", "sharpe", "max_dd_pct",
                                            "by_side_mean_net_bps", "exit_reasons")}))
    print("2x", json.dumps({k: out["2x"].get(k) for k in ("mean_net_bps", "sharpe")}), "control", json.dumps(out["control"]))
    print("checks", json.dumps(out["checks"]), "pass", out["pass"])
