"""Trade simulator for the LIT AMD research: one trade at a time per instrument, bar by bar on 1m (or 5m) bars.

A signal is (decision bar index i, side +1/-1, entry type, entry level, stop, target, flat-by time). Fills:
- market: at bar i+1's open (the bar after the decision bar closed).
- limit: a resting order at `level` from bar i+1 on, filled only if a bar trades THROUGH it by one tick (low < level -
  tick for a buy); the fill price is the level. Unfilled by `expire` → no trade (0R, counted in the fill rate).
- stop: filled when a bar trades through `level` (at max(open, level) for a buy: a gap fills at the open).
Exits, checked from the fill bar on (the fill bar itself is checked only for the stop and the target beyond the fill):
- stop and target touched in the same bar → the stop counts (conservative, no intrabar path assumed).
- a gap through the stop fills at the bar's open (worse than the stop).
- flat at the first bar whose start is at/after `flat_by` (its open), and never across a gap of more than
  `max_gap_min` minutes (the 17:00 New York break, NQ's roll), which exits at the last bar's close before the gap.
R is measured against the PLANNED risk |reference - stop| (reference = the decision bar's close for a market order,
the order level otherwise), because a position is sized from it before the fill; costs (one fill each side,
`cost_side` price units, times `cost_mult`) are subtracted from the P&L before dividing by that risk. A fill already
through the stop exits at once at the fill price (costs paid).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class Signal:
    i: int                 # decision bar (closed) index
    side: int              # +1 long, -1 short
    kind: str              # "market" | "limit" | "stop"
    level: float           # limit/stop price; ignored for market
    stop: float
    target: float          # absolute price; np.nan = none (time exit only)
    flat_by: pd.Timestamp  # exit at the first bar starting at/after this time (UTC)
    expire: pd.Timestamp | None = None  # limit/stop orders cancelled at this time (UTC)
    tag: str = ""
    max_hold: pd.Timedelta | None = None  # time exit this long after the fill (at the first bar starting at/after it)
    meta: dict | None = None  # levels and flags carried to the trade row (confluences, controls)


def run(bars: pd.DataFrame, signals: list[Signal], cost_side, tick: float, cost_mult: float = 1.0,
        max_gap_min: float = 30.0, manage: dict | None = None, tick_rel: bool = False) -> pd.DataFrame:
    """Simulates `signals` in time order; a signal that comes while a trade is open or an order rests is skipped.
    `cost_side(price) -> price units`. `manage` = {"be_at_r": 1.0} moves the stop to entry at +1R (checked on closes)."""
    t = bars.index.as_unit("ns")  # pandas 3 indexes may be in us or ms; every time test below is in ns
    o, h, lo, c = (bars[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    gap_after = np.r_[np.diff(t.asi8) / 6e10 > max_gap_min, True]  # bar k is the last before a break
    tvals = t.asi8
    out = []
    busy_until = -1
    tick0 = tick
    for s in sorted(signals, key=lambda z: z.i):
        if s.i <= busy_until or s.i + 1 >= len(t):
            continue
        if s.kind == "market" and gap_after[s.i]:
            continue  # a decision on the last bar before a break never fills across it
        tick = tick0 * c[s.i] if tick_rel else tick0  # a relative tick is priced at the decision close
        k = s.i + 1
        flat_ns = s.flat_by.value
        exp_ns = (s.expire.value if s.expire is not None else flat_ns)
        fill = np.nan
        # ── entry ──
        if s.kind == "market":
            if tvals[k] >= flat_ns:
                continue
            fill = o[k]
        else:
            while k < len(t) and tvals[k] < exp_ns:
                if s.kind == "limit":
                    hit = lo[k] < s.level - tick if s.side > 0 else h[k] > s.level + tick
                    # a bar that opens beyond the limit fills at its open (the price it traded), else at the level
                    px = min(o[k], s.level) if s.side > 0 else max(o[k], s.level)
                else:  # stop entry
                    hit = h[k] >= s.level if s.side > 0 else lo[k] <= s.level
                    px = max(o[k], s.level) if s.side > 0 else min(o[k], s.level)
                if hit:
                    fill = px
                    break
                if gap_after[k]:  # orders do not rest across a break; the order ends on this bar
                    break
                k += 1
            if np.isnan(fill):
                out.append(dict(sig_t=t[s.i], side=s.side, tag=s.tag, filled=False, r=0.0, **(s.meta or {})))
                busy_until = min(k, len(t) - 1)
                continue
        # R is against the PLANNED risk (decision close for market orders, the order level otherwise): the size is set
        # from it before the fill. (Fill-based risk blew up to |R| ~ 1e7 when an open landed a tick from the stop.)
        ref = c[s.i] if s.kind == "market" else s.level
        risk = abs(ref - s.stop)
        if risk <= 0:
            continue  # not a tradable plan
        if (s.side > 0 and s.stop >= fill) or (s.side < 0 and s.stop <= fill):
            # the fill is already through the stop: the stop triggers at once, out at the fill, costs paid
            cost = 2 * cost_side(fill) * cost_mult
            out.append(dict(sig_t=t[s.i], entry_t=t[k], exit_t=t[k], side=s.side, tag=s.tag, filled=True, entry=fill,
                            stop=s.stop, target=s.target, exit=fill, why="stop_at_fill", risk=risk, r=-cost / risk,
                            r_gross=0.0, cost_r=cost / risk, **(s.meta or {})))
            busy_until = k
            continue
        stop = s.stop
        if s.max_hold is not None:
            flat_ns = min(flat_ns, tvals[k] + s.max_hold.value)
        # ── exit ──
        j, exit_px, why = k, np.nan, ""
        while j < len(t):
            if j > k and tvals[j] >= flat_ns:
                exit_px, why = o[j], "time"
                break
            # a limit or stop fill happens inside bar k: its high/low may have come before the fill, so on that bar
            # only the stop counts (conservative); a market fill is at bar k's open, so all of bar k follows it
            tgt_ok = not np.isnan(s.target) and (j > k or s.kind == "market")
            if s.side > 0:
                if lo[j] <= stop:
                    exit_px, why = (min(o[j], stop) if j > k else stop), "stop"
                    break
                # a target is a resting limit: it needs a trade THROUGH it by a tick, like the limit entries; a bar
                # opening beyond it (or a market fill at such an open) exits at that open
                if tgt_ok and h[j] > s.target + tick:
                    exit_px, why = (max(o[j], s.target) if (j > k or s.kind == "market") else s.target), "target"
                    break
            else:
                if h[j] >= stop:
                    exit_px, why = (max(o[j], stop) if j > k else stop), "stop"
                    break
                if tgt_ok and lo[j] < s.target - tick:
                    exit_px, why = (min(o[j], s.target) if (j > k or s.kind == "market") else s.target), "target"
                    break
            if manage and "be_at_r" in manage and (c[j] - fill) * s.side >= manage["be_at_r"] * risk:
                stop = fill if (stop - fill) * s.side < 0 else stop
            if gap_after[j]:
                exit_px, why = c[j], "break"
                break
            j += 1
        if np.isnan(exit_px):
            j = len(t) - 1
            exit_px, why = c[j], "end"
        cost = (cost_side(fill) + cost_side(exit_px)) * cost_mult
        pnl = (exit_px - fill) * s.side - cost
        out.append(dict(sig_t=t[s.i], entry_t=t[k], exit_t=t[j], side=s.side, tag=s.tag, filled=True, entry=fill,
                        stop=s.stop, target=s.target, exit=exit_px, why=why, risk=risk, r=pnl / risk,
                        r_gross=(exit_px - fill) * s.side / risk, cost_r=cost / risk, **(s.meta or {})))
        busy_until = j
    return pd.DataFrame(out)


def _selftest() -> None:
    idx = pd.date_range("2024-01-02 14:00", periods=8, freq="1min", tz="UTC")
    b = pd.DataFrame({"open": [100, 100, 101, 102, 103, 104, 105, 106.0],
                      "high": [100.5, 101, 102, 103, 104, 105, 106, 107.0],
                      "low": [99.5, 99.8, 100.5, 101.5, 102.5, 103.5, 104.5, 105.5],
                      "close": [100, 101, 102, 103, 104, 105, 106, 107.0]}, index=idx)
    flat = idx[-1] + pd.Timedelta("1min")
    # long at bar 1 open (100), stop 99, target 104 → target hit on bar 4 (high 104) → +4R gross
    r = run(b, [Signal(0, 1, "market", 0, 99.0, 104.0, flat)], lambda p: 0.0, 0.01)
    assert r.iloc[0].why == "target" and abs(r.iloc[0].r - 4.0) < 1e-9, r
    # same bar touches stop and target → stop wins
    b2 = b.copy()
    b2.iloc[2, b2.columns.get_loc("low")] = 98.0
    b2.iloc[2, b2.columns.get_loc("high")] = 105.0
    r = run(b2, [Signal(0, 1, "market", 0, 99.0, 104.0, flat)], lambda p: 0.0, 0.01)
    assert r.iloc[0].why == "stop" and abs(r.iloc[0].r + 1.0) < 1e-9, r
    # limit buy at 100.4 needs a trade through (low < 100.39): bar 1 low 99.8 → fill 100.4
    # limit buy at 99.9 needs a trade through (low < 99.89): bar 1 low 99.8, open 100 above it → fill at 99.9
    r = run(b, [Signal(0, 1, "limit", 99.9, 99.0, 103.0, flat)], lambda p: 0.0, 0.01)
    assert r.iloc[0].filled and r.iloc[0].entry == 99.9, r
    # limit buy at 100.4 with bar 1 opening at 100 (below it): fills at the open, the price that traded
    r = run(b, [Signal(0, 1, "limit", 100.4, 99.0, 103.0, flat)], lambda p: 0.0, 0.01)
    assert r.iloc[0].filled and r.iloc[0].entry == 100.0, r
    # a target only touched (high == target) does not fill: bar 4 high 104 = target, bar 5 high 105 → exit 104 open
    r = run(b, [Signal(0, 1, "market", 0, 99.0, 104.0, flat)], lambda p: 0.0, 0.01)
    assert r.iloc[0].exit_t == idx[5] and r.iloc[0].exit == 104.0, r
    # costs: 0.5 a side on a 1.0 risk → −1R gross becomes −2R
    r = run(b2, [Signal(0, 1, "market", 0, 99.0, 104.0, flat)], lambda p: 0.5, 0.01)
    assert abs(r.iloc[0].r + 2.0) < 1e-9, r
    # planned risk: decision close 100 (bar 0), stop 99 → risk 1; a next open at 99.0001 must not blow R up
    b4 = b.copy()
    b4.iloc[1, b4.columns.get_loc("open")] = 99.0001
    b4.iloc[1, b4.columns.get_loc("low")] = 98.0
    r = run(b4, [Signal(0, 1, "market", 0, 99.0, 104.0, flat)], lambda p: 0.0, 0.01)
    assert abs(r.iloc[0].r - (99.0 - 99.0001)) < 1e-9, r
    # a fill through the stop (open 98.5 < stop 99) exits at once: R = -costs / planned risk
    b4.iloc[1, b4.columns.get_loc("open")] = 98.5
    r = run(b4, [Signal(0, 1, "market", 0, 99.0, 104.0, flat)], lambda p: 0.1, 0.01)
    assert r.iloc[0].why == "stop_at_fill" and abs(r.iloc[0].r + 0.2) < 1e-9, r
    # an unfilled limit that meets a break must not block later signals (bug found 2026-12-13: it blocked all)
    idx2 = idx.append(pd.date_range("2024-01-02 16:00", periods=4, freq="1min", tz="UTC"))
    b3 = pd.concat([b, b.iloc[:4]]).set_axis(idx2)
    far = idx2[-1] + pd.Timedelta("1D")
    r = run(b3, [Signal(0, 1, "limit", 50.0, 49.0, 60.0, far, expire=far),
                 Signal(8, 1, "market", 0, 99.0, 101.0, far)], lambda p: 0.0, 0.01)
    assert len(r) == 2 and not r.iloc[0].filled and r.iloc[1].filled, r
    print("sim selftest ok")


if __name__ == "__main__":
    _selftest()
