"""Crypto round 7, relative: the main session's ONE holdout look at the frozen finalist file relative-2.yaml.

relative-1 gets NO look (edge critic, 2026-12-05: 73% of its trades open inside a Donchian v3 position whose 2025-26 result is already
known, so a look would not be independent). A real look at any other file is refused; --window-check still runs on any file.

Built from scripts/research/crypto_round7/basis/holdout_look.py (same path and same one-look rule). The engine path is
crypto_round2.run_coin (batch.stock_spec + engine.run, the app's crypto costs) at 1x and 2x, entries in the coin's
point-in-time top-N months of the window (spot volume rank, delisted coins included; default top 250), graded with
crypto_round2.evaluate against the trades before the window. Window: entries --start .. --end (inclusive days).

Own loader (no lib.py import: lib.py's fixed 2024-07-01 guard stays for the search code). Every spot bar (crypto_pit_data.load,
which run_coin, the btc() hook and pair() all read through), every perp candle (crypto_perp_data.load) and every funding
settlement is cut at --end + 1 day the moment it is read, asserted, and the BTC and ETH frames are asserted again after the run.

pair("ETHUSDT", expr) is defined here, as written in the search (relative/dsl_ext.py): `expr` evaluated on the partner coin's
Binance spot bars of the same bar size, read at each bar's close from the partner bar stamped at or before it (the same date on
daily bars, no lookahead); NaN on every bar when the coin IS the partner (a coin has no ratio to itself) and before the partner has
bars. btc() is the app's own function over r2's cut BTC loader.

One look per file content (sha256), logged in data/results/research/crypto_round7/looks.json BEFORE any number is computed;
a second look is refused. A look must start on or after 2024-07-01. --window-check runs a window that ends before 2024-07-01
(refused otherwise), is not a look and is never logged: it proves the path reproduces the validation numbers (--expect).

Random checks (200 draws, seed 7, as basis): a control file = the spec with its rules replaced by `close > 0`, the relative feature
known (`<feature> > -1e9`, so the coins the rule could have traded) and the rule's own btc() market filter, other side None, the
same exits. "Any day": a control trade of the same coin entered in the window; "same day": a control trade of another member coin
entered on the same day. `any_day_unfiltered` repeats any day with the btc() filter dropped (only when the rule has one).

Added for relative-2 (the edge critic's look checks, fixed before the look; its scripts rday.py / rchk.py / rrun.py read, not edited):
  * same-day pool control: the rules without the zscore condition (close > 0 + the confluences: BTC above its 50-day average, close in
    the top 40% of the range), same stop / target / time stop, same universe; reported with the z-score exit dropped (the critic's
    control: that exit is the z-score again) and with it kept. Edge over the pool per trade, per entry day and by episode (entry days
    no more than 10 days apart), at 1x and 2x costs.
  * demo account: the grade keeps batch.demo_account unchanged (same-time entries in symbol order); also its return and drawdown over
    200 random orders of the same-time entries (p5/p50/p95), information only.
  * the out-of-sample drawdown against config/risk.yaml backtest_gates.max_drawdown_pct; R when BTC fell vs rose over the hold; R when
    BTC closed under its 50-day average on the exit day.

  .venv/bin/python -I scripts/research/crypto_round7/relative/holdout_look.py scripts/research/crypto_round7/relative/finalists/relative-2.yaml
  .venv/bin/python -I scripts/research/crypto_round7/relative/holdout_look.py scripts/research/crypto_round7/relative/finalists/relative-2.yaml --window-check --start 2022-08-01 --end 2024-06-30 --expect 508,0.586,4.34
"""

from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing as mp
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parents[1]))
import crypto_perp_data as perp  # noqa: E402
import crypto_pit_data as pit  # noqa: E402
import crypto_round2 as r2  # noqa: E402

from edgewise.backtest import batch  # noqa: E402
from edgewise.strategies import expr  # noqa: E402

