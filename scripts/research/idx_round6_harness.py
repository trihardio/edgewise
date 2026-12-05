"""IDX round 6 research harness (2026-11-28): the official engine per stock on the long window, in-sample only.

Why: rounds 1-5 tuned every IDX strategy on bars from 2018, so their "out of sample" (2024-2026) was one falling
regime and is spent. Round 6 runs one engine pass per stock over 2009-01-01 to 2026-11-28 (end exclusive, cached on disk,
the same cache the batch reads) and splits trades by ENTRY DATE, not by the batch's 70/30 bar cut:
  design set = entries 2018-01-01 .. 2026-11-27 (already spent data: selection happens here only)
  holdout    = entries 2009-01-01 .. 2017-12-31 (no IDX strategy was tuned on it: one look per frozen version)

Each stock runs exactly as a batch runs it (batch.stock_spec with the swing mode's caps and the clean filter's entry
rules, pump-reviewed stocks skipped, engine.run). `run` prints design-set figures only. `holdout` prints the holdout
and the per-year table of every year, and is run once per frozen version (then the official batches follow).
`--no-open` copies each bar's close into its open (fills then happen at the next session's close): Yahoo's IDX open
field is a copy of the close on about 90% of liquid-stock bars in 2010-2012 (38% 2013, 57% 2014, about 10% from 2015),
so this measures on clean years what that quirk does to a strategy.

Commands (from the repo root, .venv/bin/python):
  scripts/research/idx_round6_harness.py prefetch            # download the window once (4 at a time, like a batch)
  scripts/research/idx_round6_harness.py breadth             # breadth table from the cached window (see build_breadth)
  scripts/research/idx_round6_harness.py run SPEC [SPEC ...] [--years] [--no-open]  # design-set figures per spec
  scripts/research/idx_round6_harness.py holdout SPEC [SPEC ...]                     # ONE look per frozen version
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from edgewise.backtest import batch, engine, pumps
from edgewise.backtest.grade import clustered
from edgewise.data import breadth
from edgewise.data.market import SourceDown, load_ohlcv
from edgewise.strategies.spec import load_spec

START, END, MODE = "2009-01-01", "2026-11-28", "swing"
SPLIT = int(pd.Timestamp("2018-01-01", tz="Asia/Jakarta").timestamp())  # holdout = entries before
ROOT = Path(__file__).resolve().parents[2]


def bars(sym: str) -> pd.DataFrame:
    return batch.closed_bars(load_ohlcv(sym, "1d", START, END), "1d", market="idx")


def universe() -> list[str]:
    skip = pumps.reviewed("idx")
    return [s for s, _ in batch.universe_rows("idx_all") if s not in skip]


# ── data ─────────────────────────────────────────────────────
def prefetch() -> None:
    syms = [s for s, _ in batch.universe_rows("idx_all")]

    def one(s: str) -> tuple[str, str]:
        for wait in (0, 60, 300, 900):
            time.sleep(wait)
            try:
                return s, f"{len(bars(s))} bars"
            except SourceDown as e:
                why = str(e)[:80]
                continue
            except Exception as e:  # noqa: BLE001 - a stock Yahoo has no data for is reported, not fatal
                return s, f"error {str(e)[:80]}"
        return s, f"source down: {why}"
    with ThreadPoolExecutor(4) as ex:
        out = list(ex.map(one, syms))
    bad = [x for x in out if not x[1].endswith("bars")]
    print(f"{len(out) - len(bad)} of {len(out)} loaded; {len(bad)} without data")
    for s, why in bad[:15]:
        print(" ", s, why)


def build_breadth(write: bool = False) -> None:
    """The breadth table (data/breadth.py) starts 2016-06 by default, so `breadth(50)` reads NaN, and blocks every
    entry, before 2016-08. This computes the same table (breadth.compute, same universe, same MIN_STOCKS rule) from the
    cached long window and, with `write`, replaces the table with it. Measured 2026-11-28: the table on disk was built
    before `market._drop_idx_filler` (it had 119 Jakarta holidays as sessions and differed by 1-7 points a session), so
    the next `breadth.ensure` rebuild would change its values anyway; this is that rebuild, extended back to 2009."""
    closes = {}
    for s, _ in batch.universe_rows(breadth.UNIVERSE["idx"]):
        try:
            df = bars(s)
        except Exception:  # noqa: BLE001, S112 - same rule as breadth.build: a stock that cannot load is left out
            continue
        c = df["close"]
        c.index = df.index.tz_convert(breadth.TZ["idx"]).normalize().tz_localize(None)
        c = c[~c.index.duplicated()]
        if len(c) >= breadth.WINDOWS[0]:
            closes[s] = c
    new = breadth.compute(closes).dropna(subset=[f"above{breadth.WINDOWS[0]}"])
    old = breadth.table("idx")
    first = old.index[0] if old is not None and len(old) else pd.Timestamp.max
    both = new.index.intersection(old.index) if old is not None else []
    for w in breadth.WINDOWS:
        if len(both):
            a, b = new.loc[both, f"above{w}"], old.loc[both, f"above{w}"]
            m = a.notna() & b.notna()
            print(f"above{w}: {int(m.sum())} common sessions, max |new-old| {float((a[m] - b[m]).abs().max()):.4f}, "
                  f"mean {float((a[m] - b[m]).abs().mean()):.4f}")
    head = new[new.index < first]
    print(f"stocks {len(closes)}; new table {new.index[0].date()}..{new.index[-1].date()}; old starts {first.date()}; "
          f"{len(head)} sessions to prepend (first above50 {head['above50'].first_valid_index()})")
    print("stocks with a value by year (n, first session):",
          {int(y): int(g['n'].iloc[0]) for y, g in head.groupby(head.index.year)})
    if write:
        new.rename_axis("date").to_csv(breadth.file("idx"))
        print(f"wrote {breadth.file('idx')}: {new.index[0].date()}..{new.index[-1].date()}, {len(new)} sessions")


# ── one stock ────────────────────────────────────────────────
@lru_cache(maxsize=64)
def _spec(path: str):
    return load_spec(path)


def one(path: str, sym: str, no_open: bool = False) -> list[dict[str, Any]]:
    """Every trade of one stock with `h` (entered in the holdout). Empty on any error (as a batch row error)."""
    try:
        df = bars(sym)
        if no_open:
            df = df.assign(open=df["close"])
        if len(df) < batch.MIN_BARS:
            return []
        cap, soft = (int(batch.MODES[MODE][k]) for k in ("cap_days", "soft_days"))
        s = batch.stock_spec(_spec(path), MODE, sym, cap, pumps.filter_rules("idx", 1), soft)
        res = engine.run(s, df, sym)
        t = res.trades
        if t.empty:
            return []
        cost = (t["entry"] * t["qty"]).abs()
        out = []
        for (_, x), c in zip(t.iterrows(), cost, strict=True):
            if c:
                out.append({"symbol": sym, "entry_time": int(x["entry_time"].timestamp()),
                            "exit_time": int(x["exit_time"].timestamp()), "entry": float(x["entry"]),
                            "stop": float(x["stop"]), "pct": 100 * float(x["pnl"]) / c, "r": float(x["r"]),
                            "bars": int(x["bars"]), "reason": str(x["reason"]),
                            "h": int(x["entry_time"].timestamp()) < SPLIT})
        return out
    except Exception:  # noqa: BLE001
        return []


def _one(a: tuple[str, str, bool]) -> list[dict[str, Any]]:
    return one(*a)


# ── figures ──────────────────────────────────────────────────
def figures(ts: list[dict[str, Any]], label: str = "") -> dict[str, Any]:
    """Pooled figures of a trade list, the same functions a batch uses (pooled_stats in exit order, demo_account)."""
    if not ts:
        return {"label": label, "trades": 0}
    ts = sorted(ts, key=lambda t: t["exit_time"])
    p = batch.pooled_stats([t["r"] for t in ts], [t["pct"] for t in ts], [t["bars"] for t in ts])
    demo = batch.demo_account(ts, batch.IDX_EQUITY, 100, "idx") or {}
    by: dict[str, list[float]] = defaultdict(list)
    for t in ts:
        by[t["symbol"]].append(t["r"])
    c = clustered(by)
    pct = [t["pct"] for t in ts]
    return {"label": label, "trades": p["trades"], "stocks": len(by), "exp_r": p["expectancy_r"],
            "pf": p["profit_factor"], "win": p["win_rate_pct"], "dd_1pct": p["max_drawdown_pct"],
            "avg_pct": p.get("avg_trade_pct"), "avg_win_pct": p.get("avg_win_pct"),
            "hit10": round(100 * sum(x >= 10 for x in pct) / len(pct), 1),
            "hit3": round(100 * sum(x >= 3 for x in pct) / len(pct), 1),
            "demo": demo.get("return_pct"), "demo_dd": demo.get("max_drawdown_pct"), "taken": demo.get("taken"),
            "p05": c["p05_r"], "no_top": c["without_top_r"], "avg_bars": p.get("avg_bars")}


def by_year(ts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Per calendar year of entry: trades, expectancy, and the demo return of a fresh Rp 100 M account that takes only
    that year's entries (so years can be compared; it is not the compounded path)."""
    g: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for t in ts:
        g[datetime.fromtimestamp(t["entry_time"], UTC).year].append(t)
    out = []
    for y in sorted(g):
        d = batch.demo_account(g[y], batch.IDX_EQUITY, 100, "idx") or {}
        out.append({"year": y, "n": len(g[y]), "exp_r": round(statistics.fmean(t["r"] for t in g[y]), 3),
                    "demo": d.get("return_pct")})
    return out


