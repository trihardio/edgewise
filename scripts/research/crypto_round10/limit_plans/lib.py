"""Crypto round 10, family limit_plans: shared paths, the design cut, and the exit walker.

The plans are D-157's stored history plans (scripts/research/crypto_round7/limits_hist/gen.py, made with the live
screener/limits.for_coin on closed spot candles; results in data/results/research/crypto_round7/limits_hist/work1_*).
walk2() is limits_hist/engine.walk copied rule by rule, plus the round-10 exit rules (B1 to B4). With no extra rule it
must give engine.walk's numbers exactly (checked in walk.py and selftest.py).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
LH = ROOT / "scripts" / "research" / "crypto_round7" / "limits_hist"
for p in (str(LH), str(ROOT / "scripts" / "research"), str(ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

import pandas as pd  # noqa: E402

OUT = ROOT / "data" / "results" / "research" / "crypto_round10" / "limit_plans"
OUT.mkdir(parents=True, exist_ok=True)
D157 = ROOT / "data" / "results" / "research" / "crypto_round7" / "limits_hist"
CUT = int(pd.Timestamp("2024-07-01", tz="UTC").timestamp())  # design = plans made (t_dec) before this
MAXBARS = 8760  # engine.MAXBARS: still open after this many 1h bars = marked at the last close

EXITS = ("hold", "prot", "b1", "b2", "b3", "b4")


def plans(kind: str, part: str, coin: str) -> pd.DataFrame:
    """One coin's stored D-157 plans of `kind`, design (t_dec < CUT) or holdout part. The design read asserts the cut."""
    k = 24 if kind == "intraday" else 1
    d = pd.read_parquet(D157 / f"work1_{kind}_k{k}" / f"{coin}.parquet")
    if d.empty:
        return d
    d = d[d["t_dec"] < CUT] if part == "design" else d[d["t_dec"] >= CUT]
    if part == "design":
        assert (d["t_dec"] < CUT).all()
    return d.reset_index(drop=True)


def walk2(sgn: int, fp: float, j0: int, stop: float, target: float, dist: float, B, cost, guard: dict | None = None,
          market: bool = False, b2: tuple[int, float] | None = None, far: float | None = None,
          be_at: float | None = None, leak: bool = False) -> dict:
    """engine.walk plus:
    b2 = (k, x): at the close of the k-th bar after the fill bar, a trade under +x R closes at the next bar's open;
    far: a 1h close beyond this price (against the trade; the level's far edge) closes it at the next bar's open,
         the fill bar's close included; the hard stop stays;
    be_at: once the best price of closed bars (a limit fill bar excluded, as broker._in_trade) reaches +be_at R, the
           stop goes to the entry price, acting from the next bar;
    leak (tests only): the close rules read the NEXT bar's close, a deliberate look into the future.
    Market closes are slipped like a stop fill. Reason: 0 stop, 1 target, 2 data end, 3 rule close."""
    ts, o, h, l, c = B.ts, B.o, B.h, B.l, B.c
    f, s = cost.fee, cost.slip
    jmax = min(len(ts), j0 + MAXBARS)
    t_in = ts[j0]
    rem, pnl, fees, fund = 1.0, 0.0, f * fp, 0.0
    parts = guard["partials"] if guard else []
    done, best, reason, j = 0, None, 2, j0
    be = fp * (1 + sgn * (2 * f + 2 * s))
    xp = fp
    pend = False
    bbest = None
    while j < jmax:
        op, hi, lo = o[j], h[j], l[j]
        fresh = j == j0
        if pend:  # a close decided on the last bar's close: out at this open
            xp = op * (1 - sgn * s)
            reason = 3
            break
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
                if 0 < q < rem:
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
            if not fresh or market:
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
        if be_at is not None:
            if not fresh or market:
                x = hi if sgn > 0 else lo
                bbest = x if bbest is None else (max(bbest, x) if sgn > 0 else min(bbest, x))
            if bbest is not None and sgn * (bbest - fp) / dist >= be_at:
                stop = max(stop, fp) if sgn > 0 else min(stop, fp)
        jc = j + 1 if leak else j  # the close the rules read
        if jc < len(ts):
            if b2 is not None and j == j0 + b2[0] and sgn * (c[jc] - fp) < b2[1] * dist:
                pend = True
            if far is not None and sgn * (c[jc] - far) < 0:
                pend = True
        j += 1
    if reason == 2:
        j = jmax - 1
        xp = c[j]
    pnl += sgn * rem * (xp - fp)
    fees += rem * xp * f
    fund += rem * cost.fund(t_in, ts[j])
    return {"r": (pnl - fees - sgn * fp * fund) / dist, "exit_ts": ts[j], "exit_j": j, "reason": reason, "xp": xp,
            "partial": done > 0}


def fill(sgn: int, L: float, stop: float, target: float, j0: int, expire_ts: float, B) -> tuple[int, float, float] | None:
    """engine.run_limit's order part: (fill bar, fill price, risk) or None when it never fills."""
    ts, o, h, l = B.ts, B.o, B.h, B.l
    j, n = j0, len(ts)
    while j < n and ts[j] < expire_ts:
        if (l[j] <= L) if sgn > 0 else (h[j] >= L):
            fp = min(L, o[j]) if sgn > 0 else max(L, o[j])
            dist = sgn * (fp - stop)
            if dist <= 0:
                dist = abs(L - stop)
            return j, fp, dist
        if (h[j] >= target) if sgn > 0 else (l[j] <= target):
            return None
        j += 1
    return None


def scaled(cost, k: float):
    """engine Cost with fees, slippage and funding times k (engine.Costs.scaled does the same to all three)."""
    from engine import Cost
    return Cost(cost.fee * k, cost.slip * k, cost.ft, None if cost.fc is None else [x * k for x in cost.fc])


def exit_args(name: str, guard: dict, far: float, fp: float, dist: float, sgn: int, target: float) -> dict:
    """The walk2 keywords of each exit version. hold/b1..b4 have no protect; prot is the bot's protect (B5)."""
    return {"hold": {"target": target},
            "prot": {"target": target, "guard": guard},
            "b1": {"target": fp + sgn * dist},
            "b2": {"target": target, "b2": (4, 0.5)},
            "b3": {"target": target, "far": far},
            "b4": {"target": target, "be_at": 0.5}}[name]
