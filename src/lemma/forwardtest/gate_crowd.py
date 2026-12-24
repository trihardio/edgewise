"""Gate Crowd Book on paper: stand against the crowd on Gate.io, half long and half short, in Binance perps (round 22, lab crypto_new).

The rule is the reviewer's rebuild, `scripts/research/round22/review_crypto_new/` (eng.py, exact.py and round.py, his headline), copied and not
changed (tests/test_gate_crowd.py gives his weights again):
- Coins at 00:00 UTC: the 100 Binance USDT perps with the highest 30-day median volume, at least $2m a day, traded for 60 days or more.
- Facts from Gate's futures statistics, days closed before that moment: who was forcibly closed (long less short liquidations), how much money
  stands behind each account, how one-sided the accounts are. 59 facts, each read in both directions.
- Each fact makes a book a day: long the top fifth, short the bottom fifth, equal parts, half the account a side. What is held is the mean of
  its last 14 daily books. Every January the ten with the best Sharpe since November 2023 are chosen and averaged into one netted book.
  `config/round22/gate_crowd.json` holds the choice, made by `scripts/research/round22/wire_gate_crowd.py`. A year without one stops with an error.

GATE'S ROWS. The daily row fills in its liquidations one to two days late and stays almost empty on about 1 day in 16, so the 24 hourly rows of a
day are added up; open interest and accounts are those of the hour that starts at 23:00, which equal the daily row's. An hour's row holds zeros
and old values until some minutes after the hour. So a finished day is read twice, GAP seconds apart, and is used only when all 24 hours are
there and both readings agree. Otherwise the day stops with an error, the positions stay and the job tries again. Closed days are kept as read in
`data/cache/gate_crowd/`. The test used the daily rows, so single coins can differ from it.

GATE RESCALES OPEN INTEREST. On 23 and 24 December 2026 the whole past of 46 of 201 coins (BNB, LTC, ENA, ZEC and others) fell by one common
factor, 14% to 23% in 25 hours, while their newest row went on matching the ticker. So a day's open interest is kept as first read and never read again,
and a coin whose newest row is over 20% off Gate's own ticker is brought to the ticker's scale. A factor of 1.16 or 0.85 on those coins moves
under 2% of the account, a factor of 0.5 up to 9%.

Costs as reviewed: 0.05% a side plus 0.02% on majors, 0.10% on other coins and 1% on memecoins; real funding. Every coin goes to its target once a
UTC day, some minutes after 00:00 (a day late made 35.4% a year in the review). Own 100,000 USDT account in `gate_crowd.json`; the account is
lean_all.py's.
"""

from __future__ import annotations

import json
import os
import re
import time
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import big_money_lean as bml
from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import lean_all as la
from lemma.forwardtest import miner_all as ma
from lemma.forwardtest import ml_crypto as ml

RULE, FILE = "crypto-gate-crowd-book", "gate_crowd.json"
HALT = 15.0          # percent under the peak: 1.25 x the reviewer's worst fall of 11.8% is 14.8, and 15 is the least; frozen 2026-12-25
TESTED = {"sharpe": 1.80, "year_pct": 34.7, "max_drawdown_pct": 11.8, "window": "2024-01 to 2026-12-22, facts chosen each January",
          "note": "Plan on 10 to 18% a year. 2024 lost 9.0%; 2025 made 56.0% and 2026 71.0%, 23.5 points of it from funding. Without its ten best "
                  "coins 7.7% a year is left. 24.7% at double costs. The 100 coins are the luckiest of six counts tried: the other five made "
                  "18 to 26%. Not proven to add something to the older coin books."}

