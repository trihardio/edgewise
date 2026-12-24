"""Strongest-coin rotation on paper, alone and with a BTC/ETH trend sleeve (round 19, lab "trend"). Two accounts.

The rule is `scripts/research/round19/trend/` (rot.py, core.py, combo.py), copied and not changed (tests/test_coin_rotation.py
gives the lab's weights on the same bars). It decides on closed UTC days and trades once a day, from 00:02:
- Rotation: among the U most traded Binance USDT SPOT coins (30-day median volume, 30+ bars old), hold the K with the best
  positive momentum at 1/K each, or cash while BTC is under its 100-day mean and/or the 50 largest alts under their 50-day mean.
- Trend sleeve: BTC and ETH, spot when long, USDT perp with its real funding when short.
- Each is the equal average of 20 versions, the best by Sharpe on all earlier days, chosen once a year with the lab's code
  (`config/round19/coin_rotation.json`; no year in there, no trade).
- The joint account runs both at full size and scales them down together when they add up to more than 1x.
- Costs as tested, on spot and perp alike: 0.10% plus 2 bps (majors) or 10 bps of slippage a side. A coin Binance stops
  trading leaves at its last price, 2% worse.

It has its own ledger code because flow_book.py prices, charges and funds everything as a perp. Here a plain symbol is spot (no
funding) and `BTCUSDT.P` is the perp. Dead pairs stay in the panel, as in the test: they still count in the volume ranks and in
the alt index. The lab's name filter lost JUP, SYRUP and the one-letter coins; they are back in, as the reviewer advised.
Closed daily bars are kept in `data/cache/coin_rotation/`, so a day costs one small request a coin.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import re
import time
from datetime import UTC, datetime
from typing import Any

import numpy as np
import pandas as pd

from lemma.data.crypto_universe import not_a_coin, stock_tokens
from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb
from lemma.screener.crypto import _get

log = logging.getLogger(__name__)
PICKS = json.loads((bot.ROOT / "config/round19/coin_rotation.json").read_text(encoding="utf-8"))
# HALT: percent under the peak where the account closes for good, 1.25 x the reviewer's rebuilt worst fall. Frozen 2026-12-22.
ROTATION = {"file": "coin_rotation.json", "rule": "crypto-coin-rotation", "halt": 56.0,
            "tested": {"sharpe": 1.34, "year_pct": 60.0, "max_drawdown_pct": 45.1, "window": "2020-01 to 2026-12"}}
JOINT = {"file": "coin_rotation_trend.json", "rule": "crypto-coin-rotation-trend", "halt": 61.0,
         "tested": {"sharpe": 1.46, "year_pct": 77.1, "max_drawdown_pct": 48.5, "window": "2020-01 to 2026-12"}}
SPOT = "https://data-api.binance.vision/api/v3"
CACHE = bot.ROOT / "data" / "cache" / "coin_rotation"
DAY = pd.Timedelta(days=1)
DAYS = 130           # days of bars kept a coin: 90 of momentum, 7 of averaging, 81 for the alt index
MAJOR_DAYS = 1000    # BTC and ETH: a 200-day breakout needs years to forget where it started
DEAD = 0.02          # a coin that stopped trading is sold this much under its last price
LBS = {"14": 14, "30": 30, "60": 60, "90": 90, "mix": (14, 30, 60, 90), "fast": (7, 14, 28), "slow": (60, 120, 200)}
SETS = {"20": (20,), "50": (50,), "100": (100,), "150": (150,), "200": (200,), "fast": (10, 20, 40), "mid": (30, 60, 90),
        "slow": (100, 150, 200), "all": (10, 20, 50, 100, 200)}
COINS = {"btc": (1, 0), "eth": (0, 1), "both": (0.5, 0.5)}
# pegged coins crypto_universe.NOT_COINS lacks: the lab's list of old ones, and three of today's
PEGGED = {"USDS", "USDSB", "PAX", "SUSD", "BKRW", "BIDR", "IDRT", "BVND", "NGN", "RUB", "UAH", "ZAR", "USTC", "FRAX", "LUSD",
          "GUSD", "HUSD", "USDK", "USDJ", "VAI", "EURC", "USDF", "USDQ", "U", "RWUSD", "KGST"}


def side_cost(sym: str) -> float:
    return 1e-3 + (2e-4 if sym.removesuffix(".P") in fb.MAJORS else 1e-3)


def picks(now: float) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The 20 rotation and the 20 trend versions of this year."""
    year = str(datetime.fromtimestamp(now, UTC).year)
    if year not in PICKS["rotation"]:
        raise RuntimeError(f"no versions chosen for {year}: see scripts/research/round19/wiring_rotation/pick_2027.py")
    return PICKS["rotation"][year], PICKS["trend"][year]


