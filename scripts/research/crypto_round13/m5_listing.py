"""Round 13 W4 family M5: Listing Decay Short with a bounce (sell-limit) entry, against the parent, on 1h perp bars.

Parent (strategies/crypto-listing-decay-short.yaml, D-152): coin 10-24 days past its first Binance spot daily bar, a
down day on the perp's UTC daily bar (close < previous close), at least 6 daily bars; short at the next daily open
(10 bps slippage), stop = entry + max(5-day high - close, 5% of close), target 2R, half off at 1R, stop to break-even
(costs covered) from the bar after +1R, 60-day time stop; one position per coin at a time (engine rule).
Variants V1 / V2: sell limit at signal close x 1.02 / 1.04, live through the 24 hourly bars of the next UTC day; fills
when a 1h high trades 0.1% through it (at the limit, or the open if the bar opened past it; no slippage, taker fee);
stop and target PRICES = the parent's; skipped if the limit is at or past the stop; partial and break-even at the
variant's own 1R; on the fill bar no partial or target (its high came first), its stop side counts.
Costs: taker 0.05% a side, 10 bps slippage on market and stop fills, real funding on the open fraction.

  .venv/bin/python -I scripts/research/crypto_round13/m5_listing.py fetch      # Nov-Dec 2026 bars and funding, recent coins
  .venv/bin/python -I scripts/research/crypto_round13/m5_listing.py dv         # reconcile, design + validation
  .venv/bin/python -I scripts/research/crypto_round13/m5_listing.py holdout    # refused unless looks.json names M5
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_1m as fx  # noqa: E402  (polite HTTP helper, zip reader)
from lib import OUT, SHARED, boot5, day_t, demo_dd, win  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "cache" / "round13_crypto"
GAPFILL = ROOT / "data" / "results" / "research" / "round9" / "crypto-statarb" / "gapfill"
FEE, SLIP = 0.0005, 0.0010
RECENT = pd.Timestamp("2026-07-15", tz="UTC")
DATA_END = pd.Timestamp("2026-12-11", tz="UTC")
VARIANTS = {"V1": 0.02, "V2": 0.04}
H = pd.Timedelta("1h")
SIGNAL_END = [DATA_END]   # dv sets it to the holdout start: no signal at or after it is simulated


# ── data ─────────────────────────────────────────────────────────────────────────────────────────────────────
def spot_start(perp: str) -> pd.Timestamp | None:
    name = perp.removesuffix("USDT")
    bases = [name] + [name.removeprefix(p) for p in ("1000000", "1000", "1M") if name.startswith(p) and len(name) > len(p)][:1]
    for base in bases:
        f = SHARED / "spot_1d" / f"{base}USDT.parquet"
        if f.exists():
            d = pd.read_parquet(f, columns=["close"])
            if len(d):
                return d.index[0].normalize()
    return None


def perp_list() -> list[str]:
    return json.loads((SHARED / "perp_coin_symbols.json").read_text())


def fetch() -> None:
    out = CACHE / "perp_1h_ext"
    out.mkdir(parents=True, exist_ok=True)
    (CACHE / "funding_ext").mkdir(parents=True, exist_ok=True)
    coins = [c for c in perp_list() if (s := spot_start(c)) is not None and s >= RECENT]
    print("recent coins", len(coins), coins, flush=True)
    for c in coins:
        f = out / f"{c}.parquet"
        if f.exists():
            continue
        parts = []
        have = (SHARED / "perp_1h" / f"{c}.parquet").exists()
        months = ["2026-11"] if have else ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]
        for m in months:
            raw = fx.get(f"{fx.CDN}/monthly/klines/{c}/1h/{c}-1h-{m}.zip")
            if raw:
                parts.append(fx.frame(fx.zip_rows(raw)))
            time.sleep(0.2)
        for day in pd.date_range(pd.Timestamp("2026-12-01", tz="UTC"), pd.Timestamp("2026-12-10", tz="UTC")):
            raw = fx.get(f"{fx.CDN}/daily/klines/{c}/1h/{c}-1h-{day:%Y-%m-%d}.zip")
            if raw:
                parts.append(fx.frame(fx.zip_rows(raw)))
            else:
                a = int(day.timestamp() * 1000)
                data = json.loads(fx.get(f"{fx.FAPI}/klines?symbol={c}&interval=1h&startTime={a}&endTime={a + 86_399_999}&limit=30") or b"[]")
                if isinstance(data, list) and data:
                    parts.append(fx.frame([r[:12] for r in data]))
            time.sleep(0.2)
        if parts:
            d = pd.concat(parts)
            d = d[~d.index.duplicated(keep="last")].sort_index()
            d.to_parquet(f)
        start = int(pd.Timestamp("2026-07-01", tz="UTC").timestamp() * 1000)
        data = json.loads(fx.get(f"{fx.FAPI}/fundingRate?symbol={c}&startTime={start}&limit=1000") or b"[]")
        if isinstance(data, list) and data and "fundingRate" in data[0]:
            fr = pd.DataFrame(data)
            fr.index = pd.to_datetime(fr["fundingTime"].astype("int64"), unit="ms", utc=True)
            fr[["fundingRate"]].astype(float).rename(columns={"fundingRate": "rate"}).to_parquet(CACHE / "funding_ext" / f"{c}.parquet")
        print(c, "bars", 0 if not parts else len(d), flush=True)


def bars_1h(c: str) -> pd.DataFrame | None:
    parts = []
    for p in (SHARED / "perp_1h" / f"{c}.parquet", GAPFILL / f"{c}.parquet", CACHE / "perp_1h_ext" / f"{c}.parquet"):
        if p.exists():
            parts.append(pd.read_parquet(p)[["open", "high", "low", "close", "quote_volume"]])
    if not parts:
        return None
    d = pd.concat(parts)
    d = d[~d.index.duplicated(keep="first")].sort_index()
    d = d[(d["quote_volume"] > 0) & (d.index < DATA_END)]
    return d if len(d) else None


def funding(c: str) -> pd.Series:
    parts = []
    for p in (SHARED / "funding" / f"{c}.parquet", SHARED / "funding_archive" / f"{c}.parquet",
              CACHE / "funding_ext" / f"{c}.parquet"):
        if p.exists():
            x = pd.read_parquet(p)
            parts.append(x["rate"] if "rate" in x else x.iloc[:, 0])
    if not parts:
        return pd.Series(dtype=float)
    f = pd.concat(parts).sort_index()
    return f[~f.index.duplicated(keep="first")]


# ── simulation ───────────────────────────────────────────────────────────────────────────────────────────────
def signals(c: str, h1: pd.DataFrame, L: pd.Timestamp) -> pd.DataFrame:
    d = h1.resample("1D").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    age = (d.index - L).days
    hh5 = d["high"].rolling(5).max()
    n = np.arange(1, len(d) + 1)
    sig = (age >= 10) & (age <= 24) & (d["close"] < d["close"].shift(1)) & (n >= 6)
    s = d[sig].copy()
    s["dist"] = np.maximum(hh5[sig] - s["close"], 0.05 * s["close"])
    s["age"] = age[sig]
    s["day"] = s.index
    return s


def walk(h1: pd.DataFrame, fund: pd.Series, i0: int, entry: float, stop: float, target: float, limit_fill: bool,
         k: float = 1.0) -> dict:
    """Short from bar i0 at `entry` (fill already includes slippage). Returns R and details."""
    o, hi, lo, c = (h1[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    t = h1.index
    fee, slip = FEE * k, SLIP * k
    dist = stop - entry
    t_end = t[i0] + pd.Timedelta(days=60)
    qty, realized, best, part_done, st = 1.0, 0.0, entry, False, stop
    cuts = [(t[i0], 1.0)]
    reason, fill_px, j = "end_of_data", c[-1], len(o) - 1
    for i in range(i0, len(o)):
        if i > i0 and t[i] >= t_end:
            reason, fill_px, j = "time_stop", o[i], i
            break
        if i > i0 and (entry - best) / dist >= 1:
            st = min(st, entry * (1 - 2 * fee - 2 * slip))       # break-even, costs covered (engine rule)
        fb = limit_fill and i == i0
        oi = o[i] if i > i0 or not limit_fill else entry
        hit_stop = oi >= st or hi[i] >= st
        if not hit_stop and not fb and not part_done and lo[i] <= entry - dist:
            px = min(entry - dist, oi)
            realized += 0.5 * (entry - px * (1 + slip)) - 0.5 * px * (1 + slip) * fee
            qty, part_done = 0.5, True
            cuts.append((t[i], 0.5))
        if oi >= st and i > i0:
            reason, fill_px, j = "stop_gap", oi, i
            break
        if hi[i] >= st:
            reason, fill_px, j = "stop", st, i
            break
        if not fb and lo[i] <= target:
            reason, fill_px, j = "target", min(target, oi), i
            break
        best = min(best, c[i] if fb else lo[i])
    x = fill_px * (1 + slip)
    pnl = realized + qty * (entry - x) - qty * x * fee - entry * fee
    ts = fund[(fund.index > t[i0]) & (fund.index <= t[j])] if len(fund) else fund
    fr = 0.0
    for when, rate in ts.items():
        frac = [f for (a, f) in cuts if a <= when][-1]
        fr += rate * frac * entry          # short receives when rate > 0
    pnl += fr
    return {"R": pnl / dist, "fundR": fr / dist, "reason": reason, "exit_time": t[j], "entry": entry,
            "stop": stop, "target": target, "rr": (entry - target) / dist}


def run_coin(c: str, mode: str, k: float = 1.0, every_young: bool = False) -> list[dict]:
    """mode 'parent' or a variant id. Sequential (one position or order at a time) unless every_young (control pool:
    every young day independently, up or down)."""
    L = spot_start(c)
    h1 = bars_1h(c)
    if L is None or h1 is None:
        return []
    fund = funding(c)
    if every_young:
        d = h1.resample("1D").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        age = (d.index - L).days
        hh5 = d["high"].rolling(5).max()
        n = np.arange(1, len(d) + 1)
        ok = (age >= 10) & (age <= 24) & (n >= 6)
        sig = d[ok].copy()
        sig["dist"] = np.maximum(hh5[ok] - sig["close"], 0.05 * sig["close"])
        sig["age"], sig["day"] = age[ok], sig.index
    else:
        sig = signals(c, h1, L)
    out, free_at = [], pd.Timestamp("2000-01-01", tz="UTC")
    idx = h1.index
    for s in sig.itertuples():
        nxt = s.day + pd.Timedelta("1D")
        if nxt >= SIGNAL_END[0]:
            break
        if not every_young and nxt <= free_at:
            continue
        i0 = int(idx.searchsorted(nxt))
        if i0 >= len(idx) or idx[i0] != nxt:
            continue                                   # no bar at the next day's open
        p_entry = h1["open"].iloc[i0] * (1 - SLIP * k)
        p_stop, p_tgt = p_entry + s.dist, p_entry - 2 * s.dist
        base = {"sym": c, "signal_day": s.day, "age": int(s.age), "p_entry": p_entry}
        if mode == "parent":
            r = walk(h1, fund, i0, p_entry, p_stop, p_tgt, False, k)
            out.append({**base, **r, "filled": True, "entry_time": idx[i0]})
            free_at = r["exit_time"]
            continue
        lim = s.close * (1 + VARIANTS[mode])
        if lim >= p_stop:
            out.append({**base, "filled": False, "R": 0.0, "why_nf": "limit_past_stop", "entry_time": idx[i0]})
            free_at = nxt + pd.Timedelta("1D") - pd.Timedelta("1s")
            continue
        j = i0
        filled = None
        while j < len(idx) and idx[j] < nxt + pd.Timedelta("1D"):
            if h1["high"].iloc[j] >= lim * 1.001:
                filled = (j, max(lim, h1["open"].iloc[j]))
                break
            j += 1
        if filled is None:
            out.append({**base, "filled": False, "R": 0.0, "why_nf": "no_fill", "entry_time": idx[i0]})
            free_at = nxt + pd.Timedelta("1D") - pd.Timedelta("1s")
            continue
        jf, px = filled
        if px >= p_stop:   # opened past the stop: cancelled
            out.append({**base, "filled": False, "R": 0.0, "why_nf": "gap_past_stop", "entry_time": idx[jf]})
            free_at = nxt + pd.Timedelta("1D") - pd.Timedelta("1s")
            continue
        r = walk(h1, fund, jf, px, p_stop, p_tgt, True, k)
        out.append({**base, **r, "filled": True, "entry_time": idx[jf]})
        free_at = r["exit_time"]
    return out


def paired(c: str, var: str, parent_trades: pd.DataFrame, k: float = 1.0) -> list[dict]:
    """The variant's order for each signal the PARENT took (no occupancy), for the per-signal paired difference."""
    L, h1 = spot_start(c), bars_1h(c)
    if L is None or h1 is None or parent_trades.empty:
        return []
    fund, idx, out = funding(c), h1.index, []
    sig = signals(c, h1, L).set_index("day")
    for p in parent_trades.itertuples():
        s = sig.loc[p.signal_day]
        nxt = p.signal_day + pd.Timedelta("1D")
        i0 = int(idx.searchsorted(nxt))
        p_stop, p_tgt = p.p_entry + s["dist"], p.p_entry - 2 * s["dist"]
        lim = s["close"] * (1 + VARIANTS[var])
        R = 0.0
        if lim < p_stop:
            j = i0
            while j < len(idx) and idx[j] < nxt + pd.Timedelta("1D"):
                if h1["high"].iloc[j] >= lim * 1.001:
                    px = max(lim, h1["open"].iloc[j])
                    if px < p_stop:
                        R = walk(h1, fund, j, px, p_stop, p_tgt, True, k)["R"]
                    break
                j += 1
        out.append({"sym": c, "signal_day": p.signal_day, "entry_time": p.entry_time, "R_parent": p.R, "R_var": R})
    return out