PICKS: dict[str, list[str]] = json.loads((bot.ROOT / "config/round22/gate_crowd.json").read_text(encoding="utf-8"))["picks"]
CACHE = bot.ROOT / "data" / "cache" / "gate_crowd"
DAY = pd.Timedelta(days=1)
TOP, MIN_QV, MIN_AGE, PARTS, MIN_NAMES = 100, 2e6, 60, 14, 10
KEYS = ["long_liq_usd", "short_liq_usd", "open_interest_usd", "long_users", "short_users"]
READ, KEEP = 80, 150     # days asked of a new coin (Gate answers for about 83 days of hours); days kept. The facts of 2026 and 2027 need 74
OPEN = 600.0             # seconds after 00:00 UTC of the first reading: an hour's row is filled in some minutes late
GAP = 300.0              # seconds between the two readings
OFF = 1.2                # a newest row this many times over or under the ticker's open interest is on another scale
MIN_SHARE = 0.9          # of the coins of the day with Gate's values; the test had 97 to 99%
SECONDS = 100.0          # most time one try may spend on Gate; the next one goes on where it stopped
ALIAS = {"DODOX": "DODO", "LUNA2": "LUNA", "BEAMX": "BEAM", "RAYSOL": "RAY", "BROCCOLI714": "BROCCOLI"}


