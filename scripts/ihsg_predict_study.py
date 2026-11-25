"""IHSG direction model study: the numbers behind vault/40-Backtests/2026-11-26 IHSG direction model.md.

    .venv/bin/python scripts/ihsg_predict_study.py            # prints the tables, writes the JSON beside the note

Design period: forecasts before predict.TEST_FROM (2010-2019), used to choose the feature list and the penalty.
Test period: 2020 onward, read once on 2026-11-26. Rerunning this later extends the test with new sessions; it must
not be used to choose settings again.
"""
from __future__ import annotations

import json
import warnings
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore")
from edgewise.brief import predict as P
from edgewise.brief import story

OUT = Path(__file__).resolve().parents[1] / "vault" / "40-Backtests" / "assets" / "ihsg-direction-model.json"


def main() -> None:
    px = P.download()
    f = P.features(px, P.official_close())
    r1, out = f["e_ihsg_r1"], {"asof": f.index[-1].date().isoformat(), "rows": len(f), "models": {}}
    print(f"{len(f)} sessions {f.index[0].date()} to {f.index[-1].date()} · test from {P.TEST_FROM}")
    for when in ("evening", "morning"):
        for hz in P.HORIZONS:
            step = 5 if hz == "week" else 1
            wf = P.walk_forward(f, when, hz)
            row = {"design": P.evaluate(wf, r1, until=P.TEST_FROM, step=step), "test": P.evaluate(wf, r1, since=P.TEST_FROM, step=step),
                   "monte_carlo": P.monte_carlo(wf, since=P.TEST_FROM, step=step)}
            out["models"][f"{when}.{hz}"] = row
            for tag in ("design", "test"):
                e = row[tag]
                tiers = " ".join(f"{t['edge']:.2f}:{(t['hit'] or 0):.3f}@{t['share']:.2f}" for t in e["tiers"])
                print(f"{when:7s} {hz:5s} {tag:6s} n={e['n']:5d} hit={e['hit']:.3f} always_up={e['always_up']:.3f} "
                      f"repeat={e['repeat_today']:.3f} brier={e['brier']:.4f}/{e['brier_base']:.4f} big={e['big_days']['hit']} | {tiers}")
            m = row["monte_carlo"]
            print(f"        Monte Carlo (test): hit {m['hit']:.3f} interval {m['interval']} edge {m['edge_over_base']:+.3f} "
                  f"{m['edge_interval']} luck95 {m['luck_95']:.3f} p {m['p_value']:.3f}")
    close = f["close"]
    out["simulation_check"] = {d: P.simulate_check(close, days=d) for d in (1, 5)}
    print("simulation check", out["simulation_check"])
    bars = pd.DataFrame({"high": px[f"{P.INDEX}:high"], "low": px[f"{P.INDEX}:low"], "close": px[P.INDEX]}).dropna()
    out["levels"] = story.level_study(bars)
    for k, v in sorted(out["levels"]["kinds"].items(), key=lambda x: -x[1]["gap"]):
        print(f"  level {k:20s} touches={v['touches']:5d} held={v['held']:.3f} placebo={v['placebo']:.3f} gap={v['gap']:+.3f} [{v['gap_low']:+.3f}, {v['gap_high']:+.3f}]")
    OUT.write_text(json.dumps(out, indent=1, default=str))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
