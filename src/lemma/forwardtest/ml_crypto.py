"""Two learned crypto books on paper (round 19 ml_crypto lab): "ML book" and "Winner picker", one account each.

The rules are `scripts/research/round19/ml_crypto/` (menu.py, final.py, pick5.py), copied and not changed. Both read closed UTC
days only: 58 facts a coin (taker flow, funding, premium, returns, volatility, volume, age, spot flow) as percentile ranks.
- ML book: the facts, plain or mixed into 3,000 random cosine waves, are small long/short books inside a slice of the volume
  ranking. Weights learned from those books' own past returns mix them; 5% at most a coin, held 7, 14 or 28 days in daily
  tranches. The 20 of 192 versions with the best past Sharpe on 1 January, in equal parts, times a constant to gross 1.
- Winner picker: boosted trees score each coin's chance of a big gain in the next 14 days. Long the best 30 (or 10) equally in
  daily tranches, short the 100 most traded coins equally for the same amount, gross 1. The best 10 of 48 versions on 1 January.

`config/round19/ml_crypto.json` holds each year's versions, `ml_crypto_<quarter>.npz` a quarter's fitted numbers (the live job
never trains) and `ml_crypto_waves.npz` the fixed random waves. A quarter without its file stops both books with an error.
It is made from the last day of the quarter before, in scripts/research/round19, with
    python heavy.py ../../../.venv/bin/python wiring_ml/train.py 2027Q2
A row decided on day d is traded on d + 1 and uses the model of the quarter d + 1 is in, as in the lab.

Bars, hourly sums and premium are kept in `data/cache/ml_crypto/`; funding days are flow_v2.py's. A cold cache fills for
SECONDS a try and goes on at the next one. A coin that stopped trading keeps its place in earlier days' ranks, as in the
lab, but is not held: the lab carries it at no return, here its share stays in cash.
"""

from __future__ import annotations

import json
import os
import re
import time
from collections.abc import Callable
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.data.binance_budget import bulk
from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import flow_v2 as f2
from lemma.screener.crypto import Binance, _get

BOOK, PICKER = "crypto-ml-book", "crypto-winner-picker"
FILES = {BOOK: "ml_book.json", PICKER: "ml_picker.json"}
HALT = {BOOK: 20.0, PICKER: 20.0}  # 1.25 x 13.6 and 14.9 are 17 and 18.6, lifted to 20; frozen 2026-12-22, before the first trade
JUDGE = None
TESTED = {
    BOOK: {"sharpe": 0.67, "year_pct": 5.9, "max_drawdown_pct": 12.5, "window": "2022-01 to 2026-11, plan on 6 to 12% a year",
           "note": "The reviewer's figures, with the weaker models put back in the yearly choice. The lab's own 21.5% a year (Sharpe 1.93) "
                   "came from kinds of model that were chosen after seeing these years. Plan on 6 to 12% a year."},
    PICKER: {"sharpe": 1.53, "year_pct": 23.8, "max_drawdown_pct": 14.9, "window": "2022-01 to 2026-12-21",
             "note": "Lives on a few pumps: 13.1% a year without 2026. The one fresh test, December 1-21, lost 8.6%. Buying the 20 "
                     "wildest small coins did as well as the trees."}}

CONFIG = bot.ROOT / "config" / "round19"
CACHE = bot.ROOT / "data" / "cache" / "ml_crypto"
SPOT = "https://data-api.binance.vision/api/v3"
DAY = pd.Timedelta(days=1)
ROWS = 28            # the longest hold: the days whose choices are still in today's book
DAYS = ROWS + 202    # daily bars: Bitcoin against its 200-day average
HOURS = ROWS + 30    # days of hourly sums, premium, spot and funding: 30-day facts
SECONDS = 110.0      # most time one try may spend on bars; a normal day needs about 1,200 of the shared 1,500 requests a minute
MIN_QV, CAP = 1e6, 0.05
BARS = ["high", "low", "close", "qv", "taker"]


