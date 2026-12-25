"""Crypto Flow Book v2 on paper: the average of a whole grid of flow books, plus the trend book (round 19 flowbook lab).

The rule is `scripts/research/round19/flowbook/` (v2.py, core.py, feats.py), copied and not changed; the reviewer rebuilt
it and it held. This is the FIXED average of all cells: the yearly cell chooser added nothing (review_flowbook/report.md).
- Four groups of facts, on closed UTC days, ranked inside the 40, 80 and 150 most traded coins (at least $2M a day, 30+
  days old): taker buying, funding, buying against open interest, and fading the crowd (long/short ratios, open interest).
- Seven sums of those groups, long the top and short the bottom 10, 20 and 30%, inverse 30-day volatility, held 5 to 20
  days in overlapping daily tranches. All averaged, then the weights of trend_book.py added.
- Scaled to 15% yearly volatility, measured on today's weights over 60 days, at most 3x, smoothed over 5 days.
- A coin is traded only when it is more than 0.2% of the account from its target.
A coin with no open interest or long/short data counts as neutral in those groups, as in the test.

Positioning history: Binance's API keeps 30 days and the rule needs 80, so older days come from its public archive
(data.binance.vision, 5-minute rows from 00:00 to 23:55, out about 7 hours after the day ends) and only the days the
archive lacks from the API (the same rows, ratios cut to 4 decimals). Both are kept in `data/cache/flow_v2/`. A cold cache
fills for at most SECONDS a try and goes on at the next one, because the bot loop has one thread.
A day is stored once, as first read: Binance rewrote its archive files in late 2026 (open interest moved by up to 2.5%).

Costs, funding, the once-a-day rebalance and the ledger code are flow_book.py's, on its own 100,000 USDT account in
`flow_v2.json`.
"""

from __future__ import annotations

import copy
import io
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import warnings
import zipfile
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import trend_book as tb
from lemma.screener.crypto import Binance, _get

RULE, FILE = "crypto-flow-book-v2", "flow_v2.json"
GROUPS = {"flow7": ["tk7"], "flowM": ["tk3", "tk7", "tk14", "tk28"], "carry3": ["fu3"], "carryM": ["fu1", "fu3", "fu7", "fu14"],
          "flowOI": ["flow_oi7", "flow_oi28"], "crowd": ["ls7", "ls_chg", "oi7", "oi30", "tta7"]}
MINUS = {"carry3", "carryM", "crowd"}   # cheap to hold and unloved by the crowd is good
SETS = [["flow7", "carry3"], ["flowM"], ["flowM", "carryM"], ["flowM", "carryM", "flowOI"], ["flowM", "crowd"],
        ["flowM", "carryM", "crowd"], ["flowM", "carryM", "crowd", "flowOI"]]
UNI = {40: 1 / 2 * 1 / 3 + 1 / 3 * 1 / 3, 80: 1 / 6 + 1 / 9 + 1 / 3, 150: 1 / 9}
HOLDS = {7: 1 / 4, 14: 1 / 4, 5: 1 / 6, 10: 1 / 6, 20: 1 / 6}
QS = (0.1, 0.2, 0.3)
VOL, VOL_DAYS, VOL_FLOOR, VOL_CAP, SMOOTH, BAND = 0.15, 60, 0.05, 3.0, 5, 0.002
WARM = 30            # days of the smoothed scale kept: an older day weighs under (2/3)^30, 0.0005% of today's
HALT = 20.0         # the reviewer expects falls of 13 to 17% in normal use; frozen 2026-12-22, before the first trade
JUDGE = None        # no "under water on day N" rule: a sound book with this Sharpe fails one about one time in eight
# The reviewer's rebuild of the ROLLING version (cells and risk layer chosen each January from the past only). The fixed
# average traded here shows 43.5% a year, Sharpe 2.56 and a 10.1% worst fall over the same days, but its groups, trend, volatility
# target and band were chosen after seeing them: flattered by hindsight. The reviewer expects 25 to 30% a year.
TESTED = {"sharpe": 2.11, "year_pct": 34.3, "max_drawdown_pct": 10.3, "window": "2022-01 to 2026-11"}

CACHE = bot.ROOT / "data" / "cache" / "flow_v2"
ARCHIVE = "https://data.binance.vision/data/futures/um/daily/metrics/{s}/{s}-metrics-{d}.zip"
DAY = pd.Timedelta(days=1)
SECONDS = 60.0       # most time one try may spend on missing history
API_DAYS = 28        # the API answers for 30 days
FACTS = ["oi", "oiv", "ls", "tta"]
_PANEL: dict[pd.Timestamp, tuple[dict[str, pd.DataFrame], pd.DataFrame]] = {}  # today's, shared with flow_machine.py: do not change it