def fmt(f: dict[str, Any]) -> str:
    if not f.get("trades"):
        return f"{f['label']}: no trades"
    return (f"{f['label']}: n {f['trades']} ({f['stocks']} st) exp {f['exp_r']:+.3f}R pf {f['pf']} win {f['win']}% "
            f"dd1% {f['dd_1pct']}% demo {f['demo']}% (dd {f['demo_dd']}%, {f['taken']} taken) avg {f['avg_pct']}% "
            f"hit10 {f['hit10']}% hit3 {f['hit3']}% p05 {f['p05']:+.3f} noTop {f['no_top']:+.3f} bars {f['avg_bars']}")


def trades(path: str, no_open: bool = False) -> list[dict[str, Any]]:
    t = breadth.table("idx")
    # another tab's `make breadth` rebuilds from 2016: holdout entries would then be blocked by NaN breadth
    assert t is not None and t.index[0] < pd.Timestamp("2010-01-01"), "breadth table starts after 2009: run `breadth --write`"
    with ProcessPoolExecutor(6) as ex:
        args = [(str(Path(path).resolve()), s, no_open) for s in universe()]
        return [t for ts in ex.map(_one, args, chunksize=8) for t in ts]


def _years(ts: list[dict[str, Any]]) -> str:
    return " | ".join(f"{y['year']}: {y['n']} {y['exp_r']:+.2f}R {y['demo']}%" for y in by_year(ts))


