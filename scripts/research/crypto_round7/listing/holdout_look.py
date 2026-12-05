"""Crypto round 7, LISTING search: the main session's ONE holdout look at a frozen finalist file.

Self-contained and separate from lib.py: lib.py keeps the 2024-07-01 guard for the search code; this file has its own
loader, listing panel and engine hooks with NO fixed cut. Bars are read only below BAR_CUT = (--end + 1 day), through a
parquet filter and an assert. Default window (the look) = entries 2024-07-01 .. 2026-11-27.

What it does (same engine path as engine_runs.py with LISTING_TRIM_PERP=1 LISTING_AGE=1):
  * universe: every spot USDT coin pair that has a USDT-M perp (delisted included; stablecoins, fiat, leveraged and
    tokenized stocks left out as in crypto_pit_data); the coin's own bars start at its first perp candle (what the live
    scan loads on `.P` candles); `listing_age()` = whole days from the first spot bar of the coin's current listing
    (a gap over 2 days starts a new listing); listings under 8 bars are dropped (r2.MIN_SEG = 8);
  * `crypto_round2.run_coin`: the real engine at 1x and at 2x costs; `crypto_round2.evaluate` with the trades entered
    before (start - 126 days) as the reference side; t by entry day, entry days, without best 3 coins / months,
    per-year table, demo account, real funding settled while the short was open (received or paid);
  * random checks, 200 draws each, same exits:
      PRIMARY (the validation check): simulator draws, seed 1: "any day" = same coin, a random day on which the perp exists
        and a stop exists, any listing age, inside the window; "same day" = a random other eligible coin on the same entry
        day. The simulator is the one verified against the engine trade by trade (engine_check.py).
      ENGINE CHECK (round-6 holdout.py style, real engine, one position at a time, seed 7): the same draws from Control A's
        trades (any day: same coin; same day: another coin).
  * the version dict beside the YAML (`<stem>.version.json`) feeds the simulator; the file's rules and exits must equal
    what dsl.to_spec writes for it (asserted), so simulator and engine run the same rule.

Beside the frozen spec's result (the primary result, unchanged) it reports, fixed before the look (edge critic, 2026-12-05):
  1. the same result without halt-reset trades: an entry whose listing age 0 came from a gap of more than 2 days on a coin
     that already had spot bars before that gap (decided from the coin's bars up to the entry day only);
  2. Control A = short every day at listing age 10-24, Control B = short up days (`close >= prev(close, 1)`) at age 10-24,
     same exits, same universe and window; the engine random check draws from Control A;
  3. results by entry quarter: trades, mean R, wins;
  4. real funding per trade from the funding archive beside the engine's flat charge (and R with the real funding in);
  5. 1x and 2x costs, both random checks, t by entry day, each year, without the best 3 coins and best 3 months, and the
     demo account with its drawdown.

One look per file sha256, logged in data/results/research/crypto_round7/looks.json BEFORE any number is computed; a second
look is refused. `--window-check` is not a look: it is refused unless the window ends before 2024-07-01, so no bar from
2024-07-01 on is ever read (asserted again by the loader).

Holdout runs first extend the data (`extend()`: spot pairs without a cached file, perps from fapi exchangeInfo with their
onboardDate, funding for new perps). That part was NOT run when this file was written (those months were not touched).

  .venv/bin/python -I scripts/research/crypto_round7/listing/holdout_look.py FILE.yaml [--workers 3]
  .venv/bin/python -I scripts/research/crypto_round7/listing/holdout_look.py FILE.yaml --window-check --start 2022-08-01 --end 2024-06-30
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "research"))
sys.path.insert(0, str(HERE))
import crypto_perp_data as perp  # noqa: E402
import crypto_pit_data as pit  # noqa: E402
import crypto_round2 as r2  # noqa: E402
import dsl  # noqa: E402  (pure)
import space  # noqa: E402  (pure)

CACHE = pit.CACHE
EXT = CACHE / "listing_extend"
RES = ROOT / "data" / "results" / "research" / "crypto_round7" / "listing" / "holdout"
LOOKS = ROOT / "data" / "results" / "research" / "crypto_round7" / "looks.json"
EPOCH = pd.Timestamp("1970-01-01", tz="UTC")
HOLD0 = pd.Timestamp("2024-07-01", tz="UTC")
GAP = pd.Timedelta("2D")
MIN_SEG = 8
BAR_CUT: pd.Timestamp = HOLD0
PFIRST: dict[str, str | None] = {}
SPOT_SEG: dict[str, np.ndarray] = {}


# ── loader (no fixed cut: bars below BAR_CUT only) ───────────────────────────────────────────────────────────────
def _read(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    try:
        d = pd.read_parquet(path, filters=[("time", "<", BAR_CUT)])
    except Exception:  # some cached files name the index column __index_level_0__
        d = pd.read_parquet(path, filters=[("__index_level_0__", "<", BAR_CUT)])
    assert d.empty or d.index.max() < BAR_CUT, f"bar at or after the cut {path}"
    return None if d.empty else d


def load_spot(sym: str, tf: str = "1d") -> pd.DataFrame | None:
    return _read(CACHE / f"spot_{tf}" / f"{sym}.parquet")


def funding(psym: str) -> pd.Series | None:
    for d in ("funding", "funding_archive"):
        f = CACHE / d / f"{psym}.parquet"
        if f.exists():
            x = pd.read_parquet(f)
            x = x[x.index < BAR_CUT]
            assert x.empty or x.index.max() < BAR_CUT
            return x["rate"] if len(x) else None
    return None


def perp_first_day(psym: str) -> pd.Timestamp | None:
    d = _read(CACHE / "perp_1h" / f"{psym}.parquet")
    if d is not None:
        d = d[d["quote_volume"] > 0]
        if len(d):
            return d.index[0].floor("D")
    f = EXT / "perp_onboard.json"                      # holdout runs: fapi exchangeInfo onboardDate of newer perps
    if f.exists():
        iso = json.loads(f.read_text()).get(psym)
        if iso and pd.Timestamp(iso) < BAR_CUT:
            return pd.Timestamp(iso).floor("D")
    return None


def spot_symbols() -> list[str]:
    base = list(pit.symbols())                         # cached, sorted; order kept so row order matches lib.py's panel
    f = EXT / "spot_symbols_extra.json"
    extra = json.loads(f.read_text()) if f.exists() else []
    return base + sorted(set(extra) - set(base))


def perp_symbols() -> set[str]:
    f = EXT / "perp_symbols_extra.json"
    return set(perp.symbols()) | (set(json.loads(f.read_text())) if f.exists() else set())


def _segments(d: pd.DataFrame):
    cut = [0, *np.flatnonzero(pd.Series(d.index).diff().gt(GAP).to_numpy()), len(d)]
    return [d.iloc[a:b] for a, b in pairwise(cut) if b - a >= MIN_SEG]


def listings() -> pd.DataFrame:
    """One row per spot USDT coin pair with a bar before BAR_CUT: first bar, perp symbol and its first candle day."""
    perps = perp_symbols()
    rows = []
    for s in spot_symbols():
        d = load_spot(s)
        if d is None or (s[:-4].endswith("B") and d.index[0] >= pit.TOKENIZED_FROM):
            continue
        p = pit.perp_of(s, perps)
        rows.append({"sym": s, "first": d.index[0], "last": d.index[-1], "perp": p,
                     "perp_first": perp_first_day(p) if p else None})
    return pd.DataFrame(rows)


# ── engine hooks (every process that runs the engine calls setup) ───────────────────────────────────────────────
def load_trimmed(sym: str, tf: str = "1d") -> pd.DataFrame | None:
    """The coin's own bars from its first perp day on; None without a perp. BTC and context are not trimmed."""
    d = load_spot(sym, tf)
    pf = PFIRST.get(sym)
    if d is None or pf is None:
        return None
    d = d[d.index >= pd.Timestamp(pf)]
    return None if d.empty else d


