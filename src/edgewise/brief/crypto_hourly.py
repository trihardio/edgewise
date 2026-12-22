"""Crypto hourly forecast: what the last closed 1h candle says about the next 4 hours. Rules on free data, no AI.

For Bitcoin and for alts (the equal-weight average of the 50 most traded perps except Bitcoin):
  direction  the chance that the close 1, 2, 3 and 4 hours from now is above this one, from boosted trees. A call is
             made only at 55% or more either way; anything closer is "no clear lean".
  range      the 10% to 90% band of that close and, for Bitcoin, of the highest high and lowest low by then: a log
             volatility regression (last 1, 6, 24 and 168 hours, hour of day, weekday) times the last year's moves.

The study (scripts/research/crypto_hourly_study.py) and the live forecast share `feature_groups` and `range_features`,
so they cannot drift apart. A row is labelled with its candle's OPEN time and holds only what is known when that candle
closes; open interest and the long/short ratio must be 5 minutes old by then. The models are fitted by the study's
`fit` step and stored as plain numbers in config/crypto_hourly_model.json.gz, so the app needs no scikit-learn.
They were tested with a refit every quarter: `forecast` warns when the stored fit is older than that.

Measured once on 2024-01 to 2026-10 (vault: 2026-12-01 Crypto hourly forecast): the range bands hold, and the direction
edge is small (Bitcoin 1h 53.5% against 52.2% for the best simple rule), smaller in 2026 and below trading costs.
It never picks or sizes a trade. Every forecast is logged before its outcome is known and scored afterwards (LOG).
"""

from __future__ import annotations

import gzip
import json
import os
import tempfile
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data import binance_budget, crypto_universe

ROOT = Path(__file__).resolve().parents[3]
MODEL = ROOT / "config" / "crypto_hourly_model.json.gz"
LOG = ROOT / "data" / "crypto-forecasts.csv"
MEMBERS = ROOT / "data" / "cache" / "crypto_hourly_members.json"
FAPI = "https://fapi.binance.com"
H = pd.Timedelta(hours=1)
HORIZONS = (1, 2, 3, 4)
WEEK = 168
WARMUP = 1000      # hours of candles behind a live forecast: the 200-hour average needs a long, settled run
TOP_N, MIN_COINS, MIN_LIVE = 50, 20, 40  # coins in the basket, the fewest for a past hour, and for a live forecast
UP_AT, DOWN_AT = 0.55, 0.45  # a direction is called only at or past these chances (fixed before the test)
REFIT_DAYS = 100   # a quarter and a little: past this the stored fit is older than any the test used


# ── features (the study and the live forecast) ──────────────────────────────────────────────────────────────────
def basket(closes: pd.DataFrame, lists: dict[str, list[str]]) -> pd.DataFrame:
    """Equal-weight hourly return, share of coins up, coin count and spread, each hour from its own month's list."""
    r = closes.pct_change(fill_method=None)
    month = closes.index.strftime("%Y-%m")
    member = pd.DataFrame(False, index=closes.index, columns=closes.columns)
    for m, coins in lists.items():
        member.loc[month == m, [s for s in coins if s in closes.columns]] = True
    r = r.where(member)
    n = r.notna().sum(axis=1)
    ok = n >= MIN_COINS
    return pd.DataFrame({"ret": r.mean(axis=1).where(ok), "up": ((r > 0).sum(axis=1) / n).where(ok), "n": n,
                         "spread": r.std(axis=1).where(ok)})


def _ewvol(r: pd.Series) -> pd.Series:
    return np.sqrt((r**2).ewm(halflife=24, min_periods=WEEK).mean())


def _rsi(c: pd.Series, n: int = 14) -> pd.Series:
    d = c.diff()
    up, dn = d.clip(lower=0).ewm(alpha=1 / n, min_periods=n).mean(), (-d.clip(upper=0)).ewm(alpha=1 / n, min_periods=n).mean()
    return 100 - 100 / (1 + up / dn)


