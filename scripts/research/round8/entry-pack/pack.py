"""IDX round 8 entry pack (2026-12-05): three pre-fixed changes on the 7 live IDX daily strategies, DESIGN SET ONLY.

Fixed before the run (main session's task, no parameter search):
  E1   failed-breakout exit: the parent's stop and exits, plus: if a session in the first 10 after entry (the entry
       bar is session 1, as in round8/scout-entries/descriptive_check.py) CLOSES below
       signal_low - 0.1 * ATR(14 at the signal bar), sell at the next open.
  E2   buy-stop entry: a buy stop at the signal bar's high + 1 IDX tick, live the next 2 sessions; fills when the high
       reaches it, at max(open, stop price) plus the engine's slippage (a triggered stop is a market order, as in
       backtest/orders.py); no fill = no trade. Protective stop = fill - the parent's distance (3 ATR of the signal bar).
  E12  E1 + E2.
  E3   extra entry rule `volume / prev(sma(volume, 5), 1) <= 1.0` (quiet breakout); E3b the control `> 1.0`.

How it runs:
  P, E3, E3b   the official engine per stock (idx_round6_harness.trades) on YAML variants (E3/E3b files in specs/).
  P0, E1, E2, E12  `run_x` below: a research-only COPY of engine.run (src/edgewise/backtest/engine.py as of
       2026-12-05) cut to the path the parents use (long only, market entry at the next open, no entry.limit,
       entry.confirm or orders: asserted), with the two changes behind flags. P0 (both off) must reproduce the
       official parent trade by trade (`judge` prints the proof). src/ is not edited. Removed or shortened trades free
       the stock for its next signal exactly as the engine does (it is the engine loop, not a replay).
Design set = signal bar on or after 2018-01-01 (the harness splits by entry date; the two differ only for entries in
the first sessions of 2018, and for E2 fills up to 2 sessions after the signal). Every trade of every run is saved to
data/results/research/round8/entry-pack/all/<parent>--<tag>.json (harness fields; `h` = signal bar before 2018), and the
E-runs' order facts to extra/ (same row order). Holdout rows are saved, never read: `judge` drops them first.

  .venv/bin/python scripts/research/round8/entry-pack/pack.py run [parent ...]   # engines, saves all/ and extra/
  .venv/bin/python scripts/research/round8/entry-pack/pack.py judge              # proof, table, family, self-attack
"""
from __future__ import annotations

import json
import statistics as st
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # scripts/research
import idx_round6_harness as h6
from idx_round7_confirm import orders
from idx_round7_variants import PARENTS, YEARS, check_loads

from edgewise.backtest import batch, engine, pumps
from edgewise.screener.hunt import idx_tick
from edgewise.strategies.spec import target_distance
from edgewise.ta.indicators import atr as atr_fn

RES = h6.ROOT / "data/results/research/round8/entry-pack"
SPECS = HERE / "specs"
MODES = {"P0": (False, False), "E1": (True, False), "E2": (False, True), "E12": (True, True)}
GATES = {"E3": "volume / prev(sma(volume, 5), 1) <= 1.0", "E3b": "volume / prev(sma(volume, 5), 1) > 1.0"}
TAGS = ["E1", "E2", "E3", "E3b", "E12"]
FIELDS = ("symbol", "entry_time", "exit_time", "entry", "stop", "pct", "r", "bars", "reason", "h")
E1_SESSIONS, E1_ATR, E2_SESSIONS = 10, 0.1, 2


