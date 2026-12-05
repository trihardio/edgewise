"""Crypto round 3: the same eight exit plans on every 1h to 4h crypto strategy, on point-in-time perpetuals.

Protocol: vault/30-Research/2026-11-29 Crypto strategies round 3, managed exits.md (written before any result).
Data: crypto_perp_data.py. Trades come from engine.run, figures and grades from crypto_round2.evaluate (batch.detail
and grade.grade_result). Signals are built once per coin and reused for each exit plan; nothing else is re-implemented.

  .venv/bin/python -I scripts/research/crypto_round3.py design strategies/ict-sweep-cisd-poi.yaml [--plans base half]
  .venv/bin/python -I scripts/research/crypto_round3.py holdout FILE.yaml     # its own exits; one look per file content
"""

from __future__ import annotations

import argparse
import copy
import dataclasses
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_perp_data as perp
import crypto_round2 as r2

from edgewise.backtest import batch, engine
from edgewise.strategies import expr
from edgewise.strategies.spec import build_signals, load_spec, trade_kind

OUT = r2.ROOT / "data" / "results" / "research" / "crypto_round3"
RUNS, LOOKS = OUT / "runs.jsonl", OUT / "looks.json"
r2.GAP["15m"] = pd.Timedelta("1D")
START, SPLIT, HOLD = (pd.Timestamp(x, tz="UTC") for x in ("2020-01-01", "2023-01-01", "2025-01-01"))
WARM = pd.Timestamp("2024-06-01", tz="UTC")  # the holdout run starts here so indicators are warm on its first entry

BE = {"breakeven_at_r": 1}
PLANS: dict[str, dict[str, Any] | None] = {
    "base": None,
    "be": BE,
    "half": BE | {"partials": [{"at_r": 1, "pct": 50}]},
    "thirds": BE | {"partials": [{"at_r": 1, "pct": 33}, {"at_r": 2, "pct": 33}], "lock": [{"at_r": 2, "to_r": 1}]},
    "slplus": {"lock": [{"at_r": 1, "to_r": 0.25}, {"at_r": 2, "to_r": 1}, {"at_r": 3, "to_r": 2}]},
    "runner": {"partials": [{"at_r": 1.5, "pct": 30}], "lock": [{"at_r": 1.5, "to_r": 0.25}, {"at_r": 3, "to_r": 1.5}]},
    "early": BE | {"partials": [{"at_r": 1, "pct": 50}],
                   "take_early": {"long": "rsi(close, 14) > 75", "short": "rsi(close, 14) < 25", "min_r": 1}},
    "trail": {"trail": {"length": 14, "mult": 3, "after_r": 2}},
}
# amendment 1 (see the note): for stops of 3 ATR or more, where +1R is seldom reached inside the holding time
NEAR_EARLY = {"long": "rsi(close, 14) > 70", "short": "rsi(close, 14) < 30", "min_r": 0.75}
WIDE_PLANS: dict[str, dict[str, Any]] = {
    "near": {"partials": [{"at_r": 0.5, "pct": 50}], "lock": [{"at_r": 1, "to_r": 0.25}]},
    "nearbe": {"partials": [{"at_r": 0.5, "pct": 50}], "breakeven_at_r": 0.75, "lock": [{"at_r": 1.25, "to_r": 0.5}]},
    "ladder": {"partials": [{"at_r": 0.5, "pct": 33}, {"at_r": 1, "pct": 33}], "lock": [{"at_r": 1, "to_r": 0.25}],
               "take_early": NEAR_EARLY},
}
EVERY: dict[str, dict[str, Any] | None] = PLANS | WIDE_PLANS

_BTC: dict[str, pd.DataFrame] = {}


def bars(sym: str, tf: str) -> pd.DataFrame | None:
    df = perp.load(sym, "15m" if tf == "15m" else "1h")
    if df is None or tf in ("15m", "1h"):
        return df
    how = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum", "quote_volume": "sum"}
    buy = (df["taker"] * df["quote_volume"]).resample(tf).sum()
    out = df.resample(tf).agg(how)
    out["taker"] = buy / out["quote_volume"].where(out["quote_volume"] > 0)
    full = df["close"].resample(tf).count() == int(pd.Timedelta(tf) / pd.Timedelta("1h"))
    return out[full]  # a bar missing hours is not a real bar


def _btc_bars(tf: str, start: str, end: str | None) -> pd.DataFrame:
    if tf not in _BTC:
        if tf == "1d":
            b = r2.pit.load("BTCUSDT", "1d")
        else:
            b = bars("BTCUSDT", tf)
        b = b[["open", "high", "low", "close", "volume"]].copy()
        b.attrs["symbol"] = "BINANCE:BTCUSDT.P"
        _BTC[tf] = b
    b = _BTC[tf]
    b = b[b.index >= pd.Timestamp(start, tz="UTC")]
    return b[b.index < pd.Timestamp(end, tz="UTC")] if end else b


expr._btc_bars = _btc_bars


