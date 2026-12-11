"""Order simulator for W2 (fills, exits, costs, locks as in PREREG.md). Reconciled against engine.run in reconcile.py.

An order is a dict:
  i      signal bar (decided at its close)
  kind   'open' (market at bar i+1 open) | 'at' (market at the open of bar `at`) | 'limit' (resting buy at `lim`,
         live bars i+1 .. `until` inclusive)
  stop   absolute stop price, or `stop_dist` (stop = fill - dist, engine style)
  target absolute target price, or `tgt_r` (fill + r * (fill - stop)), or none
  day_exit  sell at the close of the last bar of session-day k (entry day = 1); cap_days: same, hard cap
  exit_when (bool array, decided on a close, exit next open), tstop / soft (bars, engine semantics)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from data import bands, ceil_tick, floor_tick

BF, SF = 0.0015, 0.0025


def tk(p: float) -> float:
    return 1.0 if p < 200 else 2.0 if p < 500 else 5.0 if p < 2000 else 10.0 if p < 5000 else 25.0


class Arr:
    def __init__(self, a: pd.DataFrame):
        self.t = a.index
        self.o, self.h, self.l, self.c = (a[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        self.v = a["volume"].to_numpy(float)
        self.dn = a["dayn"].to_numpy()
        self.n = len(a)
        last = a.groupby("dayn")["pos"].transform("max").to_numpy()
        self.dlast = a["pos"].to_numpy() == last
        pc = a["pc"].to_numpy(float)
        days = a["day"].to_numpy()
        up = np.full(self.n, np.inf)
        dn = np.full(self.n, -np.inf)
        cache: dict = {}
        for j in range(self.n):
            if np.isfinite(pc[j]):
                key = (days[j], pc[j])
                if key not in cache:
                    cache[key] = bands(pd.Timestamp(days[j]), pc[j])
                up[j], dn[j] = cache[key]
        self.lock_up = self.l >= up  # whole bar at or above the upper limit: no buy fill
        self.lock_dn = self.h <= dn  # whole bar at or below the lower limit: no sell fill


def _exit(A: Arr, e_i: int, entry: float, stop: float, target: float, od: dict, k: float, tt: bool, locks: bool,
          limit_bar: bool):
    o, h, l, c, dn = A.o, A.h, A.l, A.c, A.dn
    ew = od.get("exit_when")
    tstop, soft = od.get("tstop"), od.get("soft")
    end_day = dn[e_i] + od["day_exit"] - 1 if od.get("day_exit") else None
    cap_day = dn[e_i] + od["cap_days"] - 1 if od.get("cap_days") else None
    carry = None  # an exit that could not fill in a lower-locked bar

    def sell(i, px, why):
        return i, px - k * tk(px), why

    for i in range(e_i, A.n):
        locked = locks and A.lock_dn[i]
        if i > e_i:
            if carry and not locked:
                return sell(i, o[i], carry)
            why = None
            if ew is not None and ew[i - 1]:
                why = "exit_rule"
            elif tstop and (i - 1 - e_i + 1) >= tstop:
                why = "time_stop"
            elif soft and (i - 1 - e_i + 1) >= soft and c[i - 1] > entry:
                why = "soft_time_stop"
            if od.get("x_open") == i:
                why = why or "planned_open"
            if why:
                if locked:
                    carry = carry or why
                    continue
                return sell(i, o[i], why)
        if carry:
            continue
        if o[i] <= stop or l[i] <= stop:
            if locked:
                carry = "stop_locked"
                continue
            if o[i] <= stop and not (limit_bar and i == e_i):
                return sell(i, o[i], "stop_gap")
            return sell(i, min(stop, o[i]) if limit_bar and i == e_i else stop, "stop")
        if not (limit_bar and i == e_i) and np.isfinite(target):
            thr = target + (tk(target) if tt else 0.0)
            if h[i] >= thr:
                return i, max(o[i], target), "target"
        if od.get("x_close") == i:
            if locked:
                carry = "planned_close"
                continue
            return sell(i, c[i], "planned_close")
        if A.dlast[i] and ((end_day is not None and dn[i] >= end_day) or (cap_day is not None and dn[i] >= cap_day)):
            if locked:
                carry = "time"
                continue
            return sell(i, c[i], "time")
    return sell(A.n - 1, c[-1], "end_of_data")


def run_orders(A: Arr, orders: list[dict], k: float = 1.0, tt: bool = True, locks: bool = True) -> list[dict]:
    """Orders in signal order; one trade or pending order at a time. Returns one row per order that was not skipped
    as busy: filled or not, with R and net % (fees x k, k ticks a market fill)."""
    out = []
    busy = -1
    o, l = A.o, A.l
    for od in orders:
        first = od["at"] if od["kind"] == "at" else od["i"] + 1
        if first >= A.n or first <= busy:
            continue
        row = {"i": od["i"], "sig_time": A.t[od["i"]], "filled": False, "R": 0.0, "pct": 0.0}
        row.update({kk: od[kk] for kk in ("sigval", "tag") if kk in od})
        e_i, entry, limit_bar = None, None, False
        if od["kind"] in ("open", "at"):
            if not (locks and A.lock_up[first]):
                e_i, entry = first, o[first] + k * tk(o[first])
            busy = first
        else:
            lim, until = od["lim"], min(od["until"], A.n - 1)
            for i in range(first, until + 1):
                stop_abs = od.get("stop")
                if stop_abs is not None and o[i] <= stop_abs:  # opened past the stop: the setup is gone
                    break
                if l[i] <= lim - (tk(lim) if tt else 0.0):
                    e_i, entry, limit_bar = i, min(o[i], lim), True
                    break
            busy = e_i if e_i is not None else until
        if e_i is None:
            out.append(row)
            continue
        if "stop_dist" in od:
            stop = entry - od["stop_dist"]
        elif "stop_pct" in od:
            stop = float(floor_tick(entry * (1 - od["stop_pct"])))
        else:
            stop = od["stop"]
        if not entry - stop > 0:
            out.append(row)
            continue
        if "tgt_r" in od:
            target = entry + od["tgt_r"] * (entry - stop)
        elif "tgt_pct" in od:
            target = float(ceil_tick(entry * (1 + od["tgt_pct"])))
        elif "tgt_dist" in od:
            target = entry + od["tgt_dist"]
        else:
            target = od.get("target", np.inf)
        x_i, x_px, why = _exit(A, e_i, entry, stop, target, od, k, tt, locks, limit_bar)
        net = (x_px - entry) - k * (BF * entry + SF * x_px)
        row.update({"filled": True, "e_i": e_i, "x_i": x_i, "entry_time": A.t[e_i], "exit_time": A.t[x_i],
                    "entry": entry, "stop": stop, "target": target, "exit": x_px, "reason": why,
                    "R": net / (entry - stop), "pct": 100 * net / entry, "bars": x_i - e_i + 1,
                    "days": int(A.dn[x_i] - A.dn[e_i] + 1), "plan_rr": (target - entry) / (entry - stop)})
        busy = x_i
        out.append(row)
    return out
