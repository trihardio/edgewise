"""W5 Part 2: three sub-hourly IDX families on the minute path (PREREG.md, Part 2). Long only.

F1 BSJP (buy the strong close, sell next morning), F2 closing-print markdown reversal, F3 session-2 VWAP reload;
12 cells. Every trade of every cell over the whole window is written with its entry date; p2_report.py reads the
design part, names the finalists, and only then looks at the holdout.

  .venv/bin/python scripts/research/idx_round13/w5_minutes/part2.py trades [--workers 4]
  .venv/bin/python scripts/research/idx_round13/w5_minutes/part2.py controls CELL [CELL] [--workers 4]

Writes data/results/research/idx_round13/w5_minutes/{p2_trades.parquet, p2_ctrl_<cell>.parquet}.
"""
from __future__ import annotations

import argparse
import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kaggle_bars as kb  # noqa: E402

ROOT = HERE.parents[3]
OUT = ROOT / "data" / "results" / "research" / "idx_round13" / "w5_minutes"
TZ = "Asia/Jakarta"
CLOSE_MIN, CONT_END = 15 * 60, 14 * 60 + 50
BUY, SELL = 0.15 / 100, 0.25 / 100
VAL_FLOOR, PX_FLOOR = 10e9, 100.0
N_CTRL = 200
CELLS = [f"F1_X{x}_{e}" for x in (3, 5) for e in ("moc", "lim")] + \
        [f"F2_m{m}_{r}" for m in (1, 3) for r in ("all", "up")] + \
        [f"F3_Y{y}_{x}" for y in (2, 4) for x in ("c", "n")]


def tick(p: float) -> float:
    return 1.0 if p < 200 else 2.0 if p < 500 else 5.0 if p < 2000 else 10.0 if p < 5000 else 25.0


def floor_tick(p: float) -> float:
    return float(np.floor(p / tick(p) + 1e-9) * tick(p))


def ceil_tick(p: float) -> float:
    return float(np.ceil(p / tick(p) - 1e-9) * tick(p))


def ara_arb(pc: float) -> tuple[float, float]:
    up = 0.35 if pc <= 200 else 0.25 if pc <= 5000 else 0.20
    return floor_tick(pc * (1 + up)), ceil_tick(pc * 0.93)


