"""Trade engine for the limit-plan history study: the paper broker's rules (forwardtest/broker.py) on candle arrays.

Copied rule by rule from broker._fill_price / _open / _walk_order / _walk_position / _guard_stop / _partials:
- limit: fills on the first bar after the plan that trades at or through it, at the limit or the better open; the order
  ends unfilled at `expire_ts` or when a bar reaches the target first (a bar that touches both the limit and the target
  counts as a fill);
- every bar: the stop is checked first (a bar that holds both stop and target is a stop), a stop fill is slipped against
  the trader and gaps fill at the open; the fill bar checks only the stop (no target, no partial);
- protect exits (config/screener.yaml forward_bot.protect, read through broker.guard_cfg()): a third off at +1R, the stop
  to break-even at +1R, to +1R at +2R, trailing from +2.5R; the stop moves from the best price of CLOSED bars and acts
  from the next bar; a limit fill bar does not count towards the best price (broker._in_trade), a market fill bar does;
- costs: fee both sides (limit fills too: the broker charges the taker fee, no maker discount), slippage on stop and
  market fills only (never on limit or target fills), real funding from the Binance archive for a perp (a long pays a
  positive rate, a short receives it), settlements counted in (fill bar open, exit bar open].
R = net profit / (fill price - stop) for one unit, as broker._close (`pnl / risk`). Unfilled = 0R.
"""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass

MAXBARS = 8760  # a trade still open after this many bars is marked at its last close (no time stop in the live bot)


@dataclass
class Cost:
    fee: float                  # per side, a fraction of the price
    slip: float                 # against the trader on stop and market fills
    ft: list | None = None      # funding settlement times (s), ascending; None = no perp (spot costs, no funding)
    fc: list | None = None      # fc[k] = sum of the first k funding rates

    def fund(self, t0: float, t1: float) -> float:
        """Sum of the funding rates settled in (t0, t1]."""
        return 0.0 if not self.ft else self.fc[bisect_right(self.ft, t1)] - self.fc[bisect_right(self.ft, t0)]


@dataclass
class Bars:
    ts: list
    o: list
    h: list
    l: list
    c: list
    step: int


def walk(sgn: int, fp: float, j0: int, stop: float, target: float, dist: float, B: Bars, cost: Cost,
         guard: dict | None = None, market: bool = False) -> dict:
    """Walk one filled position from bar `j0` (its fill bar) to its exit. `dist`: the risk the R is measured against."""
    ts, o, h, l = B.ts, B.o, B.h, B.l
    f, s = cost.fee, cost.slip
    jmax = min(len(ts), j0 + MAXBARS)
    t_in = ts[j0]
    rem, pnl, fees, fund = 1.0, 0.0, f * fp, 0.0
    parts = guard["partials"] if guard else []
    done, best, reason, j = 0, None, 2, j0
    be = fp * (1 + sgn * (2 * f + 2 * s))  # broker._breakeven: the entry plus both sides' fees and slippage
    xp = fp
    while j < jmax:
        op, hi, lo = o[j], h[j], l[j]
        fresh = j == j0
        if (lo <= stop) if sgn > 0 else (hi >= stop):
            xp = (min(stop, op) if sgn > 0 else max(stop, op)) * (1 - sgn * s)
            reason = 0
            break
        if guard and not fresh:
            while done < len(parts):
                at, pct = parts[done]
                lv = fp + sgn * at * dist
                if not ((hi >= lv) if sgn > 0 else (lo <= lv)):
                    break
                done += 1
                q = pct / 100
                if 0 < q < rem:  # the last piece always rides to the stop, the target or an exit rule
                    px = max(lv, op) if sgn > 0 else min(lv, op)
                    pnl += sgn * q * (px - fp)
                    fees += q * px * f
                    fund += q * cost.fund(t_in, ts[j])
                    rem -= q
        if not fresh and ((hi >= target) if sgn > 0 else (lo <= target)):
            xp = max(target, op) if sgn > 0 else min(target, op)
            reason = 1
            break
        if guard:
            if not fresh or market:  # broker._in_trade
                x = hi if sgn > 0 else lo
                best = x if best is None else (max(best, x) if sgn > 0 else min(best, x))
            b = fp if best is None else best
            reached = sgn * (b - fp) / dist
            lv = [fp + sgn * to * dist for at, to in guard.get("lock") or [] if reached >= at]
            if guard.get("breakeven_at_r") is not None and reached >= guard["breakeven_at_r"]:
                lv.append(be)
            if guard.get("trail") and reached >= guard["trail"][0]:
                lv.append(b - sgn * guard["trail"][1] * dist)
            for v in lv:
                stop = max(stop, v) if sgn > 0 else min(stop, v)
        j += 1
    if reason == 2:  # data ended or MAXBARS: marked at the last close
        j = jmax - 1
        xp = B.c[j]
    pnl += sgn * rem * (xp - fp)
    fees += rem * xp * f
    fund += rem * cost.fund(t_in, ts[j])
    return {"r": (pnl - fees - sgn * fp * fund) / dist, "fee_r": fees / dist, "fund_r": sgn * fp * fund / dist,
            "exit_ts": ts[j], "exit_j": j, "reason": reason, "xp": xp, "partial": done > 0}


