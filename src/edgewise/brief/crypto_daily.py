"""Crypto next-day forecast: what the UTC daily candle that just closed says about the next one. Rules, no AI.

Made at 00:00 UTC from data closed by then, for the candle that closes 24 hours later. For Bitcoin and for alts (the
hourly forecast's basket, brief/crypto_hourly.py): the chance of a higher close, and the 10% to 90% band of that close
(for Bitcoin also of the candle's high and low).

Rules, periods and pass marks were written before any result: scripts/research/crypto_daily/PREREG.md. The study
(scripts/research/crypto_daily/study.py) and the live forecast share `feature_groups` and `range_features`. A row is
labelled with its candle's OPEN day and holds only what is known when that candle closes. Every window is a fixed
rolling window, so a limited live download gives the same numbers as the full history. The models are fitted by the
study's `fit` step and stored as plain numbers in config/crypto_daily_model.json.gz, so the app needs no scikit-learn.

Measured once on decisions from 2024-01-01 to 2026-11-30 (vault: 2026-12-09 Crypto brief backtest): the direction has
no edge (Bitcoin right 50.4% of 1,065 days against 51.4% for the best simple rule, alts 49.4% against 50.7%), so its
gate failed and no direction is ever called; the 80% bands held 78% to 80%. The chance is still logged and scored, so
the live record can be read later. It never picks or sizes a trade. Each forecast is logged once, before its outcome
is known (LOG).
"""

from __future__ import annotations

import gzip
import json
import os
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from edgewise.brief import crypto_hourly as hourly

MODEL = hourly.ROOT / "config" / "crypto_daily_model.json.gz"
LOG = hourly.ROOT / "data" / "crypto-daily-forecasts.csv"
STABLE_URL = "https://stablecoins.llama.fi/stablecoincharts/all"
DAY = pd.Timedelta(days=1)
DAYS = (1, 2, 3, 5, 7, 14, 30)
# Yahoo symbol -> (name, True for a return, False for a change in level)
MACRO = {"^IXIC": ("ndx", True), "DX-Y.NYB": ("dxy", True), "GC=F": ("gold", True), "^VIX": ("vix", False), "^TNX": ("us10y", False)}
US_FINAL = ("America/New_York", "17:00")  # as brief/predict.py: every US bar dated D is final by then
# Round 12 calibration (scripts/research/brief_r12/crypto_calib_out.txt, the 2024-26 test outputs, look 2): the chance was
# overconfident (expected calibration error 2.1 points for Bitcoin, 5.4 for alts), so the SHOWN chance is pulled to 50% as
# sigmoid(a x logit p); the log keeps the model's own. a = 0.2 is the search's floor: the chance carries almost nothing.
TEMPERATURE = {"btc": 0.2, "alts": 0.31}


# ── features (the study and the live forecast) ──────────────────────────────────────────────────────────────────
def day_bars(b: pd.DataFrame) -> pd.DataFrame:
    """UTC daily candles from 1h candles. A day without all 24 hours is NaN."""
    day = b.index.floor("D")
    g = b.groupby(day)
    d = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(), "close": g["close"].last(),
                      "volume": g["volume"].sum(), "quote_volume": g["quote_volume"].sum(),
                      "taker": (b["taker"] * b["quote_volume"]).groupby(day).sum() / g["quote_volume"].sum()})
    return d.where(g["close"].count() == 24)


def _intraday(r: pd.Series) -> pd.DataFrame:
    """Per UTC day from hourly log returns: realised variance, the day's return and the last 4 hours' return.
    NaN unless all 24 hours are there."""
    day = r.index.floor("D")
    out = pd.DataFrame({"rv": (r**2).groupby(day).sum(), "ret": r.groupby(day).sum(), "late": r.where(r.index.hour >= 20).groupby(day).sum()})
    return out.where(r.groupby(day).count() == 24)