HOLDOUT0 = pd.Timestamp("2024-07-01", tz="UTC")
OUT = ROOT / "data" / "results" / "research" / "crypto_round7"
LOOKS = OUT / "looks.json"
RES = OUT / "relative" / "holdout"
CUT: pd.Timestamp | None = None                  # data end (exclusive), set from --end before anything is read
DATA_START = "2017-01-01"                        # each listing from its first bar, as basis
DONCHIAN = ROOT / "strategies" / "crypto-trend-donchian-v3.yaml"
RISK = ROOT / "config" / "risk.yaml"             # read only: the backtest gates
LOOK_OK = {"6e49043f6f0cf3e89296da24cc6c92b67a0aa781491cd577cf7e00b23aa3c27c": "relative-2.yaml"}      # sha256 of finalists/relative-2.yaml
NO_LOOK = {"6030d6c59146f30d2c7d0aa3c363f0232a34d6cb2ae840a96d991b4d1b512333":
           "relative-1.yaml: no look (edge critic: 73% of its trades sit inside a Donchian v3 position whose 2025-26 result is known)"}
_SEEN: list[pd.DataFrame | pd.Series] = []       # everything read through the loader, re-asserted at the end


def _cut(d):
    if d is None:
        return None
    d = d[d.index < CUT]
    assert d.empty or d.index.max() < CUT
    _SEEN.append(d)
    return d


_raw_load, _raw_perp_load = pit.load, perp.load
pit.load = lambda sym, tf="1d": _cut(_raw_load(sym, tf))        # run_coin, r2's btc() hook and pair() read through this
perp.load = lambda sym, tf: _cut(_raw_perp_load(sym, tf))
_PERPS: set[str] | None = None


def perp_of(sym: str) -> str | None:
    global _PERPS
    if _PERPS is None:
        _PERPS = set(json.loads((pit.CACHE / "perp_coin_symbols.json").read_text())) | pit.perp_symbols()
    return pit.perp_of(sym, _PERPS)


def _funding_rates(symbol: str, start: str, end: str | None):
    p = perp_of(symbol.split(":")[1].removesuffix(".P"))
    for d in ("funding_archive", "funding"):
        f = pit.CACHE / d / f"{p}.parquet"
        if p and f.exists():
            r = _cut(pd.read_parquet(f))["rate"]
            return r[r.index < pd.Timestamp(end, tz="UTC")] if end else r
    return None


expr._funding_rates = r2.expr._funding_rates = _funding_rates

# ── pair("ETHUSDT", expr): the research definition from relative/dsl_ext.py, reading the cut loader ───────────────
_PARTNER: dict[tuple[str, str], pd.DataFrame | None] = {}


def _pair(df: pd.DataFrame, sym: str, e: str) -> pd.Series:
    me = str(df.attrs.get("symbol") or "").upper().split(":")[-1]
    if me == sym.upper():
        return pd.Series(np.nan, index=df.index)
    step = pd.Series(df.index).diff().median()
    tf = {pd.Timedelta("1D"): "1d", pd.Timedelta("4h"): "4h", pd.Timedelta("1h"): "1h"}[step]
    key = (sym.upper(), tf)
    if key not in _PARTNER:
        b = pit.load(sym.upper(), tf)
        _PARTNER[key] = None if b is None else b[["open", "high", "low", "close", "volume"]].copy()
    b = _PARTNER[key]
    if b is None:
        return pd.Series(np.nan, index=df.index)
    b = b.copy()
    b.attrs["symbol"] = f"BINANCE:{sym.upper()}"
    val = expr.Evaluator(b).eval(e)
    val = val if isinstance(val, pd.Series) else pd.Series(val, index=b.index)
    return val.reindex(df.index, method="ffill")


_orig_build = expr.build_functions


def _build_functions(df: pd.DataFrame):
    f = _orig_build(df)
    f["pair"] = lambda sym, e: _pair(df, str(sym), str(e))
    return f


expr.build_functions = _build_functions


# ── statistics ──────────────────────────────────────────────────────────────────────────────────────────────────
def t_cluster(r: np.ndarray, day: np.ndarray) -> float:
    """Cluster-robust t of mean R, trades grouped by entry day (the formula of the search's validation numbers)."""
    n = len(r)
    if n < 3:
        return float("nan")
    u, inv = np.unique(day, return_inverse=True)
    cnt, sm = np.bincount(inv), np.bincount(inv, weights=r)
    se = float(np.sqrt(((sm - r.mean() * cnt) ** 2).sum())) / n
    return float(r.mean() / se) if se > 0 else float("nan")


def t_daymean(t: pd.DataFrame) -> float:
    m = t.groupby(t["entry_time"].dt.normalize())["r"].mean()
    return float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))) if len(m) > 2 and m.std(ddof=1) > 0 else float("nan")


