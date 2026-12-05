"""Round 4, part D: the one holdout look at a frozen stock finalist, graded by the app's own code.

Protocol: vault/30-Research/2026-11-30 Crypto strategies round 4, fewer stop-outs.md (part D). Trades come from engine.run
with batch.stock_spec (the swing or intraday holding limits), and figures, demo account and grade from batch.detail and
grade.grade_result. `design` uses only entries before the cut-off, so a search agent's numbers can be reproduced before
its finalist's only look. `look` is recorded before anything is printed, and is refused a second time.

  .venv/bin/python scripts/research/round4_finalists.py fetch us                     # daily bars to data/cache
  .venv/bin/python scripts/research/round4_finalists.py design us FILE.yaml --from 2017-01-01
  .venv/bin/python scripts/research/round4_finalists.py look us FILE.yaml
  .venv/bin/python scripts/research/round4_finalists.py control us FILE.yaml          # after the look: random entries
  .venv/bin/python scripts/research/round4_finalists.py pit us FILE.yaml              # after the look: the real index list
  .venv/bin/python scripts/research/round4_finalists.py pit-control us FILE.yaml      # random entries on that list
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))  # crypto_round3 and its data

from edgewise.backtest import batch, engine, grade, pumps
from edgewise.core.registry import ROOT
from edgewise.data.market import load_ohlcv
from edgewise.strategies.spec import StrategySpec, build_signals, load_spec, trade_kind

OUT = ROOT / "data" / "results" / "research" / "crypto_round4"
LOOKS = OUT / "finalist_looks.json"
BARS = ROOT / "data" / "cache" / "round4_bars"
# first bar, holdout start, end (exclusive, only complete sessions)
UNIVERSE = {"us": "ndx100", "idx": "idx_all"}
WINDOWS = {"us": ("2009-01-01", "2023-01-01", "2026-11-28"),
           "idx": ("2009-01-01", "2024-01-01", "2026-11-28"),       # the saved bars of rounds 6 and 7
           "crypto": ("2020-01-01", "2025-01-01", "2026-11-01")}    # crypto_round3's own windows


def utc(x: str) -> pd.Timestamp:
    return pd.Timestamp(x, tz="UTC")


def symbols(market: str) -> list[str]:
    return [sym for sym, _ in batch.universe_rows(UNIVERSE[market])]


def bars(market: str, sym: str) -> pd.DataFrame | None:
    """Closed daily bars. IDX: the files rounds 6 and 7 saved, only read here. US: what `fetch` saved."""
    if market == "idx":
        start, _, end = WINDOWS["idx"]
        key = hashlib.md5(f"{sym}|1d|{start}|{end}".encode()).hexdigest()[:12]
        if not (ROOT / "data" / "cache" / f"{sym.replace(':', '-')}_1d_{key}.csv").exists():
            return None  # never downloads
        return batch.closed_bars(load_ohlcv(sym, "1d", start, end), "1d", market="idx")
    f = BARS / f"{sym.replace(':', '-')}_1d.parquet"
    return pd.read_parquet(f) if f.exists() else None


def tested(path: str, market: str, mode: str, sym: str) -> StrategySpec:
    """The strategy as the app's batch runs it: holding limits and, on IDX, the clean filter's entry rules."""
    cap, soft = (batch.MODES[mode][k] for k in ("cap_days", "soft_days"))
    return batch.stock_spec(load_spec(path), mode, sym, cap, pumps.filter_rules("idx", 1) if market == "idx" else None, soft)


HISTORY = Path(__file__).resolve().parent / "ndx_history"


def ndx_history() -> dict[str, list[tuple[str, str]]]:
    """{price ticker: [(first day in the Nasdaq-100, first day out)]} since 2016-12-19, rebuilt backwards from today's
    list like ndx_history/check.py. A ticker is the one its prices are under now, so a renamed member is one stock."""
    changes = sorted(json.loads((HISTORY / "changes.json").read_text()), key=lambda c: c["effective"], reverse=True)
    renames = sorted((t for t in json.loads((HISTORY / "ticker_changes.json").read_text()) if t["old"] != t["new"]),
                     key=lambda t: t["date"])
    later = {r["ticker"]: r["later_ticker"] for c in changes for r in c["removed"] if r.get("later_ticker")}

    def now(ticker: str, day: str) -> str:
        for t in renames:
            if t["date"] > day and t["old"] == ticker:
                ticker = t["new"]
        return later.get(ticker, ticker)

    rows = [x for x in (HISTORY / "today.csv").read_text().splitlines() if x and not x.startswith("#")]
    col = rows[0].split(",").index("symbol")
    state, end = {x.split(",")[col] for x in rows[1:]}, "9999-12-31"
    spans: dict[str, list[tuple[str, str]]] = {}
    back = sorted(renames, key=lambda t: t["date"], reverse=True)
    for c in changes:
        day = c["effective"]
        for x in state:  # `state` is the list from this change until `end`
            spans.setdefault(now(x, day if end == "9999-12-31" else max(day, end)), []).append((day, end))
        while back and back[0]["date"] > day:
            t = back.pop(0)
            if t["new"] in state:
                state = state - {t["new"]} | {t["old"]}
        state = state - {a["ticker"] for a in c["added"]} | {r["ticker"] for r in c["removed"]}
        end = day
    return {k: sorted(v) for k, v in spans.items()}


def member(spans: list[tuple[str, str]], days: pd.Index) -> np.ndarray:
    out = np.zeros(len(days), bool)
    for a, b in spans:
        out |= np.asarray((days >= a) & (days < b))
    return out


def fetch(market: str, pit: bool = False) -> None:
    start, _, end = WINDOWS[market]
    BARS.mkdir(parents=True, exist_ok=True)
    bad = []
    for n, sym in enumerate([f"NASDAQ:{x}" for x in sorted(ndx_history())] if pit else symbols(market), 1):
        out = BARS / f"{sym.replace(':', '-')}_1d.parquet"
        if out.exists():
            continue
        try:
            df = load_ohlcv(sym, "1d", start, end, use_cache=False)
            if len(df):
                df.to_parquet(out)
            else:
                bad.append(sym)
        except Exception as e:  # noqa: BLE001 - one missing stock is reported, a rate limit stops the run
            bad.append(f"{sym}: {type(e).__name__}")
            if "rate" in str(e).lower() or "429" in str(e):
                break
        time.sleep(0.4)
        if n % 25 == 0:
            print(f"{n} done", flush=True)
    print(f"{len(list(BARS.glob('*.parquet')))} files; not loaded: {bad}")


def run_one(args: tuple[str, str, str, str, str, str, list[tuple[str, str]] | None]) -> pd.DataFrame:
    """One stock's trades at 1x and 2x costs, entries from `lo` until `hi`. `hi` also ends the bars: a design run never
    loads a holdout price, and a trade still open there is dropped, not closed at a made-up price. `spans` (the real
    index list): enter only on days the stock was a member. If its data ended before `hi` it was delisted, so a trade
    still open then counts at its last close: dropping it could hide a large loss."""
    path, market, sym, mode, lo, hi, spans = args
    df = bars(market, sym)
    if df is None or len(df := df[df.index < utc(hi)]) < batch.MIN_BARS:
        return pd.DataFrame()
    df.attrs["symbol"] = sym
    s = tested(path, market, mode, sym)
    gone = spans is not None and df.index[-1] < utc(hi) - pd.Timedelta("10D")
    out, real = [], engine.build_signals
    if spans is not None:
        days = pd.Index(df.index.strftime("%Y-%m-%d"))
        sig = build_signals(s, df)
        sig["long_entry"] &= np.append(member(spans, days)[1:], False)  # a signal fills at the next bar's open
        engine.build_signals = lambda _s, _d: sig
    for x2 in (False, True):
        costs = engine.Costs.from_spec(s)
        try:
            t = engine.run(s, df, sym, costs=costs.scaled(2.0) if x2 else costs).trades
        finally:
            if x2:
                engine.build_signals = real
        if not t.empty:
            t = t[(t["entry_time"] >= utc(lo)) & (t["entry_time"] < utc(hi)) & (gone | (t["reason"] != "end_of_data"))].copy()
            t["symbol"], t["x2"] = sym, x2
            hold = df["close"].reindex(t["exit_time"]).to_numpy(float) / t["entry"].to_numpy(float) - 1
            t["hold_pct"] = 100 * hold
            out.append(t)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def crypto_trades(path: str, mode: str, lo: str, hi: str) -> pd.DataFrame:
    """Round 3's own run on the point-in-time top 100 perps, dead coins included, entries from `lo` until `hi`."""
    import crypto_perp_data as perp
    import crypto_round3 as r3

    hold = hi > WINDOWS["crypto"][1]
    months: dict[str, list[str]] = {}
    for m, coins in perp.members().items():
        if (m >= f"{r3.HOLD:%Y-%m}") == hold:
            for c in coins:
                months.setdefault(c, []).append(m)
    with ProcessPoolExecutor(2) as ex:
        parts = [p for p in ex.map(r3.run_coin, [(path, c, ms, hold, mode, ["own"]) for c, ms in sorted(months.items())],
                                   chunksize=4) if len(p)]
    t = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    return t[(t["entry_time"] >= utc(lo)) & (t["entry_time"] < utc(hi))] if len(t) else t