def _at(s: pd.Series, when: pd.DatetimeIndex, idx: pd.DatetimeIndex, tolerance: str) -> pd.Series:
    """The last value of `s` stamped at or before each `when`, none older than `tolerance`."""
    want = pd.DataFrame({"t": when.as_unit("ns")})
    have = pd.DataFrame({"t": s.index.as_unit("ns"), "v": s.to_numpy(float)}).sort_values("t")
    return pd.Series(pd.merge_asof(want, have, on="t", tolerance=pd.Timedelta(tolerance))["v"].to_numpy(), idx)


def _path(r: pd.Series, vol: pd.Series, prefix: str = "") -> dict[str, pd.Series]:
    return {f"{prefix}r{n}": r.rolling(n).sum() / (vol * np.sqrt(n)) for n in DAYS}


def macro_features(px: pd.DataFrame, idx: pd.DatetimeIndex) -> dict[str, pd.Series]:
    """The last US session before each row's close. Row t (closing at t + 1 day, 00:00 UTC) reads bars dated t or
    earlier. A return counts only from a session dated t itself, which closed in the 24 hours before; else it is 0."""
    day, close = idx.tz_localize(None).as_unit("ns"), idx + DAY
    out: dict[str, pd.Series] = {}
    fresh = np.zeros(len(idx), bool)
    for sym, (name, is_return) in MACRO.items():
        s = px[sym].dropna()
        s = s[s > 0]
        dates = s.index.as_unit("ns")
        pos = np.searchsorted(dates.values, day.values, side="right") - 1
        ok, at = pos >= 0, np.clip(pos, 0, None)
        final = (dates + pd.Timedelta(f"{US_FINAL[1]}:00")).tz_localize(US_FINAL[0]).tz_convert("UTC")
        if not (final[at[ok]] <= close[ok]).all():
            raise AssertionError(f"{sym}: a bar that is not final by 00:00 UTC was read")
        same = ok & (dates.values[at] == day.values)
        fresh |= same
        lv = np.log(s)
        step = (lv.diff() if is_return or name == "vix" else s.diff()).to_numpy()
        out[f"m_{name}"] = pd.Series(np.where(same, step[at], 0.0), idx).where(ok)
        if name == "vix":
            out["m_vix_level"] = pd.Series(lv.to_numpy()[at], idx).where(ok)
        if name in ("ndx", "dxy"):
            out[f"m_{name}5"] = pd.Series(lv.diff(5).to_numpy()[at], idx).where(ok)
    out["m_fresh"] = pd.Series(fresh.astype(float), idx)
    return out