# ── the engine copy ───────────────────────────────────────────
def run_x(spec, df: pd.DataFrame, modes: dict[str, tuple[bool, bool]]) -> dict[str, list[dict[str, Any]]]:
    """engine.run's bar loop for the parents' path, once per mode (e1, e2) on one signal build."""
    costs = engine.Costs.from_spec(spec)
    assert not spec.raw.get("orders") and not spec.raw.get("entry") and spec.short is None, "parents: market entries, long only"
    assert costs.funding_pct_8h == 0
    # IDX costs as the engine sets them (config/markets.yaml); `attack` and `check_rules` use the same numbers
    assert (costs.buy_fee_pct, costs.sell_fee_pct, costs.slippage_bps, costs.lot_size) == (0.15, 0.25, 10.0, 100.0)
    sig = engine.build_signals(spec, df)
    assert not sig["short_entry"].to_numpy(bool).any()
    risk = spec.risk
    equity0 = float(risk.get("initial_equity", 10_000))
    risk_pct = float(risk.get("risk_per_trade_pct", 1.0)) / 100
    max_pos = float(risk.get("max_position_pct", 100)) / 100
    tstop, soft = spec.exit.get("time_stop_bars"), spec.exit.get("soft_time_stop_bars")
    tgt = spec.exit.get("target", {"type": "rr", "value": 2})
    atr14 = atr_fn(df, 14).to_numpy()
    man = spec.exit.get("manage") or {}
    partials = sorted(({"r": float(x["at_r"]), "pct": float(x["pct"]) / 100} for x in man.get("partials") or []),
                      key=lambda x: x["r"])
    be_r = man.get("breakeven_at_r")
    be_r = None if be_r is None else float(be_r)
    locks = [(float(x["at_r"]), float(x["to_r"])) for x in man.get("lock") or []]
    early_min = float((man.get("take_early") or {}).get("min_r", 0.5))
    tr = man.get("trail") or {}
    tr_mult, tr_after = float(tr.get("mult", 0) or 0), float(tr.get("after_r", 0) or 0)
    tr_atr = atr_fn(df, int(tr.get("length", 14))).to_numpy() if tr_mult > 0 else None
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    le, xl = sig["long_entry"].to_numpy(bool), np.asarray(sig["exit_long"], bool)
    early = np.asarray(sig["early_long"], bool)
    sd, lscore = sig["stop_dist"].to_numpy(float), sig["long_score"].to_numpy(float)
    slip = costs.slippage_bps / 10_000
    idx = df.index

    def loop(e1: bool, e2: bool) -> list[dict[str, Any]]:
        cash, pos, pend = equity0, None, None
        trades: list[dict[str, Any]] = []

        def take_part(i: int, price: float, q: float) -> None:
            nonlocal cash
            fill = price * (1 - slip)
            got = (fill - pos["entry"]) * q - abs(fill * q) * (costs.sell_fee_pct / 100)
            cash += got
            pos["realized"] = pos.get("realized", 0.0) + got
            pos["qty"] -= q

        def open_pos(i: int, entry: float, stop: float, target: float, score: float, x: dict) -> bool:
            nonlocal cash, pos
            dist = entry - stop
            if not dist > 0:
                return False
            qty = min(cash * risk_pct / dist, cash * max_pos / entry)
            if costs.lot_size >= 1:
                qty = np.floor(qty / costs.lot_size) * costs.lot_size
            if qty <= 0:
                return False
            fee = entry * qty * (costs.buy_fee_pct / 100)
            cash -= fee
            s = x["s"]  # E1's level: the signal bar's low less 0.1 ATR(14) of the signal bar (NaN ATR: never fires)
            pos = {"i": i, "entry": entry, "stop": stop, "target": target, "qty": qty, "risk_amt": dist * qty,
                   "entry_fee": fee, "dist": dist, "stop0": stop, "qty0": qty, "next_part": 0, "best": entry,
                   "score": score, "x": x, "lvl": l[s] - E1_ATR * atr14[s]}
            return True

        def close_pos(i: int, price: float, reason: str) -> None:
            nonlocal cash, pos
            fill = price * (1 - slip)
            fee = abs(fill * pos["qty"]) * (costs.sell_fee_pct / 100)
            pnl = (fill - pos["entry"]) * pos["qty"] - pos["entry_fee"] - fee + pos.get("realized", 0.0)
            cash += (fill - pos["entry"]) * pos["qty"] - fee
            x = dict(pos["x"])
            if reason == "e1_fail":  # self-attack: the decision session fell 6.5% or more and closed at its low
                k = i - 1
                x["ld"] = bool(c[k] <= 0.935 * c[k - 1] and c[k] <= l[k] + 1e-9)
            trades.append({"entry_time": idx[pos["i"]], "exit_time": idx[i], "entry": pos["entry"], "stop": pos["stop0"],
                           "qty": pos["qty0"], "pnl": pnl, "r": pnl / pos["risk_amt"] if pos["risk_amt"] else 0.0,
                           "bars": i - pos["i"] + 1, "reason": reason, "x": x})
            pos = None

        for i in range(len(df)):
            # 1) entries from the previous bar's signal: the next open (parent) or a buy stop (E2)
            if pos is None and pend is None and i > 0 and le[i - 1]:
                dist = sd[i - 1]
                if np.isfinite(dist) and dist > 0:
                    tdist = target_distance(tgt, dist, c[i - 1], atr14[i - 1] if np.isfinite(atr14[i - 1]) else None)
                    score, x = float(lscore[i - 1]), {"s": i - 1}
                    if e2:
                        sp = h[i - 1] + idx_tick(h[i - 1])
                        pend = {"sp": sp, "dist": dist, "tdist": tdist, "score": score, "until": i + E2_SESSIONS, "x": x}
                    else:
                        entry = o[i] * (1 + slip)
                        open_pos(i, entry, entry - dist, entry + tdist if np.isfinite(tdist) else np.nan, score, x)
            if pend is not None:  # E2's resting buy stop (live sessions i .. until-1)
                if h[i] >= pend["sp"]:
                    p, pend = pend, None
                    raw = max(o[i], p["sp"])
                    entry = raw * (1 + slip)
                    x = {**p["x"], "sp": p["sp"], "gap": bool(o[i] >= p["sp"]),
                         "touch": bool(o[i] < p["sp"] and h[i] - p["sp"] <= idx_tick(p["sp"]) + 1e-9)}
                    if open_pos(i, entry, entry - p["dist"], entry + p["tdist"] if np.isfinite(p["tdist"]) else np.nan,
                                p["score"], x):
                        pos["fill_open"] = raw  # the bar's open was before the fill: no exit at it
                elif i + 1 >= pend["until"]:
                    pend = None
            # 2) pending exits decided on the previous close -> this open (E1 last: a parent reason keeps its label)
            if pos is not None and i > pos["i"]:
                held = i - pos["i"]
                if xl[i - 1]:
                    close_pos(i, o[i], "exit_rule")
                elif early[i - 1] and (c[i - 1] - pos["entry"]) >= early_min * pos["dist"]:
                    close_pos(i, o[i], "early_profit")
                elif tstop and held >= int(tstop):
                    close_pos(i, o[i], "time_stop")
                elif soft and held >= int(soft) and c[i - 1] - pos["entry"] > 0:
                    close_pos(i, o[i], "soft_time_stop")
                elif e1 and held <= E1_SESSIONS and c[i - 1] < pos["lvl"]:
                    close_pos(i, o[i], "e1_fail")
            # 3a) management from bars closed before this one
            if pos is not None and i > pos["i"] and (be_r is not None or locks or tr_atr is not None):
                e0, R = pos["entry"], pos["dist"]
                reached = (pos["best"] - e0) / R
                if be_r is not None and reached >= be_r:
                    pos["stop"] = max(pos["stop"], e0 * (1 + (costs.buy_fee_pct + costs.sell_fee_pct) / 100 + 2 * slip))
                for at, to in locks:
                    if reached >= at:
                        pos["stop"] = max(pos["stop"], e0 + to * R)
                if tr_atr is not None and reached >= tr_after and np.isfinite(tr_atr[i - 1]):
                    pos["stop"] = max(pos["stop"], pos["best"] - tr_mult * tr_atr[i - 1])
            # 3) intrabar stop / target (stop first), partial take-profits
            if pos is not None:
                oi = pos["fill_open"] if pos["i"] == i and "fill_open" in pos else o[i]
                pos["hi"], pos["lo"] = max(pos.get("hi", h[i]), h[i]), min(pos.get("lo", l[i]), l[i])
                stop, target = pos["stop"], pos["target"]
                hit_stop = oi <= stop or l[i] <= stop
                while not hit_stop and pos["next_part"] < len(partials):
                    pt = partials[pos["next_part"]]
                    lvl = pos["entry"] + pt["r"] * pos["dist"]
                    if not h[i] >= lvl:
                        break
                    q = pos["qty0"] * pt["pct"]
                    if costs.lot_size >= 1:
                        q = np.floor(q / costs.lot_size) * costs.lot_size
                    q = min(q, pos["qty"])
                    pos["next_part"] += 1
                    if 0 < q < pos["qty"]:
                        take_part(i, max(lvl, oi), q)
                if oi <= stop:
                    close_pos(i, oi, "stop_gap")
                elif l[i] <= stop:  # an E2 fill bar's low may predate the fill: counted as a stop (worst case)
                    close_pos(i, stop, "stop")
                elif np.isfinite(target) and h[i] >= target:
                    close_pos(i, max(target, oi) if oi >= target else target, "target")
            if pos is not None:
                pos["best"] = max(pos["best"], h[i])
        if pos is not None:
            close_pos(len(df) - 1, c[-1], "end_of_data")
        return trades

    return {m: loop(*f) for m, f in modes.items()}