def _btc_bars(tf: str, start: str, end: str | None) -> pd.DataFrame:
    b = load_spot("BTCUSDT", tf)[["open", "high", "low", "close", "volume"]].copy()
    b.attrs["symbol"] = "BINANCE:BTCUSDT"
    b = b[b.index >= pd.Timestamp(start, tz="UTC")]
    return b[b.index < min(pd.Timestamp(end, tz="UTC"), BAR_CUT)] if end else b


def _fund_rates(symbol: str, start: str, end: str | None):
    p = pit.perp_of(symbol.split(":")[1], perp_symbols())
    r = funding(p) if p else None
    return None if r is None else (r[r.index < pd.Timestamp(end, tz="UTC")] if end else r)


def setup(cut_iso: str) -> None:
    global BAR_CUT, PFIRST
    BAR_CUT = pd.Timestamp(cut_iso)
    assert BAR_CUT.tzinfo is not None
    PFIRST = json.loads(Path(os.environ["HL_PFIRST"]).read_text())
    pit.load = load_trimmed
    r2.MIN_SEG = MIN_SEG
    r2.expr._btc_bars, r2.expr._funding_rates = _btc_bars, _fund_rates
    orig = r2.expr.build_functions

    def build(df):
        f = orig(df)
        sym = str(df.attrs.get("symbol", "")).split(":")[-1]

        def listing_age():
            if sym not in SPOT_SEG:
                d = load_spot(sym)
                SPOT_SEG[sym] = np.sort(pd.DatetimeIndex([s.index[0] for s in _segments(d)] if d is not None else []).as_unit("ns").asi8)
            st = SPOT_SEG[sym]
            if not len(st):
                return pd.Series(np.nan, index=df.index)
            t = df.index.floor("D").as_unit("ns").asi8
            k = np.searchsorted(st, t, side="right") - 1
            return pd.Series(np.where(k >= 0, (t - st[np.clip(k, 0, None)]) / 86_400_000_000_000, np.nan), index=df.index)
        f["listing_age"] = listing_age
        return f
    r2.expr.build_functions = build


if os.environ.get("HL_BAR_CUT"):                        # engine worker processes (spawn) re-import this module
    setup(os.environ["HL_BAR_CUT"])


def _run(args):
    assert r2.pit.load is load_trimmed
    return r2.run_coin(args)