def run_limit(sgn: int, L: float, stop: float, target: float, j0: int, expire_ts: float, B: Bars, cost: Cost,
              guard: dict | None = None) -> dict:
    """A limit order placed after the bar before `j0`, ending at `expire_ts`."""
    ts, o, h, l = B.ts, B.o, B.h, B.l
    j, n = j0, len(ts)
    while j < n and ts[j] < expire_ts:
        if (l[j] <= L) if sgn > 0 else (h[j] >= L):
            fp = min(L, o[j]) if sgn > 0 else max(L, o[j])
            dist = sgn * (fp - stop)
            if dist <= 0:  # a gap through the stop: the broker still opens it; measure R against the planned risk
                dist = abs(L - stop)
            return {"filled": True, "fill_ts": ts[j], "fp": fp, "dist": dist, **walk(sgn, fp, j, stop, target, dist, B, cost, guard)}
        if (h[j] >= target) if sgn > 0 else (l[j] <= target):
            return {"filled": False, "end_ts": ts[j] + B.step, "why": "target"}
        j += 1
    return {"filled": False, "end_ts": expire_ts, "why": "expired"}


def run_market(sgn: int, j0: int, dist: float, rt: float, B: Bars, cost: Cost, guard: dict | None = None) -> dict | None:
    """A market order at the open of bar `j0`, with a stop `dist` and a target `rt` away from the fill."""
    if j0 >= len(B.ts):
        return None
    fp = B.o[j0] * (1 + sgn * cost.slip)
    return {"filled": True, "fill_ts": B.ts[j0], "fp": fp, "dist": dist,
            **walk(sgn, fp, j0, fp - sgn * dist, fp + sgn * rt, dist, B, cost, guard, market=True)}


if __name__ == "__main__":  # hand-made checks of the rules above
    G = {"partials": [[1.0, 33]], "breakeven_at_r": 1.0, "lock": [[2.0, 1.0]], "trail": None}
    c0 = Cost(0.0, 0.0)
    mk = lambda rows: Bars(list(range(len(rows))), *(list(x) for x in zip(*rows)), step=1)  # noqa: E731  rows: (o, h, l, c)
    # long limit 100, stop 99, target 102: bar 0 touches 100 and the stop -> stopped on the fill bar
    r = run_limit(1, 100, 99, 102, 0, 10, mk([(101, 101, 98.5, 100)]), c0)
    assert r["filled"] and r["reason"] == 0 and abs(r["r"] + 1) < 1e-9, r
    # fills at 100 (bar 0), bar 1 reaches the target 102 -> +2R
    r = run_limit(1, 100, 99, 102, 0, 10, mk([(101, 101, 99.5, 101), (101, 102.5, 100.5, 102)]), c0)
    assert r["reason"] == 1 and abs(r["r"] - 2) < 1e-9, r
    # target printed before the limit fills -> the order is dropped
    r = run_limit(1, 100, 99, 102, 0, 10, mk([(101, 102.5, 100.5, 102), (101, 101, 99.5, 100)]), c0)
    assert not r["filled"] and r["why"] == "target", r
    # a bar that touches both the limit and the target counts as a fill (then the fill bar checks only the stop)
    r = run_limit(1, 100, 99, 102, 0, 10, mk([(101, 102.5, 99.8, 102), (101, 102.5, 100.5, 102)]), c0)
    assert r["filled"] and r["exit_j"] == 1, r
    # limit never touched inside the wait -> expired
    r = run_limit(1, 100, 99, 102, 0, 2, mk([(101, 101, 100.5, 101)] * 3 + [(100, 100, 99.5, 100)]), c0)
    assert not r["filled"] and r["why"] == "expired", r
    # protect: fill bar 0; bar 1 reaches +1R (101): third off at 101; stop to BE (100) from bar 2; bar 2 falls back -> stop at 100
    r = run_limit(1, 100, 99, 102, 0, 10, mk([(100, 100.5, 99.8, 100), (100.5, 101.2, 100.2, 101), (100.8, 100.9, 99.9, 100)]), c0, G)
    assert r["reason"] == 0 and abs(r["r"] - 0.33) < 1e-9, r  # 1/3 of 1R, the rest at break-even
    # the same path held to the stop: bar 2 low 99.9 > stop 99 -> still open, no exit -> censored at the last close
    r = run_limit(1, 100, 99, 102, 0, 10, mk([(100, 100.5, 99.8, 100), (100.5, 101.2, 100.2, 101), (100.8, 100.9, 99.9, 100)]), c0)
    assert r["reason"] == 2, r
    # short mirror: limit 100, stop 101, target 98; bar 1 reaches 98 -> +2R
    r = run_limit(-1, 100, 101, 98, 0, 10, mk([(99, 100.2, 99, 99.5), (99, 99.5, 97.5, 98)]), c0)
    assert r["reason"] == 1 and abs(r["r"] - 2) < 1e-9, r
    # costs: fee 0.1% both ways on a 1R-wide trade (100 vs 99): -1R stop costs 0.1+0.099 -> r = -(1 + .2)
    r = run_limit(1, 100, 99, 102, 0, 10, mk([(101, 101, 98.5, 100)]), Cost(0.001, 0.0))
    assert abs(r["r"] - (-1 - 0.001 * 100 - 0.001 * 99)) < 1e-9, r
    # funding: 2 settlements of +0.01% while long -> 0.01% * 2 * 100 / 1 = -0.02R
    r = run_limit(1, 100, 99, 102, 0, 10, mk([(101, 101, 99.5, 101), (101, 101, 99.5, 101), (101, 101, 99.5, 101), (101, 102.5, 100.5, 102)]),
                  Cost(0.0, 0.0, [1.5, 2.5], [0.0, 0.0001, 0.0002]))
    assert abs(r["r"] - (2 - 0.02)) < 1e-9, r
    print("engine self-test ok")