def _stock(a: tuple[str, str]) -> dict[str, Any]:
    """h6.one with run_x: every mode's trades of one stock as harness rows plus the order facts in `x`."""
    path, sym = a
    try:
        df = h6.bars(sym)
        if len(df) < batch.MIN_BARS:
            return {m: [] for m in MODES}
        cap, soft = (int(batch.MODES[h6.MODE][k]) for k in ("cap_days", "soft_days"))
        s = batch.stock_spec(h6._spec(path), h6.MODE, sym, cap, pumps.filter_rules("idx", 1), soft)
        out: dict[str, Any] = {}
        for m, ts in run_x(s, df, MODES).items():
            out[m] = []
            for x in ts:
                cost = abs(x["entry"] * x["qty"])
                if cost:
                    out[m].append({"symbol": sym, "entry_time": int(x["entry_time"].timestamp()),
                                   "exit_time": int(x["exit_time"].timestamp()), "entry": float(x["entry"]),
                                   "stop": float(x["stop"]), "pct": 100 * float(x["pnl"]) / cost, "r": float(x["r"]),
                                   "bars": int(x["bars"]), "reason": str(x["reason"]),
                                   "h": int(df.index[x["x"]["s"]].timestamp()) < h6.SPLIT, "x": x["x"]})
        return out
    except Exception as e:  # noqa: BLE001 - counted and printed, as the harness's silent [] would hide a bug here
        return {"err": f"{type(e).__name__}: {str(e)[:60]}"}


