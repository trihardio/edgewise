"""Crypto round 4, part A: can any mix of price, volume, taker, market and funding data pick better trades?

Protocol: vault/30-Research/2026-11-30 Crypto strategies round 4, fewer stop-outs.md. Design data only (before 2025).
A gradient-boosted model per side, trained on earlier years with a gap as long as the holding time, tested on 2022, 2023
and 2024. One position per coin at a time, on the side with the higher prediction. Settings are fixed, never tuned.

scikit-learn is not a project dependency, so it comes from a scratch folder:
  PYTHONPATH=<folder with scikit-learn> .venv/bin/python scripts/research/crypto_round4_model.py check
  PYTHONPATH=... .venv/bin/python scripts/research/crypto_round4_model.py run intraday|swing
"""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_perp_data as perp
import crypto_round4 as r4

OUT = perp.CACHE.parents[1] / "results" / "research" / "crypto_round4"
FEE = 0.0005
# bar for the ATR, hours between decisions, stop in ATR, target in R, longest hold in hours
SHAPES: dict[str, dict[str, Any]] = {
    "intraday": {"tf": "4h", "every": 4, "stop": 2.0, "target": 2.0, "hold": 48},
    "swing": {"tf": "1D", "every": 24, "stop": 2.0, "target": 3.0, "hold": 336},
}
TOP_SHARE = 0.05
TEST_YEARS = (2022, 2023, 2024)


def slip(sym: str) -> float:
    return 0.0002 if sym in ("BTCUSDT", "ETHUSDT") else 0.0010


def hourly(sym: str, end: pd.Timestamp = r4.HOLD) -> pd.DataFrame | None:
    """Closed 1h bars before `end` on a complete hourly index; hours with no trades are NaN."""
    df = perp.load(sym, "1h")
    if df is None:
        return None
    df = df[df.index < end]
    if len(df) < 24 * 40:
        return None
    return df.reindex(pd.date_range(df.index[0], df.index[-1], freq="1h"))


def atr(df: pd.DataFrame, tf: str, n: int = 14) -> pd.Series:
    """Wilder's ATR of `tf` bars, on the hourly bar that closes each one and carried forward (known at that close)."""
    g = df.resample(tf)
    b = pd.DataFrame({"h": g["high"].max(), "l": g["low"].min(), "c": g["close"].last()})
    b = b[g["close"].count() == int(pd.Timedelta(tf) / pd.Timedelta("1h"))]  # a bar missing hours is not a real bar
    pc = b["c"].shift(1)
    tr = pd.concat([b["h"] - b["l"], (b["h"] - pc).abs(), (b["l"] - pc).abs()], axis=1).max(axis=1)
    a = tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    a.index = a.index + pd.Timedelta(tf) - pd.Timedelta("1h")  # the last hourly bar inside the bar
    return a.reindex(df.index, method="ffill", tolerance=pd.Timedelta(tf))


def rsi(c: pd.Series, n: int) -> pd.Series:
    d = c.diff()
    up, dn = (x.ewm(alpha=1 / n, adjust=False, min_periods=n).mean() for x in (d.clip(lower=0), -d.clip(upper=0)))
    return 100 * up / (up + dn)