# ── the rule ──
def rotation(close: pd.DataFrame, qv: pd.DataFrame, versions: list[dict[str, Any]]) -> pd.DataFrame:
    """Average weights of the versions by UTC day x coin. Row d uses days up to d and is traded at the next 00:00."""
    lc = np.log(close)
    vol = lc.diff().rolling(30, min_periods=20).std()
    rank = qv.rolling(30, min_periods=20).median().rank(axis=1, ascending=False)
    old = close.notna().cumsum() >= 30
    base = [s.split("#")[0] for s in close.columns]
    btc = close["BTCUSDT"]
    alts = (rank.shift(1) <= 50) & ~np.isin(base, ["BTCUSDT", "ETHUSDT"])
    alt = (1 + (close / close.shift(1) - 1).where(alts).clip(-0.9, 3).mean(axis=1).fillna(0)).cumprod()
    up = lambda x, n: x > x.rolling(n, min_periods=int(n * 0.6)).mean()
    gates = {"btc100": up(btc, 100), "alt50": up(alt, 50)}
    gates["both"] = gates["btc100"] & gates["alt50"]
    back = lambda n: lc - lc.shift(n)
    mom = {k: back(n) if isinstance(n, int) else sum(back(i) / i**0.5 for i in n) / len(n)
           for k, n in LBS.items() if k in {v["lb"] for v in versions}}
    out = 0
    for v in versions:
        m = mom[v["lb"]]
        u = (rank <= v["U"]) & old & (m > 0)
        if v["gate"] != "none":
            u = u & gates[v["gate"]].to_numpy()[:, None]
        w = ((m / vol if v["adj"] else m).where(u).rank(axis=1, ascending=False) <= v["K"]).astype(np.float32)
        if v["inv"] == "vt":  # a slot shrinks when its coin moves more than 60% a year
            w = w * (0.60 / (vol * 365**0.5)).clip(upper=1).fillna(0)
        out = out + (w / v["K"]).rolling(v["H"], min_periods=1).mean().fillna(0) / len(versions)
    return out


