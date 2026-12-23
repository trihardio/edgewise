"""Miner All on paper (round 20, lab alpha_miner, the reviewer's corrected version): about 2,000 small formulas vote on each coin.

A formula is a short random program over daily facts of the 150 most traded Binance perps: ranks, averages, z-scores, correlations of
price, volume, taker flow, funding, premium and spot flow, some switched by the state of the market. Its score becomes a small book:
long the high ranks and short the low ones by 1 / volatility (or each coin on its own sign), held 3 to 28 days in daily tranches.
Eight bags of 3,000 formulas; each January every bag keeps its best 40, 100 and 300 on the five-day blocks before that day. The kept
books are summed, divided by their average gross since 2022, and traded once a day after 00:00 UTC, leaving a coin alone while it is
within a band of its target. Smoothing and band are chosen each January too.

What the review took out, and this file too: the open-interest and long/short facts. They came from files that existed only for coins
about to become popular. A formula that asks for one gets no value, as in the review.

`config/round20/miner_all.json` holds the names, the scale and the yearly setting, `miner_all_<year>.npz` the year's formulas and
their weights. A year without its file stops the book with an error. Both are made by
`scripts/research/round20/wire_miner_all.py`; the live job never picks.

Bars, hourly sums, spot bars and funding are kept in `data/cache/miner_all/`. A cold cache fills for SECONDS a try and goes on at the
next one. The machine below is the lab's am.c in numpy: this app also runs where there is no C compiler.
"""

from __future__ import annotations

import json
import math
import os
import re
import time
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import flow_v2 as f2
from lemma.forwardtest import ml_crypto as ml
from lemma.screener.crypto import Binance, _get

RULE, FILE = "crypto-miner-all", "miner_all.json"
HALT = 17.0  # 1.25 x the reviewer's worst fall of 13.6
TESTED = {"sharpe": 1.39, "year_pct": 21.5, "max_drawdown_pct": 13.6, "window": "2022-01 to 2026-11",
          "note": "The reviewer's corrected book, 1x, after costs. The lab's own 31.6% read the future through five facts. 2022 and 2023 "
                  "made almost nothing. It adds nothing to round 19's four coin books: after them -4% a year is left. 13.9% a year at "
                  "double costs."}

CONFIG = bot.ROOT / "config" / "round20"
CACHE = bot.ROOT / "data" / "cache" / "miner_all"
DAY = pd.Timedelta(days=1)
TOP, MIN_QV, MIN_AGE = 150, 2e6, 30
DAYS = 440       # daily bars and funding: a market state against its median of 365 days
WINDOW = 300     # days of facts the formulas read
SECONDS = 110.0
BARS = ["open", "high", "low", "close", "qv", "taker"]

(TERM, MEAN, STD, DELTA, ZS, TSR, EWM, AMAX, AMIN, DELAY, SKEW, CORR, BETA, ADD, SUB, MUL, GATE, RANK, NEU, SOFF, SFLIP, SPICK, ABS,
 NEG, MAXR, MINR, _NEUK) = range(27)


# ── the formula machine: arrays are day x coin, float32 between steps as in the lab, nan = no value ──
def _total(x: np.ndarray, d: int) -> np.ndarray:
    c = np.cumsum(x, axis=0, dtype=np.float64)
    c[d:] = c[d:] - c[:-d]
    return c


def _need(d: int) -> int:
    return max(math.ceil(0.7 * d), 2)