def basic(r: np.ndarray) -> dict:
    w, lo = r[r > 0], r[r <= 0]
    be = float(100 * -lo.mean() / (w.mean() - lo.mean())) if len(w) and len(lo) else float("nan")
    return {"n": int(len(r)), "mean_r": round(float(r.mean()), 3) if len(r) else None, "win_pct": round(float(100 * len(w) / len(r)), 1) if len(r) else None,
            "breakeven_pct": round(be, 1), "pf": round(float(w.sum() / -lo.sum()), 2) if len(lo) and lo.sum() < 0 else None}


def without_best(t: pd.DataFrame, key: pd.Series, k: int = 3) -> float:
    s = t.groupby(key)["r"].sum().sort_values(ascending=False)
    rest = t[~key.isin(s.index[:k])]
    return round(float(rest["r"].mean()), 3) if len(rest) else float("nan")


def events(day: pd.Series, gap: int = 10) -> pd.Series:
    """Entry days no more than `gap` days apart are one event (the search's crash-event rule)."""
    d = (day - pd.Timestamp("1970-01-01", tz="UTC")).dt.days.to_numpy()
    u = np.unique(d)
    ev = np.r_[0, np.cumsum(np.diff(u) > gap)]
    return pd.Series(ev[np.searchsorted(u, d)], index=day.index)


def random_checks(sig: pd.DataFrame, base: pd.DataFrame, n: int = 200, seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    base = base.assign(day=base["entry_time"].dt.normalize())
    coin = {c: g["r"].to_numpy() for c, g in base.groupby("symbol")}
    day = {d: g for d, g in base.groupby("day")}
    days = sig["entry_time"].dt.normalize()
    pools = [(day[d][day[d]["symbol"] != c]["r"].to_numpy() if d in day else np.array([])) for c, d in zip(sig["symbol"], days, strict=True)]
    cover = sum(len(p) > 0 for p in pools)
    anyd, same = [], []
    for _ in range(n):
        anyd.append(np.mean([rng.choice(coin[c]) for c in sig["symbol"] if c in coin]))
        same.append(np.mean([rng.choice(p) for p in pools if len(p)]))
    a = float(sig["r"].mean())
    return {"actual": round(a, 3), "draws": n, "control_trades": int(len(base)),
            "any_day": {"mean": round(float(np.mean(anyd)), 3), "beats": round(float(np.mean(np.array(anyd) < a)), 3),
                        "covered": f"{sum(c in coin for c in sig['symbol'])}/{len(sig)}"},
            "same_day": {"mean": round(float(np.mean(same)), 3), "beats": round(float(np.mean(np.array(same) < a)), 3), "covered": f"{cover}/{len(sig)}"}}


def market_filters(d: dict, side: str) -> list[str]:
    ex = list(d[side]["rules"]) + [i["when"] for i in (d[side].get("confluences") or {}).get("items", [])]
    return [e for e in ex if e.strip().startswith("btc(")]


def control_spec(path: Path, keep_market: bool) -> Path:
    d = yaml.safe_load(path.read_text())
    side = "long" if d.get("long") else "short"
    rel = next((r for r in d[side]["rules"] if "pair(" in r or "/ btc(" in r), None)
    known = [re.sub(r"\s*[<>]=?\s*-?[0-9.]+\s*$", " > -1e9", rel)] if rel else []
    d[side] = {"rules": ["close > 0", *known, *(market_filters(d, side) if keep_market else [])]}
    d["short" if side == "long" else "long"] = None
    p = RES / f"{path.stem}-control{'' if keep_market else '-nofilter'}.yaml"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump(d, sort_keys=False))
    return p


def pool_spec(path: Path, keep_exit: bool) -> Path | None:
    """The same-day pool: the spec's rules without its zscore condition (the confluences stay: they are the BTC and range filters),
    the same stop / target / time stop. `exit_when` is dropped unless keep_exit (its z-score is the removed condition again).
    None when the spec has no zscore rule."""
    d = yaml.safe_load(path.read_text())
    side = "long" if d.get("long") else "short"
    keep = [x for x in d[side]["rules"] if "zscore(" not in x]
    if len(keep) == len(d[side]["rules"]):
        return None
    d[side] = {**d[side], "rules": ["close > 0", *keep]}
    d["short" if side == "long" else "long"] = None
    assert not any("zscore(" in x or "pair(" in x for x in d[side]["rules"] + [i["when"] for i in (d[side].get("confluences") or {}).get("items", [])])
    if not keep_exit:
        d["exit"] = {k: v for k, v in d["exit"].items() if k != "exit_when"}
    p = RES / f"{path.stem}-pool{'-keepexit' if keep_exit else ''}.yaml"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump(d, sort_keys=False))
    return p


