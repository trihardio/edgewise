"""Crypto strategies round 2: survivorship-free re-test of the live crypto strategies on the official engine.

Vault note: vault/30-Research/2026-11-28 Crypto strategies round 2, survivorship-free.md (protocol, fixed before the
holdout looks). Bars: scripts/research/crypto_pit_data.py (Binance spot archive, delisted pairs included).

What runs: per coin, `batch.stock_spec` (the batch's copy of the spec: crypto costs with the coin's slippage tier,
funding 0.01%/8h, swing or intraday hold caps in calendar days, $10k equity, long and short) and `engine.run` at 1x and
at 2x costs (`Costs.scaled(2.0)`), exactly as `batch.run_one` / `service.run_backtest` do. Pooled figures, the demo
account and the per-year table come from `batch.detail` (gates from `metrics.gates`), the grade from
`grade.grade_result` with the batch's coin-clustered robustness test. Nothing in the engine is re-implemented.

Trade sets (see the note):
  seen      the D-094 coins (the 40 of that strategy's own D-094 batch) with entries inside its D-094 window
  pit       point-in-time top 40: entries only in months the coin was a member (crypto_pit_data.pit_members)
  holdout   pit minus seen: coins outside the D-094 list, or entries before the D-094 window. The clean test.
  design    pit and seen together (D-094 coins in D-094 months while they were members): what variants are chosen on
  top40     the D-094 coins over the whole archive, no membership rule (survivor list applied to the past)

Discipline: `design`, `top40` and `d094` print freely (all seen or survivor data). `holdout` and `pit` print only
with --look, at most once per spec file content (data/results/research/crypto_round2/looks.json); every run is
appended to runs.jsonl.

  .venv/bin/python -I scripts/research/crypto_round2.py strategies/crypto-trend-donchian-v2.yaml --sets design top40
  .venv/bin/python -I scripts/research/crypto_round2.py strategies/crypto-trend-donchian-v2.yaml --sets pit holdout --look
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_pit_data as pit

from edgewise.backtest import batch, engine, grade
from edgewise.strategies import expr
from edgewise.strategies.spec import load_spec, trade_kind

OUT = ROOT / "data" / "results" / "research" / "crypto_round2"
RUNS, LOOKS = OUT / "runs.jsonl", OUT / "looks.json"
END = pit.END
# D-094 windows (data/results/batch/<job>.json start/end): swing batches from 2018-01-01, the 4h intraday batches from
# 2024-12-08, both to 2026-11-27 exclusive. The seen coins are each job's own 40 symbols.
D094_JOB = {"crypto-trend-donchian-v2": "4a4fd1998e14", "crypto-trend-pullback": "c494bdadf7d1",
            "crypto-trend-donchian": "c4b5a26c57ea", "crypto-squeeze-breakout": "e3180554c0c6",
            "crypto-crash-rebound": "bc100ac2f1e2", "crypto-capitulation-reversal": "99b414f19693",
            "crypto-capitulation-reversal-v2": "8f3bccc0110c"}
REF_JOB = "4a4fd1998e14"   # specs with no D-094 batch (new versions, swing-mode 4h specs) use this job's coins
SEEN_END = pd.Timestamp("2026-11-27", tz="UTC")
ARCHIVE_START = pd.Timestamp("2017-08-17", tz="UTC")   # BTCUSDT's first day on Binance spot
# a halt this long splits the listing: token swaps and redenominations (COCOS x1295, SUN x0.001, BNX x0.009 across
# 4-6 day halts) and relistings (LUNAUSDT 2022) must never join two price scales inside one trade
GAP = {"1d": pd.Timedelta("2D"), "4h": pd.Timedelta("1D"), "1h": pd.Timedelta("1D")}
MIN_SEG = 50                # a listing shorter than this cannot warm up any rule used here


def d094(job: str) -> tuple[list[str], pd.Timestamp]:
    j = json.loads((ROOT / "data" / "results" / "batch" / f"{job}.json").read_text())
    syms = [s if isinstance(s, str) else s[0] for s in j["symbols"]]
    return [s.split(":")[1] for s in syms], pd.Timestamp(j["start"], tz="UTC")


def seen_of(slug: str, mode: str) -> tuple[set[str], pd.Timestamp]:
    job = D094_JOB.get(slug)
    if job is None:  # a new version: seen = the coins and window its parent family was graded on
        job = D094_JOB["crypto-capitulation-reversal"] if mode == "intraday" else REF_JOB
    coins, start = d094(job)
    return set(coins), start


# ── BTC context: btc() reads the same archive bars, sliced at the window end ─────────────────────────────────
_BTC: dict[str, pd.DataFrame] = {}


def _btc_bars(tf: str, start: str, end: str | None) -> pd.DataFrame:
    # same Binance BTCUSDT klines load_ohlcv would fetch, from the archive cache (one file, no request per window end)
    if tf not in _BTC:
        b = pit.load("BTCUSDT", tf)
        b = b[["open", "high", "low", "close", "volume"]].copy()
        b.attrs["symbol"] = "BINANCE:BTCUSDT"
        _BTC[tf] = b
    b = _BTC[tf]
    b = b[b.index >= pd.Timestamp(start, tz="UTC")]
    return b[b.index < pd.Timestamp(end, tz="UTC")] if end else b


expr._btc_bars = _btc_bars

# xrank() peers: the point-in-time top 40 of each month (not today's list), bars from the same archive
_PEERS: dict[str, Any] = {}


def _peer_set(df: pd.DataFrame, tf: str) -> dict[str, list[str]]:
    if "members" not in _PEERS:
        _PEERS["members"] = {m: [f"BINANCE:{s}" for s in v] for m, v in pit.pit_members().items()}
    return _PEERS["members"]


def _peer_bars(symbol: str, tf: str, start: str, end: str | None) -> pd.DataFrame | None:
    key = (symbol, tf)
    if key not in _PEERS:
        b = pit.load(symbol.split(":")[1], tf)
        _PEERS[key] = None if b is None else b[["open", "high", "low", "close", "volume"]]
    b = _PEERS[key]
    return None if b is None else b[b.index < pd.Timestamp(end, tz="UTC")] if end else b


def _funding_rates(symbol: str, start: str, end: str | None) -> pd.Series | None:
    """Funding settlements of the coin's perp from the archive cache (crypto_pit_data.fetch_funding)."""
    perp = pit.perp_of(symbol.split(":")[1], pit.perp_symbols())
    f = pit.CACHE / "funding" / f"{perp}.parquet"
    if perp is None or not f.exists():
        return None
    r = pd.read_parquet(f)["rate"]
    return r[r.index < pd.Timestamp(end, tz="UTC")] if end else r