def engine_trades(spec_path: Path, coins: list[str], start: str, end: str, workers: int) -> pd.DataFrame:
    assert pd.Timestamp(end, tz="UTC") <= BAR_CUT
    key = hashlib.sha1((spec_path.read_text() + "swing" + start + end + BAR_CUT.isoformat() + "trim-age").encode()).hexdigest()[:12]
    d = RES / "trades" / f"{spec_path.stem}-{key}"
    d.mkdir(parents=True, exist_ok=True)
    todo = [c for c in coins if not (d / f"{c}.parquet").exists()]
    if todo:
        with ProcessPoolExecutor(workers) as ex:
            for c, t in zip(todo, ex.map(_run, [(str(spec_path), "swing", c, start, end) for c in todo], chunksize=2), strict=True):
                (t if not t.empty else pd.DataFrame({"symbol": []})).to_parquet(d / f"{c}.parquet")
    parts = [pd.read_parquet(d / f"{c}.parquet") for c in coins]
    parts = [p for p in parts if not p.empty and "entry_time" in p]
    return pd.concat(parts, ignore_index=True)


# ── listing panel + simulator (copies of panel.py / sim.py / val.py, on this loader) ─────────────────────────────
def _rsi(c: pd.Series, n: int) -> pd.Series:
    d = c.diff()
    up, dn = d.clip(lower=0), (-d).clip(lower=0)
    ru, rd = up.ewm(alpha=1 / n, adjust=False, min_periods=n).mean(), dn.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 - 100 / (1 + ru / rd.replace(0, np.nan))


def build_panel(L: pd.DataFrame) -> pd.DataFrame:
    from edgewise.ta.indicators import atr as atr_fn
    bc = load_spot("BTCUSDT")["close"]
    ma200, ma50 = bc.rolling(200).mean(), bc.rolling(50).mean()
    ctx = pd.DataFrame({"b_up200": (bc > ma200).astype(float).where(ma200.notna()), "b_up50": (bc > ma50).astype(float).where(ma50.notna()),
                        "b_roc20": 100 * bc.pct_change(20), "b_roc7": 100 * bc.pct_change(7), "b_ret1": bc.pct_change(1), "b_close": bc})
    parts = []
    for r in L.itertuples():
        d = load_spot(r.sym)
        for k, seg in enumerate(_segments(d)):
            seg = seg[["open", "high", "low", "close", "volume", "quote_volume"]].copy()
            c = seg["close"]
            f = pd.DataFrame(index=seg.index)
            f["sym"], f["seg"] = r.sym, k
            f["age"] = np.arange(len(seg))
            f["o"], f["h"], f["l"], f["c"], f["qv"] = seg["open"], seg["high"], seg["low"], c, seg["quote_volume"]
            f["atr14"] = atr_fn(seg, 14).to_numpy()
            for m in (1, 2, 3, 5, 7, 10, 14, 20, 30):
                f[f"roc{m}"] = 100 * c.pct_change(m)
            for m in (5, 10, 20, 30, 50):
                f[f"hh{m}"] = seg["high"].rolling(m).max()
                f[f"ll{m}"] = seg["low"].rolling(m).min()
                f[f"sma{m}"] = c.rolling(m).mean()
            f["rsi14"] = _rsi(c, 14)
            f["rvol10"] = seg["volume"] / seg["volume"].rolling(10).mean()
            f["perp_first"] = r.perp_first
            parts.append(f)
    P = pd.concat(parts)
    for col in ctx.columns:
        P[col] = ctx[col].reindex(P.index).to_numpy()
    P.index.name = "time"
    assert P.index.max() < BAR_CUT
    return P


class Panel:
    def __init__(self, P: pd.DataFrame) -> None:
        self.df = P.reset_index()
        self.n = len(P)
        self.t = self.df["time"]
        self.day = (self.t - EPOCH).dt.days.to_numpy()
        self.X = {c: self.df[c].to_numpy(float) for c in self.df.columns if self.df[c].dtype.kind in "fiu"}
        self.sym = self.df["sym"].to_numpy()
        codes, _ = pd.factorize((self.df["sym"] + "#" + self.df["seg"].astype(str)).to_numpy())
        self.seg = codes.astype(np.int64)
        last = np.r_[self.seg[1:] != self.seg[:-1], True]
        self.is_last = last
        end = np.empty(self.n, np.int64)
        e = self.n - 1
        for i in range(self.n - 1, -1, -1):
            if last[i]:
                e = i
            end[i] = e
        self.end = end
        self.slip = np.where(np.isin(self.sym, ["BTCUSDT", "ETHUSDT"]), 0.0002, 0.0010)
        self.o, self.h, self.l, self.c = (self.X[k].tolist() for k in ("o", "h", "l", "c"))
        self.atr = self.X["atr14"]
        self.age = self.X["age"].astype(np.int64)
        pf = pd.to_datetime(self.df["perp_first"], utc=True)
        pday = (pf.dt.floor("D") - EPOCH).dt.days.to_numpy().astype(float)
        self.age_p = self.day - pday
        self.perp_ok = np.isfinite(self.age_p) & (self.age_p >= 0)
        self.month = self.t.dt.strftime("%Y-%m").to_numpy()
        self.year = self.t.dt.year.to_numpy()

    def atr_list(self, n: int) -> list[float]:
        from edgewise.ta.indicators import atr as atr_fn
        out = np.full(self.n, np.nan)
        for s in np.unique(self.seg):
            ix = np.flatnonzero(self.seg == s)
            seg = self.df.iloc[ix].set_index("time")[["o", "h", "l", "c", "qv"]]
            seg.columns = ["open", "high", "low", "close", "volume"]
            out[ix] = atr_fn(seg, n).to_numpy()
        return out.tolist()