# ── the rule ──
def _rank(x: Any) -> np.ndarray:
    return pd.DataFrame(x).rank(axis=1, pct=True).to_numpy() - 0.5


def facts(D: dict[str, pd.DataFrame]) -> dict[str, np.ndarray]:
    """The 17 facts by UTC day x coin, known at the end of that day. 32-bit like the research: rounding decides ties."""
    m = lambda x, n: x.rolling(n, min_periods=max(1, int(n * 0.7))).mean()
    s = lambda x, n: x.rolling(n, min_periods=int(n * 0.8)).sum()
    net = (2 * D["taker"] - 1) * D["qv"]
    F = {f"tk{n}": m(D["taker"], n) for n in (3, 7, 14, 28)} | {f"fu{n}": m(D["fund"], n) for n in (1, 3, 7, 14)}
    F |= {f"flow_oi{n}": s(net, n) / m(D["oiv"], n) for n in (7, 28)} | {f"oi{n}": D["oi"] / D["oi"].shift(n) for n in (7, 30)}
    F |= {"ls7": m(D["ls"], 7), "ls_chg": D["ls"] / m(D["ls"], 30), "tta7": m(D["tta"], 7)}
    return {k: v.to_numpy(np.float32) for k, v in F.items()}


def universe(close: pd.DataFrame, qv: pd.DataFrame, top: int) -> pd.DataFrame:
    med = qv.rolling(30, min_periods=15).median()
    return ((med.rank(axis=1, ascending=False) <= top) & (med >= fb.MIN_QV)
            & (close.notna().cumsum().where(close.notna()) >= fb.MIN_AGE))


def grid(D: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """The average of the 126 books. D: close, qv, taker, fund, oi, oiv, ls, tta. Row d is held from the next 00:00."""
    close, F, out = D["close"], facts(D), 0
    inv = 1 / close.pct_change(fill_method=None).rolling(30, min_periods=20).std().clip(lower=0.01)
    for top, share in UNI.items():
        u = universe(close, D["qv"], top).to_numpy() & ~np.isnan(F["tk7"])
        G = {}
        for g, names in GROUPS.items():
            r = [(-1 if g in MINUS else 1) * _rank(np.where(u, F[k], np.nan)) for k in names]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)  # a coin outside the universe has no rank at all
                G[g] = np.nan_to_num(_rank(np.nanmean(r, axis=0) if len(r) > 1 else r[0])).astype(np.float32)
        day = 0
        for names in SETS:
            total = np.zeros(u.shape)
            for g in names:
                total += G[g]
            score = pd.DataFrame(np.where(u, total, np.nan), close.index, close.columns)
            rk, enough = score.rank(axis=1, pct=True), (score.notna().sum(axis=1) >= fb.MIN_NAMES).astype(float)
            for q in QS:
                long, short = inv.where(rk > 1 - q), inv.where(rk <= q)
                day = day + (0.5 * long.div(long.sum(axis=1), axis=0).fillna(0)
                             - 0.5 * short.div(short.sum(axis=1), axis=0).fillna(0)).mul(enough, axis=0)
        day = day / len(SETS) / len(QS)
        out = out + share * sum(w * day.rolling(h, min_periods=1).mean() for h, w in HOLDS.items())
    return out


def scaled(w: pd.DataFrame, close: pd.DataFrame) -> pd.DataFrame:
    """Scale each row to the volatility target, from that row's weights over the last VOL_DAYS closed days."""
    ret = close.pct_change(fill_method=None).fillna(0).to_numpy()
    at = close.index.get_indexer(w.index)
    if at.min() < VOL_DAYS:
        raise RuntimeError("not enough price history for the volatility target")
    vol = np.array([(ret[t - VOL_DAYS + 1:t + 1] @ x).std() * 365**0.5 for t, x in zip(at, w.to_numpy(), strict=True)])
    return w.mul(pd.Series(VOL / np.maximum(vol, VOL_FLOOR), w.index).clip(upper=VOL_CAP).ewm(span=SMOOTH).mean(), axis=0)


def band(w: pd.Series, held: pd.Series) -> pd.Series:
    """Keep what is held unless it is more than BAND from its target or has to be closed."""
    i = w.index.union(held.index)
    w, held = w.reindex(i, fill_value=0.0), held.reindex(i, fill_value=0.0)
    return w.where(((w - held).abs() > BAND) | ((w.abs() < 1e-9) & (held != 0)), held)


# ── positioning and funding history, kept on disk ──
def _load(name: str) -> pd.DataFrame:
    p = CACHE / name
    return pd.read_parquet(p) if p.exists() else pd.DataFrame()


def _save(d: pd.DataFrame, name: str) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{name}.{os.getpid()}.tmp"
    d.to_parquet(tmp)
    os.replace(tmp, CACHE / name)