def feature_groups(d: pd.DataFrame, b: pd.DataFrame, alts: pd.DataFrame, fund: pd.Series, prem: pd.Series, oi: pd.Series,
                   ls: pd.Series, fng: pd.Series | None = None, stable: pd.Series | None = None, macro: pd.DataFrame | None = None,
                   v_alt: pd.Series | None = None) -> dict[str, dict[str, dict[str, pd.Series]]]:
    """{side: {group: {feature: values}}} for every day of `d` (Bitcoin's UTC daily candles on an unbroken daily index).

    `b`: Bitcoin's 1h candles. `alts`: what `crypto_hourly.basket` returns, hourly. `prem`: hourly premium index.
    `oi`, `ls`: 5-minute open interest and long/short ratio. `fng`: Fear & Greed by UTC day. `stable`: stablecoin supply
    by UTC day. `macro`: Yahoo daily closes (columns of MACRO). `v_alt`: the brief's alts verdict net by day.
    A group whose input is None is left out."""
    from edgewise.brief import crypto as brief  # here, not at the top: crypto imports this module

    idx = d.index
    close = idx + DAY  # when row t is known
    lc = np.log(d["close"])
    r = lc.diff()
    hb = _intraday(np.log(b["close"]).diff()).reindex(idx)
    vol = np.sqrt(hb["rv"].rolling(30).mean())
    rng = (d["high"] - d["low"]).where(lambda x: x > 0)
    month = hb["rv"].rolling(30).mean()
    price = {**_path(r, vol), **{f"sma{n}": (lc - lc.rolling(n).mean()) / vol for n in (20, 50, 200)},
             "rsi": hourly._rsi(lc) - 50, "clv": (2 * d["close"] - d["high"] - d["low"]) / rng, "body": (d["close"] - d["open"]) / rng,
             "hi20": (lc - np.log(d["high"].rolling(20).max())) / vol, "lo20": (lc - np.log(d["low"].rolling(20).min())) / vol,
             "late4": hb["late"] / vol, "vr1": 0.5 * np.log(hb["rv"] / month), "vr7": 0.5 * np.log(hb["rv"].rolling(7).mean() / month)}

    t, lq = d["taker"], np.log(d["quote_volume"].where(d["quote_volume"] > 0))
    vz = lq - lq.rolling(30).mean()
    g: dict[str, dict[str, pd.Series]] = {
        "price": price,
        "flow": {"tk1": t - t.rolling(30).mean(), "tk7": t.rolling(7).mean() - t.rolling(30).mean(), "vz": vz, "vz_r1": vz * price["r1"]}}

    prem = prem.where(prem != 0)  # an exact zero in Binance's premium candles is a missing value (342 hours, most in 2020-21)
    pday = prem.groupby(prem.index.floor("D"))
    p = pday.mean().where(pday.count() >= 20).reindex(idx)
    minute, five = close - pd.Timedelta(minutes=1), close - pd.Timedelta(minutes=5)
    g["funding"] = {"fund": _at(fund, minute, idx, "9h"), "fund7": _at(fund.rolling(21).mean(), minute, idx, "9h"),
                    "prem": p, "prem_d": p - p.rolling(7).mean()}

    o = np.log(_at(oi.where(oi > 0).dropna(), five, idx, "1h"))
    lr = _at(ls.dropna(), five, idx, "1h")
    g["oi"] = {"oi1": o.diff(), "oi7": o.diff(7), "oi1_r1": o.diff() * price["r1"], "ls1": lr.diff(), "ls7": lr.diff(7),
               "ls_d7": lr - lr.rolling(7).mean()}

    ha = _intraday(np.log1p(alts["ret"])).reindex(idx)
    ar, avol, amonth = ha["ret"], np.sqrt(ha["rv"].rolling(30).mean()), ha["rv"].rolling(30).mean()
    aday = alts.groupby(alts.index.floor("D"))
    up = (aday["up"].mean().reindex(idx) - 0.5).where(ha["rv"].notna())
    ap = _path(ar, avol, "a_")
    alp = ar.cumsum()
    rel = ar - r

    bv = brief.verdict(brief.group_votes(brief.btc_checks(d, fund, fng), brief.BTC_GROUPS))
    voting = bv["groups_voting"] >= brief.config()["verdict"]["min_groups"]
    shared: dict[str, dict[str, pd.Series]] = {"verdict": {"v_btc": bv["net"].where(voting).astype(float)}}
    if v_alt is not None:
        shared["verdict"]["v_alt"] = v_alt.reindex(idx)
    if fng is not None:
        f = fng.reindex(idx) / 100
        shared["verdict"] |= {"fng": f - 0.5, "fng_d7": f.diff(7)}
    if stable is not None:
        # the point stamped t is a full day old at the close. A day move over 2% is DefiLlama adding coverage
        # (40 such days in 2020-23, the largest 31%), so each day's move is capped there
        s = np.log(stable.where(stable > 0)).reindex(idx).diff().clip(-0.02, 0.02)
        shared["stable"] = {"st7": s.rolling(7).sum(), "st30": s.rolling(30).sum()}
    if macro is not None:
        shared["macro"] = macro_features(macro, idx)
    shared["time"] = {f"d{k}": pd.Series((close.day_of_week == k).astype(float), idx) for k in range(1, 7)}  # the target candle's weekday

    g_alt = {"price": {**ap, "a_sma20": (alp - alp.rolling(20).mean()) / avol, "a_up": up, "a_up7": up.rolling(7).mean(),
                       "a_spread": aday["spread"].mean().reindex(idx) / (avol / np.sqrt(24)), "a_late4": ha["late"] / avol,
                       "a_vr1": 0.5 * np.log(ha["rv"] / amonth), "a_vr7": 0.5 * np.log(ha["rv"].rolling(7).mean() / amonth)},
             "cross": {**{k: price[k] for k in ("r1", "r7", "sma50", "clv")}, "rel1": rel / vol,
                       "rel7": rel.rolling(7).sum() / (vol * np.sqrt(7)), "rel30": rel.rolling(30).sum() / (vol * np.sqrt(30))},
             **{k: g[k] for k in ("flow", "funding", "oi")}, **shared}
    g["cross"] = {"a_r1": ap["a_r1"], "a_r7": ap["a_r7"], "a_rel1": rel / vol, "a_rel7": rel.rolling(7).sum() / (vol * np.sqrt(7)), "a_up": up}
    return {"btc": {**g, **shared}, "alts": g_alt}


