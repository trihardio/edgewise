"""W5 Part 1: entry variants for the seven alive IDX daily strategies, measured on the minute path (PREREG.md).

One official engine pass per stock (as scripts/research/idx_round12/collect.py), trades entered 2021-11-01..2023-01-06
kept; each one's signal is then re-entered six ways (V0-V5) on the raw minute bars and its exit replayed on the app's
adjusted daily bars with `replay()`, a copy of engine.run's exit logic for these strategies, reconciled first.

  .venv/bin/python scripts/research/idx_round13/w5_minutes/part1.py [--workers 4] [--limit N]

Writes data/results/research/idx_round13/w5_minutes/{p1_signals.parquet, p1_ctrl.npz, p1_collect.json}.
Prints nothing about results (design and holdout are read by p1_report.py).
"""
from __future__ import annotations

import argparse
import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1]))
import idx_round6_harness as h6  # noqa: E402
import kaggle_bars as kb  # noqa: E402

from edgewise.backtest import batch, engine, pumps  # noqa: E402
from edgewise.screener.hunt import idx_tick  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

ROOT = HERE.parents[3]
OUT = ROOT / "data" / "results" / "research" / "idx_round13" / "w5_minutes"
TZ = "Asia/Jakarta"
W0, W1 = pd.Timestamp("2021-11-01", tz="UTC"), pd.Timestamp("2023-01-07", tz="UTC")
STOP_ENTRY = ["idx-52w-high-hold-v10", "idx-52w-high-hold-alt-v4", "idx-calm-uptrend-v5"]
OPEN_ENTRY = ["idx-elliott-wave3-swing-v11", "idx-near-high-squeeze-release-momentum", "idx-turtle-breakout-sweep",
              "idx-foreign-accumulation"]
VARS = ["V0", "V1", "V2", "V3", "V4", "V5"]
CLOSE_MIN, CONT_END = 15 * 60, 14 * 60 + 50  # closing print at 15:00; continuous trading before 14:50
N_CTRL = 200


def tick(p: float) -> float:
    return 1.0 if p < 200 else 2.0 if p < 500 else 5.0 if p < 2000 else 10.0 if p < 5000 else 25.0


def floor_tick(p: float) -> float:
    t = tick(p)
    return np.floor(p / t + 1e-9) * t


def ara_arb(pc: float) -> tuple[float, float]:
    """Auto-rejection prices of the window (ARB 7% all prices to 2023-06-04; ARA 35/25/20% by band), on the grid."""
    up = 0.35 if pc <= 200 else 0.25 if pc <= 5000 else 0.20
    a = floor_tick(pc * (1 + up))
    b = pc * 0.93
    b = np.ceil(b / tick(b) - 1e-9) * tick(b)
    return a, b


# ── exit replay: engine.run's exit logic for these seven strategies ─────────────
def replay(o, h, l, c, xl, j: int, e: float, dist: float, fb: tuple[float, float, float], ex: dict,
           costs: engine.Costs) -> dict[str, Any]:
    """Per-unit copy of engine.run from the fill bar j on: stop / gap stop, exit rule and hard/soft time stops at the
    next open, break-even, partials. `fb` = (open, high, low) of the fill bar after the fill. R in units of `dist`."""
    slip = costs.slip
    stop, best, qty, realized, nxt = e - dist, e, 1.0, 0.0, 0
    hi = lo = e
    fee_in = e * costs.buy_fee_pct / 100
    tstop, soft, be_r, parts = ex["tstop"], ex["soft"], ex["be_r"], ex["partials"]
    n = len(o)

    def done(i: int, price: float, why: str) -> dict[str, Any]:
        fill = price * (1 - slip(price))
        fee = fill * qty * costs.sell_fee_pct / 100
        pnl = (fill - e) * qty - fee_in - fee + realized
        if why in ("stop",):
            lo2 = max(lo, price)
        else:
            lo2 = lo
        return {"R": pnl / dist, "pct": 100 * pnl / e, "exit_i": i, "why": why, "mfe": (hi - e) / dist,
                "mae": (lo2 - e) / dist}

    for i in range(j, n):
        if i > j:
            k = i - 1 - j + 1
            if xl[i - 1]:
                return done(i, o[i], "exit_rule")
            if tstop and k >= tstop:
                return done(i, o[i], "time_stop")
            if soft and k >= soft and c[i - 1] - e > 0:
                return done(i, o[i], "soft_time_stop")
            if be_r is not None and (best - e) / dist >= be_r:
                be = e * (1 + (costs.buy_fee_pct + costs.sell_fee_pct) / 100 + 2 * slip(e))
                stop = max(stop, be)
        oi, hi_, li_ = fb if i == j else (o[i], h[i], l[i])
        hi, lo = max(hi, hi_), min(lo, li_)
        hit = oi <= stop or li_ <= stop
        while not hit and nxt < len(parts):
            r_at, pct = parts[nxt]
            lvl = e + r_at * dist
            if hi_ < lvl:
                break
            nxt += 1
            q = min(pct, qty)
            if 0 < q < qty:
                p = max(lvl, oi)
                fill = p * (1 - slip(p))
                realized += (fill - e) * q - fill * q * costs.sell_fee_pct / 100
                qty -= q
        if oi <= stop:
            return done(i, oi, "stop_gap")
        if li_ <= stop:
            return done(i, stop, "stop")
        best = max(best, hi_)
    return done(n - 1, c[-1], "end_of_data")