def stats5(t: pd.DataFrame, months: float) -> dict:
    if t.empty:
        return {"n": 0}
    R = t["R"].to_numpy(float)
    w, ls = R[R > 0], R[R <= 0]
    days = t["entry_time"].dt.floor("D")
    top = t.groupby(days)["R"].sum().nlargest(10).index
    topc = t.groupby("sym")["R"].sum().nlargest(3).index
    return {"n": int(len(t)), "days": int(days.nunique()), "coins": int(t["sym"].nunique()),
            "per_month": len(t) / months, "win": float((R > 0).mean()),
            "be_win": float(abs(ls.mean()) / (w.mean() + abs(ls.mean()))) if len(w) and len(ls) else float("nan"),
            "meanR": float(R.mean()), "pf": float(w.sum() / abs(ls.sum())) if ls.sum() < 0 else float("inf"),
            "t": day_t(t), "boot5": boot5(t), "dd": demo_dd(t.assign(exit_time=t.get("exit_time", t["entry_time"]))),
            "noTop10d": float(t.loc[~days.isin(top), "R"].mean()), "noTop3c": float(t.loc[~t["sym"].isin(topc), "R"].mean()),
            "rr": float(t["rr"].mean()) if "rr" in t else float("nan"),
            "by_year": {int(y): [int(n), round(float(m), 3)] for y, n, m in
                        zip(t.groupby(t["entry_time"].dt.year)["R"].size().index, t.groupby(t["entry_time"].dt.year)["R"].size(),
                            t.groupby(t["entry_time"].dt.year)["R"].mean())}}