def _t_days(x: pd.Series) -> float:
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")


def edge_over_pool(fin: pd.DataFrame, pool: pd.DataFrame, gap: int = 10) -> dict:
    """Finalist trades against the same-day pool (one cost level). Per trade: each trade's R minus the mean R of all pool trades
    entered that day (days with no pool trade drop out; t clustered by entry day). Per entry day: finalist day-mean minus pool
    day-mean on the days both traded (t of the day differences). By episode: those day differences averaged inside each episode
    (entry days no more than `gap` days apart), t over episodes; `episodes_14d` is the critic's 14-day split for the cross-check."""
    fd = fin["entry_time"].dt.normalize()
    pm = pool.groupby(pool["entry_time"].dt.normalize())["r"].mean()
    ex = fin["r"].to_numpy() - fd.map(pm).to_numpy()
    ok = np.isfinite(ex)
    dayint = (fd - pd.Timestamp("1970-01-01", tz="UTC")).dt.days.to_numpy()
    fm = fin.groupby(fd)["r"].mean()
    j = pd.concat([fm.rename("fin"), pm.rename("pool")], axis=1, join="inner").sort_index()
    x = j["fin"] - j["pool"]

    def episodes(g: int) -> dict:
        ev = events(pd.Series(j.index, index=j.index), g).to_numpy()
        e = x.groupby(ev).mean()
        return {"episodes": int(len(e)), "mean_excess_r": round(float(e.mean()), 3), "t": round(_t_days(e), 2), "positive": int((e > 0).sum())}
    return {"finalist_trades": int(len(fin)), "finalist_mean_r": round(float(fin["r"].mean()), 3), "pool_trades": int(len(pool)),
            "pool_mean_r_all_days": round(float(pool["r"].mean()), 3),
            "per_trade": {"trades_with_a_pool_day": int(ok.sum()), "pool_mean_on_those_days": round(float(fd.map(pm).to_numpy()[ok].mean()), 3),
                          "mean_excess_r": round(float(ex[ok].mean()), 3), "t_by_entry_day": round(t_cluster(ex[ok], dayint[ok]), 2)},
            "per_day": {"days": int(len(j)), "finalist_day_mean": round(float(j["fin"].mean()), 3), "pool_day_mean": round(float(j["pool"].mean()), 3),
                        "mean_excess_r": round(float(x.mean()), 3), "t": round(_t_days(x), 2), "days_positive": int((x > 0).sum())},
            "by_episode": episodes(gap), "episodes_14d": episodes(14)}


_DEMO: list[tuple] = []                          # the exact (args, kwargs) the grade's demo account got, captured from r2.evaluate
_orig_demo = batch.demo_account


def _demo(*a, **k):
    _DEMO.append((a, k))
    return _orig_demo(*a, **k)


batch.demo_account = _demo


def demo_random_orders(n: int = 200, seed: int = 7) -> dict:
    """The grade's demo account (batch.demo_account, unchanged) re-run with the same-time entries in a random order instead of symbol
    order. Information only: the grade keeps symbol order."""
    (a, k), = _DEMO
    trades = a[0]
    base = _orig_demo(*a, **k)
    keyed = [(t["entry_time"]) for t in trades]
    tied = int(sum(c for c in pd.Series(keyed).value_counts() if c > 1))
    rng = np.random.default_rng(seed)
    ret, dd, taken = [], [], []
    for _ in range(n):
        order = rng.permutation(len(trades))
        d = _orig_demo([{**t, "symbol": f"{order[i]:06d}"} for i, t in enumerate(trades)], *a[1:], **k)
        ret.append(d["return_pct"]); dd.append(d["max_drawdown_pct"]); taken.append(d["taken"])

    def pc(v):
        return {f"p{q}": round(float(np.percentile(v, q)), 2) for q in (5, 50, 95)}
    return {"draws": n, "seed": seed, "trades_sharing_an_entry_time": tied, "symbol_order": {"return_pct": base["return_pct"], "max_drawdown_pct": base["max_drawdown_pct"], "taken": base["taken"]},
            "return_pct": pc(ret), "max_drawdown_pct": {**pc(dd), "note": "negative; p5 is the worse tail"}, "taken": pc(taken)}