def rolling(op: int, d: int, x: np.ndarray) -> np.ndarray:
    """One coin's own past d days, today included. Fewer than 70% of them known: no value."""
    if op in (DELTA, DELAY):
        out = np.full_like(x, np.nan)
        out[d:] = x[d:] - x[:-d] if op == DELTA else x[:-d]
        return out
    ok = ~np.isnan(x)
    if op == EWM:
        a, n, w, c = 2 / (d + 1), np.zeros(x.shape[1]), np.zeros(x.shape[1]), np.cumsum(ok, axis=0)
        out, v = np.empty(x.shape), np.where(ok, x, 0.0)
        for t in range(len(x)):
            n = n * (1 - a) + a * v[t]
            w = w * (1 - a) + a * ok[t]
            out[t] = n / np.maximum(w, 1e-30)
            ok[t] &= w > 0.3
        return np.where(ok & (c >= _need(d)), out, np.nan).astype(np.float32)
    count = _total(ok, d)
    if op in (TSR, MAXR, MINR, AMAX, AMIN):
        if op == TSR:
            low, same = np.zeros(x.shape), np.ones(x.shape)
            for k in range(1, min(d, len(x))):
                low[k:] += x[:-k] < x[k:]
                same[k:] += x[:-k] == x[k:]
            out = (low + 0.5 * same) / np.maximum(count, 1) - 0.5
        else:
            best, age, beats = x.copy(), np.zeros(x.shape), np.greater if op in (MAXR, AMAX) else np.less
            for k in range(1, min(d, len(x))):
                new = beats(x[:-k], best[k:])
                best[k:][new] = x[:-k][new]
                age[k:][new] = k
            out = x - best if op in (MAXR, MINR) else -age / d
        return np.where(ok & (count >= _need(d)), out, np.nan).astype(np.float32)
    n, v = np.maximum(count, 1), np.where(ok, x, 0.0).astype(np.float64)
    m = _total(v, d) / n
    if op == MEAN:
        return np.where(count >= _need(d), m, np.nan).astype(np.float32)
    s2 = _total(v * v, d) / n
    var = s2 - m * m
    fine = (count >= _need(d)) & (var > 1e-14 + 1e-9 * m * m)
    sd = np.sqrt(np.where(fine, var, 1.0))
    if op == STD:
        out = sd
    elif op == ZS:
        out = (x - m) / sd
    else:
        out = (_total(v**3, d) / n - 3 * m * s2 + 2 * m**3) / sd**3
    return np.where(fine, out, np.nan).astype(np.float32)


