"""Final tables for crypto round 2 from the cached trades (no new runs, no new looks): every looked spec's top40, PIT,
holdout and design results with the full-precision demo account, its overlap with Donchian v2, the drawdown-halt date,
the extreme trades, and its dependence on the best coins. Writes data/results/research/crypto_round2/final.json.

  .venv/bin/python -I scripts/research/crypto_round2_report.py
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_round2 as h

from edgewise.strategies.spec import load_spec, trade_kind

SPECS = ["crypto-trend-donchian", "crypto-trend-donchian-v2", "crypto-trend-donchian-v3", "crypto-trend-donchian-v4",
         "crypto-trend-pullback", "crypto-squeeze-breakout", "crypto-trend-ensemble", "crypto-xs-momentum",
         "crypto-crash-rebound", "crypto-capitulation-reversal", "crypto-capitulation-reversal-v2",
         "breakout-retest-discount", "crypto-elliott-wave3"]


def sets_of(slug: str) -> tuple[dict[str, pd.DataFrame], str, pd.Timestamp]:
    path = f"strategies/{slug}.yaml"
    spec = load_spec(h.ROOT / path)
    mode = "intraday" if trade_kind(spec.raw, str(spec.timeframe)) == "intraday" else "swing"
    coins, start = h.seen_of(slug, mode)
    members = h.pit.pit_members()
    universe = sorted(coins | {s for v in members.values() for s in v})
    t = h.all_trades(str(h.ROOT / path), mode, universe, "2017-08-01")
    seen, mem = h.seen_mask(t, coins, start), h.member_mask(t, members)
    return ({"top40": t[t["symbol"].isin(coins)], "seen": t[seen], "design": t[seen & mem], "pit": t[mem],
             "holdout": t[mem & ~seen]},
            mode, start)


def inside(a: pd.DataFrame, b: pd.DataFrame) -> float | None:
    """Share of a's trades whose entry falls inside one of b's trades on the same coin."""
    a1, b1 = a[~a["x2"]], b[~b["x2"]]
    if a1.empty:
        return None
    hit = 0
    for sym, g in a1.groupby("symbol"):
        bb = b1[b1["symbol"] == sym]
        for t in g["entry_time"]:
            hit += bool(((bb["entry_time"] <= t) & (bb["exit_time"] >= t)).any())
    return round(100 * hit / len(a1), 1)


def main() -> None:
    looks = {Path(v["spec"]).stem for v in json.loads(h.LOOKS.read_text()).values()}
    ref, _, _ = sets_of("crypto-trend-donchian-v2")
    out = {}
    for slug in SPECS:
        sets, mode, start = sets_of(slug)
        span = {"design": (h.SEEN_END - start).days / 365.25}
        res = {}
        for k in ("design", "top40", "pit", "holdout"):
            if k in ("pit", "holdout") and slug not in looks:
                continue
            refset = sets["design"] if k in ("pit", "holdout") else sets["seen"]
            res[k] = h.evaluate(sets[k], refset, mode, span.get(k, (h.SEEN_END - h.ARCHIVE_START).days / 365.25))
        one = sets["pit"][~sets["pit"]["x2"]]
        ext = one.nsmallest(3, "r")[["symbol", "entry_time", "r", "reason"]].assign(entry_time=lambda d: d.entry_time.astype(str))
        top = one.nlargest(3, "r")[["symbol", "entry_time", "r", "reason"]].assign(entry_time=lambda d: d.entry_time.astype(str))
        out[slug] = {"mode": mode, "res": res,
                     "overlap_in_dv2_pct": inside(sets["pit"], ref["pit"]) if slug != "crypto-trend-donchian-v2" else None,
                     "dv2_in_it_pct": inside(ref["pit"], sets["pit"]) if slug != "crypto-trend-donchian-v2" else None,
                     "worst": ext.to_dict("records"), "best": top.to_dict("records")}
        r = res.get("holdout") or res["design"]
        p = res.get("pit") or {}
        print(f"{slug:32s} hold n {r['trades']} ({r['per_year']}/y) win {r['win_pct']} exp {r['exp_r']} pf {r['pf']} "
              f"demo {r['demo_pct']} dd {r['demo_dd']} {r['grade']} | pit n {p.get('trades')} exp {p.get('exp_r')} "
              f"demo {p.get('demo_pct')} dd {p.get('demo_dd')} {p.get('grade')} | overlap {out[slug]['overlap_in_dv2_pct']}")
    (h.OUT / "final.json").write_text(json.dumps(out, default=str, indent=1))
    print("written", h.OUT / "final.json", datetime.now(UTC).isoformat(timespec="seconds"))


if __name__ == "__main__":
    main()