def _coin(a):
    return r2.run_coin(a)


def trades(spec: Path, coins: list[str], workers: int) -> pd.DataFrame:
    with mp.get_context("fork").Pool(workers) as pool:   # fork: workers keep this file's loader and the pair() hook
        parts = pool.map(_coin, [(str(spec), "swing", s, DATA_START, f"{CUT:%Y-%m-%d}") for s in coins], chunksize=2)
    t = pd.concat([p for p in parts if len(p)], ignore_index=True)
    assert t["entry_time"].max() < CUT and t["exit_time"].max() < CUT
    return t


def overlap(h1: pd.DataFrame, parent: pd.DataFrame) -> dict:
    mine = h1[["symbol", "entry_time"]].reset_index(drop=True)
    same = mine.merge(parent[["symbol", "entry_time"]].drop_duplicates(), on=["symbol", "entry_time"], how="inner").drop_duplicates()
    j = mine.reset_index().merge(parent[["symbol", "entry_time", "exit_time"]].rename(columns={"entry_time": "p_in", "exit_time": "p_out"}), on="symbol", how="left")
    inside = j[(j["entry_time"] >= j["p_in"]) & (j["entry_time"] <= j["p_out"])]["index"].unique()
    flag = np.zeros(len(mine), bool)
    flag[inside] = True
    r = h1["r"].to_numpy()
    return {"parent_trades": int(len(parent)), "same_coin_same_entry_day_pct": round(100 * len(same) / len(mine), 1),
            "inside_parent_position_pct": round(100 * flag.mean(), 1),
            "inside_n": int(flag.sum()), "inside_mean_r": round(float(r[flag].mean()), 3) if flag.any() else None,
            "outside_n": int((~flag).sum()), "outside_mean_r": round(float(r[~flag].mean()), 3) if (~flag).any() else None}


def btc_hold(h1: pd.DataFrame) -> dict:
    """R and net % against BTC's return over the same hold (BTC open at the entry bar to BTC close of the exit day): slope and intercept
    at flat BTC. The slope is per +10% BTC."""
    bt = pit.load("BTCUSDT", "1d")
    eo = bt["open"].reindex(pd.DatetimeIndex(h1["entry_time"])).to_numpy()
    ec = bt["close"].reindex(pd.DatetimeIndex(h1["exit_time"]).normalize()).to_numpy()
    ret = ec / eo - 1
    ok = np.isfinite(ret)
    pct = np.asarray(batch.trade_pct(h1)) / 100.0
    r = h1["r"].to_numpy()
    sr, ar = np.polyfit(ret[ok], r[ok], 1)
    sp, ap = np.polyfit(ret[ok], pct[ok], 1)
    dn, up = ok & (ret < 0), ok & (ret > 0)
    sma = bt["close"].rolling(50).mean().reindex(pd.DatetimeIndex(h1["exit_time"]).normalize()).to_numpy()
    sk = ok & np.isfinite(sma)
    under = sk & (ec < sma)
    over = sk & (ec >= sma)

    def grp(m: np.ndarray) -> dict:
        return {"trades": int(m.sum()), "mean_r": round(float(r[m].mean()), 3) if m.any() else None,
                "mean_net_pct": round(float(100 * pct[m].mean()), 2) if m.any() else None,
                "share_positive": round(float(np.mean(r[m] > 0)), 3) if m.any() else None,
                "total_r": round(float(r[m].sum()), 1)}
    return {"trades": int(ok.sum()), "btc_same_hold_pct": round(float(100 * ret[ok].mean()), 2), "net_pct": round(float(100 * pct[ok].mean()), 2),
            "r_on_btc": {"slope_r_per_10pct_btc": round(float(sr * 0.1), 3), "intercept_r_at_flat_btc": round(float(ar), 3)},
            "pct_on_btc": {"slope_pct_per_pct_btc": round(float(sp), 3), "intercept_pct_at_flat_btc": round(float(100 * ap), 2)},
            "btc_fell_during_hold": grp(dn), "btc_rose_during_hold": grp(up),
            # diagnostic, not a rule: the exit-day BTC close is only known after the exit bar closes
            "btc_close_under_sma50_on_exit_day": grp(under), "btc_close_at_or_over_sma50_on_exit_day": grp(over)}