def _day(rows: dict[str, pd.Series]) -> dict[str, float]:
    """One day of 5-minute rows as the research read it: last open interest, mean ratios, zeros and gaps left out."""
    v = {k: x[x > 0] for k, x in rows.items()}
    last, mean = (lambda x: float(x.iloc[-1]) if len(x) else np.nan), (lambda x: float(x.mean()) if len(x) else np.nan)
    return {"oi": last(v["oi"]), "oiv": last(v["oiv"]), "ls": mean(v["ls"]), "tta": mean(v["tta"])}


def archive_rows(sym: str, day: pd.Timestamp) -> pd.DataFrame | None:
    """The day's 5-minute rows, oldest first. None when the archive has no file for that coin and day."""
    url = ARCHIVE.format(s=urllib.parse.quote(sym), d=day.date())
    for wait in (1, None):
        try:
            with urllib.request.urlopen(url, timeout=10) as r:
                z = zipfile.ZipFile(io.BytesIO(r.read()))
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if wait is None:
                raise
        except (OSError, zipfile.BadZipFile):
            if wait is None:
                raise
        time.sleep(wait)
    d = pd.read_csv(z.open(z.namelist()[0])).sort_values("create_time")
    return d[d["create_time"].str[:10] == str(day.date())]


def from_archive(sym: str, day: pd.Timestamp) -> dict[str, float] | None:
    d = archive_rows(sym, day)
    if d is None:
        return None
    col = lambda c: pd.to_numeric(d[c], errors="coerce")
    return _day({"oi": col("sum_open_interest"), "oiv": col("sum_open_interest_value"), "ls": col("count_long_short_ratio"),
                 "tta": col("count_toptrader_long_short_ratio")})


def from_api(sym: str, day: pd.Timestamp) -> dict[str, float] | None:
    """The same rows from the API. None when it has none for that day; an error while the day's last row is not out."""
    a, got = int(day.timestamp() * 1000), {}
    for path, names in (("openInterestHist", {"oi": "sumOpenInterest", "oiv": "sumOpenInterestValue"}),
                        ("globalLongShortAccountRatio", {"ls": "longShortRatio"}),
                        ("topLongShortAccountRatio", {"tta": "longShortRatio"})):
        rows = _get(f"{Binance.base}/futures/data/{path}", symbol=sym, period="5m", limit=500, startTime=a,
                    endTime=a + 86_400_000 - 1)
        if not rows:
            return None
        rows.sort(key=lambda r: r["timestamp"])
        if rows[-1]["timestamp"] < a + 86_100_000:
            raise RuntimeError(f"{path} of {sym} is not complete yet")
        got |= {k: pd.Series([float(r[c]) for r in rows]) for k, c in names.items()}
    return _day(got)


def _read_day(cell: tuple[str, pd.Timestamp, pd.Timestamp, float]) -> dict[str, Any] | None:
    """One coin-day as a cache row, or None when it should be asked for again. No request starts after `end`."""
    sym, day, today, end = cell
    if time.monotonic() > end:
        return None
    try:
        d, src = (from_archive(sym, day), "archive") if day < today - DAY else (None, "")
        if d is None and day >= today - API_DAYS * DAY:
            d, src = from_api(sym, day), "api"
    except Exception as e:  # noqa: BLE001 - one coin-day failing is counted by the caller
        fb.log.warning("flow v2: %s %s not read (%s)", sym, day.date(), type(e).__name__)
        return None
    if d is None:
        if day >= today - 3 * DAY:
            return None
        d, src = dict.fromkeys(FACTS, np.nan), "none"  # a real gap: neutral, as in the test
    return {"sym": sym, "day": day, **d, "src": src}


def positioning(u: pd.DataFrame, today: pd.Timestamp, seconds: float = SECONDS) -> dict[str, pd.DataFrame]:
    """Open interest and long/short ratios for every coin and day the rule reads. `u`: the largest universe by day."""
    need = u.iloc[::-1].rolling(31, min_periods=1).max().iloc[::-1] > 0  # a member's own day and the 30 before it
    lo, known = need.index[0], _load("metrics.parquet")
    have = set(zip(known["sym"], known["day"], strict=True)) if len(known) else set()
    want = [(s, d) for d, row in need.iloc[::-1].iterrows() for s in need.columns[row]]  # newest first
    end = time.monotonic() + seconds
    todo = [(s, d, today, end) for s, d in want if (s, d) not in have]
    with ThreadPoolExecutor(16) as ex:
        while todo and time.monotonic() < end:
            part, todo = todo[:300], todo[300:]
            rows = [r for r in ex.map(_read_day, part) if r]
            if rows:
                known = pd.concat([known, pd.DataFrame(rows)], ignore_index=True)
                _save(known, "metrics.parquet")
    if todo:
        raise RuntimeError(f"positioning history: {len(todo)} coin-days left to fetch, goes on at the next try")
    have = set(zip(known["sym"], known["day"], strict=True))
    for d, row in need.iterrows():
        names = need.columns[row]
        if (n := sum((s, d) in have for s in names)) < fb.MIN_COINS * len(names):
            raise RuntimeError(f"positioning of {d.date()}: only {n} of {len(names)} coins answered")
    known = known[known["day"] >= lo]
    return {k: known.pivot(index="day", columns="sym", values=k).reindex(index=u.index, columns=u.columns) for k in FACTS}


