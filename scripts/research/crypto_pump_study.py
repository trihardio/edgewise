"""Crypto pump-and-dump event study on every Binance USDT-M perpetual (2026-11-28). Research only: no orders.
Vault note: "2026-11-28 Crypto pump and dump study". Rules below were fixed BEFORE any result was looked at.

    .venv/bin/python scripts/research/crypto_pump_study.py fetch --cache DIR    # free public REST, ~1 h, resumable
    .venv/bin/python scripts/research/crypto_pump_study.py study --cache DIR --split is    # look 1: in sample only
    .venv/bin/python scripts/research/crypto_pump_study.py study --cache DIR --split oos   # look 2: out of sample, once

DATA     Binance USDT-M perpetuals, contractType PERPETUAL, quote USDT, status TRADING or SETTLING (SETTLING = delisted
         but still in exchangeInfo; its klines are kept). TRADIFI_PERPETUAL (stock/commodity perps) left out. Perps
         delisted and dropped from exchangeInfo are missing: survivorship bias remains, toward survivors.
         1h klines (open, high, low, close, quote volume), real funding from /fapi/v1/fundingRate.
WINDOW   events 2024-11-27 00:00 UTC to 2026-11-27 00:00 UTC (bars from 2024-11-19 for warm-up). Closed bars only.
         A bar with zero volume is treated as missing (a delisted perp prints flat zero-volume bars after delivery;
         fetching stops at its deliveryDate).
SPLIT    in sample = events before 2026-03-16 00:00 UTC (65% of the window) minus a 96 h embargo before the cut (so
         no in-sample trade runs into the out-of-sample period); out of sample = events from the cut.

Per coin, per closed bar t (qv = quote volume of a bar, USDT):
  r1   = close[t] / close[t-1] - 1          r24 = close[t] / close[t-24] - 1
  rvol1  = qv[t] / mean(qv[t-23..t])                       (the live screener's rvol_1h: this hour vs the 24 h average)
  rvol24 = sum(qv[t-23..t]) / (sum(qv[t-191..t-24]) / 7)   (the last day vs the 7 days before it)
  value24 = sum(qv[t-23..t])                                (trailing 24 h traded value; must be >= $1M)
EVENTS (3 variants, no more)
  V1 PUMP24  r24 >= +30% and rvol24 >= 3     a slow pump: up 30% in a day on 3x normal volume
  V2 SPIKE1  r1  >= +10% and rvol1  >= 5     a fast pump: up 10% in one hour on 5x the day's hourly volume
  V3 DROP1   r1  <= -10% and rvol1  >= 5     a fast dump (mirror of V2)
  A coin is "already in an event" for 72 bars after one: no new event of the same variant on that coin until t+73.
ENTRIES (each at a bar's OPEN after the decision bar closed; held h = 4, 24, 72 bars, exit at the close of bar h)
  pumps (V1, V2):  L0 long continuation at open[t+1] · S0 short fade at open[t+1] ·
                   S1 short fade after exhaustion: first bar k in t+1..t+24 with close[k] < low[t]; short at open[k+1]
  dump  (V3):      S0 short continuation at open[t+1] · L0 long rebound at open[t+1] ·
                   L1 long rebound after recovery: first bar k in t+1..t+24 with close[k] > high[t]; long at open[k+1]
COSTS    per side: taker 0.05% + slippage 0.10% (1.00% when value24 at the decision bar is under $5M). Funding: the real
         rate of every settlement with entry < fundingTime <= exit; a long pays it, a short receives it. Net return is
         floored at -100% (the position is gone).
CONTROL  per event, 5 random hours on the same coin in the same split, at least 72 bars from any bar that met any
         variant's raw condition, value24 >= $1M; the same entry rule (triggers included) and costs. Seed 20261128.
INTERVAL bootstrap 95% (percentile, 5,000 resamples) resampling whole UTC event days (events on one day share a market
         move), for the mean net return and for event mean minus control mean.
HELD IS  n >= 100, mean net > 0, its interval above 0, and event minus control interval above 0.
HELD OOS the same on out-of-sample events, judged once, only for cells that held in sample.
LOOKS    27 cells (3 variants x 3 entries x 3 horizons). Each `study` run is logged in looks.json in the cache dir.
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

H = 3_600_000
FETCH_START = int(datetime(2024, 11, 19, tzinfo=UTC).timestamp() * 1000)
START = int(datetime(2024, 11, 27, tzinfo=UTC).timestamp() * 1000)
END = int(datetime(2026, 11, 27, tzinfo=UTC).timestamp() * 1000)
CUT = int(datetime(2026, 3, 16, tzinfo=UTC).timestamp() * 1000)
EMBARGO = 96 * H
HORIZONS = (4, 24, 72)
COOLDOWN = 72
TRIGGER_BARS = 24
MIN_VALUE, THIN_VALUE = 1e6, 5e6
FEE, SLIP, SLIP_THIN = 0.0005, 0.0010, 0.0100
CONTROLS_PER_EVENT, SEED, BOOT = 5, 20261128, 5000
VARIANTS = {"PUMP24": ("L0", "S0", "S1"), "SPIKE1": ("L0", "S0", "S1"), "DROP1": ("S0", "L0", "L1")}
BASE = "https://fapi.binance.com"

# ── fetch ────────────────────────────────────────────────────
_lock = threading.Lock()


def _get(path: str, **params) -> tuple[object, int]:
    url = f"{BASE}{path}?{urllib.parse.urlencode(params)}"
    for attempt in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Edgewise"}), timeout=30) as r:
                return json.load(r), int(r.headers.get("x-mbx-used-weight-1m") or 0)
        except urllib.error.HTTPError as e:
            if e.code in (418, 429):  # rate limited: wait as told, never hammer
                time.sleep(float(e.headers.get("Retry-After") or 60))
            elif e.code >= 500:
                time.sleep(5 * (attempt + 1))
            else:
                raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"gave up on {url}")


def universe(cache: Path) -> list[dict]:
    p = cache / "exchangeInfo.json"
    if not p.exists():
        info, _ = _get("/fapi/v1/exchangeInfo")
        p.write_text(json.dumps(info))
    info = json.loads(p.read_text())
    return [s for s in info["symbols"] if s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT"
            and s.get("status") in ("TRADING", "SETTLING") and s.get("onboardDate", 0) < END
            and s.get("deliveryDate", 4e12) > START]


def fetch_klines(cache: Path, s: dict) -> None:
    out = cache / "klines" / f"{s['symbol']}.parquet"
    if out.exists():
        return
    cur, rows = max(FETCH_START, s.get("onboardDate", 0) // H * H), []
    stop = min(END, int(s.get("deliveryDate", END)) + H)
    while cur < stop:
        k, w = _get("/fapi/v1/klines", symbol=s["symbol"], interval="1h", startTime=cur, endTime=stop - 1, limit=1000)
        if w > 1500:  # half-way past Binance's 2,400 a minute: let the minute roll over
            time.sleep(61 - datetime.now(UTC).second)
        if not k:
            break
        rows += [[r[0], float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])] for r in k]
        cur = k[-1][0] + H
        if len(k) < 1000:
            break
        time.sleep(0.25)
    df = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "qv"]).drop_duplicates("t")
    df.to_parquet(out, index=False)


def fetch_funding(cache: Path, s: dict) -> None:
    out = cache / "funding" / f"{s['symbol']}.parquet"
    if out.exists():
        return
    cur, rows = FETCH_START, []
    while cur < END:
        f, _ = _get("/fapi/v1/fundingRate", symbol=s["symbol"], startTime=cur, endTime=END - 1, limit=1000)
        time.sleep(0.7)  # fundingRate shares 500 requests per 5 minutes per IP: stay near 85 a minute
        if not f:
            break
        rows += [[int(r["fundingTime"]), float(r["fundingRate"])] for r in f]
        cur = int(f[-1]["fundingTime"]) + 1
        if len(f) < 1000:
            break
    pd.DataFrame(rows, columns=["t", "rate"]).drop_duplicates("t").to_parquet(out, index=False)


def fetch(cache: Path) -> None:
    (cache / "klines").mkdir(parents=True, exist_ok=True)
    (cache / "funding").mkdir(parents=True, exist_ok=True)
    syms = universe(cache)
    print(f"{len(syms)} perps ({sum(s['status'] == 'SETTLING' for s in syms)} delisted)", flush=True)

    def funding_all() -> None:
        for i, s in enumerate(syms):
            fetch_funding(cache, s)
            if i % 50 == 0:
                print(f"funding {i}/{len(syms)}", flush=True)

    t = threading.Thread(target=funding_all)
    t.start()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i, _ in enumerate(pool.map(lambda s: fetch_klines(cache, s), syms)):
            if i % 50 == 0:
                print(f"klines {i}/{len(syms)}", flush=True)
    t.join()
    print("done", flush=True)


# ── events and returns ───────────────────────────────────────
def bars(cache: Path, sym: str) -> pd.DataFrame | None:
    p = cache / "klines" / f"{sym}.parquet"
    if not p.exists():
        return None
    df = pd.read_parquet(p)
    if len(df) < 300:
        return None
    df = df.set_index("t").sort_index()
    df = df[df["qv"] > 0]  # no trades in the hour: missing, not a price
    df = df.reindex(np.arange(df.index[0], df.index[-1] + H, H))  # gaps stay NaN: no event, no trade across them
    df = df[df.index + H <= END]  # closed bars only
    qv, c = df["qv"], df["close"]
    mean24 = qv.rolling(24).mean()
    base = qv.rolling(168).sum().shift(24) / 7
    df["r1"], df["r24"] = c / c.shift(1) - 1, c / c.shift(24) - 1
    df["rvol1"] = (qv / mean24).where(mean24 > 0)
    df["rvol24"] = (qv.rolling(24).sum() / base).where(base > 0)
    df["value24"] = qv.rolling(24).sum()
    return df


def raw_masks(df: pd.DataFrame) -> dict[str, np.ndarray]:
    ok = (df["value24"] >= MIN_VALUE).to_numpy() & (df.index >= START) & (df.index < END)
    return {"PUMP24": ok & (df["r24"] >= 0.30).to_numpy() & (df["rvol24"] >= 3).to_numpy(),
            "SPIKE1": ok & (df["r1"] >= 0.10).to_numpy() & (df["rvol1"] >= 5).to_numpy(),
            "DROP1": ok & (df["r1"] <= -0.10).to_numpy() & (df["rvol1"] >= 5).to_numpy()}


def cooldown(mask: np.ndarray) -> list[int]:
    out, last = [], -10**9
    for i in np.flatnonzero(mask):
        if i > last + COOLDOWN:
            out.append(int(i))
            last = i
    return out


def funding_sum(ft: np.ndarray, cs: np.ndarray, a: int, b: int) -> float:
    """Sum of funding rates with a < fundingTime <= b."""
    i, j = np.searchsorted(ft, a, "right"), np.searchsorted(ft, b, "right")
    return float((cs[j - 1] if j else 0.0) - (cs[i - 1] if i else 0.0))


def arrays(df: pd.DataFrame) -> tuple[np.ndarray, ...]:
    return (df["open"].to_numpy(), df["high"].to_numpy(), df["low"].to_numpy(), df["close"].to_numpy(),
            df["value24"].to_numpy(), df.index.to_numpy())


def trades(a: tuple[np.ndarray, ...], i: int, variant: str, ft: np.ndarray, cs: np.ndarray) -> dict[tuple[str, int], tuple]:
    """Net return (and adverse excursion) of every entry x horizon for a decision at bar i."""
    o, hi, lo, c, v24, times = a
    n = len(o)
    out: dict[tuple[str, int], tuple] = {}
    for entry in VARIANTS[variant]:
        k = i
        if entry in ("S1", "L1"):
            k = None
            for j in range(i + 1, min(i + 1 + TRIGGER_BARS, n)):
                if np.isnan(c[j]):
                    break
                if (entry == "S1" and c[j] < lo[i]) or (entry == "L1" and c[j] > hi[i]):
                    k = j
                    break
            if k is None:
                continue
        side = 1 if entry.startswith("L") else -1
        slip = SLIP if v24[k] >= THIN_VALUE else SLIP_THIN
        for h in HORIZONS:
            e, x = k + 1, k + h
            if x >= n or np.isnan(o[e]) or np.isnan(c[x]) or np.isnan(c[e:x + 1]).any():
                continue
            gross = c[x] / o[e] - 1
            f = funding_sum(ft, cs, int(times[e]), int(times[x]) + H)
            net = side * gross - 2 * (FEE + slip) - side * f
            mae = (np.nanmin(lo[e:x + 1]) / o[e] - 1) if side == 1 else -(np.nanmax(hi[e:x + 1]) / o[e] - 1)
            out[(entry, h)] = (max(net, -1.0), min(mae, 0.0), f, slip == SLIP_THIN)
    return out


def split_of(t_ms: int) -> str | None:
    if START <= t_ms < CUT - EMBARGO:
        return "is"
    if CUT <= t_ms < END:
        return "oos"
    return None


def collect(cache: Path) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    recs = []
    syms = sorted(p.stem for p in (cache / "klines").glob("*.parquet"))
    no_funding = 0
    for sym in syms:
        df = bars(cache, sym)
        if df is None:
            continue
        fp = cache / "funding" / f"{sym}.parquet"
        if not fp.exists():
            no_funding += 1
            continue
        fd = pd.read_parquet(fp).sort_values("t")
        ft, cs = fd["t"].to_numpy(), np.cumsum(fd["rate"].to_numpy())
        masks = raw_masks(df)
        arr = arrays(df)
        times = arr[5]
        anyraw = np.zeros(len(df), bool)
        for m in masks.values():
            anyraw |= m
        near = np.convolve(anyraw.astype(int), np.ones(2 * COOLDOWN + 1, int), "same") > 0
        base = ~near & (df["value24"] >= MIN_VALUE).to_numpy()
        elig_split = {"is": np.flatnonzero(base & (times >= START) & (times < CUT - EMBARGO)),
                      "oos": np.flatnonzero(base & (times >= CUT) & (times < END))}
        for variant, mask in masks.items():
            for i in cooldown(mask):
                s = split_of(int(times[i]))
                if s is None:
                    continue
                day = int(times[i] // (24 * H))
                for (entry, h), (net, mae, f, thin) in trades(arr, i, variant, ft, cs).items():
                    recs.append((variant, entry, h, s, "event", sym, int(times[i]), day, net, mae, f, thin))
                pool = elig_split[s]
                if len(pool):
                    for j in rng.choice(pool, size=min(CONTROLS_PER_EVENT, len(pool)), replace=False):
                        for (entry, h), (net, mae, f, thin) in trades(arr, int(j), variant, ft, cs).items():
                            recs.append((variant, entry, h, s, "control", sym, int(times[j]), int(times[j] // (24 * H)),
                                         net, mae, f, thin))
    print(f"coins without a funding file (left out): {no_funding}", file=sys.stderr)
    return pd.DataFrame(recs, columns=["variant", "entry", "h", "split", "kind", "sym", "t", "day", "net", "mae",
                                       "funding", "thin"])


def boot_means(v: np.ndarray, d: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    days, inv = np.unique(d, return_inverse=True)
    sums, cnt = np.bincount(inv, v), np.bincount(inv)
    idx = rng.integers(0, len(days), size=(BOOT, len(days)))
    return sums[idx].sum(1) / cnt[idx].sum(1)


def table(rec: pd.DataFrame, split: str) -> list[dict]:
    rng = np.random.default_rng(SEED)
    rows = []
    for variant, entries in VARIANTS.items():
        for entry in entries:
            for h in HORIZONS:
                sel = (rec.variant == variant) & (rec.entry == entry) & (rec.h == h) & (rec.split == split)
                ev, co = rec[sel & (rec.kind == "event")], rec[sel & (rec.kind == "control")]
                if len(ev) < 2 or len(co) < 2:
                    rows.append({"variant": variant, "entry": entry, "h": h, "n": len(ev)})
                    continue
                be = boot_means(ev.net.to_numpy(), ev.day.to_numpy(), rng)
                bc = boot_means(co.net.to_numpy(), co.day.to_numpy(), rng)
                diff = be - bc
                r = {"variant": variant, "entry": entry, "h": h, "n": len(ev), "coins": ev.sym.nunique(),
                     "mean": ev.net.mean(), "lo": np.percentile(be, 2.5), "hi": np.percentile(be, 97.5),
                     "median": ev.net.median(), "win": (ev.net > 0).mean(), "ctrl": co.net.mean(), "n_ctrl": len(co),
                     "diff": ev.net.mean() - co.net.mean(), "dlo": np.percentile(diff, 2.5),
                     "dhi": np.percentile(diff, 97.5), "mae50": ev.mae.median(), "mae90": ev.mae.quantile(0.1),
                     "funding": ev.funding.mean(), "thin": ev.thin.mean()}
                r["held"] = bool(r["n"] >= 100 and r["mean"] > 0 and r["lo"] > 0 and r["dlo"] > 0)
                rows.append(r)
    return rows


def fmt(rows: list[dict]) -> str:
    p = lambda x: f"{100 * x:+.2f}%"
    lines = [("| variant | entry | h | n | coins | mean net | 95% CI | median | win | control | event-control (95% CI) "
              "| MAE p50 / p90 | funding | thin | held |"), "|" + "---|" * 15]
    for r in rows:
        if "mean" not in r:
            lines.append(f"| {r['variant']} | {r['entry']} | {r['h']} | {r['n']} | | too few | | | | | | | | | |")
            continue
        lines.append(f"| {r['variant']} | {r['entry']} | {r['h']}h | {r['n']} | {r['coins']} | {p(r['mean'])} | "
                     f"{p(r['lo'])} to {p(r['hi'])} | {p(r['median'])} | {100 * r['win']:.0f}% | {p(r['ctrl'])} | "
                     f"{p(r['diff'])} ({p(r['dlo'])} to {p(r['dhi'])}) | {p(r['mae50'])} / {p(r['mae90'])} | "
                     f"{p(r['funding'])} | {100 * r['thin']:.0f}% | {'yes' if r['held'] else 'no'} |")
    return "\n".join(lines)


def study(cache: Path, split: str) -> None:
    rec_path = cache / "records.parquet"
    if rec_path.exists():
        rec = pd.read_parquet(rec_path)
    else:
        rec = collect(cache)
        rec.to_parquet(rec_path, index=False)
    ev = rec[rec.kind == "event"].drop_duplicates(["variant", "sym", "t"])
    print("events by variant and split:", ev.groupby(["variant", "split"]).size().to_dict())
    print(f"coins with any event: {ev.sym.nunique()}")
    rows = table(rec, split)
    looks = cache / "looks.json"
    log = json.loads(looks.read_text()) if looks.exists() else []
    log.append({"at": datetime.now(UTC).isoformat(timespec="seconds"), "split": split, "cells": len(rows),
                "held": [f"{r['variant']} {r['entry']} {r['h']}h" for r in rows if r.get("held")]})
    looks.write_text(json.dumps(log, indent=1))
    (cache / f"table_{split}.json").write_text(json.dumps(rows, indent=1, default=float))
    print(f"## {split.upper()} (look {len(log)})")
    print(fmt(rows))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "study"])
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--split", choices=["is", "oos"], default="is")
    a = ap.parse_args()
    a.cache.mkdir(parents=True, exist_ok=True)
    fetch(a.cache) if a.cmd == "fetch" else study(a.cache, a.split)


if __name__ == "__main__":
    main()