def run_coin(args: tuple[str, str, list[str], bool, str, list[str]]) -> pd.DataFrame:
    """Trades of one coin for each exit plan ("own" = the file's exits) at 1x and 2x costs."""
    path, sym, months, hold, mode, plans = args
    spec = load_spec(path)
    tf = str(spec.timeframe)
    df = bars(sym, tf)
    if df is None:
        return pd.DataFrame()
    df = df[df.index >= WARM] if hold else df[df.index < HOLD]
    out = []
    for k, seg in enumerate(r2.segments(df, tf)):
        seg = seg.copy()
        name = f"BINANCE:{sym}.P"
        seg.attrs["symbol"] = name
        per_day = batch.bars_per_day(seg, "UTC")
        cap, soft = ((int(batch.MODES[mode][x]) * per_day if batch.MODES[mode][x] else None) for x in ("cap_days", "soft_days"))
        s = batch.stock_spec(spec, mode, name, cap, None, soft)
        sig = build_signals(s, seg)
        ok = pd.Series(seg.index.strftime("%Y-%m").isin(months), index=seg.index)
        ok &= (seg.index >= HOLD) if hold else (seg.index >= START)
        for side in ("long_entry", "short_entry"):
            sig[side] = sig[side].astype(bool) & ok  # enter only while the coin is in that month's list
        for plan in plans:
            sp, sg = s, sig
            if plan != "own":
                sp = dataclasses.replace(s, exit={**copy.deepcopy(s.exit), "manage": EVERY[plan]})
                rule = (EVERY[plan] or {}).get("take_early") or {}
                ev = expr.Evaluator(seg)
                sg = sig.assign(**{f"early_{d}": ev.eval_bool(rule[d]) if rule.get(d) and getattr(s, d) else False
                                   for d in ("long", "short")})
            engine.build_signals = lambda _spec, _df, g=sg: g  # reuse the signals just built for this coin
            c = engine.Costs.from_spec(sp)
            for x2 in (False, True):
                t = engine.run(sp, seg, name, costs=c.scaled(2.0) if x2 else c).trades
                if not t.empty:
                    t = t.copy()
                    t["symbol"], t["listing"], t["x2"], t["plan"] = sym, k, x2, plan
                    out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def trades_of(path: str, hold: bool, mode: str, plans: list[str], limit: int | None) -> pd.DataFrame:
    """Each coin's trades. `limit`: the coins listed in the most member months of the window (design runs only)."""
    months: dict[str, list[str]] = {}
    for m, coins in perp.members().items():
        if (m >= f"{HOLD:%Y-%m}") == hold:
            for c in coins:
                months.setdefault(c, []).append(m)
    syms = sorted(months, key=lambda c: (-len(months[c]), c))[:limit]
    with ProcessPoolExecutor(7) as ex:
        parts = list(ex.map(run_coin, [(path, c, months[c], hold, mode, plans) for c in syms], chunksize=2))
    parts = [p for p in parts if not p.empty]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def line(name: str, t: pd.DataFrame, ref: pd.DataFrame, mode: str, span: float) -> dict[str, Any]:
    v = r2.evaluate(t, ref, mode, span)
    one = t[~t["x2"]]
    cut = [one[one["entry_time"] < SPLIT]["r"], one[one["entry_time"] >= SPLIT]["r"]]
    v["halves"] = [round(float(x.mean()), 3) if len(x) else None for x in cut]
    v["long_r"], v["short_r"] = (round(float(one[one["side"] == s]["r"].mean()), 3) if (one["side"] == s).any() else None
                                 for s in ("long", "short"))
    print(f"  {name:8s} n {v['trades']:5d} ({v['per_year']:6}/y) win {v['win_pct']}% R {v['exp_r']} halves {v['halves']} L/S "
          f"{v['long_r']}/{v['short_r']} pf {v['pf']} x2 {v['x2_r']} demo {v['demo_pct']}% dd {v['demo_dd']} "
          f"avgwin {v['avg_win_pct']}% {v['grade']} ({v['score']})", flush=True)
    return v


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["design", "holdout"])
    ap.add_argument("specs", nargs="+")
    ap.add_argument("--plans", nargs="+", default=list(PLANS), choices=[*EVERY, "own"])
    ap.add_argument("--limit", type=int, default=120)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for path in a.specs:
        spec = load_spec(path)
        mode = "intraday" if trade_kind(spec.raw, str(spec.timeframe)) == "intraday" else "swing"
        digest = hashlib.sha1(Path(path).read_text().encode()).hexdigest()[:12]
        hold = a.cmd == "holdout"
        looks = json.loads(LOOKS.read_text()) if LOOKS.exists() else {}
        if hold and digest in looks:
            print(f"already looked at this version on {looks[digest]['at']}: {path}")
            continue
        plans = ["own"] if hold else a.plans
        t0 = time.time()
        t = trades_of(path, hold, mode, plans, None if hold else a.limit)
        print(f"{Path(path).stem} [{mode} {spec.timeframe}] {a.cmd} {time.time() - t0:.0f}s", flush=True)
        if hold:  # recorded before the result is printed: a look is a look even when the result is empty
            looks[digest] = {"spec": path, "at": datetime.now(UTC).isoformat(timespec="seconds")}
            LOOKS.write_text(json.dumps(looks, indent=1))
        if t.empty:
            print("  no trades")
            continue
        res = {}
        ref_all = trades_of(path, False, mode, ["own"], None) if hold else t
        span = ((perp.END - HOLD) if hold else (HOLD - START)).days / 365.25
        for plan in plans:
            x = t[t["plan"] == plan]
            if x.empty:
                print(f"  {plan:8s} no trades")
                continue
            ref = ref_all if hold else x
            res[plan] = line(plan, x, ref, mode, span)
        with RUNS.open("a") as f:
            f.write(json.dumps({"at": datetime.now(UTC).isoformat(timespec="seconds"), "cmd": a.cmd, "spec": path,
                                "digest": digest, "limit": None if hold else a.limit, "res": res}, default=str) + "\n")


if __name__ == "__main__":
    main()