def window_of(ts: pd.Series) -> pd.Series:
    out = pd.Series("pre", index=ts.index)
    for w in ("design", "validation", "holdout", "forward"):
        a, z = win(w)
        if w == "design":
            a = pd.Timestamp("2019-09-01", tz="UTC")
        out[(ts >= a) & (ts < z)] = w
    return out


def all_runs(modes: list[str], k: float = 1.0) -> dict[str, pd.DataFrame]:
    coins = sorted(set(perp_list()) | {p.stem for p in (CACHE / "perp_1h_ext").glob("*.parquet")})
    res = {m: [] for m in modes}
    for c in coins:
        for m in modes:
            res[m] += run_coin(c, m, k)
    return {m: pd.DataFrame(v) for m, v in res.items()}


def reconcile(parent: pd.DataFrame) -> dict:
    eng = pd.read_parquet(ROOT / "data" / "results" / "research" / "crypto_round11" / "listing_structure"
                          / "trades-design-parent-V07-V08-V09-V10-leak.parquet")
    eng = eng[(eng["job"] == "parent") & (eng["kind"] == "main") & (~eng["x2"].astype(bool))]
    eng = eng.assign(Rreal=eng["r"] + eng["fund_r"], key=eng["symbol"] + eng["entry_time"].dt.strftime("%Y-%m-%d"))
    mine = parent[parent["entry_time"] < pd.Timestamp("2024-07-01", tz="UTC")]
    mine = mine.assign(key=mine["sym"] + mine["entry_time"].dt.strftime("%Y-%m-%d"))
    m = eng.merge(mine, on="key", how="outer", indicator=True)
    both = m[m["_merge"] == "both"]
    return {"engine_trades": int(len(eng)), "mine_trades": int(len(mine)), "matched": int(len(both)),
            "engine_only": int((m["_merge"] == "left_only").sum()), "mine_only": int((m["_merge"] == "right_only").sum()),
            "engine_meanR_real_funding": float(eng["Rreal"].mean()), "mine_meanR": float(mine["R"].mean()),
            "matched_engine_meanR": float(both["Rreal"].mean()), "matched_mine_meanR": float(both["R"].mean()),
            "matched_corr": float(np.corrcoef(both["Rreal"], both["R"])[0, 1]) if len(both) > 2 else float("nan"),
            "matched_abs_gap_median": float((both["Rreal"] - both["R"]).abs().median()),
            "engine_only_sample": m.loc[m["_merge"] == "left_only", "key"].head(8).tolist(),
            "mine_only_sample": m.loc[m["_merge"] == "right_only", "key"].head(8).tolist()}