# ── data per stock ───────────────────────────────────────────
def load(code: str) -> dict[str, Any] | None:
    m = kb.minutes(code)
    if m.empty:
        return None
    loc = m.tz_convert(TZ)
    date = loc.index.tz_localize(None).normalize()
    a = {k: loc[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume")}
    a["mod"] = (loc.index.hour * 60 + loc.index.minute).to_numpy()
    days, starts = np.unique(date.to_numpy(), return_index=True)
    a["days"] = pd.DatetimeIndex(days)
    a["bounds"] = np.append(starts, len(date))
    return a


def day(a: dict[str, Any], i: int) -> dict[str, Any]:
    s, e = a["bounds"][i], a["bounds"][i + 1]
    d = {k: a[k][s:e] for k in ("open", "high", "low", "close", "volume", "mod")}
    mod = d["mod"]
    cont = np.nonzero(mod < CONT_END)[0]
    cp = np.nonzero(mod >= CLOSE_MIN)[0]
    d["jc"] = int(cont[-1]) if len(cont) else -1
    d["cpi"] = int(cp[0]) if len(cp) else -1
    gaps = np.nonzero((np.diff(mod[cont]) > 20))[0] if len(cont) > 1 else np.array([], int)
    d["s1_end"] = int(cont[gaps[0]]) if len(gaps) else d["jc"]  # last minute before the lunch gap
    d["s2_start"] = int(cont[gaps[0] + 1]) if len(gaps) else -1
    return d


def locked(d, lo: bool, lvl: float) -> np.ndarray:
    flat = d["high"] == d["low"]
    return flat & ((d["close"] <= lvl + 1e-9) if lo else (d["close"] >= lvl - 1e-9))


# ── exit path ────────────────────────────────────────────────
def exit_path(segs: list[tuple[dict, int, int, float]], fill: float, stop: float, target: float,
              no_target_first: bool, slip_t: int = 1) -> tuple[float, str, bool]:
    """segs = [(day, first index, last index inclusive, ARB price)]. Stop first within a minute; a target fills when a
    minute's high is a tick above it, at max(open, target); a stop at min(open, stop) - slip; time exit at the last
    minute's close - slip. Returns (exit price, reason, time exit on an ARB-locked minute)."""
    first = True
    for d, j0, j1, arb in segs:
        if j1 < j0:
            continue
        o, h, l, c = (d[k][j0:j1 + 1] for k in ("open", "high", "low", "close"))
        lk = locked(d, True, arb)[j0:j1 + 1]
        sh = (l <= stop) & ~lk
        th = h >= target + tick(target) - 1e-9
        if first and no_target_first:
            th[0] = False
        first = False
        a = int(np.argmax(sh)) if sh.any() else 10**9
        b = int(np.argmax(th)) if th.any() else 10**9
        if a == b == 10**9:
            continue
        if a <= b:
            p = min(o[a], stop)
            return p - slip_t * tick(p), "stop", False
        return max(o[b], target), "target", False
    d, j0, j1, arb = segs[-1]
    p = d["close"][j1]
    return p - slip_t * tick(p), "time", bool(locked(d, True, arb)[j1])


def result(fill: float, stop: float, ex: float, fee_k: float = 1.0) -> tuple[float, float]:
    pnl = ex - fill - fee_k * (BUY * fill + SELL * ex)
    return pnl / (fill - stop), 100 * pnl / fill


# ── signals and trades of one stock ─────────────────────────
def stock(code: str) -> list[dict[str, Any]]:
    a = load(code)
    if a is None:
        return []
    U = UNIV.get(code, {})
    out: list[dict[str, Any]] = []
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
        if d["jc"] < 0 or d["cpi"] < 0:
            continue
        nxt = i + 1
        if (a["days"][nxt] - dt).days > 5:
            continue
        dn = D(nxt)
        if dn["s1_end"] < 0:
            continue
        ara, arb = ara_arb(pc)
        cp = d["cpi"]
        cprint = d["close"][cp]
        ara_n, arb_n = ara_arb(cprint)
        last_c = d["close"][d["jc"]]
        hi_c, lo_c = d["high"][: d["jc"] + 1].max(), d["low"][: d["jc"] + 1].min()
        next_seg = (dn, 0, dn["s1_end"], arb_n)
        base = {"code": code, "date": dt}

        # F1 BSJP
        top = hi_c - lo_c > 0 and last_c >= lo_c + 0.9 * (hi_c - lo_c)
        for x in (3, 5):
            if not (last_c / pc - 1 >= x / 100 and top and last_c < ara):
                continue
            for e in ("moc", "lim"):
                if e == "moc":
                    if cprint >= ara - 1e-9:
                        continue
                    fill, slipped = cprint + tick(cprint), True
                else:
                    if not cprint <= last_c - tick(last_c) + 1e-9:
                        continue
                    fill, slipped = cprint, False
                stop, tgt = floor_tick(fill * 0.98), ceil_tick(fill * 1.04)
                out.append(trade(base, f"F1_X{x}_{e}", "close_print", fill, slipped, stop, tgt, [next_seg], False,
                                 {"close_print": True}))
        # F2 closing-print markdown
        for m in (1, 3):
            lim = last_c - m * tick(last_c)
            if not cprint <= lim - tick(lim) + 1e-9:
                continue
            fill = cprint
            tgt = last_c
            stop = floor_tick(fill - (tgt - fill) / 2)
            if not stop < fill:
                continue
            for r in ("all", "up"):
                if r == "up" and not up20:
                    continue
                out.append(trade(base, f"F2_m{m}_{r}", "close_print", fill, False, stop, tgt, [next_seg], False,
                                 {"close_print": True}))
        # F3 session-2 VWAP reload
        if d["s2_start"] >= 0:
            s1 = slice(0, d["s1_end"] + 1)
            s1h, s1l, s1c = d["high"][s1].max(), d["low"][s1].min(), d["close"][d["s1_end"]]
            v = d["volume"][s1]
            tp = (d["high"][s1] + d["low"][s1] + d["close"][s1]) / 3
            vwap = (tp * v).sum() / v.sum() if v.sum() > 0 else np.nan
            for y in (2, 4):
                if not (np.isfinite(vwap) and s1c / pc - 1 >= y / 100 and s1h > s1l
                        and s1c >= s1l + 0.75 * (s1h - s1l) and s1c < ara):
                    continue
                lim = floor_tick(vwap)
                s2 = d["s2_start"]
                win = [j for j in range(s2, d["jc"] + 1) if d["mod"][j] < d["mod"][s2] + 60]
                lku = locked(d, False, ara)
                fj, fill = None, None
                for j in win:
                    if lku[j]:
                        continue
                    if (j == s2 and d["open"][j] <= lim) or d["low"][j] <= lim - tick(lim) + 1e-9:
                        fj, fill = j, min(d["open"][j], lim)
                        break
                if fj is None:
                    continue
                xd = max(2 * tick(fill), 0.5 * (s1h - vwap))
                stop, tgt = floor_tick(fill - xd), ceil_tick(fill + 2 * xd)
                for xr in ("c", "n"):
                    segs = [(d, fj, cp, arb)] + ([next_seg] if xr == "n" else [])
                    out.append(trade(base, f"F3_Y{y}_{xr}", "s2", fill, False, stop, tgt, segs, True,
                                     {"s2_offset": int(d["mod"][fj] - d["mod"][s2]), "close_print": False}))
    return out


def trade(base, cell, kind, fill, slipped, stop, tgt, segs, ntf, extra) -> dict[str, Any]:
    ex, why, lk = exit_path(segs, fill, stop, tgt, ntf)
    R, pct = result(fill, stop, ex)
    # 2x costs: fees doubled and one more tick on every market or stop fill; levels as planned at 1x
    fill2 = fill + (tick(fill) if slipped else 0.0)
    ex2 = ex - (tick(ex) if why != "target" else 0.0)
    pnl2 = ex2 - fill2 - 2 * (BUY * fill2 + SELL * ex2)
    return {**base, "cell": cell, "kind": kind, "fill": fill, "stop": stop, "target": tgt, "exit": ex, "why": why,
            "R": R, "pct": pct, "R2x": pnl2 / (fill - stop), "pct2x": 100 * pnl2 / fill2,
            "rr_plan": (tgt - fill) / (fill - stop), "stop_pct": (fill - stop) / fill, "tgt_pct": (tgt - fill) / fill,
            "exit_next_day": len(segs) > 1 or segs[0][0] is not None and cell[:2] in ("F1", "F2"),
            "time_exit_locked": lk, **extra}


# ── universe ─────────────────────────────────────────────────
UNIV: dict[str, dict] = {}


def universe() -> dict[str, dict]:
    d = pd.read_parquet(OUT / "days.parquet", columns=["code", "date", "cprint", "last_close", "value"])
    d = d.sort_values(["code", "date"])
    d["pcl"] = d["cprint"].fillna(d["last_close"])
    g = d.groupby("code")
    d["pc"] = g["pcl"].shift(1)
    d["val20"] = g["value"].transform(lambda s: s.shift(1).rolling(20, min_periods=15).mean())
    d["ma20"] = g["pcl"].transform(lambda s: s.shift(1).rolling(20, min_periods=15).mean())
    d["up20"] = d["pc"] > d["ma20"]
    u = d[(d["val20"] >= VAL_FLOOR) & (d["pc"] >= PX_FLOOR)]
    res: dict[str, dict] = {}
    for code, x in u.groupby("code"):
        res[code] = {t: (pc, bool(up)) for t, pc, up in zip(x["date"], x["pc"], x["up20"], strict=True)}
    return res


def _init() -> None:
    global UNIV
    UNIV = universe()


# ── controls ─────────────────────────────────────────────────
def control_one(code: str, reqs: list[dict[str, Any]]) -> list[tuple[int, int, float]]:
    """Market entries copying a real trade's session-relative entry, stop and target distances and time exit."""
    a = load(code)
    if a is None:
        return []
    pos = {t: i for i, t in enumerate(a["days"])}
    U = UNIV.get(code, {})
    out = []
    for q in reqs:
        i = pos.get(q["date"])
        if i is None or i + 1 >= len(a["days"]):
            continue
        d, dn = day(a, i), day(a, i + 1)
        if d["cpi"] < 0 or dn["s1_end"] < 0:
            continue
        pc = U.get(q["date"], (np.nan,))[0]
        if not np.isfinite(pc):
            continue
        ara, arb = ara_arb(pc)
        cprint = d["close"][d["cpi"]]
        if q["kind"] == "close_print":
            if cprint >= ara - 1e-9:
                continue
            raw, j, segs = cprint, None, None
            fill = raw + tick(raw)
            segs = [(dn, 0, dn["s1_end"], ara_arb(cprint)[1])]
        else:
            if d["s2_start"] < 0:
                continue
            tmod = d["mod"][d["s2_start"]] + q["s2_offset"]
            js = np.nonzero((d["mod"] >= tmod) & (np.arange(len(d["mod"])) <= d["jc"]))[0]
            if not len(js):
                continue
            j = int(js[0])
            fill = d["open"][j] + tick(d["open"][j])
            segs = [(d, j, d["cpi"], arb)] + ([(dn, 0, dn["s1_end"], ara_arb(cprint)[1])] if q["xr"] == "n" else [])
        stop, tgt = floor_tick(fill * (1 - q["stop_pct"])), ceil_tick(fill * (1 + q["tgt_pct"]))
        if not stop < fill:
            continue
        ex, _, _ = exit_path(segs, fill, stop, tgt, q["kind"] != "close_print")
        out.append((q["ctl"], q["draw"], q["trade"], result(fill, stop, ex)[0]))
    return out


def _ctrl_job(arg):
    return control_one(*arg)


def controls(cell: str, workers: int, design_only: bool = False) -> None:
    t = pd.read_parquet(OUT / "p2_trades.parquet")
    t = t[t["cell"] == cell].reset_index()  # "index" = the trade's row in p2_trades (p2_report's tid)
    if design_only:  # report-only context for a cell that is no finalist: the holdout stays unread
        t = t[pd.to_datetime(t["date"]) < pd.Timestamp("2022-07-01")]
    UNIV.update(universe())
    days_of = {c: sorted(v) for c, v in UNIV.items()}
    by_day: dict[pd.Timestamp, list[str]] = {}
    for c, v in UNIV.items():
        for dt in v:
            by_day.setdefault(dt, []).append(c)
    reg_up = cell.endswith("_up")
    rng = np.random.default_rng(zlib.crc32(cell.encode()))
    reqs: dict[str, list] = {}
    for k, r in t.iterrows():
        tmpl = {"kind": r["kind"], "stop_pct": r["stop_pct"], "tgt_pct": r["tgt_pct"],
                "s2_offset": int(r["s2_offset"]) if r["kind"] == "s2" else 0, "xr": cell[-1]}
        ok_days = [x for x in days_of.get(r["code"], []) if x.to_period("M") != r["date"].to_period("M")
                   and (not reg_up or UNIV[r["code"]][x][1])]
        others = [c for c in by_day.get(r["date"], []) if c != r["code"]]
        for draw in range(N_CTRL):
            if ok_days:
                reqs.setdefault(r["code"], []).append({**tmpl, "date": ok_days[rng.integers(len(ok_days))],
                                                       "ctl": 0, "draw": draw, "trade": int(r["index"])})
            if others:
                reqs.setdefault(others[rng.integers(len(others))], []).append({**tmpl, "date": r["date"], "ctl": 1,
                                                                             "draw": draw, "trade": int(r["index"])})
    rows = []
    with ProcessPoolExecutor(workers, initializer=_init) as ex:
        for res in ex.map(_ctrl_job, list(reqs.items()), chunksize=2):
            rows += res
    c = pd.DataFrame(rows, columns=["ctl", "draw", "trade", "R"])
    c.to_parquet(OUT / f"p2_ctrl_{cell}{'_design' if design_only else ''}.parquet")
    print(json.dumps({"cell": cell, "control_trades": len(c)}))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["trades", "controls"])
    ap.add_argument("cells", nargs="*")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--codes", default="")
    ap.add_argument("--design-only", action="store_true")
    a = ap.parse_args()
    if a.cmd == "controls":
        for cell in a.cells:
            controls(cell, a.workers, a.design_only)
        return
    codes = a.codes.split(",") if a.codes else kb.codes("minutes")
    rows = []
    with ProcessPoolExecutor(a.workers, initializer=_init) as ex:
        for r in ex.map(stock, codes, chunksize=4):
            rows += r
    t = pd.DataFrame(rows)
    sfx = "_test" if a.codes else ""
    t.to_parquet(OUT / f"p2_trades{sfx}.parquet")
    print(json.dumps({"codes": len(codes), "trades": len(t)}))


if __name__ == "__main__":
    main()