def _path(r: pd.Series, vol: pd.Series, prefix: str = "") -> dict[str, pd.Series]:
    out = {f"{prefix}r{n}": r.rolling(n).sum() / (vol * np.sqrt(n)) for n in (1, 2, 3, 4, 6, 12, 24, 72, 168)}
    lp = r.fillna(0).cumsum()
    for n in (20, 50, 200):
        out[f"{prefix}ema{n}"] = (lp - lp.ewm(span=n, min_periods=n).mean()) / vol
    out[f"{prefix}rsi"] = _rsi(lp) - 50
    return out


def _clock(idx: pd.DatetimeIndex) -> dict[str, pd.Series]:
    nxt = idx + H  # the hour being forecast
    ang = 2 * np.pi * nxt.hour / 24
    return {"sin": pd.Series(np.sin(ang), idx), "cos": pd.Series(np.cos(ang), idx),
            "sin2": pd.Series(np.sin(2 * ang), idx), "cos2": pd.Series(np.cos(2 * ang), idx),
            "weekend": pd.Series((nxt.day_of_week >= 5).astype(float), idx),
            "us_open": pd.Series(nxt.hour.isin([13, 14]).astype(float), idx),
            "pre_funding": pd.Series(nxt.hour.isin([7, 15, 23]).astype(float), idx)}


def at_close(s: pd.Series, idx: pd.DatetimeIndex, lag: pd.Timedelta) -> pd.Series:
    """The last value of `s` stamped at or before each candle's close minus `lag` (none older than 9 hours)."""
    want = pd.DataFrame({"t": (idx + H - lag).as_unit("ns")})
    have = pd.DataFrame({"t": s.index.as_unit("ns"), "v": s.to_numpy(float)}).sort_values("t")
    got = pd.merge_asof(want, have, on="t", tolerance=pd.Timedelta(hours=9))
    return pd.Series(got["v"].to_numpy(), idx)


def feature_groups(b: pd.DataFrame, q15: pd.DataFrame, fund: pd.Series, prem: pd.Series, oi: pd.Series, ls: pd.Series,
                   alts: pd.DataFrame) -> dict[str, dict[str, dict[str, pd.Series]]]:
    """{side: {group: {feature: values}}} for every hour of `b` (Bitcoin's 1h candles on an unbroken hourly index).

    `q15`: Bitcoin's last 15m candle of each hour, labelled with the hour. `prem`: hourly premium index. `oi`, `ls`:
    5-minute open interest and long/short ratio. `alts`: what `basket` returns."""
    idx = b.index
    r = np.log(b["close"]).diff()
    vol = _ewvol(r)
    rng = (b["high"] - b["low"]).where(lambda x: x > 0)
    g: dict[str, dict[str, pd.Series]] = {
        "price": {**_path(r, vol), "clv": (2 * b["close"] - b["high"] - b["low"]) / rng, "body": (b["close"] - b["open"]) / rng}}

    t, lq = b["taker"], np.log(b["quote_volume"].where(b["quote_volume"] > 0))
    vz = lq - lq.rolling(WEEK).mean()
    g["flow"] = {"tk1": t - t.rolling(WEEK).mean(), "tk4": t.rolling(4).mean() - t.rolling(WEEK).mean(),
                 "tk24": t.rolling(24).mean() - t.rolling(WEEK).mean(), "vz": vz, "vz_r1": vz * g["price"]["r1"],
                 "q_r": (np.log(q15["close"] / q15["open"])).reindex(idx) / vol, "q_tk": q15["taker"].reindex(idx) - 0.5}

    minute, five = pd.Timedelta(minutes=1), pd.Timedelta(minutes=5)
    p = prem.reindex(idx)
    g["funding"] = {"fund": at_close(fund, idx, minute), "fund7": at_close(fund.rolling(21).mean(), idx, minute),
                    "prem": p, "prem_d": p - p.rolling(24).mean()}

    o = np.log(at_close(oi.where(oi > 0).dropna(), idx, five))
    lr = at_close(ls.dropna(), idx, five)
    g["oi"] = {"oi1": o.diff(), "oi4": o.diff(4), "oi24": o.diff(24), "oi1_r1": o.diff() * g["price"]["r1"],
               "ls4": lr.diff(4), "ls_z": (lr - lr.rolling(WEEK).mean()) / lr.rolling(WEEK).std()}

    a = alts.reindex(idx)
    ar = np.log1p(a["ret"])
    avol = _ewvol(ar)
    g["time"] = _clock(idx)
    ap = _path(ar, avol, "a_")
    g_alt = {"price": {**ap, "a_up": a["up"] - 0.5, "a_up4": a["up"].rolling(4).mean() - 0.5, "spread": a["spread"] / avol},
             "cross": {**{k: g["price"][k] for k in ("r1", "r2", "r4", "r24", "clv")}, "rel1": (ar - r) / vol},
             **{k: g[k] for k in ("flow", "funding", "oi", "time")}}
    return {"btc": {**g, "cross": {"a_r1": ap["a_r1"], "a_r4": ap["a_r4"], "a_rel1": (ar - r) / vol, "a_up": a["up"] - 0.5}},
            "alts": g_alt}