# ── the facts ──
def day_sums(h: pd.DataFrame) -> pd.DataFrame:
    """One coin's hourly bars (close, qv, tb: taker-buy value) as sums by UTC day."""
    r, hr = np.log(h["close"]).diff().clip(-0.5, 0.5), h.index.hour
    qv, tk = h["qv"], (h["tb"] / h["qv"].where(h["qv"] > 0)).fillna(0.5)
    sf, dn, us, asia = (2 * tk - 1) * qv, r < 0, hr >= 16, hr < 8
    out = {"sf": sf, "hqv": qv, "sf_dn": sf.where(dn), "qv_dn": qv.where(dn), "sf_up": sf.where(~dn), "qv_up": qv.where(~dn),
           "nbuy": (tk > 0.5).astype(float), "r2": r**2, "r3": r**3, "r2dn": (r**2).where(dn), "absr": r.abs(),
           "rsf": r * sf / 1e6, "sf2": (sf / 1e6) ** 2, "sf_us": sf.where(us), "qv_us": qv.where(us),
           "sf_asia": sf.where(asia), "qv_asia": qv.where(asia), "s_asia": r.where(asia), "s_us": r.where(us)}
    return pd.DataFrame(out).groupby(h.index.floor("D")).sum()


SUMS = [*day_sums(pd.DataFrame({k: [1.0] for k in ("close", "qv", "tb")}, pd.DatetimeIndex(["2026-01-01"], tz="UTC"))), "prem"]