def _funding_day(day: pd.Timestamp) -> pd.Series:
    """Funding paid in one UTC day, summed by coin: every coin in one paged read, not one request a coin (500 per 5 min)."""
    a, got = int(day.timestamp() * 1000) - 30_000, {}
    end = a + 86_400_000 - 1
    while True:
        rows = _get(f"{Binance.base}/fapi/v1/fundingRate", startTime=a, endTime=end, limit=1000)
        times = [r["fundingTime"] for r in rows]
        if times != sorted(times) or (len(rows) == 1000 and times[-1] <= a):
            raise RuntimeError("funding pages came back out of order")
        got |= {(r["symbol"], r["fundingTime"]): float(r["fundingRate"]) for r in rows}
        if len(rows) < 1000:
            break
        a = times[-1]
    if not got:
        raise RuntimeError(f"no funding for {day.date()}")
    return pd.Series(got).groupby(level=0).sum().rename(day)


def funding(days: pd.DatetimeIndex, seconds: float = SECONDS) -> pd.DataFrame:
    known, end = _load("funding.parquet"), time.monotonic() + seconds
    for d in days[::-1]:
        if d in known.index:
            continue
        if time.monotonic() > end:
            raise RuntimeError(f"funding history: still missing from {d.date()} back, goes on at the next try")
        known = pd.concat([known, _funding_day(d).to_frame().T]).sort_index()
        _save(known, "funding.parquet")
    return known.loc[days]


# ── today's target ──
def held(px: dict[str, float], file: str = FILE) -> pd.Series:
    """The account's weights at the price of this moment. Reads the ledger only."""
    L = copy.deepcopy(fb.BLANK) | bot._read(file, {})
    now = {s: p["qty"] * px.get(s, p["price"]) for s, p in L["positions"].items()}
    equity = L["equity"] + sum(v - L["positions"][s]["qty"] * L["positions"][s]["price"] for s, v in now.items())
    return pd.Series(now, dtype=float) / equity


def panel(now: float, seconds: float = SECONDS) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    """(facts by day x coin for `grid`, trend weights of the last WARM + 1 days), from days closed before today."""
    today = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    if today in _PANEL:
        return _PANEL[today]
    close, qv, taker = fb.bars(fb.coins(), today)
    rows = close.index[-(WARM + max(HOLDS)):]                        # the days whose books are still held in a row we need
    u = universe(close, qv, max(UNI)).loc[rows]
    if len(close) < WARM + VOL_DAYS + 1 or len(rows) < WARM + max(HOLDS):
        raise RuntimeError(f"only {len(close)} closed days of prices")
    days = close.index[-(WARM + max(HOLDS) + 30):]
    D = {"close": close, "qv": qv, "taker": taker}
    D["fund"] = funding(days[-(WARM + max(HOLDS) + 14):], seconds).reindex(index=close.index, columns=close.columns)
    pos = positioning(u.reindex(days, fill_value=False), today, seconds)
    D |= {k: v.reindex(close.index) for k, v in pos.items()}

    rank = qv.rolling(30, min_periods=15).median().rank(axis=1, ascending=False)
    age = close.notna().cumsum().where(close.notna())
    core = sorted(set(tb.CORE) | set(rank.columns[(rank.tail(WARM + 1 + tb.TRANCHES) <= max(tb.TOPS)).any()]))
    long, _, _ = fb.bars(core, today, tb.DAYS + WARM + 1, need=1.0)
    same = lambda d: d.reindex(index=long.index, columns=long.columns)
    _PANEL.clear()
    _PANEL[today] = D, tb.weights(long, same(rank), same(age)).tail(WARM + 1)
    return _PANEL[today]


def target(now: float) -> pd.Series:
    """Today's target weights; a coin inside the no-trade band comes back at the weight it already has."""
    D, trend = panel(now)
    w = grid(D).tail(WARM + 1).add(trend, fill_value=0.0)
    w = band(scaled(w.reindex(columns=D["close"].columns), D["close"]).iloc[-1], held(fb.prices()))
    return w[w.abs() > 1e-9]


def tick(now: float | None = None) -> None:
    fb.tick(now, FILE, target, JUDGE, HALT)


def status() -> dict[str, Any]:
    return fb.status(FILE, RULE, TESTED) | {"halt_pct": HALT}