# ── the rule: frames are UTC day x coin, row d holds what is known when day d has closed ──
def fact(name: str, D: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """One of the 59 facts. D: Gate's five values by KEYS, qv (Binance's dollar volume) and med (its 30-day median)."""
    kind, n = re.fullmatch(r"([a-z_]+?)(\d*)", name).groups()
    n = int(n or 0)
    longs, shorts, interest, lu, su = (D[k] for k in KEYS)
    if kind in ("oi", "share", "vol", "daysgn", "zsum"):
        k = max(1, n // 2)
        if kind == "daysgn":
            return -np.sign(longs - shorts).rolling(n, min_periods=k).mean()
        if kind == "zsum":
            usual = (longs + shorts).rolling(60, min_periods=20).mean().shift(1).clip(lower=500)
            return -((longs - shorts) / usual).clip(-10, 10).rolling(n, min_periods=k).mean()
        x, y = longs.rolling(n, min_periods=k).sum(), shorts.rolling(n, min_periods=k).sum()
        if kind == "share":
            return -(x - y) / (x + y + 1000)
        size, least = (interest, 1e4) if kind == "oi" else (D["qv"], 1e5)
        size = size.rolling(n, min_periods=1).mean()
        return -(x - y) / size.where(size > least)
    heads, money, med = (lu + su).where(lu + su > 20), interest.where(interest > 1e4), D["med"].where(D["med"] > 0)
    if kind == "users_per_vol":
        return np.log(heads) - np.log(med)
    if kind == "oi_per_vol":
        return np.log(money) - np.log(med)
    if kind == "oi_per_user":
        return np.log(money / heads)
    x = np.log({"users_chg": heads, "longusers_chg": lu.where(lu > 10), "shortusers_chg": su.where(su > 10), "oiuser_chg": money / heads,
                "lsr_chg": (y := (lu / su).where((lu > 10) & (su > 10))), "lsr": y}[kind])
    return x - x.shift(n) if n else x


def daily(x: np.ndarray, member: np.ndarray) -> np.ndarray:
    """A day's book: the top fifth of the members long, the bottom fifth short, equal parts, half the account a side."""
    r = pd.DataFrame(np.where(member, x, np.nan)).replace([np.inf, -np.inf], np.nan).rank(axis=1).to_numpy()
    n = np.isfinite(r).sum(1, keepdims=True)
    q = (r - 0.5) / np.maximum(n, 1)
    up, down = (np.where(n >= MIN_NAMES, on, False).astype(float) for on in (q > 0.8, q < 0.2))
    return 0.5 * up / np.maximum(up.sum(1, keepdims=True), 1) - 0.5 * down / np.maximum(down.sum(1, keepdims=True), 1)


def weights(D: dict[str, pd.DataFrame], member: np.ndarray, picks: list[str]) -> np.ndarray:
    """The mean of the chosen facts' books. "+oi7" is the fact oi7 as it is, "-lsr" the fact lsr turned round."""
    return sum((1 if p[0] == "+" else -1) * pd.DataFrame(daily(fact(p[1:], D).to_numpy(), member)).rolling(PARTS, min_periods=1).sum().to_numpy()
               for p in picks) / PARTS / len(picks)


def pick(fill: pd.Timestamp) -> list[str]:
    if str(fill.year) not in PICKS:
        raise RuntimeError(f"no facts were chosen for {fill.year}: run scripts/research/round22/wire_gate_crowd.py")
    return PICKS[str(fill.year)]


# ── Binance's coins and volumes ──
def market(today: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, list[str]]:
    """Dollar volume, its 30-day median, who is a member at the NEXT day's 00:00, by closed day, and the coins that trade now. The bars are
    Miner All's: whichever of the two books runs first reads the day."""
    coins = fb.coins()
    bars = ml.kept(str(ma.CACHE / "days.parquet"), ma._days, coins, ma.DAYS, today, time.monotonic() + SECONDS)
    days = pd.date_range(end=today - DAY, periods=ma.DAYS, freq="D")
    close, qv = (bars.pivot(index="day", columns="sym", values=k).reindex(days).astype(float) for k in ("close", "qv"))
    if (have := int(close.iloc[-1].reindex(coins).notna().sum())) < fb.MIN_COINS * len(coins):
        raise RuntimeError(f"daily bars of {days[-1]:%Y-%m-%d}: only {have} of {len(coins)} coins")
    alive = close.notna() & (qv > 0)
    med = qv.where(alive).rolling(30, min_periods=20).median()
    trades = close.notna().shift(-1)  # is there a bar on the day of the fill?
    trades.iloc[-1] = close.columns.isin(coins)
    fit = med.where((med >= MIN_QV) & (alive.cumsum() >= MIN_AGE) & trades.astype(bool))
    return qv, med, fit.rank(axis=1, ascending=False) <= TOP, coins


# ── Gate's hours ──
def on_gate(sym: str) -> str:
    base = sym.removesuffix("USDT")
    return f"{ALIAS[base]}_USDT" if base in ALIAS else bml.on_gate(sym)


def hours(sym: str, first: pd.Timestamp, now: float, size: dict[str, float]) -> pd.DataFrame:
    """Gate's hourly rows from `first` to this moment, by the hour's start. Empty for a coin Gate never had. size: contracts open by the ticker."""
    name = on_gate(sym)
    rows = bml.ask("contract_stats", contract=name, interval="1h", limit=int(now - first.timestamp()) // 3600 + 1, **{"from": int(first.timestamp())})
    got = pd.DataFrame([[float(r[k]) for k in KEYS] for r in rows], pd.to_datetime([r["time"] for r in rows], unit="s", utc=True), KEYS, dtype=float)
    if rows and size.get(name) and rows[-1]["open_interest"] and abs(np.log(scale := size[name] / float(rows[-1]["open_interest"]))) > np.log(OFF):
        got[KEYS[2]] *= scale
    return got


def add_up(got: pd.DataFrame) -> pd.DataFrame:
    """One row a day that has all its 24 hours: the liquidations added up, open interest and accounts of the hour that starts at 23:00."""
    day = got.index.floor("D")
    out = got.groupby(day).last()
    out[KEYS[:2]] = got[KEYS[:2]].groupby(day).sum()
    return out[got.groupby(day).size() == 24]


def trades(sym: str) -> bool:
    r = bml.ask(f"contracts/{on_gate(sym)}")
    return bool(r) and r["status"] == "trading" and not r["in_delisting"]


def _write(data: str | pd.DataFrame, name: str) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{name}.{os.getpid()}.tmp"
    if isinstance(data, str):
        tmp.write_text(data, encoding="utf-8")
    else:
        data.to_parquet(tmp)
    os.replace(tmp, CACHE / name)


def values(coins: list[str], day: pd.Timestamp, now: float) -> pd.DataFrame:
    """Rows (sym, day, KEYS) of closed days up to `day`, from disk and, for what is missing, from Gate. Raises until `day` was read twice alike."""
    end, path, note = time.monotonic() + SECONDS, CACHE / "days.parquet", CACHE / "first.json"
    known = pd.read_parquet(path) if path.exists() else pd.DataFrame({"sym": [], "day": pd.DatetimeIndex([], tz="UTC")} | {k: [] for k in KEYS})
    last = known.groupby("sym")["day"].max().to_dict()
    seen = json.loads(note.read_text(encoding="utf-8")) if note.exists() else {}
    seen = seen if seen.get("day") == f"{day:%Y-%m-%d}" else {}
    if seen.get("done"):
        return known
    if seen and now < seen["t"] + GAP:
        raise la.Wait(seen["t"] + GAP - now)

    size = {t["contract"]: float(t["total_size"]) for t in bml.ask("tickers")}
    start = day - (READ - 1) * DAY
    todo, fresh = [s for s in coins if last.get(s) != day], {}
    failed, late = [], []
    for s in todo:  # one at a time: 10 a second, Gate allows 20
        if time.monotonic() > end:
            failed.append(s)
            continue
        first = max(last.get(s, start - DAY) + DAY, start)
        got = fb._many(lambda c, a=first: add_up(hours(c, a, now, size)), [s])
        if s not in got:
            failed.append(s)
            continue
        rows = got[s]
        if day in rows.index:
            fresh[s] = [float(x) for x in rows.loc[day]]
        elif trades(s):
            late.append(s)
        past = rows[rows.index < day]
        if len(past):
            known = pd.concat([x for x in (known, past.rename_axis("day").reset_index().assign(sym=s)) if len(x)], ignore_index=True)
    _write(known[known["day"] > day - KEEP * DAY], "days.parquet")
    if failed:
        raise RuntimeError(f"{len(failed)} of {len(todo)} coins were not read on Gate, goes on at the next try")
    if late:
        raise RuntimeError(f"Gate's hours of {day:%Y-%m-%d} are not complete: {', '.join(late[:5])}")
    first_read = {"day": f"{day:%Y-%m-%d}", "t": now, "rows": fresh}
    _write(json.dumps(first_read, ensure_ascii=False), "first.json")
    if not seen:
        raise la.Wait(GAP)
    moved = [s for s, x in fresh.items() if s not in seen["rows"] or not np.allclose(np.delete(x, 2), np.delete(seen["rows"][s], 2), rtol=1e-6)
             or not np.isclose(x[2], seen["rows"][s][2], rtol=0.25)]  # open interest: `hours` may rescale one reading by OFF and not the other
    if moved:
        raise RuntimeError(f"Gate still changes the hours of {day:%Y-%m-%d}: {len(moved)} of {len(fresh)} coins, {', '.join(moved[:5])}")
    new = pd.DataFrame([[s, day, *x] for s, x in fresh.items()], columns=["sym", "day", *KEYS])
    known = pd.concat([known, new], ignore_index=True)
    _write(known[known["day"] > day - KEEP * DAY], "days.parquet")
    _write(json.dumps(first_read | {"done": True}, ensure_ascii=False), "first.json")
    return known


# ── today's target ──
def target(now: float) -> tuple[pd.Series, float]:
    """The day's weights by Binance perp, and no band: every coin goes to its target, as tested."""
    today = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    picks, day = pick(today), today - DAY
    qv, med, member, trading = market(today)
    coins = list(member.columns[member.iloc[-PARTS:].any()])
    known = values(coins, day, now)
    days = pd.date_range(end=day, periods=KEEP, freq="D")
    known = known[known["sym"].isin(coins)]
    D = {k: known.pivot(index="day", columns="sym", values=k).reindex(index=days, columns=coins) for k in KEYS}
    D |= {"qv": qv.loc[days, coins], "med": med.loc[days, coins]}
    now_in = member.loc[day, coins]
    if (has := int(D[KEYS[2]].loc[day, now_in].notna().sum())) < MIN_SHARE * now_in.sum():
        raise RuntimeError(f"Gate has values of only {has} of {now_in.sum()} coins for {day:%Y-%m-%d}")
    w = pd.Series(weights(D, member.loc[days, coins].to_numpy(), picks)[-1], coins)
    w = w.where(w.index.isin(trading), 0.0)  # a coin that stopped trading: its part stays in cash, as in the test
    return w[w.abs() > 1e-9], 0.0


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: from OPEN on it reads the finished day, GAP seconds later it reads it again and trades."""
    la.run(time.time() if now is None else now, FILE, OPEN, target, HALT)


def status() -> dict[str, Any]:
    return fb.status(FILE, RULE, TESTED) | {"tier": "WIN", "venue": "crypto", "halt_pct": HALT}