def simulate(P: Panel, sig, d: int, dist, tstop, target=None, man=None, cost_mult: float = 1.0, one_at_a_time: bool = True):
    """sim.py's simulate (mirrors engine.run for daily crypto), without the real-funding option."""
    FEE, FUND_DAY = 0.001, 0.0003
    o, h, l, c = P.o, P.h, P.l, P.c
    man = man or {}
    parts = sorted(((float(x["at_r"]), float(x["pct"]) / 100) for x in man.get("partials") or []))
    be_r = man.get("breakeven_at_r")
    be_r = None if be_r is None else float(be_r)
    locks = [(float(x["at_r"]), float(x["to_r"])) for x in man.get("lock") or []]
    tr = man.get("trail") or {}
    tr_mult, tr_after = float(tr.get("mult", 0) or 0), float(tr.get("after_r", 0) or 0)
    tr_atr = P.atr_list(int(tr.get("length", 14))) if tr_mult > 0 else None
    fee, fund = FEE * cost_mult, FUND_DAY * cost_mult
    tkind, tval = (target[0], float(target[1])) if target else ("none", 0.0)
    out_i, out_k, out_r = [], [], []
    free_from = -1
    for j in sig:
        i = j + 1
        if i < free_from or P.is_last[j]:
            continue
        dd = dist[j]
        if not (dd > 0 and np.isfinite(dd)):
            continue
        slip = P.slip[i] * cost_mult
        entry = o[i] * (1 + d * slip)
        stop = entry - d * dd
        if stop <= 0:
            continue
        tgt = entry + d * dd * tval if tkind == "rr" else np.nan
        end = P.end[i]
        best, nxt, qrem, realized = entry, 0, 1.0, 0.0
        exit_k, exit_px = -1, 0.0
        k = i
        while True:
            if k > i:
                kk = k - 1
                if tstop and (k - i) >= tstop:
                    exit_k, exit_px = k, o[k]
                    break
                if be_r is not None or locks or tr_atr is not None:
                    reached = d * (best - entry) / dd
                    if be_r is not None and reached >= be_r:
                        be = entry * (1 + d * (2 * fee + 2 * slip))
                        stop = max(stop, be) if d == 1 else min(stop, be)
                    for at, to in locks:
                        if reached >= at:
                            lk = entry + d * to * dd
                            stop = max(stop, lk) if d == 1 else min(stop, lk)
                    if tr_atr is not None and reached >= tr_after and tr_atr[kk] == tr_atr[kk]:
                        t_ = best - d * tr_mult * tr_atr[kk]
                        stop = max(stop, t_) if d == 1 else min(stop, t_)
            oi, hi, li = o[k], h[k], l[k]
            hit_stop = (oi <= stop or li <= stop) if d == 1 else (oi >= stop or hi >= stop)
            while not hit_stop and nxt < len(parts):
                at, pct = parts[nxt]
                lvl = entry + d * at * dd
                if not ((hi >= lvl) if d == 1 else (li <= lvl)):
                    break
                q = min(pct, qrem)
                nxt += 1
                if 0 < q < qrem - 1e-12:
                    fill = (max(lvl, oi) if d == 1 else min(lvl, oi)) * (1 - d * slip)
                    realized += q * (d * (fill - entry) - fill * fee - entry * fund * (k - i))
                    qrem -= q
            if d == 1:
                if oi <= stop:
                    exit_k, exit_px = k, oi
                    break
                if li <= stop:
                    exit_k, exit_px = k, stop
                    break
                if np.isfinite(tgt) and hi >= tgt:
                    exit_k, exit_px = k, (max(tgt, oi) if oi >= tgt else tgt)
                    break
                best = max(best, hi)
            else:
                if oi >= stop:
                    exit_k, exit_px = k, oi
                    break
                if hi >= stop:
                    exit_k, exit_px = k, stop
                    break
                if np.isfinite(tgt) and li <= tgt:
                    exit_k, exit_px = k, (min(tgt, oi) if oi <= tgt else tgt)
                    break
                best = min(best, li)
            if k >= end:
                exit_k, exit_px = k, c[k]
                break
            k += 1
        fill = exit_px * (1 - d * slip)
        rem = d * (fill - entry) - fill * fee - entry * fund * (exit_k - i)
        out_i.append(i)
        out_k.append(exit_k)
        out_r.append((realized + qrem * rem - entry * fee) / dd)
        free_from = exit_k + 1 if one_at_a_time else -1
    return {"i": np.asarray(out_i, np.int64), "k": np.asarray(out_k, np.int64), "r": np.asarray(out_r, float)}