expr._peer_set, expr._peer_bars, expr._funding_rates = _peer_set, _peer_bars, _funding_rates


# ── per coin ─────────────────────────────────────────────────────────────────────────────────────────────────
def segments(df: pd.DataFrame, tf: str) -> list[pd.DataFrame]:
    """Split a pair's bars at long gaps: a relisting under the same symbol (LUNAUSDT 2022) is another listing."""
    cut = [0, *np.flatnonzero(pd.Series(df.index).diff().gt(GAP[tf]).to_numpy()), len(df)]
    return [df.iloc[a:b] for a, b in pairwise(cut) if b - a >= MIN_SEG]


def run_coin(args: tuple[str, str, str, str, str]) -> pd.DataFrame:
    """Every trade of one coin (all listings) at 1x and 2x costs, tagged `x2`; `cut` = the batch's 70% bar."""
    spec_path, mode, sym, start, end = args
    spec = load_spec(spec_path)
    tf = str(spec.timeframe)
    df = pit.load(sym, tf)
    if df is None or df.empty:
        return pd.DataFrame()
    df = df[(df.index >= pd.Timestamp(start, tz="UTC")) & (df.index < pd.Timestamp(end, tz="UTC"))]
    out = []
    for k, seg in enumerate(segments(df[["open", "high", "low", "close", "volume"]], tf)):
        seg = seg.copy()
        seg.attrs["symbol"] = f"BINANCE:{sym}"
        per_day = 1 if tf == "1d" else batch.bars_per_day(seg, "UTC")
        cap, soft = ((int(batch.MODES[mode][x]) * per_day if batch.MODES[mode][x] else None)
                     for x in ("cap_days", "soft_days"))
        s = batch.stock_spec(spec, mode, f"BINANCE:{sym}", cap, None, soft)
        res = engine.run(s, seg, f"BINANCE:{sym}")
        stress = engine.run(s, seg, f"BINANCE:{sym}", costs=res.costs.scaled(2.0))
        for t, x2 in ((res.trades, False), (stress.trades, True)):
            if not t.empty:
                t = t.copy()
                t["symbol"], t["listing"], t["x2"] = sym, k, x2
                t["cut"] = seg.index[int(len(seg) * 0.7)]  # metrics.split_is_oos with oos 0.3
                out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def all_trades(spec_path: str, mode: str, coins: list[str], start: str, end: str = f"{END:%Y-%m-%d}",
               workers: int = 7) -> pd.DataFrame:
    """Trades of every coin, cached per spec content + mode + window + coin."""
    key = hashlib.sha1((Path(spec_path).read_text() + mode + start + end).encode()).hexdigest()[:12]
    d = OUT / "trades" / f"{Path(spec_path).stem}-{key}"
    d.mkdir(parents=True, exist_ok=True)
    todo = [c for c in coins if not (d / f"{c}.parquet").exists()]
    if todo:
        with ProcessPoolExecutor(workers) as ex:
            for c, t in zip(todo, ex.map(run_coin, [(spec_path, mode, c, start, end) for c in todo], chunksize=2), strict=True):
                (t if not t.empty else pd.DataFrame({"symbol": []})).to_parquet(d / f"{c}.parquet")
    parts = [pd.read_parquet(d / f"{c}.parquet") for c in coins]
    parts = [p for p in parts if not p.empty and "entry_time" in p]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