# ── engine pass ──────────────────────────────────────────────
@lru_cache(maxsize=16)
def _spec(stem: str):
    return load_spec(ROOT / "strategies" / f"{stem}.yaml")


def exit_params(s) -> dict[str, Any]:
    man = s.exit.get("manage") or {}
    return {"tstop": int(s.exit.get("time_stop_bars") or 0), "soft": int(s.exit.get("soft_time_stop_bars") or 0),
            "be_r": None if man.get("breakeven_at_r") is None else float(man["breakeven_at_r"]),
            "partials": [(float(x["at_r"]), float(x["pct"]) / 100) for x in sorted(man.get("partials") or [],
                                                                                    key=lambda x: x["at_r"])]}


def stop_signals(le, sd, h, entries: list[int], exits: list[int]) -> tuple[dict[int, int], list[int]]:
    """Replays engine.run's buy-stop pending logic: fill bar -> signal bar, and the signal bars whose order expired."""
    sig_of, expired, pend = {}, [], None
    spans = list(zip(entries, exits, strict=True))
    for i in range(1, len(le)):
        pos_open = any(a < i <= b for a, b in spans)
        if not pos_open and pend is None and le[i - 1] and np.isfinite(sd[i - 1]) and sd[i - 1] > 0:
            pend = {"s": i - 1, "sp": h[i - 1] + idx_tick(h[i - 1]), "until": i + 2}
        if pend is not None and not pos_open:
            if h[i] >= pend["sp"]:
                sig_of[i] = pend["s"]
                pend = None
            elif i + 1 >= pend["until"]:
                expired.append(pend["s"])
                pend = None
    return sig_of, expired


