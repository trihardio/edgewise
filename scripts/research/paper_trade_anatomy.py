"""Paper trades (2026-12-05): what a smaller stop, a higher target or a better entry would have done to the closed
paper trades, replayed on 1-minute bars from the fill to 48 hours after the close.

Rassam's questions on his own positions. Each closed trade in data/portfolio/paper.json that has a stop and a target
is replayed with its first stop and first target ("plan"), then with one thing changed:
  stop    k x the plan's stop distance, same target price (size follows the stop, so the result is in the new R)
  target  m x the plan's target distance, same stop
  entry   a limit q of the stop distance better than the fill, same stop and target prices; no fill = 0R
Worst case inside a bar: the stop counts before the target. A path with neither by the end of the window is marked at
the last close. Fees: the trade's own fees as a share of its risk, scaled with the position size.
This is a few days of trades from a handful of entry days: it describes them, it proves no rule.

  .venv/bin/python scripts/research/paper_trade_anatomy.py
"""
from __future__ import annotations

import json
import statistics as st
import time
from collections import defaultdict
from datetime import UTC, datetime

import numpy as np

from edgewise.data.market import load_ohlcv
from edgewise.forwardtest import broker

AFTER = 48 * 3600
STOPS, TARGETS, ENTRIES = (0.5, 0.75, 1.0, 1.5, 2.0), (0.5, 0.75, 1.0, 1.5, 2.0, 3.0), (0.25, 0.5)


def iso(t: float) -> str:
    return datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%dT%H:%M:%S")


def walk(hi: np.ndarray, lo: np.ndarray, cl: np.ndarray, d: int, entry: float, stop: float, target: float) -> tuple[float, int]:
    """Result in R of (entry, stop) and the bar it ended on. Long d=1, short d=-1."""
    risk = abs(entry - stop)
    hit_s = np.flatnonzero(lo <= stop if d == 1 else hi >= stop)
    hit_t = np.flatnonzero(hi >= target if d == 1 else lo <= target)
    s, t = (int(x[0]) if len(x) else len(cl) for x in (hit_s, hit_t))
    if s == t == len(cl):
        return (d * (cl[-1] - entry) / risk if len(cl) else 0.0), len(cl) - 1
    return (-1.0, s) if s <= t else (abs(target - entry) / risk, t)


def replay(x: dict, now: float) -> dict | None:
    target = (x.get("init") or {}).get("target") or x.get("target")
    if not target or not x.get("risk"):
        return None
    d, entry, stop = (1 if x["side"] == "long" else -1), float(x["entry"]), broker.first_stop(x)
    dist, tdist = abs(entry - stop), abs(float(target) - entry)
    end = min(x["closed"] + AFTER, now - 120)
    df = load_ohlcv(x["symbol"], "1m", iso(x["opened"] - 60), iso(end))
    ts = df.index.as_unit("s").astype("int64").to_numpy()
    keep = (ts > x["opened"]) & (ts <= end)
    hi, lo, cl = (df[c].to_numpy(float)[keep] for c in ("high", "low", "close"))
    if not len(cl):
        return None
    fee = (x.get("entry_fee", 0) + x.get("exit_fee", 0)) / x["risk"]  # the trade's fees in R
    out = {"r": x["r"], "plan": walk(hi, lo, cl, d, entry, stop, float(target))[0] - fee, "rr": tdist / dist}
    for k in STOPS:
        out[f"s{k}"] = walk(hi, lo, cl, d, entry, entry - d * k * dist, float(target))[0] - fee / k
    for m in TARGETS:
        out[f"t{m}"] = walk(hi, lo, cl, d, entry, stop, entry + d * m * tdist)[0] - fee
    for q in ENTRIES:
        lim = entry - d * q * dist
        got = np.flatnonzero(lo <= lim if d == 1 else hi >= lim)
        ran = np.flatnonzero(hi >= float(target) if d == 1 else lo <= float(target))
        if not len(got) or (len(ran) and ran[0] < got[0]):
            out[f"e{q}"], out[f"e{q}_fill"] = 0.0, 0
        else:
            i = int(got[0])  # the fill bar's stop side counts, its target side does not
            r = -1.0 if (lo[i] <= stop if d == 1 else hi[i] >= stop) else walk(hi[i + 1:], lo[i + 1:], cl[i + 1:], d, lim, stop, float(target))[0]
            out[f"e{q}"], out[f"e{q}_fill"] = r - fee / (1 - q), 1
    # the plan's stop-outs: did price reach the target afterwards, and how far past the stop did it go first
    s_hit = np.flatnonzero(lo <= stop if d == 1 else hi >= stop)
    t_hit = np.flatnonzero(hi >= float(target) if d == 1 else lo <= float(target))
    if len(s_hit) and (not len(t_hit) or s_hit[0] <= t_hit[0]):
        later = t_hit[t_hit > s_hit[0]]
        out["stopped"] = 1
        out["came_back"] = int(len(later) > 0)
        seg = slice(int(s_hit[0]), int(later[0]) + 1 if len(later) else None)
        out["past_stop"] = (stop - lo[seg].min()) / dist if d == 1 else (hi[seg].max() - stop) / dist
    in_trade = ts[keep] <= x["closed"]
    if in_trade.any():
        out["mae"] = (d * ((lo if d == 1 else hi)[in_trade] - entry)).min() / dist
        out["mfe"] = (d * ((hi if d == 1 else lo)[in_trade] - entry)).max() / dist
    return out