def together(op: int, d: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Correlation of two facts of one coin over d days, or the slope of the first on the second."""
    ok = ~(np.isnan(x) | np.isnan(y))
    p, q = np.where(ok, x, 0.0).astype(np.float64), np.where(ok, y, 0.0).astype(np.float64)
    count = _total(ok, d)
    n = np.maximum(count, 1)
    a, b, aa, bb, ab = (_total(v, d) / n for v in (p, q, p * p, q * q, p * q))
    va, vb = aa - a * a, bb - b * b
    fine = (count >= _need(d)) & (vb > 1e-14 + 1e-9 * bb) & (va > 1e-14 + 1e-9 * aa)
    va, vb = np.where(fine, va, 1.0), np.where(fine, vb, 1.0)
    out = (ab - a * b) / (np.sqrt(va * vb) if op == CORR else vb)
    return np.where(fine, out, np.nan).astype(np.float32)


class Machine:
    def __init__(self, facts: list[np.ndarray | None], states: np.ndarray, member: np.ndarray, vol: np.ndarray):
        """facts: by number, None for one that is not read. states: state x day of 1, 0 or nan. member: today's 150 coins by day."""
        self.empty = np.full(member.shape, np.nan, np.float32)
        self.facts = [self.empty if x is None else x.astype(np.float32) for x in facts]
        self.states, self.member = states, member
        self.vol = np.clip(np.nan_to_num(vol, nan=0.1), 0.01, None).astype(np.float32)
        self.ranks: dict[int, np.ndarray] = {}

    def rank(self, x: np.ndarray) -> np.ndarray:
        """Centred rank among the day's members that have a value, ties shared."""
        member = self.member[-len(x):]
        r = pd.DataFrame(np.where(member, x, np.nan)).rank(axis=1).to_numpy(np.float32)
        n = (~np.isnan(r)).sum(1, keepdims=True).astype(np.float32)
        half = np.float32(0.5)  # 32 bits all the way: sums of ranks tie often, and rounding must not break ties the lab kept
        return np.where(n >= 2, (r - half) / np.maximum(n, 1) - half, np.float32(np.nan))

    def without(self, x: np.ndarray, fact: int) -> np.ndarray:
        """The rank, less what the rank of one fact explains of it that day."""
        if fact not in self.ranks:
            self.ranks[fact] = self.rank(self.facts[fact])
        r, f = self.rank(x).astype(np.float64), self.ranks[fact][-len(x):].astype(np.float64)
        both = ~(np.isnan(r) | np.isnan(f))
        a, b, n = np.where(both, r, 0), np.where(both, f, 0), both.sum(1)
        c = np.maximum(n, 1)
        slope = ((a * b).sum(1) - a.sum(1) * b.sum(1) / c) / ((b * b).sum(1) - b.sum(1) ** 2 / c + 1e-9)
        out = r - np.where(n > 5, slope, 0)[:, None] * np.nan_to_num(f)
        return np.where((~np.isnan(r)).sum(1)[:, None] >= 5, out, np.nan).astype(np.float32)

    def score(self, program: np.ndarray, rows: int) -> np.ndarray:
        """The last `rows` days of a program written operands first. Each step is given only the days it needs."""
        steps = program.tolist()

        def value(n: int) -> np.ndarray:
            op, a, b = steps.pop()
            if op == TERM:
                return self.facts[a][-n:]
            if op in (CORR, BETA):
                y, x = value(n + a), value(n + a)
                return together(op, a, x, y)[-n:]
            if op <= SKEW or op in (MAXR, MINR):
                return rolling(op, a, value(len(self.member) if op == EWM else n + a))[-n:]
            if op in (ADD, SUB, MUL, GATE, SPICK):
                y, x = value(n), value(n)
                if op == GATE:
                    out = np.where(np.isnan(y), np.nan, np.where(y > 0, x, 0))
                elif op == SPICK:
                    q = self.states[a][-len(x):, None]
                    out = np.where(np.isnan(q), np.nan, np.where(q > 0.5, x, y))
                else:
                    out = x + y if op == ADD else x - y if op == SUB else x * y
                return out.astype(np.float32, copy=False)
            x = value(n)
            if op == RANK:
                return self.rank(x)
            if op == NEU:
                return self.without(x, a)
            if op in (SOFF, SFLIP):
                q = self.states[a][-len(x):, None]
                q = 1 - q if b else q
                return np.where(np.isnan(q), np.nan, np.where(q > 0.5, x, 0 * x if op == SOFF else -x)).astype(np.float32, copy=False)
            if op in (ABS, NEG):
                return np.abs(x) if op == ABS else -x
            raise ValueError(f"unknown step {op}")

        return value(rows)

    def book(self, z: np.ndarray, mode: int, rows: int) -> np.ndarray:
        """The last `rows` days' weights from a score. 0: long and short halves by rank / volatility. 1: each coin on its own sign."""
        member, vol = self.member[-rows:], self.vol[-rows:].astype(np.float64)
        enough = member.sum(1) >= 15
        if mode == 1:
            with np.errstate(divide="ignore", invalid="ignore"):
                y = z[-rows:] / np.sqrt(rolling(MEAN, 120, z * z)[-rows:])
            share = 1 / vol / np.where(member, 1 / vol, 0).sum(1, keepdims=True).clip(1e-12)
            return np.where(member & np.isfinite(y) & enough[:, None], np.tanh(y) * share, 0)
        if mode != 0:
            raise ValueError(f"unknown kind of book {mode}")
        r = self.rank(z[-rows:]).astype(np.float64)
        spread = np.nanmax(np.nan_to_num(r, nan=-9), axis=1) > np.nanmin(np.nan_to_num(r, nan=9), axis=1)  # all tied: no book
        r = np.nan_to_num(r / vol)
        up, down = np.maximum(r, 0).sum(1, keepdims=True), np.maximum(-r, 0).sum(1, keepdims=True)
        on = (enough & spread & ((self.member[-rows:] & ~np.isnan(z[-rows:])).sum(1) >= 12))[:, None] & (up > 0) & (down > 0)
        return np.where(on, 0.5 * np.where(r > 0, r / np.where(up > 0, up, 1), r / np.where(down > 0, down, 1)), 0)

    def total(self, formulas: dict[str, np.ndarray], rows: int) -> np.ndarray:
        """All formulas' held weights times their share, for the last `rows` days."""
        by_hold: dict[int, np.ndarray] = {}
        for i, share in enumerate(formulas["share"]):
            program, hold = formulas["program"][i, :formulas["steps"][i]], int(formulas["hold"][i])
            mode, n = int(formulas["mode"][i]), rows + hold - 1
            w = share * self.book(self.score(program, n + 120 if mode == 1 else n), mode, n)
            by_hold[hold] = by_hold.get(hold, 0) + w
        return sum(_total(w, hold)[-rows:] / hold for hold, w in by_hold.items())


# ── the facts ──
def universe(D: dict[str, pd.DataFrame]) -> pd.DataFrame:
    med = D["qv"].rolling(30, min_periods=15).median()
    return (med.rank(axis=1, ascending=False) <= TOP) & (med >= MIN_QV) & (D["age"] >= MIN_AGE)


def facts(D: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """The lab's daily facts a coin (build_crypto.py) without open interest and long/short ratios."""
    o, h, low, c, qv, taker = (D[k] for k in BARS)
    on = lambda v: v.where(v > 0)
    u, med = universe(D), qv.rolling(30, min_periods=15).median()
    r = np.log(c).diff().clip(-1.5, 1.5)
    mk, btc = r.where(u).mean(axis=1), r["BTCUSDT"]
    beta = r.rolling(60, min_periods=30).cov(btc).div(btc.rolling(60, min_periods=30).var(), axis=0).shift(1)
    F = {"r": r, "rm": r.sub(mk, axis=0), "rb": r - beta.mul(btc, axis=0), "lc": np.log(c), "hl": np.log(h / low),
         "clv": ((2 * c - h - low) / (h - low)).where(h > low, 0).where(c.notna()), "up": np.log(h / np.maximum(o, c)),
         "dn": np.log(np.minimum(o, c) / low), "lh": np.log(h), "ll": np.log(low), "lqv": np.log(on(qv)), "tk": taker - 0.5}
    F |= {f"tk{a}": D[f"sf_{a}"] / on(D[f"qv_{a}"]) for a in ("us", "asia", "up", "dn")}
    F |= {"nbuy": D["nbuy"], "rus": D["s_us"], "ras": D["s_asia"], "rv": np.sqrt(D["r2"]), "sk": D["r3"] / on(D["r2"]) ** 1.5,
          "dv": D["r2dn"] / on(D["r2"]), "am": np.log(on(D["absr"]) / on(D["hqv"])), "fc": D["rsf"] / on(np.sqrt(D["r2"] * D["sf2"])),
          "eff": r.abs() / on(D["absr"]), "fu": D["fund"], "pr": D["prem"], "st": D["s_tb"] / on(D["s_qv"]) - 0.5,
          "sq": np.log(on(D["s_qv"]) / on(qv))}
    b = c / D["s_close"]
    F |= {"bs": b.where((b - 1).abs() < 0.2), "sz": np.log(med), "ag": np.log(D["age"]), "be": beta,
          "vo": c.pct_change(fill_method=None).rolling(30, min_periods=20).std()}
    return {k: v.replace([np.inf, -np.inf], np.nan) for k, v in F.items()}


def states(D: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Nine yes/no facts about the whole market; five of them against their own median of the past year."""
    c, qv, u = D["close"], D["qv"], universe(D)
    r = np.log(c).diff().clip(-1.5, 1.5)
    mk, btc, bc = r.where(u).mean(axis=1), r["BTCUSDT"], c["BTCUSDT"]
    ma = c.rolling(50, min_periods=30).mean()
    month = lambda x: x.rolling(30, min_periods=20).sum()
    week = lambda x: x.rolling(7, min_periods=5).mean()
    raw = {"breadth": (c > ma).where(u & ma.notna()).mean(axis=1) - 0.5, "btc100": bc / bc.rolling(100, min_periods=50).mean() - 1,
           "mk30": month(mk), "alts": month(mk) - month(btc)}
    own = {"bvol": btc.rolling(30, min_periods=20).std(), "fund": week(D["fund"].where(u).mean(axis=1)),
           "disp": r.where(u).std(axis=1).rolling(10, min_periods=7).mean(), "flow": week(D["taker"].where(u).mean(axis=1)),
           "act": week(np.log(qv.where(u).sum(axis=1).where(lambda v: v > 0)))}
    raw |= {k: v - v.rolling(365, min_periods=120).median() for k, v in own.items()}
    raw = pd.DataFrame(raw)
    return (raw > 0).astype(np.float32).where(raw.notna())


# ── the book ──
@lru_cache(maxsize=1)
def fixed() -> dict[str, Any]:
    return json.loads((CONFIG / "miner_all.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=2)
def formulas(year: int) -> dict[str, np.ndarray]:
    path = CONFIG / f"miner_all_{year}.npz"
    if not path.exists() or str(year) not in fixed()["setting"]:
        raise RuntimeError(f"no formulas for {year}: run scripts/research/round20/wire_miner_all.py")
    with np.load(path) as z:
        return {k: z[k] for k in z.files}


def machine(D: dict[str, pd.DataFrame]) -> tuple[Machine, pd.Index]:
    """The machine on the last WINDOW days of the coins that were in the universe in them."""
    F, S, u = facts(D), states(D), universe(D).iloc[-WINDOW:]
    coins = u.columns[u.any()]
    cut = lambda d: d[coins].iloc[-WINDOW:].to_numpy()
    return Machine([cut(F[k]) if k in F else None for k in fixed()["facts"]], S[fixed()["states"]].iloc[-WINDOW:].to_numpy().T, cut(u), cut(F["vo"])), coins


def votes(D: dict[str, pd.DataFrame], rows: int) -> pd.DataFrame:
    """The formulas' summed weights of the last `rows` days. Weights decided on a day use the formulas of the year of the next day."""
    (m, coins), days = machine(D), D["close"].index[-rows:]
    year = (days + DAY).year
    out = np.zeros((rows, len(coins)))
    for y in sorted(set(year)):
        on = np.asarray(year == y)
        out[on] = m.total(formulas(y), rows)[on]
    return pd.DataFrame(out, days, coins)


def scaled(M: pd.DataFrame, gross: dict[str, float]) -> pd.DataFrame:
    """Each day's votes over the average gross of all days before it since 2022. `gross`: the days after the config's last.
    A day the config already averaged gets the config's average, which a few weeks move by less than 0.5%."""
    seed, day = fixed()["gross"], M.index.strftime("%Y-%m-%d")
    past = lambda d: [v for k, v in gross.items() if seed["last"] < k < d]
    return M.div([(seed["sum"] + sum(past(d))) / (seed["days"] + len(past(d))) for d in day], axis=0)


def orders(target: pd.Series, held: pd.Series, band: float, edge: bool) -> pd.Series:
    """New weights: a coin more than `band` from its target goes to it (or to the band's edge), one without a target is closed."""
    w, h = target.align(held, fill_value=0.0)
    d = w - h
    new = h + (d - (np.sign(d) * band if edge else 0)).where(d.abs() > band, 0.0)
    new = new.mask((w == 0) & (h != 0), 0.0)
    return new[new.abs() > 1e-9]


# ── data ──
def _hours(sym: str, a: pd.Timestamp, today: pd.Timestamp) -> pd.DataFrame:
    step = pd.Timedelta(days=60)  # 1,500 bars a request at most
    parts = [ml.read_hours(sym, d, min(d + step, today)) for d in pd.date_range(a, today - DAY, freq=step)]
    return pd.concat([p for p in parts if len(p)]) if any(map(len, parts)) else parts[0]


def _days(sym: str, a: pd.Timestamp, today: pd.Timestamp) -> pd.DataFrame:
    got = ml._ask(f"{Binance.base}/fapi/v1/klines", symbol=sym, interval="1d", startTime=int(a.timestamp() * 1000),
                  endTime=int(today.timestamp() * 1000) - 1, limit=(today - a).days)
    d = pd.DataFrame([[float(r[i]) for i in (1, 2, 3, 4, 7, 10)] for r in got],
                     pd.DatetimeIndex(pd.to_datetime([r[0] for r in got], unit="ms", utc=True)), BARS)
    d["taker"] = d["taker"] / d["qv"].where(d["qv"] > 0)
    return d


def _spot(name: str, a: pd.Timestamp, today: pd.Timestamp) -> pd.DataFrame:
    got = _get(f"{ml.SPOT}/klines", symbol=name, interval="1d", startTime=int(a.timestamp() * 1000),
               endTime=int(today.timestamp() * 1000) - 1, limit=(today - a).days)
    return pd.DataFrame([[float(r[i]) for i in (4, 7, 10)] for r in got],
                        pd.DatetimeIndex(pd.to_datetime([r[0] for r in got], unit="ms", utc=True)), ["s_close", "s_qv", "s_tb"])


def spot(pairs: dict[str, str], today: pd.Timestamp) -> pd.DataFrame:
    """Daily spot bars by coin. A paused pair keeps its gap and is asked again the next day; `read` counts who has yesterday."""
    path, start = CACHE / "spot.parquet", today - WINDOW * DAY
    known = pd.read_parquet(path) if path.exists() else pd.DataFrame({"sym": [], "day": pd.DatetimeIndex([], tz="UTC")})
    last = known.groupby("sym")["day"].max().to_dict()
    first = {s: max(last[s] + DAY, start) if s in last else start for s in pairs}
    got = fb._many(lambda s: _spot(pairs[s], first[s], today), [s for s in pairs if first[s] < today])
    if new := {s: d for s, d in got.items() if len(d)}:
        known = pd.concat([known, pd.concat(new, names=["sym", "day"]).astype(np.float32).reset_index()], ignore_index=True)
        _keep(known[known["day"] >= start - 10 * DAY], "spot.parquet")
    return known


def _borrow(today: pd.Timestamp) -> None:
    """Hours the ML book already read today: the same function made them, so Binance is not asked twice."""
    mine, theirs = CACHE / "hours.parquet", ml.CACHE / "hours.parquet"
    if not mine.exists() or not theirs.exists():
        return
    a, b = pd.read_parquet(mine), pd.read_parquet(theirs)
    last = a.groupby("sym")["day"].max()
    first = b.groupby("sym")["day"].min()
    b = b[b["sym"].isin(last.index) & (b["day"] < today)]
    b = b[(b["day"] > b["sym"].map(last)) & (b["sym"].map(first) <= b["sym"].map(last) + DAY)]
    if len(b):
        _keep(pd.concat([a, b[a.columns]], ignore_index=True), "hours.parquet")


def _keep(d: pd.DataFrame, name: str) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{name}.{os.getpid()}.tmp"
    d.to_parquet(tmp)
    os.replace(tmp, CACHE / name)


def funding(days: pd.DatetimeIndex, end: float) -> pd.DataFrame:
    path = CACHE / "funding.parquet"
    known = pd.read_parquet(path) if path.exists() else pd.DataFrame()
    for n, d in enumerate(todo := [d for d in days[::-1] if d not in known.index]):
        known = pd.concat([known, f2._funding_day(d).to_frame().T]).sort_index()
        if n % 20 == 19 or d == todo[-1] or time.monotonic() > end:
            _keep(known[known.index >= days[0]], "funding.parquet")
        if time.monotonic() > end and d != todo[-1]:
            raise RuntimeError(f"funding history: {len(todo) - n - 1} days left to read, goes on at the next try")
    return known.loc[days]


def read(today: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """Everything the facts need, from days closed before `today`."""
    end = time.monotonic() + SECONDS
    CACHE.mkdir(parents=True, exist_ok=True)
    kept = lambda name, *a: ml.kept(str(CACHE / name), *a, today, end)  # the ML book's own reader, on this book's own files
    coins = fb.coins()
    onboard = {s["symbol"]: s["onboardDate"] for s in ml._ask(f"{Binance.base}/fapi/v1/exchangeInfo")["symbols"]}
    long = kept("days.parquet", _days, coins, DAYS)
    days = pd.date_range(end=today - DAY, periods=DAYS, freq="D")
    names = sorted(long["sym"].unique())  # with the coins that stopped trading while this ran
    wide = lambda d, k: d.pivot(index="day", columns="sym", values=k).reindex(index=days, columns=names).astype(float)
    D = {k: wide(long, k) for k in BARS}
    D["age"] = ml.ages(D["close"], onboard)
    members = D["close"].columns[universe(D).iloc[-WINDOW:].any()]
    live = [s for s in coins if s in members]
    _borrow(today)
    hours = kept("hours.parquet", _hours, live, WINDOW)
    D |= {k: wide(hours, k) for k in ml.SUMS}
    listed = {r["symbol"] for r in _get(f"{ml.SPOT}/ticker/price")}
    pairs = {s: n for s in live for n in dict.fromkeys((s, re.sub("^1000000", "", s), re.sub("^1000", "", s))) if n in listed}
    bars = spot(pairs, today)
    D |= {k: wide(bars, k) for k in ("s_close", "s_qv", "s_tb")}
    D["fund"] = funding(days, end).reindex(columns=names)
    for k, of in (("close", coins), ("hqv", live), ("s_close", list(pairs))):  # an empty answer counts as "no bar yet" above
        if (have := int(D[k].iloc[-1].reindex(of).notna().sum())) < fb.MIN_COINS * len(of):
            raise RuntimeError(f"{k} of {today - DAY:%Y-%m-%d}: only {have} of {len(of)} coins")
    return D


@lru_cache(maxsize=1)
def target(today: pd.Timestamp) -> pd.Series:
    """Today's full target, before the band. An error is not remembered."""
    formulas(today.year)  # a year nobody picked for stops here, before anything is read
    D, path, setting = read(today), CACHE / "gross.json", fixed()["setting"][str(today.year)]
    gross = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    last = max(fixed()["gross"]["last"], *gross) if gross else fixed()["gross"]["last"]
    behind = (today - pd.Timestamp(last, tz="UTC")).days - 1  # days whose gross is not in the average yet; past 40 they are left out
    M = votes(D, max(min(behind, 40), 1 if setting["smooth"] == 1 else 5 * setting["smooth"]))
    gross |= {day: round(float(v), 6) for d, v in M.abs().sum(axis=1).items() if (day := f"{d:%Y-%m-%d}") > last}
    path.write_text(json.dumps(gross), encoding="utf-8")
    w = scaled(M, gross).ewm(span=setting["smooth"], adjust=False).mean().iloc[-1]
    return w.where(D["close"].iloc[-1].notna()[w.index], 0.0)  # the lab carries a dead coin at no return, here its share stays in cash


def rule(now: float) -> pd.Series:
    day = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    w, setting = target(day), fixed()["setting"][str(day.year)]
    return orders(w, f2.held(fb.prices(), FILE), setting["band"], setting["edge"])


def tick(now: float | None = None) -> None:
    fb.tick(now, FILE, rule, None, HALT)


def status() -> dict[str, Any]:
    return fb.status(FILE, RULE, TESTED) | {"tier": "WIN", "venue": "crypto", "halt_pct": HALT}