# ── minute helpers ───────────────────────────────────────────
def day_minutes(loc: pd.DataFrame, d: pd.Timestamp) -> dict[str, np.ndarray] | None:
    g = loc[loc["date"] == d]
    if g.empty:
        return None
    return {k: g[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume", "mod")}


def locked_up(m, ara: float) -> np.ndarray:
    return (m["high"] == m["low"]) & (m["close"] >= ara - 1e-9)


def first_fill_stop(m, sp: float, ara: float) -> tuple[int, float] | None:
    """Buy stop at sp: first minute (not locked at ARA) whose high reaches sp; fill max(open, sp) + 1 tick."""
    lk = locked_up(m, ara)
    for j in range(len(m["open"])):
        if m["high"][j] >= sp and not lk[j]:
            raw = max(m["open"][j], sp)
            return j, raw
    return None


def limit_after(m, j0: int, lim, ara: float) -> tuple[int, float] | None:
    """A buy limit resting after minute j0 (lim: float or array per minute). Fills when a minute's low is at least
    one tick below it, at min(open, limit)."""
    for j in range(j0 + 1, len(m["open"])):
        L = lim[j] if isinstance(lim, np.ndarray) else lim
        if not np.isfinite(L):
            continue
        if m["low"][j] <= L - tick(L) + 1e-9:
            return j, min(m["open"][j], L)
    return None


def close_idx(m) -> int:
    cp = np.nonzero(m["mod"] >= CLOSE_MIN)[0]
    return int(cp[0]) if len(cp) else len(m["open"]) - 1


def after(m, j: int) -> tuple[float, float]:
    return float(m["high"][j:].max()), float(m["low"][j:].min())


# ── worker ───────────────────────────────────────────────────
DAYS: pd.DataFrame | None = None


def _init() -> None:
    global DAYS
    DAYS = pd.read_parquet(OUT / "days.parquet", columns=["code", "date", "k", "cprint", "last_close", "value"])


def job(sym: str) -> dict[str, Any]:
    code = sym.split(":")[1]
    res_out: dict[str, Any] = {"symbol": sym, "rows": [], "ctrl": [], "drops": {}, "recon": [], "expired_seen": 0,
                               "expired_minute_trigger": 0, "errors": []}
    drops = res_out["drops"]

    def drop(why: str) -> None:
        drops[why] = drops.get(why, 0) + 1

    try:
        df = h6.bars(sym)
    except Exception as e:  # noqa: BLE001
        res_out["errors"].append(f"bars: {str(e)[:80]}")
        return res_out
    if len(df) < batch.MIN_BARS:
        return res_out
    df.attrs["ppy"] = 242
    cap, soft = (int(batch.MODES[h6.MODE][k]) for k in ("cap_days", "soft_days"))
    rules = pumps.filter_rules("idx", 1)
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    dates = df.index.tz_convert(None).normalize()
    found: list[dict[str, Any]] = []
    for stem in STOP_ENTRY + OPEN_ENTRY:
        try:
            s = batch.stock_spec(_spec(stem), h6.MODE, sym, cap, rules, soft)
            res = engine.run(s, df, sym)
        except Exception as e:  # noqa: BLE001
            res_out["errors"].append(f"{stem}: {type(e).__name__}: {str(e)[:80]}")
            continue
        t = res.trades
        if t.empty:
            continue
        E = list(df.index.get_indexer(t["entry_time"]))
        X = list(df.index.get_indexer(t["exit_time"]))
        xl = np.asarray(res.signals["exit_long"], bool)
        ex = exit_params(s)
        if stem in STOP_ENTRY:
            sig_of, expired = stop_signals(res.signals["long_entry"].to_numpy(bool),
                                           res.signals["stop_dist"].to_numpy(float), h, E, X)
            for sbar in expired:
                if W0 <= df.index[sbar] < W1:
                    res_out["expired_seen"] += 1
                    found.append({"stem": stem, "expired": sbar})
        for (_, r), ei, xi in zip(t.iterrows(), E, X, strict=True):
            if not (W0 <= r["entry_time"] < W1) or not r["qty"]:
                continue
            dist = float(r["entry"] - r["stop"])
            if stem in STOP_ENTRY:
                sbar = sig_of.get(ei)
                if sbar is None:
                    drop("signal_bar_not_found")
                    continue
                fb = (max(o[ei], h[sbar] + idx_tick(h[sbar])), h[ei], l[ei])
            else:
                sbar = ei - 1
                fb = (o[ei], h[ei], l[ei])
            rep = replay(o, h, l, c, xl, ei, float(r["entry"]), dist, fb, ex, res.costs)
            res_out["recon"].append({"stem": stem, "symbol": sym, "engine_r": float(r["r"]), "replay_r": rep["R"],
                                     "engine_reason": str(r["reason"]), "replay_reason": rep["why"],
                                     "engine_exit": xi, "replay_exit": rep["exit_i"], "partials": int(r["partials"])})
            found.append({"stem": stem, "ei": ei, "xi": xi, "sbar": sbar, "dist": dist, "engine_entry": float(r["entry"]),
                          "engine_r": float(r["r"]), "engine_mfe": float(r["mfe_r"]), "xl": xl, "ex": ex,
                          "costs": res.costs})
    if not found:
        return res_out
    # ── minutes ──
    m = kb.minutes(code)
    if m.empty:
        drop("no_minute_file")
        return res_out
    jmp = set(kb.jumps(m).index.tz_localize(None).normalize()) if len(m) else set()
    loc = m.tz_convert(TZ)
    loc = loc.assign(mod=loc.index.hour * 60 + loc.index.minute, date=loc.index.tz_localize(None).normalize())
    dd = DAYS[DAYS["code"] == code].set_index("date")
    kmap = dd["k"].to_dict()
    pcl = dd["cprint"].fillna(dd["last_close"])
    prev_close = pcl.shift(1).to_dict()
    val20 = dd["value"].shift(1).rolling(20, min_periods=15).mean().to_dict()
    for f in found:
        if "expired" in f:  # an order the daily bars let expire: did the minute path trigger it?
            sbar = f["expired"]
            for dbar in (sbar + 1, sbar + 2):
                if dbar < len(df):
                    mm, ks = day_minutes(loc, dates[dbar]), kmap.get(dates[sbar], kmap.get(dates[dbar]))
                    if mm is not None and ks and np.isfinite(ks):
                        hs = round(h[sbar] / ks / tick(h[sbar] / ks)) * tick(h[sbar] / ks)
                        if mm["high"].max() >= hs + tick(hs):
                            res_out["expired_minute_trigger"] += 1
                            break
            continue
        stem, ei, sbar, dist = f["stem"], f["ei"], f["sbar"], f["dist"]
        t_day, s_day = dates[ei], dates[sbar]
        if ei + 1 >= len(df):
            drop("no_next_day")
            continue
        n_day = dates[ei + 1]
        kt, ks, kn = kmap.get(t_day), kmap.get(s_day), kmap.get(n_day)
        mt, mn = day_minutes(loc, t_day), day_minutes(loc, n_day)
        if mt is None or not (kt and np.isfinite(kt)):
            drop("no_minutes_fill_day")
            continue
        if mn is None or not (kn and np.isfinite(kn)):
            drop("no_minutes_next_day")
            continue
        ks_missing = not (ks and np.isfinite(ks))
        ks = kt if ks_missing else ks
        if max(ks, kt, kn) / min(ks, kt, kn) - 1 > 0.005:
            drop("k_change_in_entry_window")
            continue
        span = [d for d in jmp if s_day <= d <= dates[f["xi"]]]
        if span:
            drop("split_like_jump_in_span")
            continue
        pc_t = prev_close.get(t_day, np.nan)
        if not np.isfinite(pc_t):
            drop("no_prev_close")
            continue
        ara_t, _ = ara_arb(pc_t)
        # reference price L and the trigger minute
        if stem in STOP_ENTRY:
            hs_adj = h[sbar] / ks
            hs = round(hs_adj / tick(hs_adj)) * tick(hs_adj)
            L = hs + tick(hs)
            if ei == sbar + 2:  # the order was live the day before: did the minutes trigger it there?
                mp = day_minutes(loc, dates[sbar + 1])
                if mp is not None and mp["high"].max() >= L:
                    drop("minutes_trigger_a_day_earlier")
                    continue
            ff = first_fill_stop(mt, L, ara_t)
            if ff is None:
                drop("trigger_not_in_minutes")
                continue
            j0, raw0 = ff
            sig_hi_ticks = np.nan
            ms = day_minutes(loc, s_day)
            if ms is not None:
                sig_hi_ticks = (ms["high"].max() - hs) / tick(hs)
        else:
            lk = locked_up(mt, ara_t)
            ok = np.nonzero(~lk)[0]
            if not len(ok):
                drop("fill_day_locked_at_ara")
                continue
            j0 = int(ok[0])
            raw0 = mt["open"][j0]
            L = mt["open"][0]
            sig_hi_ticks = np.nan
        costs: engine.Costs = f["costs"]
        costs2 = costs.scaled(2)
        cpi = close_idx(mt)
        cp_raw = mt["open"][cpi]
        jc = int(np.nonzero(mt["mod"] < CONT_END)[0][-1]) if (mt["mod"] < CONT_END).any() else cpi
        # entries: (filled, raw price before slippage, slipped?, day offset, minute index, minutes dict)
        ent: dict[str, Any] = {}
        ent["V0"] = (raw0, True, 0, j0, mt)
        v1 = limit_after(mt, j0, L, ara_t)
        ent["V1"] = (v1[1], False, 0, v1[0], mt) if v1 else None
        if v1:
            ent["V2"] = ent["V1"]
        else:
            ent["V2"] = (cp_raw, True, 0, cpi, mt) if not (locked_up(mt, ara_t)[cpi]) else None
        tp = (mt["high"] + mt["low"] + mt["close"]) / 3
        cv = np.cumsum(mt["volume"])
        vw = np.where(cv > 0, np.cumsum(tp * mt["volume"]) / np.where(cv > 0, cv, 1), np.nan)
        lim3 = np.full(len(tp), np.nan)
        lim3[1:] = [floor_tick(x) if np.isfinite(x) else np.nan for x in vw[:-1]]
        v3 = limit_after(mt, j0, lim3, ara_t)
        ent["V3"] = (v3[1], False, 0, v3[0], mt) if v3 else None
        if j0 >= cpi or mt["close"][jc] >= L:
            ent["V4"] = (cp_raw, True, 0, cpi, mt) if not locked_up(mt, ara_t)[cpi] else None
        else:
            ent["V4"] = None
        if f["xl"][ei]:
            ent["V5"] = None
        else:
            ara_n, _ = ara_arb(cp_raw)
            lkn = locked_up(mn, ara_n)
            first = mn["mod"][0]
            win = np.nonzero(mn["mod"] < first + 15)[0]
            v5 = None
            if not lkn[0] and mn["open"][0] <= cp_raw:
                v5 = (mn["open"][0], False, 1, 0, mn)
            else:
                for j in win[1:] if len(win) else []:
                    if not lkn[j] and mn["low"][j] <= cp_raw - tick(cp_raw) + 1e-9:
                        v5 = (min(mn["open"][j], cp_raw), False, 1, int(j), mn)
                        break
                if v5 is None:
                    rest = np.nonzero((mn["mod"] >= first + 15) & ~lkn)[0]
                    if len(rest):
                        v5 = (mn["open"][rest[0]], True, 1, int(rest[0]), mn)
            ent["V5"] = v5
        # replay every entry at 1x and 2x costs
        base: dict[str, Any] = {"stem": stem, "symbol": sym, "entry_date": t_day, "signal_date": s_day,
                                "dist": dist, "engine_entry": f["engine_entry"], "engine_r": f["engine_r"],
                                "engine_mfe": f["engine_mfe"], "stop_entry": stem in STOP_ENTRY, "L": L,
                                "gap_trigger": bool(stem in STOP_ENTRY and j0 == 0 and mt["open"][0] >= L),
                                "trigger_mod": int(mt["mod"][j0]), "ks_missing": ks_missing,
                                "sig_hi_minute_minus_daily_ticks": sig_hi_ticks, "kt": kt,
                                "val20": val20.get(s_day, np.nan)}
        e0_adj = None
        for v in VARS:
            row = dict(base, var=v)
            x = ent.get(v)
            if x is None:
                row.update(filled=False)
                res_out["rows"].append(row)
                continue
            raw, slipped, off, j, mm = x
            raw_fill = raw + (tick(raw) if slipped else 0.0)
            raw_fill2 = raw + (2 * tick(raw) if slipped else 0.0)
            k_ = kt if off == 0 else kn
            e = raw_fill * k_
            e2 = raw_fill2 * k_
            hi_a, lo_a = after(mm, j)
            fb = (raw * k_, hi_a * k_, lo_a * k_)
            bi = ei + off
            r1 = replay(o, h, l, c, f["xl"], bi, e, dist, fb, f["ex"], costs)
            r2 = replay(o, h, l, c, f["xl"], bi, e2, dist, fb, f["ex"], costs2)
            if v == "V0":
                e0_adj = e
                raw0_fill = raw_fill
            ra = replay(o, h, l, c, f["xl"], bi, e, e - (e0_adj - dist), fb, f["ex"], costs) \
                if e - (e0_adj - dist) > 0 else {"R": np.nan}
            row.update(filled=True, raw_fill=raw_fill, entry_adj=e, day_off=off, fill_mod=int(mm["mod"][j]),
                       impr_ticks=(raw0_fill - raw_fill) / tick(raw0_fill) if off == 0 else
                       (raw0_fill * kt - raw_fill * kn) / kt / tick(raw0_fill),
                       impr_R=(e0_adj - e) / dist, R=r1["R"], pct=r1["pct"], why=r1["why"], mfe=r1["mfe"],
                       hold=r1["exit_i"] - bi + 1, R2x=r2["R"], pct2x=r2["pct"], R_fixed_stop=ra["R"])
            res_out["rows"].append(row)
        # control (a): random-minute fills after the baseline fill minute, same day, open + 1 tick
        lk = locked_up(mt, ara_t)
        cand = np.array([j for j in range(j0 + 1, len(mt["open"])) if not lk[j]])
        rng = np.random.default_rng(zlib.crc32(f"{stem}|{sym}|{t_day.date()}".encode()))
        ctrl = np.full(N_CTRL, np.nan)
        if len(cand):
            for q, j in enumerate(rng.choice(cand, N_CTRL)):
                raw = mt["open"][j]
                hi_a, lo_a = after(mt, int(j))
                ctrl[q] = replay(o, h, l, c, f["xl"], ei, (raw + tick(raw)) * kt, dist,
                                 (raw * kt, hi_a * kt, lo_a * kt), f["ex"], costs)["R"]
        res_out["ctrl"].append({"stem": stem, "symbol": sym, "entry_date": t_day, "ctrl": ctrl})
    return res_out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--symbols", default="")
    a = ap.parse_args()
    have = set(kb.codes("minutes"))
    syms = [s for s in h6.universe() if s.split(":")[1] in have]
    if a.symbols:
        syms = [f"IDX:{x}" for x in a.symbols.split(",")]
    if a.limit:
        syms = syms[: a.limit]
    rows, ctrl, recon, drops, errs = [], [], [], {}, []
    exp_seen = exp_trig = 0
    with ProcessPoolExecutor(a.workers, initializer=_init) as ex:
        for r in ex.map(job, syms, chunksize=2):
            rows += r["rows"]
            ctrl += r["ctrl"]
            recon += r["recon"]
            errs += [f"{r['symbol']}: {e}" for e in r["errors"]]
            exp_seen += r["expired_seen"]
            exp_trig += r["expired_minute_trigger"]
            for k, v in r["drops"].items():
                drops[k] = drops.get(k, 0) + v
    sfx = "_test" if (a.limit or a.symbols) else ""
    pd.DataFrame(rows).to_parquet(OUT / f"p1_signals{sfx}.parquet")
    pd.DataFrame(recon).to_parquet(OUT / f"p1_recon{sfx}.parquet")
    cdf = pd.DataFrame([{k: v for k, v in x.items() if k != "ctrl"} for x in ctrl])
    np.savez_compressed(OUT / f"p1_ctrl{sfx}.npz", ctrl=np.array([x["ctrl"] for x in ctrl]),
                        stem=cdf.get("stem", pd.Series(dtype=str)).to_numpy(str),
                        symbol=cdf.get("symbol", pd.Series(dtype=str)).to_numpy(str),
                        entry_date=cdf.get("entry_date", pd.Series(dtype="datetime64[ns]")).astype(str).to_numpy(str))
    rc = pd.DataFrame(recon)
    info = {"stocks": len(syms), "signals": int(len(rows) / len(VARS)), "drops": drops, "errors": errs[:20],
            "n_errors": len(errs), "expired_orders_in_window": exp_seen, "expired_but_minutes_trigger": exp_trig,
            "recon_trades": len(rc),
            "recon_exact_1e-9": int((rc["engine_r"] - rc["replay_r"]).abs().lt(1e-9).sum()) if len(rc) else 0,
            "recon_max_abs_gap": float((rc["engine_r"] - rc["replay_r"]).abs().max()) if len(rc) else None,
            "recon_gap_no_partials": float((rc.loc[rc["partials"] == 0, "engine_r"] -
                                            rc.loc[rc["partials"] == 0, "replay_r"]).abs().max()) if len(rc) else None,
            "recon_reason_match": float((rc["engine_reason"] == rc["replay_reason"]).mean()) if len(rc) else None}
    (OUT / f"p1_collect{sfx}.json").write_text(json.dumps(info, indent=1, default=str))
    print(json.dumps({k: info[k] for k in ("stocks", "signals", "drops", "n_errors", "recon_trades", "recon_exact_1e-9",
                                           "recon_max_abs_gap", "recon_gap_no_partials", "recon_reason_match",
                                           "expired_orders_in_window", "expired_but_minutes_trigger")}, default=str))


if __name__ == "__main__":
    main()