def dv() -> None:
    SIGNAL_END[0] = win("holdout")[0]
    runs = all_runs(["parent", "V1", "V2"])
    runs2 = all_runs(["parent", "V1", "V2"], k=2.0)
    res = {"reconcile": reconcile(runs["parent"])}
    print("reconcile", res["reconcile"], flush=True)
    hold0 = win("holdout")[0]
    for m, t in runs.items():
        t["win_"] = window_of(t["entry_time"])
        t2 = runs2[m]
        t2["win_"] = window_of(t2["entry_time"])
        for w in ("design", "validation"):
            a = t[(t["win_"] == w)]
            assert (a["entry_time"] < hold0).all()
            f = a[a["filled"]]
            months = (win(w)[1] - (pd.Timestamp("2019-09-01", tz="UTC") if w == "design" else win(w)[0])).days / 30.4375
            st = stats5(f, months)
            st["signals"], st["fill_rate"] = int(len(a)), float(a["filled"].mean()) if len(a) else float("nan")
            st["meanR_per_signal"] = float(a["R"].mean()) if len(a) else float("nan")
            f2 = t2[(t2["win_"] == w) & t2["filled"]]
            st["meanR2"] = float(f2["R"].mean()) if len(f2) else float("nan")
            res[f"{m}:{w}"] = st
            print(m, w, {k_: (round(v, 3) if isinstance(v, float) else v) for k_, v in st.items() if k_ != "by_year"}, flush=True)
        t[t["entry_time"] < hold0].to_parquet(OUT / "trades" / f"m5-{m}-dv.parquet")
    # paired difference on the parent's taken signals
    par = runs["parent"]
    par = par[par["entry_time"] < hold0]
    for v in VARIANTS:
        rows = []
        for c, g in par.groupby("sym"):
            rows += paired(c, v, g)
        p = pd.DataFrame(rows)
        p["d"] = p["R_var"] - p["R_parent"]
        p["win_"] = window_of(p["entry_time"])
        for w in ("design", "validation"):
            a = p[p["win_"] == w].rename(columns={"d": "R"})
            res[f"paired:{v}:{w}"] = {"n": int(len(a)), "meanD": float(a["R"].mean()), "t": day_t(a), "boot5": boot5(a),
                                      "R_var_per_signal": float(a["R_var"].mean()), "R_parent": float(a["R_parent"].mean())}
            print("paired", v, w, res[f"paired:{v}:{w}"], flush=True)
    # finalist per PREREG: higher validation paired difference among variants with design and validation D > 0 and
    # validation mean R a fill > 0 at 2x costs
    ok = [(res[f"paired:{v}:validation"]["meanD"], v) for v in VARIANTS
          if res[f"paired:{v}:design"]["meanD"] > 0 and res[f"paired:{v}:validation"]["meanD"] > 0
          and res[f"{v}:validation"].get("meanR2", -1) > 0]
    res["finalist"] = max(ok)[1] if ok else None
    print("M5 finalist", res["finalist"], flush=True)
    (OUT / "m5_dv.json").write_text(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    (OUT / "trades").mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "dv"
    {"fetch": fetch, "dv": dv}[cmd]()