def feature_frame(groups: dict[str, dict[str, pd.Series]]) -> pd.DataFrame:
    return pd.DataFrame({k: v for grp in groups.values() for k, v in grp.items()}).replace([np.inf, -np.inf], np.nan)


def range_features(b: pd.DataFrame, alts: pd.DataFrame) -> dict[str, tuple[pd.DataFrame, pd.Series]]:
    """{side: (inputs of the log volatility regression, each hour's variance)}."""
    park = np.log(b["high"] / b["low"]) ** 2 / (4 * np.log(2))  # Parkinson: one hour's variance from its range
    ar = np.log1p(alts["ret"].reindex(b.index))
    nxt = b.index + H
    out = {}
    for side, var in (("btc", park), ("alts", ar**2)):
        x = pd.DataFrame({f"v{n}": 0.5 * np.log(var.rolling(n).mean() + 1e-8) for n in (1, 6, 24, WEEK)})
        for k in range(1, 24):
            x[f"h{k}"] = (nxt.hour == k).astype(float)
        for k in range(1, 7):
            x[f"d{k}"] = (nxt.day_of_week == k).astype(float)
        out[side] = (x, var)
    return out


# ── the stored models ───────────────────────────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=1)
def _read_model(path: str, stamp: float) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def model() -> dict[str, Any]:
    if not MODEL.exists():
        raise RuntimeError(f"the fitted model is missing ({MODEL.name}): run the study's `fit` step")
    return _read_model(str(MODEL), MODEL.stat().st_mtime)


def tree_chance(m: dict[str, Any], row: np.ndarray) -> float:
    """P(up) for one row. A node is [feature, threshold, left, right, missing goes left, value]; feature -1 is a leaf."""
    z = m["base"]
    for nodes in m["trees"]:
        n = nodes[0]
        while n[0] >= 0:
            v = row[n[0]]
            n = nodes[n[2] if (n[4] if np.isnan(v) else v <= n[1]) else n[3]]
        z += n[5]
    return float(1 / (1 + np.exp(-z)))


def band(m: dict[str, Any], row: np.ndarray) -> tuple[float, float]:
    """The 10% and 90% log moves for one row of `range_features`."""
    z = (row - np.array(m["mu"])) / np.array(m["sd"])
    scale = float(np.exp(z @ np.array(m["w"][:-1]) + m["w"][-1]))
    return scale * m["q"][0], scale * m["q"][1]


# ── live inputs (Binance USDT-M futures, free, no key, through the shared request budget) ───────────────────────
def _json(path: str, **params: Any) -> Any:
    req = urllib.request.Request(f"{FAPI}{path}?{urllib.parse.urlencode(params)}", headers={"User-Agent": "edgewise"})
    with binance_budget.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def _ms(t: pd.Timestamp) -> int:
    return int(t.timestamp() * 1000)


def klines(sym: str, interval: str, start: pd.Timestamp, end: pd.Timestamp, path: str = "klines") -> pd.DataFrame:
    """Candles that opened in [start, end) AND closed by `end`, oldest first."""
    step = pd.Timedelta(interval)
    rows: list[list[Any]] = []
    at = start
    while at < end:
        need = min(1000, int(np.ceil((end - at) / step)))
        got = _json(f"/fapi/v1/{path}", symbol=sym, interval=interval, startTime=_ms(at), endTime=_ms(end) - 1, limit=need)
        rows += got
        if len(got) < need:
            break
        at = pd.Timestamp(got[-1][0], unit="ms", tz="UTC") + step
    df = pd.DataFrame([r[:11] for r in rows], dtype=float, columns=[
        "t", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "trades", "tb", "tb_quote"])
    df.index = pd.to_datetime(df.pop("t").astype("int64"), unit="ms", utc=True)
    df["taker"] = (df["tb_quote"] / df["quote_volume"].where(df["quote_volume"] > 0)).clip(0, 1)
    df = df[~df.index.duplicated() & (df.index + step <= end)]
    return df[["open", "high", "low", "close", "volume", "quote_volume", "taker"]]