def run(paths: list[str], years: bool, no_open: bool) -> None:
    """Design-set figures (entries from 2018-01-01). The holdout half is dropped before anything is printed."""
    for path in paths:
        t0 = time.monotonic()
        d = [t for t in trades(path, no_open) if not t["h"]]
        tag = " no-open" if no_open else ""
        print(fmt(figures(d, f"DESIGN{tag} {Path(path).stem}")) + f"  [{time.monotonic() - t0:.0f}s]")
        if years:
            print("   " + _years(d))


def holdout(paths: list[str], save_dir: str | None) -> None:
    """The ONE holdout look of a frozen version: entries 2009-2017, also split at 2015 (before it the open field is
    mostly a copy of the close), and the per-year table of all years 2009-2026."""
    early = int(pd.Timestamp("2015-01-01", tz="Asia/Jakarta").timestamp())
    for path in paths:
        ts = trades(path)
        h = [t for t in ts if t["h"]]
        print(fmt(figures(h, f"HOLDOUT 2009-2017 {Path(path).stem}")))
        print("   " + fmt(figures([t for t in h if t["entry_time"] < early], "2009-2014")))
        print("   " + fmt(figures([t for t in h if t["entry_time"] >= early], "2015-2017")))
        print("   all years: " + _years(ts))
        if save_dir:
            Path(save_dir, f"{Path(path).stem}.json").write_text(json.dumps(ts))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prefetch")
    b = sub.add_parser("breadth")
    b.add_argument("--write", action="store_true")
    r = sub.add_parser("run")
    r.add_argument("specs", nargs="+")
    r.add_argument("--years", action="store_true")
    r.add_argument("--no-open", action="store_true")
    h = sub.add_parser("holdout")
    h.add_argument("specs", nargs="+")
    h.add_argument("--save-dir")
    a = ap.parse_args()
    if a.cmd == "prefetch":
        prefetch()
    elif a.cmd == "breadth":
        build_breadth(a.write)
    elif a.cmd == "run":
        run(a.specs, a.years, a.no_open)
    else:
        holdout(a.specs, a.save_dir)
    sys.exit(0)
