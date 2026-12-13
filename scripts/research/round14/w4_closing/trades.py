"""Step 3: every trade of every version over the whole window, written with its date and gate flags. Reads nothing about
results; the design report filters entries <= 2022-06-30 and the validation file is read only after finalists.json exists.

  .venv/bin/python trades.py [--workers 4]        -> work/trades.parquet  (18 pre-registered versions, PREREG.md)
  .venv/bin/python trades.py r13                  -> work/r13_f2.parquet  (round 13's F2 rule, for the reconciliation)
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
from core import (BUY, EQUITY, MAXPOS_PCT, RISK_PCT, SELL, ara_arb, ceil_tick, day, exit_path, floor_tick, load,  # noqa: E402
                  locked, tick)

XS = (1.5, 2.0, 2.5)                    # markdown threshold, % of the last continuous price
CAP_A, CAP_B = 0.10, 0.10               # order value as a share of auction volume (A) / post-closing volume (B)
UNIV: dict = {}


def _init() -> None:
    global UNIV
    UNIV = core.universe(pd.read_parquet(core.WORK / "days.parquet"))


def size_value(fill: float, stop: float) -> float:
    return min(RISK_PCT / 100 * EQUITY / ((fill - stop) / fill), MAXPOS_PCT / 100 * EQUITY)


def finish(base: dict, cell: str, entry: str, X: float, D: int, fill: float, f_slip: int, stop: float, tgt: float,
           segs, ntf: bool, extra: dict) -> dict | None:
    """Simulate the exit and cost the trade at 1x and at the 2x stress. 1x: a resting limit / auction fill and a limit
    target carry no slippage; entry C (market at the open), stops and time exits carry 1 tick. 2x: fees doubled, every
    slipped fill carries 2 ticks, and the limit fills (entry A/B, target) carry 1 tick."""
    if not stop < fill - 1e-9:
        return None
    ex, why, lk = exit_path(segs, fill, stop, tgt, ntf)
    pnl = ex - fill - (BUY * fill + SELL * ex)
    R, pct = pnl / (fill - stop), 100 * pnl / fill
    ex2, _, _ = exit_path(segs, fill, stop, tgt, ntf, slip_t=2, slip_target=1)
    fill2 = fill + tick(fill)  # 2x: one more tick on the entry (A/B: 0 -> 1 tick, C: 1 -> 2 ticks)
    pnl2 = ex2 - fill2 - 2 * (BUY * fill2 + SELL * ex2)
    return {**base, "cell": cell, "entry": entry, "X": X, "D": D, "fill": fill, "stop": stop, "target": tgt, "exit": ex,
            "why": why, "R": R, "pct": pct, "R2x": pnl2 / (fill - stop), "pct2x": 100 * pnl2 / fill2,
            "rr_plan": (tgt - fill) / (fill - stop), "stop_pct": (fill - stop) / fill, "tgt_pct": (tgt - fill) / fill,
            "time_exit_locked": lk, **extra}


def stock(code: str) -> list[dict]:
    a = load(code)
    if a is None:
        return []
    U = UNIV.get(code, {})
    out: list[dict] = []
    nd = len(a["days"])
    cache: dict[int, dict] = {}

    def D(i: int) -> dict:
        if i not in cache:
            cache[i] = day(a, i)
        return cache[i]

    for i in range(1, nd - 1):
        dt = a["days"][i]
        u = U.get(dt)
        if u is None:
            continue
        pc, up20 = u
        d = D(i)
        if d["jc"] < 0 or d["cpi"] < 0 or d["mod"][d["cpi"]] != core.CLOSE_MIN:   # strict: a real 15:00 auction bar
            continue
        nxt = i + 1
        if (a["days"][nxt] - dt).days > 5:
            continue
        dn = D(nxt)
        if dn["s1_end"] < 0 or dn["jc"] < 0:
            continue
        cp = d["cpi"]
        cprint = d["close"][cp]
        L = d["close"][d["jc"]]
        gap = L - cprint
        if gap <= 0:
            continue
        ara_n, arb_n = ara_arb(cprint)
        o0 = dn["open"][0]
        if o0 < arb_n - tick(arb_n) or o0 > ara_n + tick(ara_n):   # outside the auto-rejection band: split or other corporate action
            if cprint <= L * (1 - XS[0] / 100) + 1e-9:
                out.append({"code": code, "date": dt, "cell": "DROP_corp"})
            continue
        v_auc, v_post = d["volume"][cp] * cprint, d["volume"][cp + 1:].sum() * cprint
        base = {"code": code, "date": dt, "L": L, "cprint": cprint, "md": 100 * gap / L, "v_auc": v_auc, "v_post": v_post,
                "up20": up20, "dow": dt.dayofweek}
        s1 = (dn, 0, dn["s1_end"], arb_n)
        cl = (dn, 0, dn["jc"], arb_n)
        for X in XS:
            if not cprint <= L * (1 - X / 100) + 1e-9:
                continue
            xs = f"{int(round(X * 10))}"
            fill = cprint
            half = floor_tick(fill - gap / 2)
            full = floor_tick(fill - gap)
            specs = [("A", 1, half, L, [s1]), ("A", 2, half, ceil_tick(L + gap / 2), [s1]), ("A", 3, half, L, [cl]),
                     ("A", 4, full, L, [s1]), ("B", 1, half, L, [s1])]
            for ent, Dn, stop, tgt, segs in specs:
                if not stop < fill:
                    continue
                q = size_value(fill, stop)
                cap, v = (CAP_A, v_auc) if ent == "A" else (CAP_B, v_post)
                r = finish(base, f"{ent}_X{xs}_D{Dn}", ent, X, Dn, fill, 0, stop, tgt, segs, False,
                           {"Q": q, "gate": bool(q <= cap * v)})
                if r:
                    out.append(r)
            # entry C: market buy at the next opening auction (+1 tick) unless the gap already closed by more than half
            o = dn["open"][0]
            fc = o + tick(o)
            if fc <= cprint + gap / 2 + 1e-9 and not locked(dn, False, ara_n)[0] and fc < L:
                stop = floor_tick(fc - (L - fc) / 2)
                r = finish(base, f"C_X{xs}_D1", "C", X, 1, fc, 1, stop, L, [s1], True, {"Q": size_value(fc, stop) if stop < fc else np.nan,
                                                                                        "gate": True})
                if r:
                    out.append(r)
    return out


def r13_f2(code: str) -> list[dict]:
    """Round 13's F2 rule verbatim (part2.py): m ticks below the last continuous price, fill at the print, no slippage."""
    a = load(code)
    if a is None:
        return []
    U = UNIV.get(code, {})
    out = []
    nd = len(a["days"])
    for i in range(1, nd - 1):
        dt = a["days"][i]
        u = U.get(dt)
        if u is None:
            continue
        pc, up20 = u
        d = day(a, i)
        if d["jc"] < 0 or d["cpi"] < 0:
            continue
        nxt = i + 1
        if (a["days"][nxt] - dt).days > 5:
            continue
        dn = day(a, nxt)
        if dn["s1_end"] < 0:
            continue
        cprint = d["close"][d["cpi"]]
        last_c = d["close"][d["jc"]]
        arb_n = ara_arb(cprint)[1]
        for m in (1, 3):
            lim = last_c - m * tick(last_c)
            if not cprint <= lim - tick(lim) + 1e-9:
                continue
            fill, tgt = cprint, last_c
            stop = floor_tick(fill - (tgt - fill) / 2)
            if not stop < fill:
                continue
            ex, why, lk = exit_path([(dn, 0, dn["s1_end"], arb_n)], fill, stop, tgt, False)
            pnl = ex - fill - (BUY * fill + SELL * ex)
            out.append({"code": code, "date": dt, "m": m, "up20": up20, "R": pnl / (fill - stop), "pct": 100 * pnl / fill, "why": why})
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "main"
    w = 4
    if "--workers" in sys.argv:
        w = int(sys.argv[sys.argv.index("--workers") + 1])
    fn, name = (r13_f2, "r13_f2") if mode == "r13" else (stock, "trades")
    codes = core.kb.codes("minutes")
    with ProcessPoolExecutor(w, initializer=_init) as ex:
        rows = [r for part in ex.map(fn, codes, chunksize=8) for r in part]
    df = pd.DataFrame(rows)
    df.to_parquet(core.WORK / f"{name}.parquet")
    print(name, len(df), "rows", df["cell"].nunique() if "cell" in df else df["m"].nunique(), "cells")