def main() -> None:
    global CUT
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--top", type=int, default=250)
    ap.add_argument("--start", default=f"{HOLDOUT0:%Y-%m-%d}")
    ap.add_argument("--end", default=f"{pit.END - pd.Timedelta('1D'):%Y-%m-%d}", help="last entry day (inclusive)")
    ap.add_argument("--window-check", action="store_true")
    ap.add_argument("--expect", help="window-check only: trades,mean_r,t to reproduce, e.g. 419,0.228,3.35")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    path = Path(a.spec).resolve()
    w0, CUT = pd.Timestamp(a.start, tz="UTC"), pd.Timestamp(a.end, tz="UTC") + pd.Timedelta("1D")
    assert CUT <= pit.END and w0 < CUT
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    if a.window_check:
        if CUT > HOLDOUT0:
            sys.exit("refused: a --window-check window must end before 2024-07-01")
    else:
        if w0 < HOLDOUT0:
            sys.exit("refused: a look starts on or after 2024-07-01 (use --window-check for an earlier window)")
        if a.expect:
            sys.exit("refused: --expect is for --window-check only")
        if sha in NO_LOOK:
            sys.exit(f"refused: {NO_LOOK[sha]}")
        if sha not in LOOK_OK:
            sys.exit(f"refused: {path.name} ({sha[:12]}) is not the frozen relative-2.yaml; the runner makes a look at relative-2 only")
        looks = json.loads(LOOKS.read_text()) if LOOKS.exists() else {}
        if sha in looks:
            sys.exit(f"refused: {path.name} ({sha[:12]}) already had its look on {looks[sha]['at']}")
        looks[sha] = {"file": str(path.relative_to(ROOT)), "top": a.top, "start": a.start, "end": a.end, "at": pd.Timestamp.now(tz="UTC").isoformat()}
        LOOKS.parent.mkdir(parents=True, exist_ok=True)
        LOOKS.write_text(json.dumps(looks, indent=1))       # logged before any number is computed

    t0 = time.time()
    cache = pit.CACHE / f"pit_top{a.top}.json"
    assert cache.exists(), f"{cache} missing: the runner reads the point-in-time lists, it does not rebuild them"
    members = {m: v for m, v in pit.pit_members(top_n=a.top).items() if pd.Timestamp(m + "-01", tz="UTC") < CUT}
    coins = sorted({s for v in members.values() for s in v})
    t = trades(path, coins, a.workers)
    t = t[r2.member_mask(t, members)]
    hold = t[(t["entry_time"] >= w0) & (t["entry_time"] < CUT)]
    ref = t[t["entry_time"] < w0]
    span = (CUT - w0).days / 365.25
    res = r2.evaluate(hold, ref, "swing", span)
    h1 = hold[~hold["x2"]].copy().reset_index(drop=True)
    r = h1["r"].to_numpy()
    day = (h1["entry_time"] - pd.Timestamp("1970-01-01", tz="UTC")).dt.days.to_numpy()
    ev = events(h1["entry_time"].dt.normalize())
    half = h1["entry_time"].dt.year.astype(str) + "H" + np.where(h1["entry_time"].dt.month <= 6, "1", "2")
    gate = float(yaml.safe_load(RISK.read_text())["backtest_gates"]["max_drawdown_pct"])
    res["drawdown_gate"] = {"gate_pct": gate, "oos_pooled_1pct_path_dd_pct": res["dd_1pct"], "pass": bool(abs(res["dd_1pct"]) <= gate),
                            "note": "the gate's figure: batch.pooled_stats on the out-of-sample trades in exit order, 1% risk compounded, overlaps not modelled",
                            "demo_account_dd_pct": res["demo_dd"], "demo_account_within_gate": bool(abs(res["demo_dd"]) <= gate)}
    res["demo_random_orders"] = demo_random_orders()
    res.update({"file": str(path.relative_to(ROOT)), "sha256": sha, "top": a.top, "window": [a.start, a.end], "window_check": a.window_check,
                "stats": basic(r), "entry_days": int(len(np.unique(day))), "per_year_trades": round(len(r) / span, 1),
                "t_by_entry_day": round(t_cluster(r, day), 2), "t_by_entry_day_daymean": round(t_daymean(h1), 2),
                "events": int(ev.max()) + 1 if len(ev) else 0, "t_by_event": round(t_cluster(r, ev.to_numpy()), 2) if len(ev) else None,
                "without_best3_coins": without_best(h1, h1["symbol"]), "without_best3_months": without_best(h1, h1["entry_time"].dt.strftime("%Y-%m")),
                "without_best3_events": without_best(h1, ev),
                "half_years": {k: basic(r[(half == k).to_numpy()]) for k in sorted(set(half))},
                "x2": {"mean_r": round(float(hold[hold["x2"]]["r"].mean()), 3) if hold["x2"].any() else None, "trades": int(hold["x2"].sum())},
                "btc_hold": btc_hold(h1)})
    # random checks: control = the same exits, any bar, the relative feature known, the rule's own btc() market filter
    d0 = yaml.safe_load(path.read_text())
    has_filter = bool(market_filters(d0, "long" if d0.get("long") else "short"))
    wcoins = sorted({s for m, v in members.items() if m >= f"{w0:%Y-%m}" for s in v})
    rnd = {}
    for keep in ((True, False) if has_filter else (True,)):
        base = trades(control_spec(path, keep), wcoins, a.workers)
        base = base[r2.member_mask(base, members) & ~base["x2"] & (base["entry_time"] >= w0) & (base["entry_time"] < CUT)]
        rnd[keep] = random_checks(h1, base) if len(h1) else None
    res["random"] = rnd[True]
    res["any_day_unfiltered"] = rnd[False]["any_day"] if has_filter and rnd.get(False) else None
    # same-day pool: the rules without the zscore condition, same exits and universe, 1x and 2x costs
    pools = {}
    for keep in (False, True):
        if keep and "exit_when" not in d0["exit"]:
            break
        ps = pool_spec(path, keep)
        if ps is None:
            break
        pt = trades(ps, wcoins, a.workers)
        pt = pt[r2.member_mask(pt, members) & (pt["entry_time"] >= w0) & (pt["entry_time"] < CUT)]
        pools["z_exit_kept" if keep else "z_exit_dropped"] = {
            "1x": edge_over_pool(hold[~hold["x2"]], pt[~pt["x2"]]), "2x": edge_over_pool(hold[hold["x2"]], pt[pt["x2"]])}
    res["same_day_pool"] = pools or None
    # overlap with Donchian v3 (its own trades through the same cut loader, same universe and window)
    par = trades(DONCHIAN, coins, a.workers)
    par = par[r2.member_mask(par, members) & ~par["x2"] & (par["entry_time"] >= w0) & (par["entry_time"] < CUT)]
    res["overlap_donchian_v3"] = overlap(h1, par)
    # the cut held for every frame the run read, BTC and ETH included
    assert all(x.empty or x.index.max() < CUT for x in _SEEN)
    last = {}
    for s in ("BTCUSDT", "ETHUSDT"):                         # the two reference legs, read through the same cut loader
        b = pit.load(s, "1d")
        assert b.index.max() < CUT
        last[s] = f"{b.index.max():%Y-%m-%d}"
    res["cut_asserted"] = {"cut": f"{CUT:%Y-%m-%d}", "main_process_frames_checked": len(_SEEN), "last_bar": last}
    res["seconds"] = round(time.time() - t0)
    if a.expect:
        n_e, r_e, t_e = (float(x) for x in a.expect.split(","))
        ok = res["stats"]["n"] == int(n_e) and abs(res["stats"]["mean_r"] - r_e) <= 0.0006 and abs(res["t_by_entry_day"] - t_e) <= 0.006
        res["expect"] = {"want": a.expect, "got": [res["stats"]["n"], res["stats"]["mean_r"], res["t_by_entry_day"]], "reproduced": bool(ok)}
    RES.mkdir(parents=True, exist_ok=True)
    out = RES / f"{path.stem}{'-window-' + a.start + '-' + a.end if a.window_check else '-look'}.json"
    out.write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: v for k, v in res.items() if k != "years"}, default=str))
    print("years:", json.dumps(res.get("years"), default=str))
    if a.expect:
        print("EXPECT", json.dumps(res["expect"]))


if __name__ == "__main__":
    main()