def alt_verdict(d: pd.DataFrame, closes: pd.DataFrame, lists: dict[str, list[str]], fund: pd.Series, fng: pd.Series | None) -> pd.Series:
    """The brief's alts verdict net by day: its own checks (brief/crypto.py) on the perp daily closes of each month's
    list. `closes`: daily closes on `d`'s index, one column per coin."""
    from edgewise.brief import crypto as brief

    cfg = brief.config()
    month = closes.index.strftime("%Y-%m")
    member = pd.DataFrame(False, index=closes.index, columns=closes.columns)
    for m, coins in lists.items():
        member.loc[month == m, [s for s in coins if s in member.columns]] = True
    bv = brief.verdict(brief.group_votes(brief.btc_checks(d, fund, fng, t=cfg["thresholds"]), brief.BTC_GROUPS), cfg["verdict"])
    ac = brief.alt_checks(closes, member, d["close"], brief.verdict_vote(bv["verdict"]), cfg["thresholds"], cfg["alts"]["min_coins"])
    av = brief.verdict(brief.group_votes(ac, brief.ALT_GROUPS), cfg["verdict"])
    return av["net"].where(av["groups_voting"] >= cfg["verdict"]["min_groups"]).astype(float)


def range_features(b: pd.DataFrame, alts: pd.DataFrame) -> dict[str, tuple[pd.DataFrame, pd.Series]]:
    """{side: (inputs of the log volatility regression, each day's realised variance)}; row t is for the candle after t."""
    out = {}
    for side, r in (("btc", np.log(b["close"]).diff()), ("alts", np.log1p(alts["ret"].reindex(b.index)))):
        rv = _intraday(r)["rv"]
        x = pd.DataFrame({f"v{n}": 0.5 * np.log(rv.rolling(n).mean() + 1e-10) for n in (1, 7, 30)})
        nxt = rv.index + DAY
        for k in range(1, 7):
            x[f"d{k}"] = (nxt.day_of_week == k).astype(float)
        out[side] = (x, rv)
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


def chance(m: dict[str, Any], row: np.ndarray) -> float:
    """P(up) for one row of features: a logistic regression on standardised, clipped inputs. A missing input counts
    as average (as brief/predict._z)."""
    z = np.clip(np.nan_to_num((row - np.array(m["mu"])) / np.array(m["sd"])), -5, 5)
    return float(1 / (1 + np.exp(-(z @ np.array(m["w"][:-1]) + m["w"][-1]))))