def features(sym: str, df: pd.DataFrame) -> pd.DataFrame:
    """Everything here uses bars closed by the end of that row's hour, and funding settled by its open."""
    c, h, lo, qv, tk = (df[k] for k in ("close", "high", "low", "quote_volume", "taker"))
    a4 = atr(df, "4h")
    r1 = np.log(c).diff()
    sd = r1.rolling(720, min_periods=240).std()
    f: dict[str, Any] = {}
    for n in (4, 12, 24, 72, 168, 720):
        f[f"r{n}"] = np.log(c / c.shift(n)) / (sd * np.sqrt(n))
    for n in (48, 480):
        hi, low = h.rolling(n, min_periods=n // 2).max(), lo.rolling(n, min_periods=n // 2).min()
        f[f"pos{n}"] = (c - low) / (hi - low).where(hi > low)
    for n in (80, 200, 800):
        f[f"ema{n}"] = (c - c.ewm(span=n, adjust=False, min_periods=n // 2).mean()) / a4
    f["atr_pct"] = a4 / c
    f["vol_ratio"] = r1.rolling(24).std() / sd
    f["rsi14"], f["rsi56"] = rsi(c, 14), rsi(c, 56)
    f["qv_day"] = qv.rolling(24, min_periods=12).mean() / qv.rolling(720, min_periods=240).mean()
    f["qv_4h"] = qv.rolling(4, min_periods=2).mean() / qv.rolling(168, min_periods=84).mean()
    m, s = tk.rolling(168, min_periods=84).mean(), tk.rolling(168, min_periods=84).std()
    f["taker4"], f["taker24"] = (tk.rolling(4).mean() - m) / s, (tk.rolling(24, min_periods=12).mean() - m) / s
    h4, l4 = h.rolling(4).max(), lo.rolling(4).min()
    f["loc4"] = (c - l4) / (h4 - l4).where(h4 > l4)
    paid = pd.Series(r4.funding_hourly(sym, df.index)[0], index=df.index)
    f["fund"] = paid.rolling(24, min_periods=24).sum()  # a total: some coins settle every 4 hours, others every 8
    f["fund72"] = paid.rolling(72, min_periods=72).sum()
    f["raw24"] = np.log(c / c.shift(24))
    f["above200"] = (c > c.ewm(span=200, adjust=False, min_periods=100).mean()).where(c.notna()).astype(float)
    return pd.DataFrame(f, index=df.index).astype("float32")


def outcomes(df: pd.DataFrame, at: np.ndarray, dist: np.ndarray, shape: dict[str, Any], sl: float,
             fund: np.ndarray) -> dict[str, np.ndarray]:
    """Net R of a long and a short entered at the open after each bar in `at`, at 1x and 2x costs. A bar that touches the
    stop and the target is a stop; a gap through the stop fills at the open. A coin that stops trading exits at its last
    close. Where funding is missing both sides pay the floor."""
    o, h, lo, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    n, hold = len(df), int(shape["hold"])
    pad = np.full(hold, np.nan)
    win = {k: np.lib.stride_tricks.sliding_window_view(np.concatenate([x, pad]), hold)
           for k, x in (("o", o), ("h", h), ("l", lo), ("c", c))}
    e = at + 1
    entry = o[e]
    wo, wh, wl, wc = (win[k][e] for k in "ohlc")
    miss = np.isnan(fund)
    paid, floor = np.cumsum(np.where(miss, 0.0, fund)), np.cumsum(np.where(miss, r4.FLOOR_8H / 8, 0.0))
    seen = ~np.isnan(wc)
    last = hold - 1 - np.argmax(seen[:, ::-1], axis=1)  # the last bar that traded inside the holding time
    rows = np.arange(len(e))
    out: dict[str, np.ndarray] = {}
    for name, d in (("long", 1), ("short", -1)):
        stop, target = entry - d * dist, entry + d * shape["target"] * dist
        bad = (wl <= stop[:, None]) if d == 1 else (wh >= stop[:, None])
        good = (wh >= target[:, None]) if d == 1 else (wl <= target[:, None])
        never = hold + 1
        js = np.where(bad.any(axis=1), bad.argmax(axis=1), never)
        jt = np.where(good.any(axis=1), good.argmax(axis=1), never)
        stopped, won = (js <= jt) & (js < never), jt < js
        j = np.where(stopped, js, np.where(won, jt, last))
        gap = wo[rows, j]
        at_stop = np.where(d * gap < d * stop, gap, stop)
        px = np.where(stopped, at_stop, np.where(won, target, wc[rows, j]))
        x = np.minimum(e + j, n - 1)
        carry = d * (paid[x] - paid[e]) + (floor[x] - floor[e])
        cost = FEE * (1 + px / entry) + sl + np.where(won, 0.0, sl * px / entry)
        gross = d * (px / entry - 1)
        risk = dist / entry
        for k, tag in ((1, ""), (2, "_x2")):
            out[name + tag] = ((gross - k * cost - carry - (k - 1) * np.abs(carry)) / risk).astype("float32")
        out[name + "_stop"], out[name + "_bars"] = stopped, (j + 1).astype("int16")
    return out


def coin_rows(args: tuple[str, list[str], str]) -> pd.DataFrame | None:
    sym, months, kind = args
    shape = SHAPES[kind]
    df = hourly(sym)
    if df is None:
        return None
    f, a = features(sym, df), atr(df, shape["tf"]).to_numpy(float)
    paid, _ = r4.funding_hourly(sym, df.index)
    close = df.index + pd.Timedelta("1h")  # when the bar's close is known, which is also the entry time
    ok = (close.hour % shape["every"] == 0) & close.strftime("%Y-%m").isin(months)
    ok &= close <= r4.HOLD - pd.Timedelta(hours=shape["hold"])  # no outcome may use a holdout price
    op = df["open"].to_numpy(float)
    nxt = np.append(op[1:], np.nan)
    dist = shape["stop"] * a
    ok &= np.isfinite(nxt) & np.isfinite(dist) & (dist > 0) & (dist < 0.5 * nxt) & f["r168"].notna().to_numpy()
    at = np.flatnonzero(ok)
    if not len(at):
        return None
    out = f.iloc[at].reset_index(drop=True)
    for k, v in outcomes(df, at, dist[at], shape, slip(sym), paid).items():
        out[k] = v
    out["time"], out["coin"] = close[at], sym
    return out


def panel(kind: str) -> pd.DataFrame:
    jobs = [(c, m, kind) for c, m in sorted(r4.coins("2025").items())]
    with ProcessPoolExecutor(3) as ex:
        parts = [p for p in ex.map(coin_rows, jobs, chunksize=4) if p is not None]
    p = pd.concat(parts, ignore_index=True)
    p["coin"] = p["coin"].astype("category")
    g = p.groupby("time")
    for k in ("raw24", "r168", "r720", "fund", "atr_pct"):
        p[f"rank_{k}"] = g[k].rank(pct=True).astype("float32")
    p["breadth24"] = g["raw24"].transform(lambda x: (x > 0).mean()).astype("float32")
    p["breadth200"] = g["above200"].transform("mean").astype("float32")
    p["disp24"] = g["raw24"].transform("std").astype("float32")
    p["mean24"] = g["raw24"].transform("mean").astype("float32")
    p["mean_fund"] = g["fund"].transform("mean").astype("float32")
    btc = hourly("BTCUSDT")
    assert btc is not None
    b = features("BTCUSDT", btc)[["r4", "r24", "r168", "r720", "atr_pct", "vol_ratio"]].add_prefix("btc_")
    b["btc_sma200"] = (btc["close"] / btc["close"].rolling(4800, min_periods=4800).mean() - 1).astype("float32")
    b.index = b.index + pd.Timedelta("1h")
    p = p.join(b, on="time")
    p["hour"], p["dow"] = p["time"].dt.hour.astype("float32"), p["time"].dt.dayofweek.astype("float32")
    return p


LABELS = [s + t for s in ("long", "short") for t in ("", "_x2", "_stop", "_bars")]


def stats(x: pd.DataFrame, years: float) -> dict[str, Any]:
    """Figures for picked trades (columns r, r2, stop, time). `t` groups trades by day: trades opened together are not
    independent."""
    if len(x) < 2:
        return {"n": len(x)}
    r = x["r"].to_numpy(float)
    w, los = r[r > 0], r[r <= 0]
    be = -los.mean() / (w.mean() - los.mean()) if len(w) and len(los) else float("nan")
    day = x.groupby(x["time"].dt.floor("D"))["r"].agg(["sum", "count"])
    dev = day["sum"] - r.mean() * day["count"]
    se = float(np.sqrt((dev ** 2).sum())) / len(r)
    return {"n": len(r), "per_year": round(len(r) / years), "r": round(float(r.mean()), 3),
            "r_x2": round(float(x["r2"].mean()), 3), "win": round(100 * len(w) / len(r), 1),
            "breakeven_win": round(100 * float(be), 1), "full_stops": round(100 * float(x["stop"].mean()), 1),
            "t_by_day": round(float(r.mean()) / se, 2) if se > 0 else None, "days": len(day)}


def one_at_a_time(x: pd.DataFrame) -> pd.DataFrame:
    """Keep a pick only when the coin has no earlier pick still open."""
    keep, free = [], {}
    for i, t, c, b in zip(x.index, x["time"], x["coin"], x["bars"], strict=True):
        if t >= free.get(c, t):
            keep.append(i)
            free[c] = t + pd.Timedelta(hours=int(b))
    return x.loc[keep]


def run(kind: str) -> None:
    from sklearn.ensemble import HistGradientBoostingRegressor
    t0 = time.time()
    p = panel(kind).sort_values(["time", "coin"], ignore_index=True)
    cols = [c for c in p.columns if c not in {*LABELS, "time", "coin", "raw24", "above200"}]
    hold = pd.Timedelta(hours=SHAPES[kind]["hold"])
    res: dict[str, Any] = {"kind": kind, "shape": SHAPES[kind], "rows": len(p), "coins": int(p["coin"].nunique()),
                           "features": cols, "years": {}}
    print(f"{kind}: {len(p)} rows, {res['coins']} coins, {len(cols)} features, {time.time() - t0:.0f}s", flush=True)
    for y in TEST_YEARS:
        lo, hi = pd.Timestamp(f"{y}-01-01", tz="UTC"), pd.Timestamp(f"{y + 1}-01-01", tz="UTC")
        tr, te = p[p["time"] < lo - hold], p[(p["time"] >= lo) & (p["time"] < hi)]
        pred, cut, fit = {}, {}, {}
        for s in ("long", "short"):
            m = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=31,
                                              min_samples_leaf=2000 if kind == "intraday" else 300,
                                              l2_regularization=1.0, early_stopping=False, random_state=0)
            m.fit(tr[cols], tr[s].clip(-3, 5))
            cut[s] = float(np.quantile(m.predict(tr[cols]), 1 - TOP_SHARE))
            pred[s] = m.predict(te[cols])
            fit[s] = round(float(pd.Series(pred[s]).corr(te[s].reset_index(drop=True), method="spearman")), 4)
        year: dict[str, Any] = {"train_rows": len(tr), "test_rows": len(te), "rank_corr": fit}
        for s in ("long", "short"):
            year[f"all_{s}"] = stats(te.assign(r=te[s], r2=te[f"{s}_x2"], stop=te[f"{s}_stop"]), 1)
        edge = {s: pred[s] - cut[s] for s in pred}
        side = np.where(edge["long"] >= edge["short"], "long", "short")
        hit = np.maximum(edge["long"], edge["short"]) >= 0
        x = te[hit]
        is_long = side[hit] == "long"
        pick = pd.DataFrame({"time": x["time"], "coin": x["coin"], "side": side[hit]}, index=x.index)
        for out, tag in (("r", ""), ("r2", "_x2"), ("stop", "_stop"), ("bars", "_bars")):
            pick[out] = np.where(is_long, x[f"long{tag}"], x[f"short{tag}"])
        pick = one_at_a_time(pick)
        year["picks"] = stats(pick, 1)
        for s in ("long", "short"):
            year[f"picks_{s}"] = stats(pick[pick["side"] == s], 1)
        res["years"][y] = year
        print(json.dumps({y: year}), flush=True)
    got = [res["years"][y]["picks"] for y in TEST_YEARS]
    res["passes"] = all(g.get("n", 0) >= 100 and g["r"] >= 0.10 and g["r_x2"] > 0 for g in got)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"model_{kind}.json").write_text(json.dumps(res, indent=1))
    print(f"passes: {res['passes']}  ({time.time() - t0:.0f}s)")


def check() -> None:
    """Features at a time must not change when later bars are removed, and outcomes must match hand-worked paths."""
    for sym in ("ETHUSDT", "DOGEUSDT"):
        cut = pd.Timestamp("2023-05-17 08:00", tz="UTC")
        full, part = hourly(sym), hourly(sym, cut)
        assert full is not None and part is not None
        a, b = features(sym, full).loc[: cut - pd.Timedelta("1h")], features(sym, part)
        pd.testing.assert_frame_equal(a, b, check_exact=False, rtol=1e-4, atol=1e-5, check_freq=False)
        for tf in ("4h", "1D"):
            x, z = atr(full, tf).loc[: cut - pd.Timedelta("1h")], atr(part, tf)
            pd.testing.assert_series_equal(x, z, check_freq=False)
    idx = pd.date_range("2024-01-01", periods=6, freq="1h", tz="UTC")
    shape = {"hold": 3, "target": 2.0}
    sl, free = 0.001, np.zeros(6)

    def one(o: list[float], h: list[float], lo: list[float], c: list[float], fund: np.ndarray = free) -> dict[str, Any]:
        df = pd.DataFrame({"open": o, "high": h, "low": lo, "close": c}, index=idx)
        return {k: v[0] for k, v in outcomes(df, np.array([0]), np.array([5.0]), shape, sl, fund).items()}

    flat = [100.0] * 6
    # the target (110) trades in the second bar: a long makes 2R less its costs, a short is stopped at 105
    x = one(flat, [100, 101, 111, 100, 100, 100], flat, flat)
    assert abs(x["long"] - (0.10 - FEE * 2.1 - sl) / 0.05) < 1e-4 and not x["long_stop"] and x["long_bars"] == 2
    assert x["short_stop"] and abs(x["short"] - (-0.05 - FEE * 2.05 - sl - sl * 1.05) / 0.05) < 1e-4
    # one bar touches both: it counts as a stop for both sides
    x = one(flat, [100, 111, 100, 100, 100, 100], [100, 89, 100, 100, 100, 100], flat)
    assert x["long_stop"] and x["short_stop"]
    # a gap through the long's stop fills at the open (90), worse than the stop (95)
    x = one([100, 100, 90, 90, 90, 90], [100, 100, 91, 91, 91, 91], [100, 99, 89, 89, 89, 89], [100, 100, 90, 90, 90, 90])
    assert x["long_stop"] and abs(x["long"] - (-0.10 - FEE * 1.9 - sl - sl * 0.9) / 0.05) < 1e-4
    # the time limit (3 bars): out at the third bar's close; a positive rate is paid by the long, received by the short
    fund = np.array([0, 0, 0.001, 0, 0.5, 0])
    x = one(flat, flat, flat, [100, 100, 100, 102, 100, 100], fund)
    assert abs(x["long"] - (0.02 - 0.001 - FEE * 2.02 - sl - sl * 1.02) / 0.05) < 1e-4 and x["long_bars"] == 3
    assert abs(x["short"] - (-0.02 + 0.001 - FEE * 2.02 - sl - sl * 1.02) / 0.05) < 1e-4
    # the coin stops trading after the second bar of the trade: out at its last close
    nan = float("nan")
    x = one([100, 100, 100, nan, nan, nan], [100, 100, 100, nan, nan, nan], [100, 100, 98, nan, nan, nan],
            [100, 100, 98, nan, nan, nan])
    assert abs(x["short"] - (0.02 - FEE * 1.98 - sl - sl * 0.98) / 0.05) < 1e-4 and x["short_bars"] == 2
    print("ok: features and ATR do not change when later bars are removed, and 5 hand-worked paths match")


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    elif len(sys.argv) == 3 and sys.argv[1] == "run" and sys.argv[2] in SHAPES:
        run(sys.argv[2])
    else:
        raise SystemExit(__doc__)