def trades(path: str, market: str, mode: str, lo: str, hi: str, pit: bool = False) -> pd.DataFrame:
    if market == "crypto":
        return crypto_trades(path, mode, lo, hi)
    with ProcessPoolExecutor(2) as ex:
        if pit:
            jobs = [(path, market, f"NASDAQ:{x}", mode, lo, hi, v) for x, v in sorted(ndx_history().items())]
        else:
            jobs = [(path, market, x, mode, lo, hi, None) for x in symbols(market)]
        parts = [p for p in ex.map(run_one, jobs, chunksize=4) if len(p)]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def control_one(args: tuple[str, str, str, str, str, list[list[str]], bool]) -> np.ndarray:
    """[sum of R, trades, wins] of one stock for each draw. A draw is the dates to enter at the open of. `pit`: as in
    run_one, a trade open when a delisted stock's data ended counts at its last close."""
    path, sym, mode, lo, hi, plans, pit = args
    df = bars("us", sym)
    assert df is not None
    df = df[df.index < utc(hi)]
    df.attrs["symbol"] = sym
    s = tested(path, "us", mode, sym)
    sig, costs = build_signals(s, df), engine.Costs.from_spec(s)
    day = {d: i for i, d in enumerate(df.index.strftime("%Y-%m-%d"))}
    gone = pit and df.index[-1] < utc(hi) - pd.Timedelta("10D")
    out, real = np.zeros((len(plans), 3)), engine.build_signals
    try:
        for k, dates in enumerate(plans):
            pick = np.zeros(len(df), bool)
            pick[[day[d] - 1 for d in dates]] = True  # a signal fills at the next bar's open
            drawn = sig.assign(long_entry=pick)
            engine.build_signals = lambda _s, _d, g=drawn: g
            t = engine.run(s, df, sym, costs=costs).trades
            if not t.empty:
                r = t[(t["entry_time"] >= utc(lo)) & (gone | (t["reason"] != "end_of_data"))]["r"].to_numpy(float)
                out[k] = r.sum(), len(r), (r > 0).sum()
    finally:
        engine.build_signals = real
    return out