# ── trade sets ───────────────────────────────────────────────────────────────────────────────────────────────
def member_mask(t: pd.DataFrame, members: dict[str, list[str]]) -> pd.Series:
    month = t["entry_time"].dt.strftime("%Y-%m")
    mem = {m: set(v) for m, v in members.items()}
    return pd.Series([s in mem.get(m, ()) for s, m in zip(t["symbol"], month, strict=True)], index=t.index)


def seen_mask(t: pd.DataFrame, coins: set[str], start: pd.Timestamp) -> pd.Series:
    return t["symbol"].isin(coins) & (t["entry_time"] >= start) & (t["entry_time"] < SEEN_END)


def evaluate(oos: pd.DataFrame, ref: pd.DataFrame, mode: str, years_span: float | None = None) -> dict[str, Any]:
    """Pooled result of `oos` trades (1x and their 2x-cost twins) graded against `ref` as the in-sample side."""
    rows, pools = [], {}
    for sym in sorted(set(oos.get("symbol", [])) | set(ref.get("symbol", []))):
        o1 = oos[(oos["symbol"] == sym) & ~oos["x2"]] if len(oos) else oos
        o2 = oos[(oos["symbol"] == sym) & oos["x2"]] if len(oos) else oos
        r1 = ref[(ref["symbol"] == sym) & ~ref["x2"]] if len(ref) else ref
        recs = batch.trade_records(o1, sym, None) if len(o1) else []
        # batch.trade_records rounds prices to 4 decimals, so a coin under $0.00005 (PEPE, SHIB, BTT, ...) gets
        # entry = stop = 0 and the demo account drops or mis-sizes it (shared-code bug, reported); full prices here
        live = o1[(o1["entry"] * o1["qty"]).abs() > 0] if len(o1) else o1
        for rec, (_, x) in zip(recs, live.iterrows(), strict=True):
            rec["entry"], rec["exit"], rec["stop"] = float(x["entry"]), float(x["exit"]), float(x["stop"])
        pools[sym] = {"r": [float(x) for x in o1.get("r", [])], "wins": int((o1["pnl"] > 0).sum()) if len(o1) else 0,
                      "pct": batch.trade_pct(o1) if len(o1) else [], "trades": recs,
                      "is_r": [float(x) for x in r1.get("r", [])],
                      "x2": (float(o2["r"].mean()) if len(o2) else None, len(o2))}
        rows.append({"symbol": sym, "error": None})
    det, trades, _ = batch.detail(rows, pools, mode, "crypto", 1.0)
    st = det["stats"]
    pct = [x for p in pools.values() for x in p["pct"]]
    full = {"gates": det["gates"], "verdict": det["verdict"], "batch": True, "mode": mode,
            "summary": {"pooled_avg_win_pct": batch.pct_stats(pct, 0)["avg_win_pct"]},
            "stock_r": {s: p["r"] for s, p in pools.items() if p["r"]},
            "stats": {"is": st["is"], "oos": st["oos"], "x2": {"expectancy_r": st["x2_expectancy_r"]}}}
    g = grade.grade_result(full, kind=mode)
    demo = det["demo"] or {}
    years = year_table(trades, demo)
    minp = float(batch.MODES[mode]["min_gain_pct"])
    o = st["oos"]
    return {"trades": o.get("trades", 0), "exp_r": o.get("expectancy_r"), "pf": o.get("profit_factor"),
            "win_pct": o.get("win_rate_pct"), "dd_1pct": o.get("max_drawdown_pct"),
            "per_year": round(o.get("trades", 0) / years_span, 1) if years_span else None,
            "avg_pct": o.get("avg_trade_pct"), "avg_win_pct": o.get("avg_win_pct"),
            "hit_pct": round(100 * float(np.mean([x >= minp for x in pct])), 1) if pct else None,
            "x2_r": st["x2_expectancy_r"], "is_trades": st["is"].get("trades", 0), "is_exp_r": st["is"].get("expectancy_r"),
            "demo_pct": demo.get("return_pct"), "demo_dd": demo.get("max_drawdown_pct"), "demo_taken": demo.get("taken"),
            "demo_skipped": demo.get("skipped"), "grade": g["grade"], "score": g["score"],
            "reasons": g["reasons"][:3], "coins": len([p for p in pools.values() if p["r"]]),
            "gates": {k: v["pass"] for k, v in det["gates"].items()}, "years": years}