def xtrades(path: str) -> tuple[dict[str, list[dict]], dict[str, int]]:
    errs: dict[str, int] = defaultdict(int)
    out: dict[str, list[dict]] = {m: [] for m in MODES}
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(_stock, [(str(Path(path).resolve()), s) for s in h6.universe()], chunksize=8):
            if "err" in r:
                errs[r["err"]] += 1
                continue
            for m in MODES:
                out[m] += r[m]
    return out, dict(errs)


def sig_h(ts: list[dict]) -> list[dict]:
    """Official-engine rows: `h` by the SIGNAL bar (the bar before the entry), not the entry. They differ only for
    entries in the first sessions of 2018, so only those rows are looked up."""
    for t in ts:
        if not t["h"] and t["entry_time"] < h6.SPLIT + 20 * 86400:
            stamps = h6.bars(t["symbol"]).index.as_unit("s").astype("int64").to_numpy()
            e = int(stamps.searchsorted(t["entry_time"]))
            assert stamps[e] == t["entry_time"]
            t["h"] = bool(stamps[e - 1] < h6.SPLIT)
    return ts


def build_gate(stem: str, tag: str) -> Path:
    d = yaml.safe_load((h6.ROOT / "strategies" / f"{stem}.yaml").read_text())
    d["long"]["rules"].append(GATES[tag])
    d["name"] = f"{d['name']} [r8 {tag}]"
    path = SPECS / f"{stem}--{tag}.yaml"
    path.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=200))
    return path