def _waiting(sym: str, *args: Any) -> pd.DataFrame:
    """`klines` that waits for room in the shared request budget. Set inside each worker: `bulk` covers one thread only."""
    with binance_budget.bulk():
        return klines(sym, *args)


def _five_minutes(name: str, field: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.Series:
    """A 5-minute Bitcoin series from Binance's futures statistics (it keeps about 30 days)."""
    out: dict[int, float] = {}
    at, page = start, pd.Timedelta(minutes=5 * 499)
    while at < end:
        to = min(at + page, end)
        for r in _json(f"/futures/data/{name}", symbol="BTCUSDT", period="5m", startTime=_ms(at), endTime=_ms(to), limit=500):
            out[int(r["timestamp"])] = float(r[field])
        at = to
    s = pd.Series(out, dtype=float).sort_index()
    s.index = pd.to_datetime(s.index, unit="ms", utc=True)
    return s


def members(months: list[str]) -> dict[str, list[str]]:
    """{month: its 50 coins}: the most traded perps except Bitcoin over the 30 days before the month began, as in the
    study. Worked out once a month (one candle request per coin) and kept. Coins delisted since are not seen."""
    try:
        have: dict[str, list[str]] = json.loads(MEMBERS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        have = {}
    todo = [m for m in months if m not in have]
    if todo:
        info = _json("/fapi/v1/exchangeInfo")["symbols"]
        coins = [s["symbol"] for s in info if s.get("quoteAsset") == "USDT" and s.get("contractType") == "PERPETUAL"
                 and s.get("status") == "TRADING" and s.get("underlyingType", "COIN") == "COIN"
                 and s["baseAsset"] not in crypto_universe.NOT_COINS and s["symbol"] != "BTCUSDT"]
        first = {m: pd.Timestamp(f"{m}-01", tz="UTC") for m in todo}
        lo, hi = min(first.values()) - pd.Timedelta(days=30), max(first.values())
        with ThreadPoolExecutor(4) as ex:
            days = dict(zip(coins, ex.map(lambda s: _waiting(s, "1d", lo, hi)["quote_volume"], coins), strict=True))
        for m, t in first.items():
            vol = {s: d.loc[(d.index >= t - pd.Timedelta(days=30)) & (d.index < t)] for s, d in days.items()}
            full = {s: float(v.sum()) for s, v in vol.items() if len(v) >= 30}
            have[m] = sorted(full, key=lambda s: -full[s])[:TOP_N]
        MEMBERS.parent.mkdir(parents=True, exist_ok=True)
        MEMBERS.write_text(json.dumps(have), encoding="utf-8")
    return {m: have[m] for m in months}


def live_inputs(end: pd.Timestamp, hours: int = WARMUP) -> dict[str, Any]:
    """Everything `feature_groups` takes, up to the hour that closed at `end`."""
    start = end - hours * H
    idx = pd.date_range(start, end - H, freq="h")
    b = klines("BTCUSDT", "1h", start, end).reindex(idx)
    if np.isnan(b["close"].iloc[-1]):
        raise RuntimeError(f"Binance has no closed Bitcoin candle for the hour to {end:%H:%M} UTC yet")
    q = klines("BTCUSDT", "15m", end - H, end)
    q = q[q.index.minute == 45]
    fund = _json("/fapi/v1/fundingRate", symbol="BTCUSDT", startTime=_ms(end - pd.Timedelta(days=10)), limit=1000)
    week = end - (WEEK + 6) * H
    lists = members(sorted(set(idx.strftime("%Y-%m"))))
    coins = sorted({s for v in lists.values() for s in v})

    def close(sym: str) -> pd.Series | None:
        try:
            return _waiting(sym, "1h", start, end)["close"]
        except Exception:  # noqa: BLE001 - one coin must not stop the rest
            return None  # reported by `forecast`: fewer coins change the alts numbers

    with ThreadPoolExecutor(4) as ex:
        got = dict(zip(coins, ex.map(close, coins), strict=True))
    closes = {s: c for s, c in got.items() if c is not None}
    return {"failed": [s for s, c in got.items() if c is None], "b": b, "q15": q.set_axis(q.index - pd.Timedelta(minutes=45)),
            "fund": pd.Series([float(f["fundingRate"]) for f in fund],
                              pd.to_datetime([int(f["fundingTime"]) for f in fund], unit="ms", utc=True), dtype=float),
            "prem": klines("BTCUSDT", "1h", end - 26 * H, end, "premiumIndexKlines")["close"],
            "oi": _five_minutes("openInterestHist", "sumOpenInterest", end - 26 * H, end),
            "ls": _five_minutes("globalLongShortAccountRatio", "longShortRatio", week, end),
            "alts": basket(pd.DataFrame(closes).reindex(idx), lists)}


# ── the forecast ────────────────────────────────────────────────────────────────────────────────────────────────
def call_of(p: float) -> str | None:
    return "up" if p >= UP_AT else "down" if p <= DOWN_AT else None


def forecast(now: float) -> dict[str, Any]:
    """The forecast from the last hour that closed before `now`. Raises when Bitcoin's newest candle is missing."""
    end = pd.Timestamp(now, unit="s", tz="UTC").floor("h")
    m, inp, errors = model(), live_inputs(end), []
    failed = inp.pop("failed")
    if failed:
        errors.append(f"hourly forecast: no candles for {len(failed)} alts ({', '.join(failed[:5])}{'...' if len(failed) > 5 else ''}), "
                      "so the alts numbers can differ slightly from a full run")
    age = (end - pd.Timestamp(m["trained_to"])).days
    if age > REFIT_DAYS:
        errors.append(f"the hourly forecast was last fitted on data to {m['trained_to'][:10]}, {age} days ago: refit it")
    stale = [name for name, key in (("open interest", "oi"), ("long/short ratio", "ls"))
             if inp[key].empty or inp[key].index[-1] < end - pd.Timedelta(minutes=30)]
    if stale:
        errors.append(f"hourly forecast: {' and '.join(stale)} missing or late, so the trees use their missing-value branch")
    groups, rng = feature_groups(**inp), range_features(inp["b"], inp["alts"])
    b = inp["b"]
    price = float(b["close"].iloc[-1])
    sides: dict[str, Any] = {}
    for side, sm in m["sides"].items():
        if side == "alts" and inp["alts"]["n"].iloc[-1] < MIN_LIVE:
            errors.append(f"hourly forecast: only {int(inp['alts']['n'].iloc[-1])} of {TOP_N} alts had candles, so there is none for alts")
            continue
        row = feature_frame(groups[side])[sm["cols"]].iloc[-1].to_numpy(float)
        vol = rng[side][0][sm["range_cols"]].iloc[-1].to_numpy(float)
        if not np.isfinite(vol).all():
            errors.append(f"hourly forecast: not enough recent candles for {side}")
            continue
        hours = []
        for h in HORIZONS:
            p = tree_chance(sm["direction"][str(h)], row)
            moves = {k: band(sm["range"][f"{k}{h}"], vol) for k in ("close", "high", "low") if f"{k}{h}" in sm["range"]}
            hours.append({"h": h, "p_up": p, "call": call_of(p), "test": sm["test"][str(h)],
                          **{k: [float(np.expm1(v)) * 100 for v in mv] for k, mv in moves.items()}})
        sides[side] = {"hours": hours}
    ret = {"btc": np.log(b["close"]).diff(), "alts": np.log1p(inp["alts"]["ret"])}
    record = _log(end, sides, ret)
    for side, s in sides.items():
        s["record"] = record.get(side)
    try:  # round 12: the logged model bands first, then the live correction on top
        _conformal(end, sides, b)
    except Exception as e:  # noqa: BLE001 - the model's bands still show
        errors.append(f"hourly forecast: the live band correction failed ({type(e).__name__}), so the model's bands show")
    try:  # round 12: the next hour's champion against its shadow challenger, logged and scored live
        _shadow(end, sides, groups, b)
    except Exception as e:  # noqa: BLE001 - the champion's call still shows
        errors.append(f"hourly forecast: the challenger record failed ({type(e).__name__})")
    return {"as_of": end.timestamp(), "price": price, "trained_to": m["trained_to"], "sides": sides, "errors": errors,
            "candles": [[t.timestamp(), *map(float, v)] for t, v in
                        zip(b.index[-24:], b[["open", "high", "low", "close"]].iloc[-24:].to_numpy(), strict=True)]}


# ── the live record ─────────────────────────────────────────────────────────────────────────────────────────────
LOG_COLS = ["as_of", "side", "h", "p_up", "lo", "hi", "y", "made_at"]  # lo, hi and y are log moves from the close at `as_of`


def _now() -> float:
    return pd.Timestamp.now(tz="UTC").timestamp()


def in_time(log: pd.DataFrame) -> pd.DataFrame:
    """The next-hour rows made before their hour closed. A row from before `made_at` was logged is kept: its time is unknown."""
    return log[~(log["made_at"] >= log["as_of"] + 3600)] if "made_at" in log else log


def _log(end: pd.Timestamp, sides: dict[str, Any], ret: dict[str, pd.Series]) -> dict[str, Any]:
    """Add this hour's forecasts (the first one kept, never rewritten), fill in the outcomes that are now known, save,
    and return each side's live score."""
    try:
        log = pd.read_csv(LOG)
    except (OSError, pd.errors.EmptyDataError):
        log = pd.DataFrame(columns=LOG_COLS)
    new = pd.DataFrame([[int(end.timestamp()), side, r["h"], r["p_up"], *np.log1p(np.array(r["close"]) / 100), np.nan, _now()]
                        for side, s in sides.items() for r in s["hours"]], columns=LOG_COLS)
    log = new if log.empty else pd.concat([log, new], ignore_index=True)
    log = log.drop_duplicates(["as_of", "side", "h"], keep="first").reset_index(drop=True)
    for i in log.index[log["y"].isna()]:
        t, h = pd.Timestamp(log.at[i, "as_of"], unit="s", tz="UTC"), int(log.at[i, "h"])
        if t + h * H > end:
            continue
        part = ret[log.at[i, "side"]].reindex(pd.date_range(t, periods=h, freq="h"))  # the candles that opened after `t`
        if part.notna().all():
            log.at[i, "y"] = part.sum()
    LOG.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=LOG.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        log.to_csv(f, index=False)
    os.replace(tmp, LOG)
    return score_log(log)


REACH = ROOT / "data" / "crypto-hourly-reach.csv"  # Bitcoin's high and low bands, which LOG does not keep (round 12)
REACH_COLS = ["as_of", "h", "what", "lo", "hi", "y", "made_at"]  # log moves from the close at `as_of`, as LOG


def _save(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        df.to_csv(f, index=False)
    os.replace(tmp, path)


def _reach(end: pd.Timestamp, sides: dict[str, Any], b: pd.DataFrame) -> pd.DataFrame:
    """Add this hour's Bitcoin high and low bands to REACH (the first row kept), fill the outcomes now known from the
    candles in memory (the last WARMUP hours) and save."""
    try:
        log = pd.read_csv(REACH)
    except (OSError, pd.errors.EmptyDataError):
        log = pd.DataFrame(columns=REACH_COLS)
    new = pd.DataFrame([[int(end.timestamp()), r["h"], w, *np.log1p(np.array(r[w]) / 100), np.nan, _now()]
                        for r in sides.get("btc", {}).get("hours", []) for w in ("high", "low") if w in r], columns=REACH_COLS)
    log = new if log.empty else pd.concat([log, new], ignore_index=True)
    log = log.drop_duplicates(["as_of", "h", "what"], keep="first").reset_index(drop=True)
    for i in log.index[log["y"].isna()]:
        t, h = pd.Timestamp(log.at[i, "as_of"], unit="s", tz="UTC"), int(log.at[i, "h"])
        part, before = b.reindex(pd.date_range(t, periods=h, freq="h")), b["close"].get(t - H, np.nan)
        if t + h * H <= end and part[["high", "low"]].notna().all().all() and np.isfinite(before):
            ext = part["high"].max() if log.at[i, "what"] == "high" else part["low"].min()
            log.at[i, "y"] = np.log(ext / before)
    _save(log, REACH)
    return log


def _conformal(end: pd.Timestamp, sides: dict[str, Any], b: pd.DataFrame) -> None:
    """Round 12 (brief/conformal.py): each 80% band widened after misses and narrowed after hits, from the history
    state replayed over the live logs. The model's own band stays as `close_model` (`high_model`, `low_model`); each
    side gets `bands_live`: per hour ahead, the live share held by the model's close band and by the adjusted one."""
    from edgewise.brief import conformal

    if not conformal.config():
        return
    log, reach, now = pd.read_csv(LOG), _reach(end, sides, b), end.timestamp()
    for side, s in sides.items():
        rec = []
        for r in s["hours"]:
            for w in ("close", "high", "low"):
                if w not in r:
                    continue
                src = log[(log["side"] == side) & (log["h"] == r["h"])] if w == "close" else reach[(reach["what"] == w) & (reach["h"] == r["h"])]
                band, got = conformal.from_log(f"hourly:{side}_{w}{r['h']}", src, r["h"], now, r[w])
                # the highest high cannot sit below the last close, nor the lowest low above it
                band = [band[0], min(band[1], 0.0)] if w == "low" else [max(band[0], 0.0), band[1]] if w == "high" else band
                if got is not None:
                    r[f"{w}_model"], r[w] = r[w], band
                    if w == "close":
                        rec.append({"h": r["h"], **{k: got[k] for k in ("n", "q", "model_held", "adjusted_held", "model_ci", "adjusted_ci")}})
        s["bands_live"] = rec


def _shadow(end: pd.Timestamp, sides: dict[str, Any], groups: dict[str, Any], b: pd.DataFrame) -> None:
    """Round 12 (brief/tournament.py): log the champion's next-hour chance beside each admitted challenger's (DVOL, from
    Deribit), score both on LOG's outcomes and attach `tournament` to each side. A promoted challenger makes the call."""
    from edgewise.brief import challengers, tournament

    cfg, key = tournament.config().get("crypto_1h", {}), int(end.timestamp())
    extra = None
    if any(v.get("admitted") for v in cfg.values()):
        try:
            extra = challengers.dvol_hourly(challengers.dvol(end - 30 * H, end), np.log(b["close"]).diff())
        except Exception:  # noqa: BLE001 - Deribit did not answer: the champion is still logged and scored
            extra = None
    log = pd.read_csv(LOG)
    for side, s in sides.items():
        first, c = s["hours"][0], cfg.get(side) or {}
        probs = {"champion": first["p_up"]}
        if c.get("admitted") and extra is not None:
            x = feature_frame(groups[side]).join(extra)[c["cols"]].iloc[-1].to_numpy(float)
            probs[c["name"]] = challengers.chance(c, x)
        # the champion is logged even without a challenger, so its live scorecard runs on every side
        tournament.record("crypto_1h", side, key, probs, _now())
        y = log[(log["side"] == side) & (log["h"] == 1)].set_index("as_of")["y"]
        st = tournament.standings("crypto_1h", side, y, in_time(tournament.read()))
        name, p = tournament.pick(probs, st)
        if name != "champion":
            first.update(p_up=p, call=call_of(p))
        first["model"], s["tournament"] = name, st


def score_log(log: pd.DataFrame) -> dict[str, Any]:
    """{side: {n, hit_pct, calls, calls_hit_pct, band_pct}} over the 1-hour forecasts whose outcome is known."""
    out = {}
    log = in_time(log)
    done = log[log["y"].notna() & (log["y"] != 0) & (log["h"] == 1)]
    for side, d in done.groupby("side"):
        hit = (d["p_up"] > 0.5) == (d["y"] > 0)
        sure = (d["p_up"] >= UP_AT) | (d["p_up"] <= DOWN_AT)
        out[str(side)] = {"n": len(d), "hit_pct": float(hit.mean() * 100), "calls": int(sure.sum()),
                          "calls_hit_pct": float(hit[sure].mean() * 100) if sure.any() else None,
                          "band_pct": float(((d["y"] >= d["lo"]) & (d["y"] <= d["hi"])).mean() * 100)}
    return out