def year_table(trades: list[dict[str, Any]], demo: dict[str, Any]) -> list[dict[str, Any]]:
    """Per entry year: trades, expectancy R, average net %; demo-account return over the calendar year (exit-time
    balance curve, compounding)."""
    curve = demo.get("curve") or []
    out = []
    by: dict[int, list[dict[str, Any]]] = {}
    for t in trades:
        by.setdefault(datetime.fromtimestamp(t["entry_time"], UTC).year, []).append(t)
    years = sorted(set(by) | {datetime.fromtimestamp(p["t"], UTC).year for p in curve})
    for y in years:
        ts = by.get(y, [])
        y0 = datetime(y, 1, 1, tzinfo=UTC).timestamp()
        y1 = datetime(y + 1, 1, 1, tzinfo=UTC).timestamp()
        before = [p["v"] for p in curve if p["t"] < y0]
        inside = [p["v"] for p in curve if y0 <= p["t"] < y1]
        v0 = before[-1] if before else (curve[0]["v"] if curve else None)
        dem = round(100 * (inside[-1] / v0 - 1), 1) if inside and v0 else 0.0
        out.append({"year": y, "trades": len(ts),
                    "exp_r": round(float(np.mean([t["r"] for t in ts])), 3) if ts else None,
                    "avg_pct": round(float(np.mean([t["pct"] for t in ts])), 2) if ts else None, "demo_pct": dem})
    return out