def line(name: str, rows: list[dict], key: str) -> str:
    v = [r[key] for r in rows if key in r]
    se = st.stdev(v) / len(v) ** 0.5 if len(v) > 1 else 0
    return f"{name:>10}: {st.fmean(v):+.3f}R ± {se:.3f}, win {100 * sum(x > 0 for x in v) / len(v):.0f}%, total {sum(v):+.1f}R"


def main() -> None:
    now = time.time()
    trades = json.loads(broker.STORE.read_text())["trades"]
    groups: dict[str, list[dict]] = defaultdict(list)
    skipped = 0
    for x in trades:
        r = None
        for wait in (0, 45, 90):  # the exchange's request limit: wait and ask again (fetched windows are cached)
            time.sleep(wait)
            try:
                r = replay(x, now)
                break
            except Exception as e:  # noqa: BLE001 - a delisted or renamed coin is counted, not fatal
                why = str(e)[:60]
        else:
            print("  no bars:", x["symbol"], why)
        if r is None:
            skipped += 1
            continue
        s = x.get("setup") or {}
        groups[s.get("strategy") or s.get("order") or "no setup"].append(r)
        groups["ALL"].append(r)
    print(f"{len(trades)} closed trades, {skipped} without a target or bars")
    for g, rows in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        if len(rows) < 20:
            continue
        print(f"\n== {g}: {len(rows)} trades, plan R:R median {st.median(r['rr'] for r in rows):.2f}")
        print(line("actual", rows, "r"))
        print(line("plan held", rows, "plan"))
        for k in STOPS:
            print(line(f"stop x{k}", rows, f"s{k}"))
        for m in TARGETS:
            print(line(f"target x{m}", rows, f"t{m}"))
        for q in ENTRIES:
            print(line(f"entry -{q}R", rows, f"e{q}") + f", filled {100 * st.fmean(r[f'e{q}_fill'] for r in rows):.0f}%")
        stops = [r for r in rows if r.get("stopped")]
        back = [r for r in stops if r["came_back"]]
        win = [r for r in rows if r["r"] > 0 and "mae" in r]
        print(f"  plan stop-outs {len(stops)}: reached the target later (inside 48h) {len(back)} ({100 * len(back) / max(len(stops), 1):.0f}%), "
              f"after going a median {st.median([r['past_stop'] for r in back]) if back else 0:.2f}R past the stop")
        if win:
            print(f"  winners {len(win)}: median worst dip {st.median(r['mae'] for r in win):+.2f}R, never past -0.5R {100 * sum(r['mae'] > -0.5 for r in win) / len(win):.0f}%; "
                  f"median peak {st.median(r['mfe'] for r in win):+.2f}R against a result of {st.median(r['r'] for r in win):+.2f}R")


if __name__ == "__main__":
    main()
