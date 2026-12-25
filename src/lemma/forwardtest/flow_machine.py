"""Crypto Flow Machine on paper: a hedged book whose facts and signs are chosen each January from the past only (round 19).

The rule is `scripts/research/round19/flowbook/` (feats.py, a10_blind.py with t above 2, a17_chain.py), copied and not
changed; the reviewer got the same result from his own list of facts.
- 68 facts a coin, on closed UTC days: buying on perps and on spot, funding, premium, open interest, long/short ratios,
  returns, volatility. Each is a percentile rank inside the 100 most traded coins (at least $2M a day, 30+ days old).
- Each 1 January, every fact's own past book since 2020-09 decides whether it is kept (|t| above 2) and with which sign.
- Score = the sum of the signed ranks; a coin without a fact is neutral there. Long the top and short the bottom 10, 20
  and 30% of the top 40, 80 and 100 coins, inverse 30-day volatility, held 5 to 20 days in overlapping daily tranches.
- The layer on top is chosen the same day by the old live book's past Sharpe: nothing, the trend book added, the 15%
  volatility target with the 0.2% trade band, or both.
The picks are in `config/round19/flow_machine.json`, one a year; without one for the year the book stops trading (REPICK).

Prices, funding, open interest and long/short ratios come from flow_v2.py's panel and cache, so the two books share one
download. This module adds hourly bars and premium, spot days and the top traders' position ratio, kept in
`data/cache/flow_machine/`. Costs, funding and the daily rebalance are flow_book.py's, on its own account.
"""

from __future__ import annotations

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import numpy as np
import pandas as pd

from lemma.data import binance_budget
from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import flow_v2 as f
from lemma.screener.crypto import Binance, _get

RULE, FILE = "crypto-flow-machine", "flow_machine.json"
PICKS = bot.ROOT / "config" / "round19" / "flow_machine.json"
REPICK = ".venv/bin/python scripts/research/round19/wire_flow_machine.py pick {year}"
TOPS, QS = (40, 80, 100), (0.1, 0.2, 0.3)
HALT, JUDGE = 20.0, None  # frozen 2026-12-22, before the first trade
# The reviewer's rebuild with the layers the lab's rule picks, which is what trades here. With his own layer picks (trend plus
# volatility target every year) he got 33.0% a year, Sharpe 2.01 and an 11.4% worst fall.
TESTED = {"sharpe": 1.80, "year_pct": 30.7, "max_drawdown_pct": 16.4, "window": "2022-01 to 2026-11"}

CACHE = bot.ROOT / "data" / "cache" / "flow_machine"
SPOT = "https://api.binance.com/api/v3"
DAYS = 199           # daily bars: 120 back, 20 tranches, WARM days and today's open bar; Binance charges the same up to 499
HOURS = ["sf", "hqv", "sf_dn", "qv_dn", "sf_up", "qv_up", "nbuy", "r2", "r3", "r2dn", "absr", "rsf", "sf2", "s_asia", "s_us",
         "sf_asia", "qv_asia", "sf_us", "qv_us", "prem"]