def _state(d: dict[str, pd.DataFrame], kind: str, n: int) -> pd.DataFrame:
    c, h, lo = d["close"], d["high"].shift(1), d["low"].shift(1)
    if kind == "ma":
        return np.sign(c / c.rolling(n, min_periods=n).mean() - 1)
    if kind == "mom":
        return np.sign(c / c.shift(n) - 1)
    m, out = max(n // 2, 5), pd.DataFrame(0.0, c.index, c.columns)  # an n-day breakout, held until the opposite n/2-day one
    rules = (c > h.rolling(n).max(), c < lo.rolling(n).min(), c < lo.rolling(m).min(), c > h.rolling(m).max())
    for a in c:
        s = 0.0
        for i, (over, under, end_long, end_short) in enumerate(zip(*(r[a] for r in rules), strict=True)):
            if (s > 0 and end_long) or (s < 0 and end_short):
                s = 0.0
            s = -1.0 if under else 1.0 if over else s
            out.iloc[i, out.columns.get_loc(a)] = s
    return out


def trend(d: dict[str, pd.DataFrame], versions: list[dict[str, Any]]) -> pd.DataFrame:
    """Average weights of the BTC/ETH sleeve by UTC day; below zero is short. d: close, high, low of BTCUSDT and ETHUSDT."""
    vol = np.log(d["close"]).diff().rolling(30, min_periods=20).std() * 365**0.5
    signal = {k: sum(_state(d, k[0], n).fillna(0) for n in SETS[k[1]]) / len(SETS[k[1]])
              for k in {(v["kind"], v["ns"]) for v in versions}}
    out = 0
    for v in versions:
        s = signal[v["kind"], v["ns"]]
        w = (s.clip(lower=0) + v["short"] * s.clip(upper=0)) * np.array(COINS[v["coins"]])
        if v["tgt"]:
            w = w * (v["tgt"] / vol).clip(upper=1).fillna(0)
        if v["step"] == "in":
            w = (w * 4).round() / 4
        out = out + w / len(versions)
    return out


def joint(rot: pd.Series, core: pd.Series) -> pd.Series:
    """Both sleeves at full size, scaled down together to 1x gross. Long BTC or ETH is spot, short is the perp."""
    scale = min(1.0, 1 / max(rot.abs().sum() + core.abs().sum(), 1e-9))
    short = core.clip(upper=0).rename(lambda s: f"{s}.P")
    w = pd.concat([rot.add(core.clip(lower=0), fill_value=0.0), short]) * scale
    return w[w.abs() > 1e-9]


# ── Binance spot data ──
def pairs() -> dict[str, bool]:
    """{USDT coin pair: is it trading now}. Pairs that stopped trading are in it."""
    rows = [s for s in _get(f"{SPOT}/exchangeInfo", permissions="SPOT")["symbols"] if s["quoteAsset"] == "USDT"]
    bases = {s["baseAsset"] for s in rows}
    out = {s["symbol"]: s["status"] == "TRADING" for s in rows if re.fullmatch(r"[A-Z0-9]{1,15}", s["baseAsset"])
           and not not_a_coin(s["baseAsset"], bases) and s["baseAsset"] not in PEGGED}
    if sum(out.values()) < 200 or not out.get("BTCUSDT"):
        raise RuntimeError(f"Binance spot lists only {sum(out.values())} trading coins")
    return out


def _daily(sym: str, limit: int) -> list[list[Any]]:
    return _get(f"{SPOT}/klines", symbol=sym, interval="1d", limit=limit)


def history(live: dict[str, bool], today: pd.Timestamp) -> pd.DataFrame:
    """Closed daily bars (sym, day, close, qv) of every pair, from the cache plus what is missing in it."""
    path, cols = CACHE / "spot_1d.parquet", ["sym", "day", "close", "qv"]
    known = pd.read_parquet(path) if path.exists() else pd.DataFrame(columns=cols)
    last, ask = known.groupby("sym")["day"].max().to_dict(), {}
    for s, trading in live.items():
        gap = (today - last[s]).days if s in last else DAYS
        if gap > 1 and (trading or s not in last or gap < 7):  # a pair that stopped is asked a few days longer
            ask[s] = min(gap, DAYS) + 1
    got, old = fb._many(lambda s: _daily(s, ask[s]), list(ask)), pd.Timestamp(0, tz="UTC")
    rows = [(s, pd.Timestamp(r[0], unit="ms", tz="UTC"), float(r[4]), float(r[7])) for s, bars in got.items() for r in bars
            if float(r[5]) > 0 and float(r[3]) > 0 and float(r[4]) > 0]  # a day without a trade is no bar, as in the test
    new = pd.DataFrame([r for r in rows if last.get(r[0], old) < r[1] < today], columns=cols)
    if len(new):
        known = pd.concat([known, new], ignore_index=True) if len(known) else new
        newest = known.groupby("sym")["day"].transform("max")  # a dead pair keeps its last bar, so it is not asked for again
        known = known[(known["day"] >= today - DAYS * DAY) | (known["day"] == newest)]
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = CACHE / f"spot_1d.{os.getpid()}.tmp"
        known.to_parquet(tmp, index=False)
        os.replace(tmp, path)
    if len(got) < len(ask):
        raise RuntimeError(f"daily bars of {len(ask) - len(got)} of {len(ask)} coins not read")
    last = known.groupby("sym")["day"].max().to_dict()
    late = [s for s, trading in live.items() if trading and s in last and last[s] == today - 2 * DAY]
    if last.get("BTCUSDT") != today - DAY or len(late) > 0.01 * len(live):
        raise RuntimeError(f"yesterday's daily bar is not out for {len(late)} coins")
    stocks = known["sym"].str[:-4].isin(stock_tokens())  # their old bars stay in the cache and would keep places in the ranks
    return known[(known["day"] >= today - DAYS * DAY) & ~stocks]


def frames(known: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(close, quote volume) by day x coin. After a gap of more than 3 days a pair is a new coin (`LUNAUSDT#1`), as in the test."""
    k = known.sort_values(["sym", "day"])
    part = (k.groupby("sym")["day"].diff() > 3 * DAY).groupby(k["sym"]).cumsum()
    k = k.assign(col=k["sym"].where(part == 0, k["sym"] + "#" + part.astype(str)))
    return tuple(k.pivot(index="day", columns="col", values=v).astype(np.float32) for v in ("close", "qv"))


def majors(today: pd.Timestamp) -> dict[str, pd.DataFrame]:
    raw, out = {s: _daily(s, MAJOR_DAYS) for s in ("BTCUSDT", "ETHUSDT")}, {}
    for name, i in (("high", 2), ("low", 3), ("close", 4)):
        out[name] = pd.DataFrame({s: pd.Series([float(r[i]) for r in rows], pd.to_datetime([r[0] for r in rows], unit="ms", utc=True))
                                  for s, rows in raw.items()}).astype(np.float32)[lambda x: x.index < today]
    if out["close"].index[-1] != today - DAY or out["close"].isna().any().any():
        raise RuntimeError("BTC and ETH daily bars are not complete")
    return out


def targets(now: float, live: dict[str, bool]) -> dict[str, pd.Series]:
    """Today's target weights of both accounts, from days closed before today's 00:00 UTC."""
    today = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    versions, core_versions = picks(now)
    close, qv = frames(history(live, today))
    newest = close.columns.to_series().groupby([c.split("#")[0] for c in close.columns]).last()
    rot = rotation(close, qv, versions).iloc[-1][newest.to_numpy()].set_axis(newest.index)
    rot = rot[(rot > 1e-9) & rot.index.map(lambda s: live.get(s, False)).to_numpy(bool)]
    core = trend(majors(today), core_versions).iloc[-1]
    return {ROTATION["file"]: rot, JOINT["file"]: joint(rot, core)}


# ── the accounts ──
def prices() -> dict[str, float]:
    spot = {r["symbol"]: float(r["price"]) for r in _get(f"{SPOT}/ticker/price")}
    perp = fb.prices()
    return spot | {f"{s}.P": perp[s] for s in ("BTCUSDT", "ETHUSDT")}


def trade_to(L: dict[str, Any], w: pd.Series, px: dict[str, float], live: dict[str, bool]) -> float:
    """Move the account to the target weights of its equity; returns the cost. A pair that stopped trading leaves 2% worse."""
    eq, cost, pos = L["equity"], 0.0, {}
    for s in sorted(set(L["positions"]) | set(w.index)):
        old = L["positions"].get(s, {"qty": 0.0})
        price = px[s] if s in px else old["price"]
        dead = not s.endswith(".P") and not live.get(s, False)
        qty = 0.0 if dead else float(w.get(s, 0.0)) * eq / price
        c = abs(qty - old["qty"]) * price * (side_cost(s) + DEAD * dead)
        cost += c
        L["coins"][s] = L["coins"].get(s, 0.0) - c
        if qty:
            pos[s] = {"qty": qty, "price": price, "weight": round(qty * price / eq, 5)}
    L["positions"], L["equity"] = pos, eq - cost
    return cost


def rebalance(L: dict[str, Any], w: pd.Series, px: dict[str, float], stamps: dict[str, list[dict[str, Any]]],
              live: dict[str, bool], halt: float, now: float) -> None:
    before = L["equity"]
    got = fb.settle(L, px, stamps, now) if L["positions"] else {"price": 0.0, "funding": 0.0}
    L["peak"] = max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - halt / 100):
        L["killed"], w = now, w.iloc[:0]
    cost = trade_to(L, w, px, live)
    held = pd.Series({s: p["weight"] for s, p in L["positions"].items()}, dtype=float)
    L["since"], L["last"], L["error"], L["next_try"] = L["since"] or now, now, None, 0.0
    L["days"].append({"day": datetime.fromtimestamp(now, UTC).date().isoformat(), "t": now, "equity": round(L["equity"], 2),
                      "ret_pct": round(100 * (L["equity"] / before - 1), 4), "price": round(got["price"], 2),
                      "funding": round(got["funding"], 2), "cost": round(cost, 2), "longs": int((held > 0).sum()),
                      "shorts": int((held < 0).sum()), "gross": round(float(held.abs().sum()), 4),
                      "net": round(float(held.sum()), 4), "late_h": round(now % 86_400 / 3600, 2)})


def tick(now: float | None = None) -> None:
    """The loop's one guarded call: at most one rebalance of each account a UTC day."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        books = {a["file"]: copy.deepcopy(fb.BLANK) | bot._read(a["file"], {}) for a in (ROTATION, JOINT)}
        due = [a for a in (ROTATION, JOINT) if fb.due(books[a["file"]], now)]
        if not due or bot.lid_closed():
            return
        new = copy.deepcopy(books)  # a failed read leaves the ledgers as they were
        try:
            live = pairs()
            want = targets(now, live)
            stamps = {a["file"]: {s: fb._funding(s.removesuffix(".P"), int(books[a["file"]]["last"] * 1000))
                                  for s in books[a["file"]]["positions"] if s.endswith(".P")} for a in due}
            px = prices()
            for a in due:
                rebalance(new[a["file"]], want[a["file"]], px, stamps[a["file"]], live, a["halt"], now)
            books = new
        except Exception as e:  # a failed read must not stop the loop: it is shown and tried again
            log.exception("coin rotation paper job failed")
            for a in due:
                books[a["file"]] |= {"error": f"{type(e).__name__}: {str(e)[:150]}", "next_try": now + fb.RETRY}
        for a in due:
            bot._write(a["file"], books[a["file"]])


def status() -> list[dict[str, Any]]:
    """For the API: flow_book.status of each account. Reads the files only: no network."""
    out = []
    for a in (ROTATION, JOINT):
        s = fb.status(a["file"], a["rule"], a["tested"])
        for p in s["positions"]:
            p["symbol"] = p["symbol"].removesuffix(".P")  # flow_book adds it to every symbol; ours has it on perps already
        out.append(s | {"tier": "MOONSHOT", "venue": "crypto", "halt_pct": a["halt"]})
    return out