CONTROLS = {
    "same_month": "same stock, a random day of the same month. BIASED: the month is known to hold a signal, so its random "
                  "days include the fall before a dip (flatters a dip strategy) or the rise before a breakout (the opposite)",
    "any_day": "same stock, a random day anywhere in the window, so nothing depends on when a signal came",
    "same_day": "the same day, a random other stock of the list, so only the choice of stock differs",
}


def control(path: str, market: str, mode: str, draws: int, pit: bool = False) -> dict[str, Any]:
    """Random entries with the same exits and number of entries, in three versions (CONTROLS). Every one uses the same
    list of stocks, but a dip rule can gain more from survivorship bias than random entries do. Holdout window, and
    only after the look is recorded."""
    _, cut, end = WINDOWS[market]
    t = trades(path, market, mode, cut, end, pit)
    one = t[~t["x2"]]
    spans = {f"NASDAQ:{k}": v for k, v in ndx_history().items()} if pit else {}
    mine, dates = float(one["r"].mean()), one["entry_time"].dt.strftime("%Y-%m-%d")
    can: dict[str, np.ndarray] = {}  # stock -> the days it can be entered: 260 bars of history, as the strategy needs
    for sym in spans or symbols(market):
        f = BARS / f"{sym.replace(':', '-')}_1d.parquet"
        if f.exists():
            idx = pd.read_parquet(f, columns=["close"]).index
            ok = idx[260:]
            day = pd.Index(ok[(ok >= utc(cut)) & (ok < utc(end))].strftime("%Y-%m-%d"))
            day = day[member(spans[sym], day)] if pit else day
            if len(day):
                can[sym] = day.to_numpy()
    sets, rng = {k: set(v) for k, v in can.items()}, np.random.default_rng(20261130)
    on = {d: [k for k in can if d in sets[k]] for d in set(dates)}
    res: dict[str, Any] = {"draws": draws, "strategy_avg_r": round(mine, 3), "strategy_trades": len(one)}
    for name in CONTROLS:
        plans: dict[str, list[list[str]]] = {k: [[] for _ in range(draws)] for k in can}
        for k in range(draws):
            if name == "same_day":
                for d, sym in zip(dates, one["symbol"], strict=True):
                    plans[str(rng.choice([x for x in on[d] if x != sym]))][k].append(d)
                continue
            groups = [one["symbol"], dates.str[:7]] if name == "same_month" else [one["symbol"]]
            for key, g in dates.groupby(groups):
                pool = can[str(key[0])]
                if name == "same_month":
                    pool = pool[[x.startswith(key[1]) for x in pool]]
                plans[str(key[0])][k] += list(rng.choice(pool, min(len(g), len(pool)), replace=False))
        jobs = [(path, sym, mode, cut, end, v, pit) for sym, v in plans.items() if any(v)]
        with ProcessPoolExecutor(2) as ex:
            total = sum(ex.map(control_one, jobs, chunksize=2))
        avg = total[:, 0] / total[:, 1]
        res[name] = {"random_avg_r": round(float(avg.mean()), 3),
                     "random_5_to_95": [round(float(x), 3) for x in np.percentile(avg, [5, 95])],
                     "best_random": round(float(avg.max()), 3),
                     "random_win_pct": round(float((100 * total[:, 2] / total[:, 1]).mean()), 1),
                     "random_trades": round(float(total[:, 1].mean()), 1),
                     "draws_at_or_above_strategy": int((avg >= mine).sum())}
    return res