# ── command line ─────────────────────────────────────────────────────────────────────────────────────────────
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--sets", nargs="+", default=["design"],
                    choices=["design", "top40", "seen", "pit", "holdout", "d094"])
    ap.add_argument("--look", action="store_true", help="allow the holdout/pit sets (one look per spec content)")
    ap.add_argument("--label", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    spec = load_spec(a.spec)
    slug = Path(a.spec).stem
    mode = "intraday" if trade_kind(spec.raw, str(spec.timeframe)) == "intraday" else "swing"
    coins, start = seen_of(slug, mode)
    members = pit.pit_members()
    clean = {"holdout", "pit"} & set(a.sets)
    digest = hashlib.sha1(Path(a.spec).read_text().encode()).hexdigest()[:12]
    looks = json.loads(LOOKS.read_text()) if LOOKS.exists() else {}
    if clean:
        if not a.look:
            sys.exit("holdout/pit sets need --look (one look per spec version)")
        if digest in looks:
            sys.exit(f"already looked at this spec version on {looks[digest]['at']}: {looks[digest]['spec']}")
    tf = str(spec.timeframe)
    universe = sorted(coins | ({s for v in members.values() for s in v} if clean else set()))
    t0 = time.time()
    t = all_trades(a.spec, mode, universe, "2017-08-01")
    if t.empty:
        print("no trades")
        return
    one = t[~t["x2"]]
    seen = seen_mask(t, coins, start)
    mem = member_mask(t, members)
    ins = t["symbol"].isin(coins)
    sets = {"seen": t[seen], "top40": t[ins], "design": t[seen & mem], "pit": t[mem], "holdout": t[mem & ~seen]}
    res: dict[str, Any] = {}
    if "d094" in a.sets:  # harness check: the D-094 batch itself (its coins, window and per-coin 70/30 split)
        ok = [c for c in sorted(coins) if (b := pit.load(c, tf)) is not None
              and ((b.index >= start) & (b.index < SEEN_END)).sum() >= batch.MIN_BARS]
        t94 = all_trades(a.spec, mode, ok, f"{start:%Y-%m-%d}", f"{SEEN_END:%Y-%m-%d}")
        res["d094"] = evaluate(t94[t94["entry_time"] >= t94["cut"]], t94[t94["entry_time"] < t94["cut"]], mode)
    for name in a.sets:
        if name == "d094":
            continue
        ref = sets["design"] if name in ("holdout", "pit") else sets["seen"]
        span = (SEEN_END - start).days / 365.25 if name in ("design", "seen") else (SEEN_END - ARCHIVE_START).days / 365.25
        res[name] = evaluate(sets[name], ref, mode, span)
    if clean:
        looks[digest] = {"spec": a.spec, "at": datetime.now(UTC).isoformat(timespec="seconds"), "sets": sorted(clean)}
        LOOKS.write_text(json.dumps(looks, indent=1))
    with RUNS.open("a") as f:
        f.write(json.dumps({"at": datetime.now(UTC).isoformat(timespec="seconds"), "spec": a.spec, "digest": digest,
                            "label": a.label, "mode": mode, "tf": tf, "look": bool(clean),
                            "res": {k: {kk: vv for kk, vv in v.items() if kk != "years"} | {"years": v["years"]}
                                    for k, v in res.items()}}) + "\n")
    if a.json:
        print(json.dumps(res))
        return
    print(f"{slug} [{mode} {tf}] coins {len(universe)} trades {len(one)} in {time.time() - t0:.0f}s")
    for k, v in res.items():
        print(f"  {k:8s} n {v['trades']:4d} ({v['per_year']}/y) win {v['win_pct']}% exp {v['exp_r']} pf {v['pf']} dd1% {v['dd_1pct']} x2 {v['x2_r']} "
              f"demo {v['demo_pct']}% (dd {v['demo_dd']}, took {v['demo_taken']}/{(v['demo_taken'] or 0) + (v['demo_skipped'] or 0)}) "
              f"avgwin {v['avg_win_pct']}% hit {v['hit_pct']}% grade {v['grade']} ({v['score']}) coins {v['coins']}")
        print("           years " + " ".join(f"{y['year']}:{y['trades']}/{y['exp_r']}/{y['demo_pct']}%" for y in v["years"]))


if __name__ == "__main__":
    main()