# ── the rule ──
def facts(R: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Every fact of feats.py but `age` (a coin's true age is not in these windows), known at the end of each UTC day."""
    s = lambda k, n: R[k].rolling(n, min_periods=int(n * 0.8)).sum()
    m = lambda x, n: x.rolling(n, min_periods=max(1, int(n * 0.7))).mean()
    c, qv, taker, oi, oiv = R["close"], R["qv"], R["taker"], R["oi"], R["oiv"]
    r = c.pct_change(fill_method=None)
    btc, med = r["BTCUSDT"], qv.rolling(30, min_periods=15).median()
    beta = r.rolling(60, min_periods=30).cov(btc).div(btc.rolling(60, min_periods=30).var(), axis=0)
    resid = r - beta.shift(1).mul(btc, axis=0)
    F = {f"tk{n}": m(taker, n) for n in (1, 3, 7, 14, 28)}
    F |= {f"nf{n}": s("sf", n) / s("hqv", n) for n in (3, 7, 14, 28)}
    F |= {"tk7_own": m(taker, 7) - m(taker, 90), "tk28_own": m(taker, 28) - m(taker, 120)}
    F |= {"nbuy7": s("nbuy", 7), "nbuy28": s("nbuy", 28)}
    F |= {"chase7": s("sf_up", 7) / s("qv_up", 7), "absorb7": s("sf_dn", 7) / s("qv_dn", 7)}
    F |= {"flow_us7": s("sf_us", 7) / s("qv_us", 7), "flow_asia7": s("sf_asia", 7) / s("qv_asia", 7)}
    F["flowcorr14"] = s("rsf", 14) / np.sqrt(s("r2", 14) * s("sf2", 14))
    F |= {f"fu{n}": m(R["fund"], n) for n in (1, 3, 7, 14, 30)}
    F["fu_chg"] = F["fu3"] - F["fu30"]
    F |= {f"pr{n}": m(R["prem"], n) for n in (1, 7, 28)}
    F |= {f"ret{n}": c / c.shift(n) - 1 for n in (1, 3, 7, 14, 30, 90)}
    F |= {"res7": resid.rolling(7, min_periods=7).sum(), "res30": resid.rolling(30, min_periods=25).sum()}
    F["resmom30_8"] = resid.shift(7).rolling(23, min_periods=18).sum()
    F |= {"high90": c / R["high"].rolling(90, min_periods=30).max(), "low90": c / R["low"].rolling(90, min_periods=30).min()}
    span = R["high"] - R["low"]
    F["clv5"] = ((c - R["low"]) / span).where(span > 0).rolling(5, min_periods=4).mean()
    F |= {"vol30": r.rolling(30, min_periods=20).std(), "vol7": np.sqrt(s("r2", 7))}
    F["volchg"] = F["vol7"] / F["vol30"]
    F |= {"ivol30": resid.rolling(30, min_periods=20).std(), "beta60": beta, "max30": r.rolling(30, min_periods=20).max()}
    F |= {"skew14": s("r3", 14) / s("r2", 14) ** 1.5, "downvar14": s("r2dn", 14) / s("r2", 14)}
    F |= {"volshock": np.log(m(qv, 3) / med), "qvtrend": np.log(med / med.shift(60)), "size": med}
    F |= {"impact14": s("absr", 14) / s("hqv", 14), "us_asia30": s("s_us", 30) - s("s_asia", 30)}
    F |= {"oi7": oi / oi.shift(7), "oi30": oi / oi.shift(30), "oi_qv": oiv / med}
    F |= {"flow_oi7": s("sf", 7) / m(oiv, 7), "flow_oi28": s("sf", 28) / m(oiv, 28)}
    F |= {"ls7": m(R["ls"], 7), "ls_chg": R["ls"] / m(R["ls"], 30), "tta7": m(R["tta"], 7), "ttp7": m(R["ttp"], 7)}
    F["smart7"] = np.log(F["ttp7"] / F["ls7"])
    st = (R["spot_buy"] / R["spot_qv"]).where(R["spot_qv"] > 0)
    F |= {"sp7": m(st, 7), "sp28": m(st, 28)}
    F["sp_minus_pp7"] = F["sp7"] - F["tk7"]
    F["sp_share14"] = np.log(m(R["spot_qv"], 14).where(lambda v: v > 0) / m(qv, 14))
    basis = m(c / R["spot_close"], 7)
    F["basis7"] = basis.where((basis - 1).abs() < 0.2)  # 1000X contracts do not match spot units
    return F


def book(F: dict[str, pd.DataFrame], signs: dict[str, int], u: pd.DataFrame, rank: pd.DataFrame, close: pd.DataFrame) -> pd.DataFrame:
    """Target weights on the days of `u` (the top 100 by day). Row d is held from the next 00:00."""
    if gone := sorted(set(signs) - set(F)):
        raise RuntimeError(f"no live source for the picked facts {', '.join(gone)}")
    total = np.zeros(u.shape)
    for k, sign in signs.items():
        x = F[k].reindex(u.index).replace([np.inf, -np.inf], np.nan).where(u)
        total += sign * (x.rank(axis=1, pct=True) - 0.5).fillna(0).to_numpy(np.float32)
    score = pd.DataFrame(total.astype(np.float32).astype(float), u.index, u.columns).where(u)
    inv = (1 / close.pct_change(fill_method=None).rolling(30, min_periods=20).std().clip(lower=0.01)).reindex(u.index)
    day = 0
    for q in QS:
        for top in TOPS:
            S = score.where(rank <= top)
            rk, enough = S.rank(axis=1, pct=True), (S.notna().sum(axis=1) >= fb.MIN_NAMES).astype(float)
            long, short = inv.where(rk > 1 - q), inv.where(rk <= q)
            day = day + (0.5 * long.div(long.sum(axis=1), axis=0).fillna(0)
                         - 0.5 * short.div(short.sum(axis=1), axis=0).fillna(0)).mul(enough, axis=0)
    day = day / 9
    return sum(w * day.rolling(h, min_periods=1).mean() for h, w in f.HOLDS.items())


def pick(year: int) -> dict[str, Any]:
    """That January's facts, signs and layer. A year nobody picked for is an error, not last year's list again."""
    got = json.loads(PICKS.read_text(encoding="utf-8")).get(str(year))
    if got is None:
        raise RuntimeError(f"no facts picked for {year}: run {REPICK.format(year=year)}")
    return got


# ── the extra history, kept on disk ──
def _load(name: str) -> pd.DataFrame:
    p = CACHE / name
    return pd.read_parquet(p) if p.exists() else pd.DataFrame({"sym": [], "day": []})


def _save(d: pd.DataFrame, name: str) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{name}.{os.getpid()}.tmp"
    d.to_parquet(tmp)
    os.replace(tmp, CACHE / name)


def _history(need: pd.DataFrame, name: str, jobs: Any, read: Any, size: int, seconds: float) -> pd.DataFrame:
    """The cached rows of `name` after reading what `need` (day x coin) lacks, newest first and saved as it goes."""
    known, end = _load(name), time.monotonic() + seconds
    have = set(zip(known["sym"], known["day"], strict=True))
    todo = jobs([(s, d) for d, row in need.iloc[::-1].iterrows() for s in need.columns[row] if (s, d) not in have])

    def one(job: Any) -> list[dict[str, Any]]:
        if time.monotonic() > end:
            return []
        try:
            with binance_budget.bulk():  # waits for room instead of taking what the chart and paper fills need
                return read(*job)
        except Exception as e:  # noqa: BLE001 - one coin failing is counted below
            fb.log.warning("flow machine: %s %s not read (%s)", name, job[0], type(e).__name__)
            return []

    with ThreadPoolExecutor(8) as ex:
        while todo and time.monotonic() < end:
            part, todo = todo[:size], todo[size:]
            if rows := [r for got in ex.map(one, part) for r in got]:
                known = pd.concat([known, pd.DataFrame(rows)], ignore_index=True) if len(known) else pd.DataFrame(rows)
                known = known.drop_duplicates(["sym", "day"], keep="first", ignore_index=True)  # as first read
                _save(known, name)
    if todo:
        raise RuntimeError(f"{name}: {len(todo)} reads left, goes on at the next try")
    have = set(zip(known["sym"], known["day"], strict=True))
    for d, row in need.iterrows():
        names = need.columns[row]
        if (n := sum((s, d) in have for s in names)) < fb.MIN_COINS * len(names):
            raise RuntimeError(f"{name} of {d.date()}: only {n} of {len(names)} coins answered")
    return known[known["day"].isin(need.index)]


def by_day(k: pd.DataFrame, prem: pd.Series) -> pd.DataFrame:
    """Daily sums of hourly facts, as build_facts.py made them. `k`: close, qv, buy by hour, from one hour before the first day."""
    r = np.log(k["close"]).diff().clip(-0.5, 0.5)
    share = (k["buy"] / k["qv"].where(k["qv"] > 0)).fillna(0.5)
    qv, sf, h, dn = k["qv"], (2 * share - 1) * k["qv"], k.index.hour, r < 0
    x = {"sf": sf, "hqv": qv, "sf_dn": sf.where(dn), "qv_dn": qv.where(dn), "sf_up": sf.where(~dn), "qv_up": qv.where(~dn),
         "nbuy": (share > 0.5).astype(float), "r2": r**2, "r3": r**3, "r2dn": (r**2).where(dn), "absr": r.abs(), "rsf": r * sf / 1e6,
         "sf2": (sf / 1e6) ** 2, "s_asia": r.where(h < 8), "s_us": r.where(h >= 16), "sf_asia": sf.where(h < 8),
         "qv_asia": qv.where(h < 8), "sf_us": sf.where(h >= 16), "qv_us": qv.where(h >= 16)}
    out = pd.DataFrame(x).groupby(k.index.floor("D")).sum()
    out["prem"] = prem.groupby(prem.index.floor("D")).mean()
    return out[HOURS].astype(np.float32)


def _hours(path: str, sym: str, a: int, b: int) -> pd.DataFrame:
    """Hourly rows from a to b (ms). A range that does not reach its last hour is not out yet."""
    rows: list[list[Any]] = []
    while a < b:
        got = _get(f"{Binance.base}/fapi/v1/{path}", symbol=sym, interval="1h", startTime=a, endTime=b - 1,
                   limit=min(1500, (b - a) // 3_600_000))
        rows += got
        if not got:
            break
        a = got[-1][0] + 3_600_000
    if not rows or rows[-1][0] != b - 3_600_000:
        raise RuntimeError(f"{path} of {sym} is not complete")
    return pd.DataFrame([[float(x) for x in r[:11]] for r in rows], pd.to_datetime([r[0] for r in rows], unit="ms", utc=True))


def _read_hours(sym: str, first: pd.Timestamp, last: pd.Timestamp) -> list[dict[str, Any]]:
    a, b = int(first.timestamp() * 1000), int((last + f.DAY).timestamp() * 1000)
    k = _hours("klines", sym, a - 3_600_000, b)
    d = by_day(pd.DataFrame({"close": k[4], "qv": k[7], "buy": k[10]}), _hours("premiumIndexKlines", sym, a, b)[4])
    return [{"sym": sym, "day": day, **row} for day, row in d[d.index >= first].to_dict("index").items()]


def hourly(need: pd.DataFrame, seconds: float = f.SECONDS) -> pd.DataFrame:
    def jobs(cells: list[tuple[str, pd.Timestamp]]) -> list[tuple[str, pd.Timestamp, pd.Timestamp]]:
        days = pd.DataFrame(cells, columns=["sym", "day"]).groupby("sym", sort=False)["day"].agg(["min", "max"])
        return list(days.itertuples(name=None))

    return _history(need, "hourly.parquet", jobs, _read_hours, 24, seconds)


def _read_top(sym: str, day: pd.Timestamp, today: pd.Timestamp) -> list[dict[str, Any]]:
    """The top traders' long/short ratio by position size, a day's mean, sources and gaps as flow_v2._read_day has them."""
    d = f.archive_rows(sym, day) if day < today - f.DAY else None
    x = None if d is None else pd.to_numeric(d["sum_toptrader_long_short_ratio"], errors="coerce")
    if d is None and day >= today - f.API_DAYS * f.DAY:
        a = int(day.timestamp() * 1000)
        rows = _get(f"{Binance.base}/futures/data/topLongShortPositionRatio", symbol=sym, period="5m", limit=500, startTime=a,
                    endTime=a + 86_400_000 - 1)
        if rows and max(r["timestamp"] for r in rows) < a + 86_100_000:
            raise RuntimeError(f"position ratio of {sym} is not complete yet")
        x = pd.Series([float(r["longShortRatio"]) for r in rows]) if rows else None
    if x is None and day >= today - 3 * f.DAY:
        return []
    return [{"sym": sym, "day": day, "ttp": np.nan if x is None else float(x[x > 0].mean())}]


def top_positions(need: pd.DataFrame, today: pd.Timestamp, seconds: float = f.SECONDS) -> pd.DataFrame:
    return _history(need, "ttp.parquet", lambda cells: [(s, d, today) for s, d in cells], _read_top, 300, seconds)


def daily(names: list[str], today: pd.Timestamp, days: int = DAYS) -> dict[str, pd.DataFrame]:
    """Perp days of the coins in play: every one must answer."""
    raw = fb._many(lambda s: fb._klines(s, days), names)
    if len(raw) < len(names):
        raise RuntimeError(f"daily bars: only {len(raw)} of {len(names)} coins answered")
    col = lambda i: pd.DataFrame({s: pd.Series([float(r[i]) for r in rows], pd.to_datetime([r[0] for r in rows], unit="ms", utc=True))
                                  for s, rows in raw.items()}).sort_index()[lambda x: x.index < today]
    out = {"open": col(1), "high": col(2), "low": col(3), "close": col(4), "qv": col(7)}
    return out | {"taker": col(10) / out["qv"].where(out["qv"] > 0)}


def spot(names: list[str], today: pd.Timestamp, days: int = 99) -> dict[str, pd.DataFrame]:
    """Spot days of the coins that have a spot market, found by the name the research used."""
    listed = {r["symbol"] for r in _get(f"{SPOT}/ticker/price")}
    name = {s: n for s in names for n in (s.replace("1000", "", 1), s.replace("1000000", "", 1), s) if n in listed}
    raw = fb._many(lambda s: _get(f"{SPOT}/klines", symbol=name[s], interval="1d", limit=days), list(name))
    if len(raw) < fb.MIN_COINS * len(name):
        raise RuntimeError(f"spot: only {len(raw)} of {len(name)} coins answered")
    col = lambda i: pd.DataFrame({s: pd.Series([float(r[i]) for r in rows], pd.to_datetime([r[0] for r in rows], unit="ms", utc=True))
                                  for s, rows in raw.items()}).sort_index()[lambda x: x.index < today]
    out = {"spot_close": col(4), "spot_qv": col(7), "spot_buy": col(10)}
    if out["spot_qv"].index[-1] != today - f.DAY:
        raise RuntimeError("yesterday's spot bars are not out yet")
    return out


# ── today's target ──
def raw(now: float, seconds: float = f.SECONDS) -> tuple[dict[str, pd.DataFrame], pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(raw facts by day x coin, the top 100 by day, the volume rank, trend weights), from days closed before today."""
    today = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    D, trend = f.panel(now, seconds)
    close, qv = D["close"], D["qv"]
    rows = close.index[-(f.WARM + max(f.HOLDS)):]
    u = f.universe(close, qv, max(TOPS)) & (D["taker"].rolling(7, min_periods=5).mean().notna())
    u = u.reindex(rows).loc[:, lambda x: x.any()]
    names = sorted({*u.columns, "BTCUSDT"})  # bitcoin prices the market part of every coin's move
    u = u.reindex(columns=names, fill_value=False)
    back = lambda n: (u.reindex(close.index[-(len(rows) + n - 1):], fill_value=False).iloc[::-1]
                      .rolling(n, min_periods=1).max().iloc[::-1] > 0) & close[names].notna().iloc[-(len(rows) + n - 1):]
    R = daily(names, today)
    if R["close"].index[-1] != close.index[-1]:
        raise RuntimeError("yesterday's bars are not out yet")
    fit = lambda d: d.reindex(index=R["close"].index, columns=names)
    for known, keys in ((hourly(back(31), seconds), HOURS), (top_positions(back(8), today, seconds), ["ttp"])):
        R |= {k: fit(known.pivot(index="day", columns="sym", values=k)).astype(float) for k in keys}
    R |= {k: fit(v) for k, v in spot(names, today).items()} | {k: fit(D[k]) for k in f.FACTS}
    R["fund"] = fit(f.funding(close.index[-(len(rows) + 30):], seconds))
    return R, u, qv.rolling(30, min_periods=15).median().rank(axis=1, ascending=False).reindex(index=rows, columns=names), trend


def target(now: float) -> pd.Series:
    """Today's target weights with this year's pick."""
    p = pick(pd.Timestamp(now, unit="s", tz="UTC").year)
    R, u, rank, trend = raw(now)
    w = book(facts(R), p["facts"], u, rank, R["close"]).tail(f.WARM + 1)
    if "trend" in p["layer"]:
        w = w.add(trend, fill_value=0.0)
    if "vt" in p["layer"]:
        close = f.panel(now)[0]["close"]
        w = f.band(f.scaled(w.reindex(columns=close.columns, fill_value=0.0), close).iloc[-1], f.held(fb.prices(), FILE))
    else:
        w = w.iloc[-1]
    return w[w.abs() > 1e-9]


def tick(now: float | None = None) -> None:
    fb.tick(now, FILE, target, JUDGE, HALT)


def status() -> dict[str, Any]:
    return fb.status(FILE, RULE, TESTED) | {"tier": "WIN", "venue": "crypto", "halt_pct": HALT}