def sim_run(P: Panel, v: dict, d0: int, d1: int, cost_mult: float = 1.0, sig=None, dist=None, one=True):
    if sig is None:
        sig, dist = space.signals(P, v)
        sig = sig[(P.day[sig] >= d0) & (P.day[sig] <= d1)]
    if not len(sig):
        return {"i": np.zeros(0, np.int64), "k": np.zeros(0, np.int64), "r": np.zeros(0)}
    return simulate(P, sig, v["side"], dist, v["hold"], tuple(v["tgt"]) if v.get("tgt") else None, v.get("man"), cost_mult, one)


def sim_random_checks(P: Panel, v: dict, d0: int, d1: int, draws: int = 200, seed: int = 1) -> dict:
    """val.random_checks, unchanged: any day / same day, 200 draws, the version's own exits, simulator."""
    a = sim_run(P, v, d0, d1)
    free = {k: x for k, x in v.items() if k not in ("roc", "off", "trig", "btc")}
    free.update({"a": 0, "w": 10**6, "clock": "spot"})
    sig_all, dist = space.signals(P, free)
    ok = np.zeros(P.n, bool)
    ok[sig_all] = True
    m = P.perp_ok & (P.day >= d0) & (P.day <= d1) & ~P.is_last
    elig = m & ok
    idx = np.flatnonzero(elig)
    by_seg = {s: g.to_numpy() for s, g in pd.Series(idx).groupby(P.seg[idx])}
    by_day = {d: g.to_numpy() for d, g in pd.Series(idx).groupby(P.day[idx])}
    rng = np.random.default_rng(seed)
    own = a["i"] - 1
    own_seg, own_day, own_sym = P.seg[own], P.day[own], P.sym[own]
    strat = float(a["r"].mean())
    out = {"sim_trades": int(len(a["r"])), "sim_avg_r": round(strat, 4)}
    for name in ("any", "same"):
        means = []
        for _ in range(draws):
            picks = []
            for sg, dy, sy in zip(own_seg, own_day, own_sym):
                pool = by_seg.get(sg) if name == "any" else by_day.get(dy)
                if pool is None or not len(pool):
                    continue
                if name == "same":
                    pool = pool[P.sym[pool] != sy]
                    if not len(pool):
                        continue
                picks.append(pool[rng.integers(len(pool))])
            if picks:
                means.append(float(sim_run(P, v, d0, d1, sig=np.asarray(sorted(picks)), dist=dist, one=False)["r"].mean()))
        means = np.asarray(means)
        out[f"{name}_pct"] = round(100 * float((means < strat).mean()), 1)
        out[f"{name}_rand_mean"] = round(float(means.mean()), 4)
    return out


# ── statistics ────────────────────────────────────────────────────────────────────────────────────────────────
def by_day_t(t: pd.DataFrame) -> float:
    m = t.groupby(t["entry_time"].dt.normalize())["r"].mean()
    return float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))) if len(m) > 2 and m.std(ddof=1) > 0 else float("nan")


def without_best(t: pd.DataFrame, key: pd.Series, k: int = 3) -> float:
    s = t.groupby(key)["r"].sum().sort_values(ascending=False)
    rest = t[~key.isin(s.index[:k])]
    return float(rest["r"].mean()) if len(rest) else float("nan")


def engine_random_checks(sig: pd.DataFrame, base: pd.DataFrame, n: int = 200, seed: int = 7) -> dict:
    """crypto_round6/holdout.py random_checks: draws of control trades (any day: same coin; same day: another coin)."""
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
    return {"actual": round(a, 3), "control_trades": int(len(base)),
            "any_day": {"mean": round(float(np.mean(anyd)), 3), "beats": round(float(np.mean(np.array(anyd) < a)), 3)},
            "same_day": {"mean": round(float(np.mean(same)), 3), "beats": round(float(np.mean(np.array(same) < a)), 3), "covered": f"{cover}/{len(sig)}"}}


def control_spec(path: Path, kind: str) -> Path:
    """Control A: the finalist's listing_age() rules only (every day inside the age window). Control B: the same window on
    up days (`close >= prev(close, 1)`, the complement of the finalist's down-day rule). Exits, risk and costs unchanged."""
    d = yaml.safe_load(path.read_text())
    side = "short" if d.get("short") else "long"
    age = [r for r in d[side]["rules"] if "listing_age" in r]
    d[side] = {"rules": age if kind == "A" else age + ["close >= prev(close, 1)"]}
    p = RES / "controls" / f"{path.stem}-control{kind}.yaml"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(yaml.safe_dump(d, sort_keys=False))
    return p


def halt_flags(t: pd.DataFrame) -> pd.Series:
    """True for a halt-reset entry: the entry's listing age 0 (the first bar of its segment) follows a gap of more than
    2 days on a coin that already had spot bars before it. Reads only the coin's bars up to the entry day."""
    cache: dict[str, pd.DatetimeIndex] = {}
    out = []
    for x in t.itertuples():
        if x.symbol not in cache:
            d = load_spot(x.symbol)
            cache[x.symbol] = d.index if d is not None else pd.DatetimeIndex([], tz="UTC")
        idx = cache[x.symbol]
        upto = idx[idx <= x.entry_time.floor("D")]          # bars known at the entry
        out.append(bool(len(upto) > 1 and (pd.Series(upto).diff() > GAP).any()))
    return pd.Series(out, index=t.index)