def save(stem: str, tag: str, ts: list[dict]) -> None:
    (RES / "all" / f"{stem}--{tag}.json").write_text(json.dumps([{k: t[k] for k in FIELDS} for t in ts]))
    if ts and "x" in ts[0]:
        (RES / "extra" / f"{stem}--{tag}.json").write_text(json.dumps([t["x"] for t in ts]))


def run(stems: list[str]) -> None:
    for d in ("all", "extra"):
        (RES / d).mkdir(parents=True, exist_ok=True)
    SPECS.mkdir(exist_ok=True)
    for stem in stems:
        src = h6.ROOT / "strategies" / f"{stem}.yaml"
        save(stem, "P", sig_h(h6.trades(str(src))))
        res, errs = xtrades(str(src))
        print(f"{stem}: run_x stocks with errors {sum(errs.values())} {dict(list(errs.items())[:3])}", flush=True)
        for m, ts in res.items():
            save(stem, m, ts)
        for tag in GATES:
            path = build_gate(stem, tag)
            check_loads(path)
            save(stem, tag, sig_h(h6.trades(str(path))))
        print(f"{stem}: saved P, P0, E1, E2, E12, E3, E3b", flush=True)


# ── judging (design rows only) ────────────────────────────────
def load(stem: str, tag: str) -> list[dict]:
    """DESIGN rows only (signal bar from 2018-01-01), each with its order facts when the run has them."""
    ts = json.loads((RES / "all" / f"{stem}--{tag}.json").read_text())
    xf = RES / "extra" / f"{stem}--{tag}.json"
    xs = json.loads(xf.read_text()) if xf.exists() else [{}] * len(ts)
    return [{**t, "x": x} for t, x in zip(ts, xs, strict=True) if not t["h"]]


def year(t: dict) -> int:
    return datetime.fromtimestamp(t["entry_time"], UTC).year


def figs(d: list[dict]) -> dict[str, Any]:
    f = h6.figures(d)
    r, dd = orders(d)
    calm = [t for t in d if year(t) not in (2021, 2025)]
    rs = np.array([t["r"] for t in d])
    w, lo = rs[rs > 0], -rs[rs <= 0]
    aw, al = float(w.mean()), float(lo.mean())
    return {"trades": f["trades"], "days": len({t["entry_time"] for t in d}), "per_year": round(f["trades"] / YEARS, 1),
            "win": f["win"], "avg_win": aw, "avg_loss": al, "be_win": 100 * al / (aw + al), "exp_r": f["exp_r"],
            "pf": f["pf"], "robust": f["p05"] > 0 and f["no_top"] > 0, "demo_med": st.median(r), "demo_p25": r[50],
            "demo_p75": r[150], "dd_med": st.median(dd), "calm_med": st.median(orders(calm)[0])}


def fails(v: dict, p: dict) -> list[str]:
    """The brief's rule (trades a year: 0.5 x the parent's, as fixed for round 8)."""
    out = []
    if v["demo_med"] <= p["demo_p75"]:
        out.append("1 account not above parent p75")
    if v["dd_med"] > 1.25 * p["dd_med"]:
        out.append("2 drawdown")
    if v["trades"] < 100 or v["per_year"] < 0.5 * p["per_year"]:
        out.append("3 too few trades")
    if v["exp_r"] < 0.15 or (v["pf"] or 0) < 1.3 or (p["robust"] and not v["robust"]):
        out.append("4 gates")
    if v["calm_med"] < p["calm_med"]:
        out.append("5 not ahead without 2021/2025")
    return out