def coin_facts(D: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """The lab's 58 facts by day x coin (flowbook/feats.py without open interest and long/short data)."""
    s = lambda k, n: D[k].rolling(n, min_periods=int(n * 0.8)).sum()
    m = lambda x, n: x.rolling(n, min_periods=max(1, int(n * 0.7))).mean()
    c, h, low, qv, taker, fund = (D[k] for k in ("close", "high", "low", "qv", "taker", "fund"))
    r = c.pct_change(fill_method=None)
    btc = r["BTCUSDT"]
    beta = r.rolling(60, min_periods=30).cov(btc).div(btc.rolling(60, min_periods=30).var(), axis=0)
    resid = r - beta.shift(1).mul(btc, axis=0)
    med = qv.rolling(30, min_periods=15).median()
    F = {f"tk{n}": m(taker, n) for n in (1, 3, 7, 14, 28)} | {f"nf{n}": s("sf", n) / s("hqv", n) for n in (3, 7, 14, 28)}
    F |= {"tk7_own": m(taker, 7) - m(taker, 90), "tk28_own": m(taker, 28) - m(taker, 120), "nbuy7": s("nbuy", 7),
          "nbuy28": s("nbuy", 28), "chase7": s("sf_up", 7) / s("qv_up", 7), "absorb7": s("sf_dn", 7) / s("qv_dn", 7),
          "flow_us7": s("sf_us", 7) / s("qv_us", 7), "flow_asia7": s("sf_asia", 7) / s("qv_asia", 7),
          "flowcorr14": s("rsf", 14) / np.sqrt(s("r2", 14) * s("sf2", 14))}
    F |= {f"fu{n}": m(fund, n) for n in (1, 3, 7, 14, 30)} | {f"pr{n}": m(D["prem"], n) for n in (1, 7, 28)}
    F["fu_chg"] = F["fu3"] - F["fu30"]
    F |= {f"ret{n}": c / c.shift(n) - 1 for n in (1, 3, 7, 14, 30, 90)}
    F |= {"res7": resid.rolling(7, min_periods=7).sum(), "res30": resid.rolling(30, min_periods=25).sum(),
          "resmom30_8": resid.shift(7).rolling(23, min_periods=18).sum(),
          "high90": c / h.rolling(90, min_periods=30).max(), "low90": c / low.rolling(90, min_periods=30).min(),
          "clv5": ((c - low) / (h - low)).where(h > low).rolling(5, min_periods=4).mean(),
          "vol30": r.rolling(30, min_periods=20).std(), "vol7": np.sqrt(s("r2", 7))}
    F |= {"volchg": F["vol7"] / F["vol30"], "ivol30": resid.rolling(30, min_periods=20).std(), "beta60": beta,
          "max30": r.rolling(30, min_periods=20).max(), "skew14": s("r3", 14) / s("r2", 14) ** 1.5,
          "downvar14": s("r2dn", 14) / s("r2", 14), "volshock": np.log(m(qv, 3) / med), "qvtrend": np.log(med / med.shift(60)),
          "size": med, "age": D["age"], "impact14": s("absr", 14) / s("hqv", 14), "us_asia30": s("s_us", 30) - s("s_asia", 30)}
    st = (D["s_tb"] / D["s_qv"]).where(D["s_qv"] > 0)
    F |= {"sp7": m(st, 7), "sp28": m(st, 28), "sp_share14": np.log(m(D["s_qv"], 14).where(lambda v: v > 0) / m(qv, 14))}
    basis = m(c / D["s_close"], 7)
    F |= {"sp_minus_pp7": F["sp7"] - F["tk7"], "basis7": basis.where((basis - 1).abs() < 0.2)}  # 1000X contracts: other units
    return {k: v.replace([np.inf, -np.inf], np.nan) for k, v in F.items()}


def universe(D: dict[str, pd.DataFrame], top: int, min_qv: float = fb.MIN_QV) -> pd.DataFrame:
    med = D["qv"].rolling(30, min_periods=15).median()
    return (med.rank(axis=1, ascending=False) <= top) & (med >= min_qv) & (D["age"] >= fb.MIN_AGE)


def market(D: dict[str, pd.DataFrame]) -> dict[str, pd.Series]:
    """13 facts about the market on each day, the same for every coin (build_wide.py)."""
    c, top = D["close"], universe(D, 100)
    r = c.pct_change(fill_method=None).clip(-0.5, 0.5)
    mk, b, btc = r.where(top).mean(axis=1), r["BTCUSDT"], c["BTCUSDT"]
    st = {f"M_mk{n}": mk.rolling(n).sum() for n in (1, 7, 30, 90)} | {f"M_btc{n}": b.rolling(n).sum() for n in (1, 7, 30, 90)}
    return st | {"M_btcv": b.rolling(30).std(), "M_disp": r.where(top).std(axis=1).rolling(7).mean(),
                 "M_fund": D["fund"].where(top).mean(axis=1).rolling(7).mean(),
                 "M_above": (c > c.rolling(50).mean()).astype(float).where(top).mean(axis=1),
                 "M_btc200": btc / btc.rolling(200).mean() - 1}


def rows(D: dict[str, pd.DataFrame], facts: list[str], levels: list[str]) -> list[dict[str, Any]]:
    """The last ROWS days: the coins of the day with their fact ranks, raw levels, volume rank and volatility."""
    F, M = coin_facts(D), market(D)
    u = universe(D, 300, MIN_QV) & D["taker"].rolling(7, min_periods=5).mean().notna() & F["vol30"].notna()
    rank = D["qv"].rolling(30, min_periods=15).median().rank(axis=1, ascending=False)
    keep = u.index[-ROWS:]
    pct = {k: (F[k].loc[keep].where(u.loc[keep]).rank(axis=1, pct=True) - 0.5).to_numpy(np.float32) for k in facts}
    out = []
    for i, d in enumerate(keep):
        on = u.loc[d].to_numpy()
        raw = [F[k[2:]].loc[d].to_numpy(np.float32)[on] if k[:2] == "L_" else np.full(on.sum(), M[k].loc[d], np.float32)
               for k in levels]
        out.append({"day": d, "coins": u.columns[on], "X": np.stack([pct[k][i, on] for k in facts], 1), "levels": np.stack(raw, 1),
                    "rank": rank.loc[d].to_numpy()[on], "vol": F["vol30"].loc[d].to_numpy(np.float32)[on]})
    return out


# ── the two rules ──
def mixes(row: dict[str, Any], cells: list[str], model: dict[str, np.ndarray], waves: dict[str, np.ndarray]) -> dict[str, pd.Series]:
    """One day's weights of each ML book version, before the holding period. A version reads `rank from_to_hold_mix`."""
    Z, out = {}, {}
    for cell in cells:
        lo, hi, _, kind = cell.split("_")
        on, key = (row["rank"] > int(lo)) & (row["rank"] <= int(hi)), (lo, hi, kind[:3] == "rff")
        if on.sum() < fb.MIN_NAMES:
            continue
        if key not in Z:
            X = (pd.DataFrame(row["X"][on]).rank(pct=True) - 0.5).to_numpy(np.float32)
            X = np.nan_to_num(X) * 2 * 3**0.5 / 2                       # no fact: neutral, as in the test
            if key[2]:
                X = np.concatenate([np.cos(X @ waves["turn"] + waves["shift"]), X * 0.5], 1)
            iv = np.nan_to_num(1 / np.clip(row["vol"][on], 0.01, None))[:, None]
            Z[key] = X * iv
            Z[key] = (Z[key] - iv * (Z[key].sum(0) / iv.sum())) / iv.sum()  # dollar neutral
        w = Z[key] @ model[cell]
        out[cell] = pd.Series(np.clip(w / (np.abs(w).sum() + 1e-12), -CAP, CAP), row["coins"][on])
    return out


def boosted(model: dict[str, np.ndarray], name: str, X: np.ndarray) -> np.ndarray:
    """LightGBM's saved trees in numpy: three seeds x 200 trees x 15 nodes; a leaf points at itself."""
    X, r, total = X.astype(np.float64), np.arange(len(X))[:, None], 0.0
    for feature, cut, left, right, nan_left, value in zip(*(model[f"{name}:{k}"] for k in
                                                          ("feature", "cut", "left", "right", "nan_left", "value")), strict=True):
        t, n = np.arange(len(cut))[None], np.zeros((len(X), len(cut)), int)
        for _ in range(7):  # 8 leaves: at most 7 steps deep
            x = X[r, feature[t, n]]
            n = np.where(np.where(np.isnan(x), nan_left[t, n], x <= cut[t, n]), left[t, n], right[t, n])
        s = value[t, n].sum(1)
        total = total + (s if name.endswith("mean") else 1 / (1 + np.exp(-s))) / 3
    return total


def picks(row: dict[str, Any], cells: list[str], model: dict[str, np.ndarray]) -> dict[str, pd.Series]:
    """One day's longs of each picker version, before the holding period. A version reads `slice_score_coins_hold`."""
    X, scores, out = np.concatenate([row["X"], row["levels"]], 1), {}, {}
    for cell in cells:
        slice_, kind, n, _ = cell.split("_")
        on = row["rank"] > (100 if slice_ == "small" else 0)
        for k in ("up30", "dn30") if kind == "updn" else (kind,):
            if (slice_, k) not in scores and on.any():
                scores[slice_, k] = boosted(model, f"{slice_}_{k}", X[on]).astype(np.float32)  # the lab kept 32 bits
        if not on.any():
            continue
        s = scores[slice_, "up30"] - scores[slice_, "dn30"] if kind == "updn" else scores[slice_, kind]
        a = (pd.Series(s, row["coins"][on]).rank(ascending=False) <= int(n)).astype(float)
        out[cell] = a / max(a.sum(), 1)
    return out


def quarter(day: pd.Timestamp) -> str:
    return f"{day.year}Q{day.quarter}"


@lru_cache(maxsize=2)
def model(q: str) -> dict[str, np.ndarray]:
    path = CONFIG / f"ml_crypto_{q}.npz"
    if not path.exists():
        raise RuntimeError(f"no model for {q}: run wiring_ml/train.py {q} (command at the top of ml_crypto.py)")
    with np.load(path) as z:
        return {k: z[k] for k in z.files}


@lru_cache(maxsize=1)
def fixed() -> tuple[dict[str, Any], dict[str, np.ndarray]]:
    with np.load(CONFIG / "ml_crypto_waves.npz") as z:
        return json.loads((CONFIG / "ml_crypto.json").read_text(encoding="utf-8")), {k: z[k] for k in z.files}


def books(D: dict[str, pd.DataFrame]) -> dict[str, pd.Series]:
    """Both books' weights after the last day of D."""
    cfg, waves = fixed()
    today = D["close"].index[-1] + DAY
    if str(today.year) not in cfg["picks"]:
        raise RuntimeError(f"no versions chosen for {today.year}: run wiring_ml/train.py {quarter(today)}")
    chosen, past = cfg["picks"][str(today.year)], rows(D, cfg["facts"], cfg["levels"])
    got = {}
    for name, one in ((BOOK, lambda r, m: mixes(r, chosen[BOOK], m, waves)), (PICKER, lambda r, m: picks(r, chosen[PICKER], m))):
        total = pd.Series(0.0, D["close"].columns)
        for age, row in enumerate(reversed(past)):
            for cell, w in one(row, model(quarter(row["day"] + DAY))).items():
                hold = int(cell.split("_")[2 if name == BOOK else 3])
                if age < hold:
                    total = total.add(w / hold / len(chosen[name]), fill_value=0.0)
        got[name] = total
    top = universe(D, 100).iloc[-1].astype(float)
    got[PICKER] = (got[PICKER] - top / top.sum() * got[PICKER].sum()) / 2
    got[BOOK] = got[BOOK] / cfg["gross"]
    trading = D["close"].columns[D["close"].iloc[-1].notna()]
    return {k: w[(w.abs() > 1e-9) & w.index.isin(trading)] for k, w in got.items()}


# ── Binance public data ──
def _ask(url: str, **params: Any) -> Any:
    with bulk():  # waits for room in the shared request budget
        return _get(url, **params)


def _hours(sym: str, kind: str, a: pd.Timestamp, today: pd.Timestamp) -> pd.DataFrame:
    n = int((today - a) / pd.Timedelta(hours=1))
    got = _ask(f"{Binance.base}/fapi/v1/{kind}", symbol=sym, interval="1h", startTime=int(a.timestamp() * 1000),
               endTime=int(today.timestamp() * 1000) - 1, limit=n)
    return pd.DataFrame([[float(x) for x in r[:11]] for r in got],
                        pd.DatetimeIndex(pd.to_datetime([r[0] for r in got], unit="ms", utc=True)), range(11))


def read_hours(sym: str, a: pd.Timestamp, today: pd.Timestamp) -> pd.DataFrame:
    h = _hours(sym, "klines", a - pd.Timedelta(hours=1), today)  # one hour more: the first return of the day
    d = day_sums(h[[4, 7, 10]].set_axis(["close", "qv", "tb"], axis=1)).loc[a:]
    p = _hours(sym, "premiumIndexKlines", a, today)[4]
    if len(p) and p.index[-1] < today - pd.Timedelta(hours=1):
        raise RuntimeError(f"premium of {sym} is not complete yet")
    return d.assign(prem=p.groupby(p.index.floor("D")).mean())


def read_days(sym: str, a: pd.Timestamp, today: pd.Timestamp) -> pd.DataFrame:
    got = _ask(f"{Binance.base}/fapi/v1/klines", symbol=sym, interval="1d", startTime=int(a.timestamp() * 1000),
               endTime=int(today.timestamp() * 1000) - 1, limit=(today - a).days)
    d = pd.DataFrame([[float(r[i]) for i in (2, 3, 4, 7, 10)] for r in got],
                     pd.DatetimeIndex(pd.to_datetime([r[0] for r in got], unit="ms", utc=True)), BARS)
    d["taker"] = d["taker"] / d["qv"].where(d["qv"] > 0)
    return d


def kept(name: str, read: Callable[..., pd.DataFrame], coins: list[str], days: int, today: pd.Timestamp,
         end: float) -> pd.DataFrame:
    """Rows by coin and closed day for the last `days` days, from disk and, for what is missing, from Binance."""
    path = CACHE / name
    known = pd.read_parquet(path) if path.exists() else pd.DataFrame({"sym": [], "day": pd.DatetimeIndex([], tz="UTC")})
    last = known.groupby("sym")["day"].max().to_dict()
    first = lambda s: max(last[s] + DAY, today - days * DAY) if s in last else today - days * DAY
    for _ in range(3):
        todo = [s for s in coins if first(s) < today]
        for i in range(0, len(todo), 64):
            if time.monotonic() > end:
                raise RuntimeError(f"{name}: {len(todo) - i} coins left to read, goes on at the next try")
            got = fb._many(lambda s: read(s, first(s), today), todo[i:i + 64])
            last |= {s: today - DAY for s, d in got.items() if not len(d)}  # listed today: no closed bar yet
            got = {s: d for s, d in got.items() if len(d) and d.index[-1] == today - DAY}  # yesterday or it did not answer
            if got:
                new = pd.concat(got, names=["sym", "day"]).astype(np.float32).reset_index()
                known = pd.concat([known, new], ignore_index=True)
                last |= dict.fromkeys(got, today - DAY)
                known = known[known["day"] >= today - (days + 10) * DAY]
                CACHE.mkdir(parents=True, exist_ok=True)
                tmp = CACHE / f"{name}.{os.getpid()}.tmp"
                known.to_parquet(tmp)
                os.replace(tmp, path)
    if todo := [s for s in coins if first(s) < today]:
        raise RuntimeError(f"{name}: {len(todo)} coins did not answer, first {todo[0]}")
    return known[known["day"] >= today - days * DAY]


def spot(coins: pd.Index, today: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """Daily spot bars of the coins that have a spot market (1000PEPE's is PEPE). The spot limit is apart from the futures one."""
    listed = {r["symbol"] for r in _get(f"{SPOT}/ticker/price")}
    pairs = {s: n for s in coins for n in dict.fromkeys((s, re.sub("^1000000", "", s), re.sub("^1000", "", s))) if n in listed}
    read = lambda s: _get(f"{SPOT}/klines", symbol=pairs[s], interval="1d", limit=HOURS + 1)
    got: dict[str, Any] = {}
    for _ in range(2):  # an empty answer is no answer: a listed pair has a bar of today at least
        got |= {s: x for s, x in fb._many(read, [s for s in pairs if s not in got]).items() if x}
    if len(got) < len(pairs):
        raise RuntimeError(f"spot: {len(pairs) - len(got)} of {len(pairs)} coins did not answer")
    at = lambda k: pd.DataFrame({s: pd.Series([float(r[k]) for r in x], pd.to_datetime([r[0] for r in x], unit="ms", utc=True))
                                 for s, x in got.items()})
    return {"s_close": at(4), "s_qv": at(7), "s_tb": at(10)}


def ages(close: pd.DataFrame, onboard: dict[str, int]) -> pd.DataFrame:
    """Days a coin has traded, by day. The lab's own count where it knew the coin: Binance's listing date restarts on a relisting."""
    known, day0 = fixed()[0]["ages"], pd.Timestamp(fixed()[0]["ages_on"], tz="UTC")
    listed = lambda s: pd.Timestamp(onboard[s], unit="ms", tz="UTC").floor("D") if s in onboard else close[s].first_valid_index()
    since = {s: day0 - (known[s] - 1) * DAY if s in known else listed(s) for s in close}
    out = pd.DataFrame({s: (close.index - since[s]).days + 1.0 for s in close}, close.index)
    return out.where(close.notna())


def read(today: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """Everything `books` needs, from days closed before `today`."""
    end = time.monotonic() + SECONDS
    coins = fb.coins()
    onboard = {s["symbol"]: s["onboardDate"] for s in _ask(f"{Binance.base}/fapi/v1/exchangeInfo")["symbols"]}
    long = kept("days.parquet", read_days, coins, DAYS, today, end)
    days = pd.date_range(end=today - DAY, periods=DAYS, freq="D")
    names = sorted(long["sym"].unique())  # with the coins that stopped trading while this ran
    wide = lambda d, k: d.pivot(index="day", columns="sym", values=k).reindex(index=days, columns=names).astype(float)
    D = {k: wide(long, k) for k in BARS}
    D["age"] = ages(D["close"], onboard)
    u = universe(D, 300, MIN_QV).iloc[-ROWS:].any()
    members = u.index[u]
    hours = kept("hours.parquet", read_hours, [s for s in coins if s in members], HOURS, today, end)
    D |= {k: wide(hours, k) for k in SUMS}
    for k, of in (("close", coins), ("hqv", [s for s in coins if s in members])):  # `kept` takes an empty answer for "no bar yet"
        if (have := int(D[k].iloc[-1].reindex(of).notna().sum())) < fb.MIN_COINS * len(of):
            raise RuntimeError(f"{k} of {today - DAY:%Y-%m-%d}: only {have} of {len(of)} coins")
    near = days[-HOURS:]
    D["fund"] = f2.funding(near, max(end - time.monotonic(), 5)).reindex(index=days, columns=names)
    return D | {k: v.reindex(index=days, columns=names) for k, v in spot(members, today).items()}


@lru_cache(maxsize=1)
def targets(today: pd.Timestamp) -> dict[str, pd.Series]:
    """Read once a day for both books. An error is not remembered."""
    return books(read(today))


def target(now: float, name: str) -> pd.Series:
    return targets(pd.Timestamp(now, unit="s", tz="UTC").floor("D"))[name]


def tick(now: float | None = None) -> None:
    for name, file in FILES.items():
        fb.tick(now, file, lambda t, name=name: target(t, name), JUDGE, HALT[name])


def status() -> list[dict[str, Any]]:
    return [fb.status(file, name, TESTED[name]) | {"tier": "MOONSHOT", "venue": "crypto", "halt_pct": HALT[name]} for name, file in FILES.items()]