def fund_columns(e1: pd.DataFrame, perps: set[str]) -> pd.DataFrame:
    """Per trade: real funding settled while it was open, in % of notional, positive = received by the short (negative =
    paid), from the funding archive; the engine's flat charge (0.01% per 8 h held, always a cost) in %; both in R of the
    trade's initial risk; NaN funding where the coin has no archive."""
    rec = []
    for x in e1.itertuples():
        p = pit.perp_of(x.symbol, perps)
        s = funding(p) if p else None
        real = np.nan if s is None else 100 * float(s[(s.index >= x.entry_time) & (s.index < x.exit_time)].sum())
        flat = 0.01 * (x.exit_time - x.entry_time).total_seconds() / 3600 / 8
        stop_pct = 100 * abs(x.stop - x.entry) / x.entry
        sign = 1 if x.side == "short" else -1
        rec.append({"fund_real_pct": sign * real, "engine_flat_cost_pct": flat, "stop_pct": stop_pct})
    f = pd.DataFrame(rec, index=e1.index)
    f["fund_real_R"] = f["fund_real_pct"] / f["stop_pct"]
    f["engine_cost_R"] = -f["engine_flat_cost_pct"] / f["stop_pct"]
    return f


def quarter_table(e1: pd.DataFrame) -> dict:
    q = e1["entry_time"].dt.year.astype(str) + "Q" + ((e1["entry_time"].dt.month - 1) // 3 + 1).astype(str)
    g = e1.assign(q=q).groupby("q")["r"]
    return {k: {"trades": int(n), "mean_r": round(float(m), 3), "wins": int(w)} for k, (n, m, w) in
            g.agg(["size", "mean", lambda x: int((x > 0).sum())]).iterrows()}


def block(oos: pd.DataFrame, ref: pd.DataFrame, span: float, perps: set[str], full: bool = True) -> dict:
    """One result: app evaluate (1x and 2x twins, demo account, grade), win rate and break-even, t by entry day, entry days,
    without best 3 coins / months, per-year table, quarters, funding. `oos` holds the 1x trades and their 2x twins."""
    e1 = oos[~oos["x2"]].copy()
    if not len(e1):
        return {"trades": 0}
    res = r2.evaluate(oos, ref, "swing", span)
    r = e1["r"].to_numpy()
    w, lo = r[r > 0], r[r <= 0]
    yrs = e1["entry_time"].dt.year
    out = {"trades": int(len(e1)), "mean_r_1x": round(float(r.mean()), 4), "mean_r_2x": round(float(oos.loc[oos["x2"], "r"].mean()), 4) if oos["x2"].any() else None,
           "win_pct": round(100 * len(w) / len(r), 1), "breakeven_win_pct": round(100 * -lo.mean() / (w.mean() - lo.mean()), 1) if len(w) and len(lo) else None,
           "t_by_entry_day": round(by_day_t(e1), 3), "entry_days": int(e1["entry_time"].dt.normalize().nunique()), "coins": int(e1["symbol"].nunique()),
           "without_best3_coins": round(without_best(e1, e1["symbol"]), 3), "without_best3_months": round(without_best(e1, e1["entry_time"].dt.strftime("%Y-%m")), 3),
           "per_year": {int(y): {"trades": int((yrs == y).sum()), "mean_r": round(float(e1["r"][yrs == y].mean()), 3), "wins": int((e1["r"][yrs == y] > 0).sum())} for y in sorted(set(yrs))},
           "quarters": quarter_table(e1),
           "app": {k: res.get(k) for k in ("exp_r", "pf", "win_pct", "per_year", "avg_pct", "avg_win_pct", "hit_pct", "x2_r", "demo_pct", "demo_dd", "demo_taken", "demo_skipped", "grade", "score", "reasons")},
           "app_years": res.get("years")}
    if full:
        fc = fund_columns(e1, perps)
        ok = fc["fund_real_pct"].notna()
        out["funding"] = {"trades_with_archive": int(ok.sum()),
                          "real_pct_of_notional_received_mean": round(float(fc.loc[ok, "fund_real_pct"].mean()), 3),
                          "real_median": round(float(fc.loc[ok, "fund_real_pct"].median()), 3),
                          "share_of_trades_where_the_short_paid": round(float((fc.loc[ok, "fund_real_pct"] < 0).mean()), 3),
                          "engine_flat_cost_pct_mean": round(float(fc["engine_flat_cost_pct"].mean()), 3),
                          "real_R_mean": round(float(fc.loc[ok, "fund_real_R"].mean()), 4), "engine_cost_R_mean": round(float(fc["engine_cost_R"].mean()), 4),
                          "mean_r_with_real_funding_instead_of_flat": round(float((e1.loc[ok, "r"] - fc.loc[ok, "engine_cost_R"] + fc.loc[ok, "fund_real_R"]).mean()), 4)}
    return out


# ── data extension (holdout runs only; NOT run when this file was written) ──────────────────────────────────────
def extend() -> None:
    """Spot pairs in the archive listing without a cached 1d file are fetched; perps come from fapi exchangeInfo (their
    onboardDate stands in for the first candle where no perp_1h file exists); funding of new perps is fetched. Generic
    User-Agent `research-client/0.1`, at most 6 parallel requests, nothing shared is overwritten (own cache dir)."""
    EXT.mkdir(parents=True, exist_ok=True)
    have = {p.stem for p in (CACHE / "spot_1d").glob("*.parquet")}
    names = sorted(p.rstrip("/").rsplit("/", 1)[-1] for p in pit._list("data/spot/monthly/klines/", True))
    new = [s for s in names if pit.is_coin(s) and s not in have]
    if new:
        pit.fetch_all(new, "1d", workers=6)
    (EXT / "spot_symbols_extra.json").write_text(json.dumps(sorted(s for s in new if (CACHE / "spot_1d" / f"{s}.parquet").exists())))
    info = json.loads(pit._get("https://fapi.binance.com/fapi/v1/exchangeInfo") or b"{}")
    known = set(perp.symbols())
    onboard, extra = {}, []
    for s in info.get("symbols", []):
        sym = s["symbol"]
        if s.get("contractType") != "PERPETUAL" or s.get("underlyingType", "COIN") != "COIN" or not pit.is_coin(sym):
            continue
        if not (CACHE / "perp_1h" / f"{sym}.parquet").exists() and s.get("onboardDate"):
            onboard[sym] = pd.Timestamp(int(s["onboardDate"]), unit="ms", tz="UTC").isoformat()
        if sym not in known:
            extra.append(sym)
    (EXT / "perp_onboard.json").write_text(json.dumps(onboard))
    (EXT / "perp_symbols_extra.json").write_text(json.dumps(sorted(extra)))
    for sym in sorted(set(onboard) | set(extra)):
        if not (CACHE / "funding" / f"{sym}.parquet").exists() and not (CACHE / "funding_archive" / f"{sym}.parquet").exists():
            pit.fetch_funding(sym)
    print(f"extend: {len(new)} new spot pairs, {len(onboard)} perps from exchangeInfo, {len(extra)} new perp symbols", flush=True)


EXPECT_VALIDATION = {"sha256": "94f85346cfae1486f123363456dcdefff266f7cd1a130d4e2507ca777700fc69",
                     "primary_trades": 120, "primary_mean_r": 0.246, "primary_win": 63.3, "primary_t": 2.63,
                     "any_pct": 99.5, "same_pct": 100.0, "nohalt_trades": 113, "nohalt_mean_r": 0.222,
                     "controlA_trades": 196, "controlA_mean_r": -0.038}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--start", default="2024-07-01")
    ap.add_argument("--end", default="2026-11-27", help="last entry day, inclusive; bars are read up to the end of this day")
    ap.add_argument("--window-check", action="store_true", help="re-run a window that ends before 2024-07-01; never logs a look")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--version-json", default=None)
    a = ap.parse_args()
    path = Path(a.spec).resolve()
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    start, end = pd.Timestamp(a.start, tz="UTC"), pd.Timestamp(a.end, tz="UTC")
    cut = end + pd.Timedelta("1D")
    if a.window_check:
        if cut > HOLD0:
            sys.exit("refused: a --window-check window must end before 2024-07-01")
    else:
        if not (start >= HOLD0 and end >= start):
            sys.exit("refused: a look is for holdout dates (start on or after 2024-07-01); use --window-check for earlier windows")
        if cut > pit.END:
            sys.exit(f"refused: cached bars end at {pit.END:%Y-%m-%d}")
        looks = json.loads(LOOKS.read_text()) if LOOKS.exists() else {}
        if sha in looks:
            sys.exit(f"refused: {path.name} ({sha[:12]}) already had its look on {looks[sha]['at']}")
        looks[sha] = {"file": str(path.relative_to(ROOT)), "start": a.start, "end": a.end, "at": pd.Timestamp.now(tz="UTC").isoformat()}
        LOOKS.parent.mkdir(parents=True, exist_ok=True)
        LOOKS.write_text(json.dumps(looks, indent=1))        # logged before any number is computed
    t0 = time.time()
    RES.mkdir(parents=True, exist_ok=True)
    if not a.window_check:
        extend()
    global BAR_CUT
    BAR_CUT = cut
    L = listings()
    assert L["first"].max() < cut
    pf_map = {r.sym: (None if pd.isna(r.perp_first) else pd.Timestamp(r.perp_first).isoformat()) for r in L.itertuples()}
    pf_file = RES / f"perp_first_{cut:%Y%m%d}.json"
    pf_file.write_text(json.dumps(pf_map))
    os.environ["HL_PFIRST"], os.environ["HL_BAR_CUT"] = str(pf_file), cut.isoformat()
    setup(cut.isoformat())
    coins = sorted(s for s, p in pf_map.items() if p)
    perps = perp_symbols()
    print(f"window entries {a.start} .. {a.end}; bars below {cut:%Y-%m-%d}; {len(L)} spot pairs, {len(coins)} with a perp", flush=True)

    # the version dict beside the YAML must describe the same rules as the YAML
    vj = Path(a.version_json) if a.version_json else path.with_suffix(".version.json")
    v = json.loads(vj.read_text())["v"]
    want, got = dsl.to_spec(v, "x", "x", new_input=True), yaml.safe_load(path.read_text())
    for k in ("short", "long", "exit", "timeframe", "risk"):
        assert want[k] == got[k], f"{vj.name} does not describe {path.name} ({k})"

    d0, d1 = (start - EPOCH).days, (end - EPOCH).days
    span = (end - start).days / 365.25

    def window(t: pd.DataFrame):
        t = t.copy()
        t["day"] = (t["entry_time"].dt.floor("D") - EPOCH).dt.days
        return t[(t["day"] >= d0) & (t["day"] <= d1)], t[t["day"] < d0 - 126]

    t = engine_trades(path, coins, "2017-08-01", f"{cut:%Y-%m-%d}", a.workers)
    oos, ref = window(t)
    oos["halt"] = halt_flags(oos)               # per trade, from the coin's bars up to the entry day (x2 twins share it)
    res = {"file": str(path.relative_to(ROOT)), "sha256": sha, "window": [a.start, a.end], "window_check": a.window_check,
           "universe_coins_with_perp": len(coins)}
    res["primary"] = block(oos, ref, span, perps)
    res["without_halt_reset"] = block(oos[~oos["halt"]], ref, span, perps)
    res["halt_reset_trades"] = int(oos.loc[~oos["x2"], "halt"].sum())
    res["halt_reset_coins"] = sorted(oos.loc[~oos["x2"] & oos["halt"], "symbol"].unique().tolist())
    res["primary"]["exit_reasons"] = oos[~oos["x2"]]["reason"].value_counts().to_dict()
    res["primary"]["mean_bars_held"] = round(float(oos[~oos["x2"]]["bars"].mean()), 1)

    # controls A and B through the same engine path (full history, then the same window)
    ctrl_trades = {}
    for kind in ("A", "B"):
        ct = engine_trades(control_spec(path, kind), coins, "2017-08-01", f"{cut:%Y-%m-%d}", a.workers)
        co, cr = window(ct)
        co["halt"] = halt_flags(co)
        ctrl_trades[kind] = co
        res[f"control_{kind}"] = block(co, cr, span, perps, full=False)
        res[f"control_{kind}_without_halt_reset"] = block(co[~co["halt"]], cr, span, perps, full=False)
    c1 = ctrl_trades["A"][~ctrl_trades["A"]["x2"]]
    e1 = oos[~oos["x2"]]
    res["random_engine_controlA"] = engine_random_checks(e1, c1) if len(e1) and len(c1) else None

    # primary random checks (simulator, seed 1, as in validation) on this loader's own listing panel
    P = Panel(build_panel(L))
    res["random_primary_simulator"] = sim_random_checks(P, v, d0, d1)
    X = P.df
    san = pd.DataFrame({"year": X["time"].dt.year, "flat": X["h"] == X["l"], "zero_px": (X[["o", "h", "l", "c"]] <= 0).any(axis=1)})
    res["bar_sanity_by_year"] = {int(y): {"bars": int(len(g)), "flat": int(g["flat"].sum()), "zero_px": int(g["zero_px"].sum())} for y, g in san.groupby("year")}
    res["seconds"] = round(time.time() - t0)

    tag = "windowcheck" if a.window_check else "look"
    out = RES / f"{path.stem}-{tag}-{a.start}-{a.end}.json"
    out.write_text(json.dumps(res, indent=1, default=str))
    fc = fund_columns(e1, perps)
    pd.concat([e1[["symbol", "entry_time", "exit_time", "side", "entry", "exit", "stop", "r", "reason", "bars"]], oos.loc[e1.index, ["halt"]], fc], axis=1).to_csv(
        RES / f"{path.stem}-{tag}-{a.start}-{a.end}-trades.csv", index=False)
    show = {k: res[k] for k in res if k not in ("bar_sanity_by_year",)}
    for k, val in show.items():
        print(f"{k}: {json.dumps(val, default=str)}")
    if a.window_check and sha == EXPECT_VALIDATION["sha256"] and (a.start, a.end) == ("2022-08-01", "2024-06-30"):
        E = EXPECT_VALIDATION
        got = {"primary_trades": res["primary"]["trades"], "primary_mean_r": round(res["primary"]["mean_r_1x"], 3), "primary_win": res["primary"]["win_pct"],
               "primary_t": round(res["primary"]["t_by_entry_day"], 2), "any_pct": res["random_primary_simulator"]["any_pct"], "same_pct": res["random_primary_simulator"]["same_pct"],
               "nohalt_trades": res["without_halt_reset"]["trades"], "nohalt_mean_r": round(res["without_halt_reset"]["mean_r_1x"], 3),
               "controlA_trades": res["control_A"]["trades"], "controlA_mean_r": round(res["control_A"]["mean_r_1x"], 3)}
        print("REPRODUCTION of the validation numbers:")
        for k in got:
            print(f"  {k:16s} expected {E[k]!s:8s} got {got[k]!s:8s} {'OK' if abs(float(got[k]) - float(E[k])) < 1e-9 else 'DIFF'}")


if __name__ == "__main__":
    main()