def line(tag: str, x: dict, why: str = "") -> str:
    return (f"{tag:4} n {x['trades']:4} ({x['days']} days, {x['per_year']}/yr) win {x['win']:.1f}% W {x['avg_win']:.2f}R "
            f"L {x['avg_loss']:.2f}R BE {x['be_win']:.1f}% exp {x['exp_r']:+.3f}R pf {x['pf']} | acct {x['demo_med']:+.0f}% "
            f"[{x['demo_p25']:+.0f}, {x['demo_p75']:+.0f}] dd {x['dd_med']:.1f}% | ex21/25 {x['calm_med']:+.0f}% {why}")


def proof() -> list[str]:
    out = []
    for stem in PARENTS:
        p, q = load(stem, "P"), load(stem, "P0")
        kp = {(t["symbol"], t["entry_time"]): t for t in p}
        kq = {(t["symbol"], t["entry_time"]): t for t in q}
        same = sum(1 for k, t in kp.items() if k in kq and kq[k]["exit_time"] == t["exit_time"] and abs(kq[k]["r"] - t["r"]) <= 0.01)
        maxd = max((abs(kq[k]["r"] - t["r"]) for k, t in kp.items() if k in kq), default=0.0)
        out.append(f"{stem}: parent {len(p)} design trades, copy {len(q)}, matched {same} (entry, exit, |dR|<=0.01), "
                   f"max |dR| {maxd:.2e}, only parent {len(kp.keys() - kq.keys())}, only copy {len(kq.keys() - kp.keys())}")
    return out


def check_rules(stem: str, tag: str) -> str:
    """Independent check of E1 / E2 against the bars: every E2 fill obeys the order, and E1 fired exactly when due."""
    bad: dict[str, int] = defaultdict(int)
    by: dict[str, list[dict]] = defaultdict(list)
    for t in load(stem, tag):
        by[t["symbol"]].append(t)
    for sym, ts in by.items():
        df = h6.bars(sym)
        stamps = df.index.as_unit("s").astype("int64").to_numpy()
        o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        a = atr_fn(df, 14).to_numpy()
        for t in ts:
            s, e, x = t["x"]["s"], int(stamps.searchsorted(t["entry_time"])), int(stamps.searchsorted(t["exit_time"]))
            if tag in ("E2", "E12"):
                sp = h[s] + idx_tick(h[s])
                bad["e2 wait"] += not 1 <= e - s <= E2_SESSIONS
                bad["e2 not reached"] += not h[e] >= sp
                bad["e2 earlier bar reached"] += any(h[k] >= sp for k in range(s + 1, e))
                bad["e2 price"] += abs(t["entry"] - max(o[e], sp) * 1.001) > 1e-6 * t["entry"]
            if tag in ("E1", "E12"):
                lvl = l[s] - E1_ATR * a[s]
                early = [k for k in range(e, min(e + E1_SESSIONS - 1, x - 2) + 1) if c[k] < lvl]
                bad["e1 missed"] += bool(early)
                if t["reason"] == "e1_fail":
                    bad["e1 wrong fire"] += not (c[x - 1] < lvl and x - 1 - e <= E1_SESSIONS - 1)
    return ", ".join(f"{k} {v}" for k, v in bad.items())


