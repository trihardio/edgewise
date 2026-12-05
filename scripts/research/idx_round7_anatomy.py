"""IDX round 7 (2026-12-05): where each trade's R goes. DESIGN-SET trades only (entries from 2018-01-01).

Rassam's questions: could a smaller stop, a better entry or a later exit have earned more; are losers early entries
or stop hunts. This reads the path of every design-set trade the round 6 harness produces (the official engine per
stock) and prints, per strategy:
  winners  how deep they went against the entry before winning (MAE in R), what they gave back from the peak, and
           how far price ran in the 20 sessions after the exit
  stops    how fast the stop came, and whether price came back above the entry or reached +1R within 20 sessions
  entries  how often the first 5 sessions offered a price 0.25R / 0.5R below the fill, and who took that dip
It describes; it does not choose. Variants are judged by the engine (idx_round7_variants.py). Holdout trades are
dropped before anything is computed.

  .venv/bin/python scripts/research/idx_round7_anatomy.py strategies/idx-52w-high-hold-v8.yaml [...]
"""
from __future__ import annotations

import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import idx_round6_harness as h6


def paths(ts: list[dict]) -> list[dict]:
    """Add path figures to each trade, in R of its own initial stop distance."""
    by: dict[str, list[dict]] = defaultdict(list)
    for t in ts:
        by[t["symbol"]].append(t)
    out = []
    for sym, rows in by.items():
        df = h6.bars(sym)
        stamp = df.index.as_unit("s").astype("int64").to_numpy()  # the index is in microseconds, not nanoseconds
        hi, lo, cl = (df[c].to_numpy(float) for c in ("high", "low", "close"))
        for t in rows:
            e, x = int(np.searchsorted(stamp, t["entry_time"])), int(np.searchsorted(stamp, t["exit_time"]))
            d = t["entry"] - t["stop"]
            if d <= 0 or e >= len(stamp) or stamp[e] != t["entry_time"]:
                continue
            ent, after = t["entry"], slice(x + 1, x + 21)
            out.append({**t, "mae": (lo[e:x + 1].min() - ent) / d, "mfe": (hi[e:x + 1].max() - ent) / d,
                        "dip5": (lo[e:e + 5].min() - ent) / d,
                        "post_hi": (hi[after].max() - ent) / d if x + 1 < len(stamp) else np.nan,
                        "back": bool((cl[after] > ent).any()), "plus1": bool((hi[after] >= ent + d).any())})
    return out


def pct(xs) -> str:
    xs = list(xs)
    return f"{100 * sum(xs) / len(xs):.0f}%" if xs else "-"


def med(xs) -> str:
    xs = [x for x in xs if not np.isnan(x)]
    return f"{st.median(xs):+.2f}" if xs else "-"


def report(path: str) -> None:
    ts = paths([t for t in h6.trades(path) if not t["h"]])
    win, stop = [t for t in ts if t["r"] > 0], [t for t in ts if t["reason"] == "stop"]
    print(f"\n== {Path(path).stem}: {len(ts)} design trades, win {pct(t['r'] > 0 for t in ts)}, "
          f"avg {st.fmean(t['r'] for t in ts):+.3f}R")
    reasons: dict[str, list[float]] = defaultdict(list)
    for t in ts:
        reasons[t["reason"]].append(t["r"])
    print("  exits: " + "; ".join(f"{k} {len(v)} at {st.fmean(v):+.2f}R" for k, v in sorted(reasons.items(), key=lambda kv: -len(kv[1]))))
    print(f"  WINNERS {len(win)}: median worst dip {med(t['mae'] for t in win)}R; never dipped past -0.33R {pct(t['mae'] > -0.33 for t in win)}, "
          f"-0.5R {pct(t['mae'] > -0.5 for t in win)}, -0.67R {pct(t['mae'] > -0.67 for t in win)}")
    print(f"     median result {med(t['r'] for t in win)}R, peak {med(t['mfe'] for t in win)}R, gave back {med(t['mfe'] - t['r'] for t in win)}R; "
          f"20 sessions after the exit price was higher than the trade's peak in {pct(t['post_hi'] > t['mfe'] for t in win if t['post_hi'] == t['post_hi'])}")
    print(f"  STOPS {len(stop)} ({pct(t['reason'] == 'stop' for t in ts)} of trades): median {st.median(t['bars'] for t in stop) if stop else '-'} sessions to the stop; "
          f"within 5 sessions {pct(t['bars'] <= 5 for t in stop)}, within 10 {pct(t['bars'] <= 10 for t in stop)}")
    print(f"     in the 20 sessions after the stop: closed back above the entry {pct(t['back'] for t in stop)}, reached +1R {pct(t['plus1'] for t in stop)}; "
          f"peak before the stop {med(t['mfe'] for t in stop)}R")
    for lv in (0.25, 0.5):
        got = [t for t in ts if t["dip5"] <= -lv]
        print(f"  ENTRY {lv}R lower inside 5 sessions: {pct(t['dip5'] <= -lv for t in ts)} of trades; those win {pct(t['r'] > 0 for t in got)} "
              f"at {st.fmean(t['r'] for t in got) if got else 0:+.3f}R; the rest win {pct(t['r'] > 0 for t in ts if t['dip5'] > -lv)} "
              f"at {st.fmean([t['r'] for t in ts if t['dip5'] > -lv] or [0]):+.3f}R")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        report(p)