# ── live inputs (free, no key) ──────────────────────────────────────────────────────────────────────────────────
def live_inputs(end: pd.Timestamp) -> dict[str, Any]:
    """Everything `feature_groups` takes, closed by `end` (00:00 UTC), plus `failed`: coins whose candles did not come."""
    from edgewise.brief import crypto as brief
    from edgewise.brief import predict

    cfg = brief.config()
    # the three small sources first: when one is down, the forecast fails before any Binance request is spent
    fng, macro = brief.fng_series(10), predict.finished(predict.download(refresh=True), end)[list(MACRO)]
    with urllib.request.urlopen(urllib.request.Request(STABLE_URL, headers={"User-Agent": "edgewise"}), timeout=60) as r:
        rows = json.loads(r.read(32 * 2**20))
    if not isinstance(rows, list) or len(rows) < 1000:  # a refusal can come back as HTTP 200
        raise RuntimeError("DefiLlama did not return the stablecoin supply history")
    stable = pd.Series({pd.Timestamp(int(x["date"]), unit="s", tz="UTC"): float((x.get("totalCirculatingUSD") or {}).get("peggedUSD") or 0)
                        for x in rows}).sort_index()

    inp = hourly.live_inputs(end)  # Bitcoin's 1h candles, the hourly basket, funding and the long/short ratio
    d = hourly._waiting("BTCUSDT", "1d", end - cfg["btc"]["history_days"] * DAY, end)
    d = d.reindex(pd.date_range(d.index[0], end - DAY, freq="D"))
    week = end - (hourly.WEEK + 6) * hourly.H
    fund = inp["fund"][inp["fund"].index < end]
    start = end - cfg["alts"]["history_days"] * DAY
    lists = hourly.members(sorted(set(pd.date_range(start, end - DAY, freq="D").strftime("%Y-%m"))))
    coins = sorted({s for v in lists.values() for s in v})

    def close(sym: str) -> pd.Series | None:
        try:
            return hourly._waiting(sym, "1d", start, end)["close"]
        except Exception:  # noqa: BLE001 - one coin must not stop the rest
            return None  # reported by `forecast`

    with ThreadPoolExecutor(4) as ex:
        got = dict(zip(coins, ex.map(close, coins), strict=True))
    closes = pd.DataFrame({s: c for s, c in got.items() if c is not None}).reindex(d.index)
    return {"failed": inp["failed"] + [s for s, c in got.items() if c is None],
            "d": d, "b": inp["b"], "alts": inp["alts"], "fund": fund,
            "prem": hourly.klines("BTCUSDT", "1h", end - 9 * DAY, end, "premiumIndexKlines")["close"],
            "oi": hourly._five_minutes("openInterestHist", "sumOpenInterest", week, end), "ls": inp["ls"], "fng": fng,
            "stable": stable[stable.index < end], "macro": macro, "v_alt": alt_verdict(d, closes, lists, fund, fng)}


# ── the forecast ────────────────────────────────────────────────────────────────────────────────────────────────
def forecast(now: float) -> dict[str, Any]:
    """The forecast made at the last 00:00 UTC before `now`. It is worked out once, by the first call after that
    time, and logged; later calls read the log. Raises when the inputs cannot be had (the next call tries again)."""
    end = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    m, errors = model(), []
    try:
        log = pd.read_csv(LOG)
    except (OSError, pd.errors.EmptyDataError):
        log = pd.DataFrame(columns=LOG_COLS)
    if not (log["as_of"] == int(end.timestamp())).any():
        log, errors = _make(end, now, m, log)
    rows = log[log["as_of"] == int(end.timestamp())]
    record, sides = score_log(log), {}
    for side, sm in m["sides"].items():
        c = rows[rows["side"] == side].set_index("what")
        if c.empty:
            errors.append(f"daily forecast: none for {side} today")
            continue
        raw, passed = float(c.at["close", "p_up"]), sm["gate"] == "passed"
        p = float(1 / (1 + np.exp(-TEMPERATURE.get(side, 1.0) * np.log(raw / (1 - raw)))))
        sides[side] = {"p_up": p, "p_up_model": raw, "call": hourly.call_of(p) if passed else None, "gate": sm["gate"],
                       "note": None if passed else "no measured edge",
                       **{w: [float(np.expm1(v)) * 100 for v in (c.at[w, "lo"], c.at[w, "hi"])] for w in c.index},
                       "test": sm["test"], "record": record.get(side)}
        _conformal(sides[side], side, log, now, errors)
        _standings(sides[side], side, log, end)
    price = rows.loc[rows["side"] == "btc", "price"]
    return {"as_of": end.timestamp(), "target_close": (end + DAY).timestamp(), "made_at": float(rows["made_at"].iloc[0]),
            "price": float(price.iloc[0]) if len(price) else None, "trained_to": m["trained_to"], "sides": sides, "errors": errors}