def attack(stem: str, tag: str, p: dict) -> list[str]:
    d, out = load(stem, tag), []
    if tag in ("E2", "E12"):
        gap = [t for t in d if t["x"]["gap"]]
        touch = [t for t in d if t["x"]["touch"]]
        amb = [t for t in d if not t["x"]["gap"] and t["exit_time"] == t["entry_time"] and t["reason"] == "stop"]
        g = h6.figures(gap) if gap else {"win": 0, "exp_r": 0}
        ng = h6.figures([t for t in d if not t["x"]["gap"]])
        nt = figs([t for t in d if not t["x"]["touch"]])
        out.append(f"   {tag} gap fills {len(gap)} ({100 * len(gap) / len(d):.0f}%) win {g['win']}% exp {g['exp_r']:+.3f}R vs "
                   f"non-gap win {ng['win']}% exp {ng['exp_r']:+.3f}R; touch fills {len(touch)}; without them n {nt['trades']} "
                   f"exp {nt['exp_r']:+.3f}R acct {nt['demo_med']:+.0f}% dd {nt['dd_med']:.1f}% -> "
                   f"{'still KEEP' if not fails(nt, p) else 'no: ' + '; '.join(fails(nt, p))}; fill bar stopped (ambiguous) {len(amb)}")
    if tag in ("E1", "E12"):
        cut = [t for t in d if t["reason"] == "e1_fail"]
        ld = [t for t in cut if t["x"].get("ld")]
        # a limit-down decision day: price that open, and one session later (if the open was locked too)
        worse = []
        for t in ld:
            df = h6.bars(t["symbol"])
            stamps = df.index.as_unit("s").astype("int64").to_numpy()
            x = int(stamps.searchsorted(t["exit_time"]))
            if x + 1 < len(df):
                o1 = df["open"].iat[x + 1] * 0.999
                worse.append(((o1 * (1 - 0.0025) - t["entry"] * (1 + 0.0015)) / (t["entry"] - t["stop"])) - t["r"])
        out.append(f"   {tag} E1 exits {len(cut)} ({100 * len(cut) / len(d):.0f}% of trades) mean {np.mean([t['r'] for t in cut]) if cut else 0:+.2f}R; "
                   f"decided on a -6.5% close-at-low day {len(ld)}"
                   + (f", selling one session later instead changes their R by {np.mean(worse):+.2f} on average" if worse else ""))
    return out


def judge() -> None:
    print("REPRODUCTION (P = official engine, P0 = run_x with E1 and E2 off), design trades:")
    for s in proof():
        print("  " + s)
    fam: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    keep, lines_ = [], []
    for stem in PARENTS:
        p = figs(load(stem, "P"))
        print(f"\n== {stem}\n  {line('P', p)}" + ("" if p["robust"] else " (parent fails the few-stocks tests)"))
        for tag in TAGS:
            v = figs(load(stem, tag))
            f = fails(v, p)
            if not f:
                keep.append(f"{stem}--{tag}")
            print("  " + line(tag, v, "KEEP" if not f else "no: " + "; ".join(f)))
            fam[tag].append((v["demo_med"] - p["demo_med"], v["win"] - p["win"], v["dd_med"] - p["dd_med"]))
            if tag in ("E1", "E2", "E12"):
                print(f"   check vs bars: {check_rules(stem, tag) or 'no rule broken'}")
                for s in attack(stem, tag, p):
                    print(s)
        # by entry year: expectancy of parent and versions (gain carried by 2021 / 2025 or not)
        per = {tag: defaultdict(list) for tag in ("P", *TAGS)}
        for tag in per:
            for t in load(stem, tag):
                per[tag][year(t)].append(t["r"])
        lines_.append(f"{stem}: " + " | ".join(f"{y} " + " ".join(f"{np.mean(per[tag][y]) if per[tag][y] else 0:+.2f}" for tag in per)
                                                for y in sorted(per["P"])))
    print("\nFAMILY (versions vs parent): raised the median account on k of 7; mean change in win rate and median drawdown")
    for tag, xs in fam.items():
        print(f"  {tag:4} {sum(a > 0 for a, _, _ in xs)}/7  win {np.mean([b for _, b, _ in xs]):+.1f} pts  dd {np.mean([c for _, _, c in xs]):+.1f} pts  "
              f"account change mean {np.mean([a for a, _, _ in xs]):+.0f} pts")
    print("\nKEPT on design:", ", ".join(keep) or "none")
    (RES / "by_year_exp.txt").write_text("expectancy by entry year, order P " + " ".join(TAGS) + "\n" + "\n".join(lines_) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2:] or PARENTS)
    elif sys.argv[1] == "judge":
        judge()