def evaluate(t: pd.DataFrame, ref: pd.DataFrame, market: str, mode: str, years: float) -> dict[str, Any]:
    """The app's pooled figures and grade for `t`, with `ref` as its in-sample side, as in crypto_round2.evaluate."""
    rows, pools = [], {}
    for sym in sorted(set(t["symbol"]) | set(ref["symbol"])):
        a, b = (t[(t["symbol"] == sym) & (t["x2"] == x)] for x in (False, True))
        r = ref[(ref["symbol"] == sym) & ~ref["x2"]]
        recs = batch.trade_records(a, sym, None) if len(a) else []
        # trade_records rounds prices to 4 decimals, so a coin under $0.00005 would drop out of the demo account
        live = a[(a["entry"] * a["qty"]).abs() > 0]
        for rec, (_, x) in zip(recs, live.iterrows(), strict=True):
            rec["entry"], rec["exit"], rec["stop"] = float(x["entry"]), float(x["exit"]), float(x["stop"])
        pools[sym] = {"r": [float(x) for x in a["r"]], "wins": int((a["pnl"] > 0).sum()),
                      "pct": batch.trade_pct(a) if len(a) else [], "trades": recs,
                      "is_r": [float(x) for x in r["r"]], "x2": (float(b["r"].mean()) if len(b) else None, len(b))}
        rows.append({"symbol": sym, "error": None})
    det, _, _ = batch.detail(rows, pools, mode, market, 1.0, lot=100 if market == "idx" else 1)
    st = det["stats"]
    pct = [x for p in pools.values() for x in p["pct"]]
    g = grade.grade_result({
        "gates": det["gates"], "verdict": det["verdict"], "batch": True, "mode": mode,
        "summary": {"pooled_avg_win_pct": batch.pct_stats(pct, 0)["avg_win_pct"]},
        "stock_r": {s: p["r"] for s, p in pools.items() if p["r"]},
        "stats": {"is": st["is"], "oos": st["oos"], "x2": {"expectancy_r": st["x2_expectancy_r"]}}}, kind=mode)
    one = t[~t["x2"]]
    r = one["r"].to_numpy(float)
    win, loss = r[r > 0], r[r <= 0]
    day = one.groupby(one["entry_time"].dt.floor("D"))["r"].agg(["sum", "count"])
    se = float(np.sqrt(((day["sum"] - r.mean() * day["count"]) ** 2).sum())) / len(r)
    move = 100 * (one["exit"] / one["entry"] - 1)
    months = one["entry_time"].dt.strftime("%Y-%m")
    best_s = one.groupby("symbol")["r"].sum().nlargest(3).index
    best_m = one.groupby(months)["r"].sum().nlargest(3).index
    rest = one[~one["symbol"].isin(best_s) & ~months.isin(best_m)]["r"]
    demo = det["demo"] or {}
    return {
        "grade": g["grade"], "score": g["score"], "why": g["reasons"][:4],
        "gates": {k: [v.get("value"), v["pass"]] for k, v in det["gates"].items()},
        "trades": len(r), "per_year": round(len(r) / years, 1), "entry_days": len(day), "symbols": int(one["symbol"].nunique()),
        "win_pct": round(100 * len(win) / len(r), 1),
        "breakeven_win_pct": round(100 * float(-loss.mean() / (win.mean() - loss.mean())), 1) if len(win) and len(loss) else None,
        "avg_win_r": round(float(win.mean()), 3) if len(win) else None, "avg_loss_r": round(float(loss.mean()), 3) if len(loss) else None,
        "avg_r": round(float(r.mean()), 3), "avg_r_x2": st["x2_expectancy_r"], "profit_factor": st["oos"].get("profit_factor"),
        "full_stops_pct": round(100 * float((r <= -0.95).mean()), 1), "worst_r": round(float(r.min()), 2),
        "t_by_day": round(float(r.mean()) / se, 2) if se > 0 else None,
        "avg_r_without_3_best_symbols_and_months": round(float(rest.mean()), 3) if len(rest) else None,
        "avg_move_pct": round(float(move.mean()), 3), "avg_hold_same_days_pct": round(float(one["hold_pct"].mean()), 3) if "hold_pct" in one else None,
        "crashes": int((one["entry_time"].dt.floor("D").drop_duplicates().sort_values().diff() > pd.Timedelta("10D")).sum() + 1),
        "demo": {k: demo.get(k) for k in ("return_pct", "max_drawdown_pct", "taken", "skipped")},
        "by_year": {int(y): [len(x), round(100 * float((x > 0).mean()), 1), round(float(x.mean()), 3)]
                    for y, x in one.groupby(one["entry_time"].dt.year)["r"]},
        "reasons": {str(k): int(v) for k, v in one["reason"].value_counts().items()}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "design", "look", "control", "pit", "pit-control"])
    ap.add_argument("market", choices=list(WINDOWS))
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--from", dest="lo", default=None, help="design: the first entry date")
    a = ap.parse_args()
    if a.cmd in ("fetch", "control", "pit", "pit-control") and a.market != "us":
        sys.exit(f"{a.cmd} is only built for US stocks")
    if a.cmd == "fetch":
        fetch(a.market)
        fetch(a.market, pit=True)  # former members too
        return
    if not a.spec:
        sys.exit("give a strategy file")
    first, cut, end = WINDOWS[a.market]
    spec = load_spec(a.spec)
    mode = trade_kind(spec.raw, str(spec.timeframe))
    digest = hashlib.sha256(Path(a.spec).read_bytes()).hexdigest()
    if a.cmd == "design":
        lo = a.lo or first
        t = trades(a.spec, a.market, mode, lo, cut)
        res = evaluate(t, t, a.market, mode, (utc(cut) - utc(lo)).days / 365.25)
        print(json.dumps({"spec": Path(a.spec).name, "window": f"{lo} to {cut}", "sha256": digest[:16]} | res, default=str))
        return
    looks = json.loads(LOOKS.read_text()) if LOOKS.exists() else {}
    if a.cmd in ("pit", "pit-control"):  # amendment 2: the same frozen rules on the real index list, once
        if "result" not in looks.get(digest, {}):
            sys.exit("this runs only after this version's look")
        if (a.cmd == "pit" and "pit" in looks[digest]) or (a.cmd == "pit-control" and "pit_random_entries" in looks[digest]):
            sys.exit("already run for this version")
        if a.cmd == "pit":
            looks[digest]["pit"] = {"at": datetime.now(UTC).isoformat(timespec="seconds")}
            LOOKS.write_text(json.dumps(looks, indent=1, default=str))  # before any result
            early = trades(a.spec, a.market, mode, "2017-01-01", cut, pit=True)
            t = trades(a.spec, a.market, mode, cut, end, pit=True)
            res = {"holdout": evaluate(t, early, a.market, mode, (utc(end) - utc(cut)).days / 365.25),
                   "background_2017_22": evaluate(early, early, a.market, mode, (utc(cut) - utc("2017-01-01")).days / 365.25)}
            looks[digest]["pit"] |= res
        else:
            res = looks[digest]["pit_random_entries"] = control(a.spec, a.market, mode, 200, pit=True)
        LOOKS.write_text(json.dumps(looks, indent=1, default=str))
        print(json.dumps(res, default=str))
        return
    if a.cmd == "control":
        if "result" not in looks.get(digest, {}):
            sys.exit("the control runs only after this version's look")
        res = control(a.spec, a.market, mode, 200)
        looks[digest]["random_entries"] = res
        LOOKS.write_text(json.dumps(looks, indent=1, default=str))
        print(json.dumps(res))
        return
    if digest in looks:
        sys.exit(f"already looked at this version on {looks[digest]['at']}")
    OUT.mkdir(parents=True, exist_ok=True)
    looks[digest] = {"spec": a.spec, "at": datetime.now(UTC).isoformat(timespec="seconds"), "window": f"{cut} to {end}"}
    LOOKS.write_text(json.dumps(looks, indent=1))  # before any result: an empty look is still a look
    ref = trades(a.spec, a.market, mode, first, cut)
    t = trades(a.spec, a.market, mode, cut, end)
    res = evaluate(t, ref, a.market, mode, (utc(end) - utc(cut)).days / 365.25) if len(t) else {"trades": 0}
    looks[digest]["result"] = res
    LOOKS.write_text(json.dumps(looks, indent=1, default=str))
    print(json.dumps({"spec": Path(a.spec).name, "window": f"{cut} to {end}", "sha256": digest[:16]} | res, default=str))


if __name__ == "__main__":
    main()