# ── the live record ─────────────────────────────────────────────────────────────────────────────────────────────
# one row per forecast, band and day; lo, hi and y are log moves from the close at `as_of`; p_up on the close rows only
LOG_COLS = ["as_of", "made_at", "side", "what", "price", "p_up", "lo", "hi", "y"]


def _make(end: pd.Timestamp, now: float, m: dict[str, Any], log: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Work out the forecast for the candle that opens at `end`, add it to the log (the first one is kept, never
    rewritten), fill in the outcomes that are now known and save."""
    inp, errors = live_inputs(end), []
    failed = inp.pop("failed")
    if failed:
        errors.append(f"daily forecast: no candles for {len(failed)} alts ({', '.join(failed[:5])}{'...' if len(failed) > 5 else ''})")
    age = (end - pd.Timestamp(m["trained_to"])).days
    if age > hourly.REFIT_DAYS:
        errors.append(f"the daily forecast was last fitted on data to {m['trained_to'][:10]}, {age} days ago: refit it")
    d, b, alts = inp["d"], inp["b"], inp["alts"]
    us = inp["macro"]["^IXIC"].dropna().index[-1]
    if (end.tz_localize(None) - us).days > 4:  # a long weekend is 4 days: older than that, Yahoo did not answer
        errors.append(f"daily forecast: Yahoo's US closes end {us:%Y-%m-%d}, so the last US session is read as none")
    if d.index[-1] != end - DAY or np.isnan(d["close"].iloc[-1]):
        raise RuntimeError(f"Binance has no closed Bitcoin daily candle for {end - DAY:%Y-%m-%d} yet")
    groups, rng = feature_groups(**inp), range_features(b, alts)
    new = []
    for side, sm in m["sides"].items():
        if side == "alts" and alts["n"].iloc[-24:].min() < hourly.MIN_LIVE:
            errors.append(f"daily forecast: only {int(alts['n'].iloc[-24:].min())} of {hourly.TOP_N} alts had candles, so there is none for alts")
            continue
        x, v = hourly.feature_frame(groups[side])[sm["cols"]].iloc[-1], rng[side][0][sm["range_cols"]].iloc[-1]
        if v.name != end - DAY or not np.isfinite(v.to_numpy(float)).all() or np.isnan(x.iloc[0]):
            errors.append(f"daily forecast: not enough recent candles for {side}")
            continue
        p = chance(sm["direction"], x.to_numpy(float))
        _shadow(end, now, side, p, groups[side], d, errors)
        price = float(d["close"].iloc[-1]) if side == "btc" else np.nan
        new += [[int(end.timestamp()), float(now), side, what, price, p if what == "close" else np.nan,
                 *hourly.band(mm, v.to_numpy(float)), np.nan] for what, mm in sm["range"].items()]
    if not new:
        raise RuntimeError("; ".join(errors) or "no forecast could be made")
    new = pd.DataFrame(new, columns=LOG_COLS)
    log = new if log.empty else pd.concat([log, new], ignore_index=True)
    log = log.drop_duplicates(["as_of", "side", "what"], keep="first").reset_index(drop=True)
    lc = np.log(d["close"])
    out = {("btc", "close"): lc.diff(), ("btc", "high"): np.log(d["high"]) - lc.shift(1), ("btc", "low"): np.log(d["low"]) - lc.shift(1),
           ("alts", "close"): _intraday(np.log1p(alts["ret"]))["ret"]}
    for i in log.index[log["y"].isna()]:
        t = pd.Timestamp(log.at[i, "as_of"], unit="s", tz="UTC")  # the candle that opened at `as_of`
        y = out[log.at[i, "side"], log.at[i, "what"]].get(t, np.nan)
        if t + DAY <= end and np.isfinite(y):
            log.at[i, "y"] = y
    LOG.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=LOG.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        log.to_csv(f, index=False)
    os.replace(tmp, LOG)
    return log, errors


def _shadow(end: pd.Timestamp, now: float, side: str, p: float, groups: dict[str, Any], d: pd.DataFrame, errors: list[str]) -> None:
    """Round 12 (brief/tournament.py): the champion's chance beside the admitted DVOL challenger's, logged once a day."""
    from edgewise.brief import challengers, tournament

    c = tournament.config().get("crypto_1d", {}).get(side) or {}
    probs = {"champion": p}  # the champion is logged even without a challenger, so its live scorecard always runs
    if c.get("admitted"):
        try:
            extra = challengers.dvol_daily(challengers.dvol(end - 45 * DAY, end, "1D"), np.log(d["close"]).diff())
            x = hourly.feature_frame(groups).join(extra)[c["cols"]].iloc[-1].to_numpy(float)
            probs[c["name"]] = challengers.chance(c, x)
        except Exception as e:  # noqa: BLE001 - the forecast and the champion are still logged
            errors.append(f"daily forecast: the {side} challenger was not logged ({type(e).__name__})")
    tournament.record("crypto_1d", side, int(end.timestamp()), probs, now)


def _standings(s: dict[str, Any], side: str, log: pd.DataFrame, end: pd.Timestamp) -> None:
    """The live record of the champion and the challenger; a promoted challenger makes a call (the champion has none)."""
    from edgewise.brief import tournament

    try:
        y = log[(log["side"] == side) & (log["what"] == "close")].set_index("as_of")["y"]
        st = tournament.standings("crypto_1d", side, y)
        s["tournament"], s["model"] = st, "champion"
        mine = tournament.read()
        mine = mine[(mine["family"] == "crypto_1d") & (mine["target"] == side) & (mine["as_of"] == int(end.timestamp()))]
        probs = dict(zip(mine["model"], mine["p_up"], strict=True))
        if st["promoted"] and st["promoted"] in probs:
            p = float(probs[st["promoted"]])
            s.update(p_up=p, call=hourly.call_of(p), model=st["promoted"], note=None)
    except Exception:  # noqa: BLE001 - the forecast still shows without its scorecard
        return


def _conformal(s: dict[str, Any], side: str, log: pd.DataFrame, now: float, errors: list[str]) -> None:
    """Round 12 (brief/conformal.py): each 80% band corrected live from the history state replayed over LOG. The model's
    band stays as `<what>_model`; `bands_live` holds the live share held by the model's band and the adjusted one."""
    from edgewise.brief import conformal

    rec = []
    try:
        for w in ("close", "high", "low"):
            if w not in s:
                continue
            src = log[(log["side"] == side) & (log["what"] == w)]
            band, got = conformal.from_log(f"daily:{side}_{w}", src, 24, now, s[w])
            # shortcut: the day's low cannot sit above its open (about the last close), nor its high below it
            band = [band[0], min(band[1], 0.0)] if w == "low" else [max(band[0], 0.0), band[1]] if w == "high" else band
            if got is not None:
                s[f"{w}_model"], s[w] = s[w], band
                rec.append({"what": w, **{k: got[k] for k in ("n", "q", "model_held", "adjusted_held", "model_ci", "adjusted_ci")}})
    except Exception as e:  # noqa: BLE001 - the model's bands still show
        errors.append(f"daily forecast: the live band correction failed ({type(e).__name__}), so the model's bands show")
    s["bands_live"] = rec


def score_log(log: pd.DataFrame) -> dict[str, Any]:
    """{side: {n, hit_pct, band_pct}} over the forecasts of the close whose outcome is known."""
    out = {}
    done = log[log["y"].notna() & (log["y"] != 0) & (log["what"] == "close")]
    for side, g in done.groupby("side"):
        out[str(side)] = {"n": len(g), "hit_pct": float(((g["p_up"] > 0.5) == (g["y"] > 0)).mean() * 100),
                          "band_pct": float(((g["y"] >= g["lo"]) & (g["y"] <= g["hi"])).mean() * 100)}
    return out
