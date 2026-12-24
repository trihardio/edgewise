"""The order of the crypto picks: every coin ranked from best long to best short once a UTC day (round 22, lab picks_coins).

The screener's own score did not sort coins and chart patterns added nothing (picks_coins/report.md); this ranking by money flow, funding and open
interest did. It is `scripts/research/round22/picks_coins/coin_rank.py`, copied: half Flow Book v2's score of the day, half the weight that book wants.
- `tag(rows, coins)` puts a place, a grade, its measured chance and the reasons on each crypto setup and limit plan, and puts the best-ranked first.
  Nothing is hidden: a coin without a rank (listed on Bybit only, too new or too small) sits in the middle, in its old order.
- The chance belongs to the grade over the next 7 days with the ranking's own stop and target, not to the setup beside it.
- `places`, `usual_move` and `levels` are shared with `forwardtest/coin_pick_book.py`, which ranks by another score.

It reads the files Flow Book v2 and the ML Book keep and fetches nothing: without the crypto bot there is no rank, and the old order stands.
"""

from __future__ import annotations

import json
import logging
import os
import time
import warnings
from typing import Any

import numpy as np
import pandas as pd

from lemma.screener import CACHE

log = logging.getLogger(__name__)
ROOT = CACHE.parents[2]
DATA, DIR = CACHE.parent, CACHE / "coin_rank"
RULES: dict[str, Any] = json.loads((ROOT / "config/round22/coin_rank.json").read_text(encoding="utf-8"))
GRADES = (("A", .97), ("B", .94), ("C", .88), ("D", .75), ("F", 0.))
WIDEST = .6          # a short's stop is never further away: 1.5 points a year less in the test (2022-26), and the worst short loses 63%, not 259%
TOP = 150            # the slice the reasons are measured in: Flow Book v2's largest
ROWS = 85            # days the last row of the score reads: 20 days of tranches, 30 of facts, 31 of open interest
OLD = 3              # days the newest facts may be old: acting three days late cost the tested book 1 to 5 points a year
SAYS = {             # group of facts: (high is good for a long, high is good for a short)
    "flowM": ("buyers were more active than in {} of coins", "sellers were more active than in {} of coins"),
    "carryM": ("cheap to hold: funding is lower than in {} of coins", "longs pay up to hold it: funding is higher than in {} of coins"),
    "flowOI": ("more buying against open positions than in {} of coins", "more selling against open positions than in {} of coins"),
    "crowd": ("the crowd is less in it than in {} of coins", "more crowded than {} of coins")}
STRONG = .65         # a group counts as a reason from here


def rules(day: pd.Timestamp) -> dict[str, Any]:
    if str(day.year) not in RULES:
        raise RuntimeError(f"no coin ranges and chances for {day.year}: run scripts/research/round22/wire_coin_pick_book.py")
    return RULES[str(day.year)]


# ── shared with the Coin Pick Book ──
def places(p: pd.Series, bans: set[str] | frozenset[str] = frozenset()) -> dict[str, pd.Series]:
    """{side: place of each coin, 1 = best}. p: 0 (best short) to 1 (best long). A banned coin comes after every other long."""
    p = p.dropna()
    return {"long": (p - 2 * p.index.isin(bans)).rank(ascending=False, method="first").astype(int),
            "short": p.rank(method="first").astype(int)}


def usual_move(close: pd.DataFrame, mix: list[Any], past: dict[str, Any] | None = None) -> pd.Series:
    """The usual 7-day move (log) of each coin at the last close: the app's one-week range (brief/horizons.py). `past` holds the sums of the slow
    part before `close` began, {"day", "coins": {coin: [sum, weight]}}; without it a coin's history starts with `close`."""
    r2, (a, b, rest) = np.log(close.clip(lower=1e-12)).diff() ** 2, mix
    if rest != "slow" or b:
        raise RuntimeError("the coin range has a new form: wire_coin_pick_book.py must be run again")
    s = slow_sums(close, past)
    long = pd.Series({c: x / w if w > 0 else np.nan for c, (x, w) in s["coins"].items()}).reindex(close.columns)
    v = a * r2.ewm(alpha=.06, min_periods=20).mean().iloc[-1] + (1 - a) * long
    return np.sqrt(7 * v).where(close.iloc[-1].notna())


def slow_sums(close: pd.DataFrame, past: dict[str, Any] | None = None) -> dict[str, Any]:
    """The slow variance's running sums at the last close, half-life 756 days, as pandas' ewm(adjust=True) keeps them."""
    lam, r2 = .5 ** (1 / 756), np.log(close.clip(lower=1e-12)).diff() ** 2
    day = pd.Timestamp(past["day"], tz=close.index.tz) if past else None
    if day is None or not close.index[0] <= day <= close.index[-1]:
        past, day = {"coins": {}}, None
    age = np.arange(len(close))[::-1]
    out = {}
    for c in close:
        x, old = r2[c].to_numpy(), past["coins"].get(c)
        new = np.isfinite(x) & (True if old is None else np.asarray(close.index > day))
        w = lam ** age[new]
        s, n = float(x[new] @ w), float(w.sum())
        if old is not None:
            back = lam ** (close.index[-1] - day).days
            s, n = s + old[0] * back, n + old[1] * back
        out[c] = [s, n]
    return {"day": f"{close.index[-1]:%Y-%m-%d}", "coins": out}


def levels(move: pd.Series, side: str, rule: dict[str, Any]) -> tuple[pd.Series, pd.Series]:
    """(stop, target) as shares of the entry price: the stop where 1 coin-week in 50 of earlier years reached, the target where 1 in 20 did."""
    up, down = (lambda k: np.expm1(rule[k] * move)), (lambda k: -np.expm1(rule[k] * move))
    if side == "long":
        return down("dn98").clip(upper=.95), up("up95").clip(upper=9)
    return up("up98").clip(upper=WIDEST), down("dn95").clip(upper=.95)


# ── the day's ranking ──
def score(D: dict[str, pd.DataFrame]) -> tuple[pd.Series, dict[str, pd.Series]]:
    """(0 = best short to 1 = best long, the four groups of facts behind it) on the last day of D, as `flow_v2.panel` shapes it."""
    from lemma.forwardtest import flow_v2 as f2
    F, close = f2.facts(D), D["close"]
    num, den, why = np.zeros(close.shape), np.zeros(close.shape), {}
    for top, share in f2.UNI.items():
        u = f2.universe(close, D["qv"], top).to_numpy() & ~np.isnan(F["tk7"])
        G = {}
        for g, names in f2.GROUPS.items():
            r = [(-1 if g in f2.MINUS else 1) * f2._rank(np.where(u, F[k], np.nan)) for k in names]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)  # a coin outside the slice has no rank at all
                G[g] = f2._rank(np.nanmean(r, axis=0))
        if top == TOP:
            why = {g: pd.Series(G[g][-1] + .5, close.columns) for g in SAYS}
        for names in f2.SETS:
            total = sum(np.nan_to_num(G[g]) for g in names)
            num += np.nan_to_num(f2._rank(np.where(u, total, np.nan))) * share / len(f2.SETS)
        den += u * share
    with np.errstate(invalid="ignore"):
        now = pd.Series(np.where(den[-1] > 0, num[-1] / den[-1], np.nan), close.columns)
    vol = close.pct_change(fill_method=None).tail(30).std().clip(lower=.01)
    want = (f2.grid(D).iloc[-1].reindex(close.columns) * vol).where(now.notna())  # undo the inverse-volatility size
    return (now.rank(pct=True) + want.rank(pct=True)).rank(pct=True), why


def facts() -> dict[str, pd.DataFrame]:
    """The last ROWS days of the facts the live books keep on disk, up to the last day that is complete in all of them."""
    d = pd.read_parquet(DATA / "ml_crypto/days.parquet", columns=["sym", "day", "close", "qv", "taker"])
    m = pd.read_parquet(DATA / "flow_v2/metrics.parquet", columns=["sym", "day", "oi", "oiv", "ls", "tta"]).drop_duplicates(["sym", "day"], keep="last")
    fund = pd.read_parquet(DATA / "flow_v2/funding.parquet")
    D = {k: d.pivot(index="day", columns="sym", values=k) for k in ("close", "qv", "taker")}
    D |= {k: m.pivot(index="day", columns="sym", values=k) for k in ("oi", "oiv", "ls", "tta")} | {"fund": fund}
    n = {k: D[k].notna().sum(axis=1) for k in ("close", "oi", "fund")}
    full = [t for t in n["close"].index[-OLD:] if all(x.get(t, 0) >= .9 * x.get(t - pd.Timedelta(days=1), np.inf) for x in n.values())]
    if not full:
        raise RuntimeError("the day's coin facts are not complete")
    ix = pd.date_range(end=full[-1], periods=ROWS, freq="D")
    return {k: v.reindex(index=ix, columns=D["close"].columns).astype(float) for k, v in D.items()}


def _bans() -> tuple[dict[str, float], dict[str, float], dict[str, float]]:
    """(loan rates, unlocks, rule) of the newest do-not-hold list the live accounts wrote."""
    files = sorted((DATA / "coin_ban").glob("20*.json"))
    b = json.loads(files[-1].read_text(encoding="utf-8")) if files else {}
    return b.get("borrow", {}), b.get("unlock", {}), b.get("rule", {})


def build(D: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """The ranking of D's last day: {"day", "of", "coins": {perp: {"long": {...}, "short": {...}}}}."""
    from lemma.forwardtest import coin_ban as cb
    day = D["close"].index[-1]
    p, groups = score(D)
    p, chance = p.dropna(), rules(day)["chances"]
    rates, unlocks, rule = _bans()
    bad = {c: w for c in p.index if rule and (w := cb.why(rates.get(cb.bare(c), []), unlocks.get(cb.bare(c)), rule))}
    place, coins = places(p, set(bad)), {}
    for c, v in p.items():
        coins[c] = {}
        for side in ("long", "short"):
            x = v if side == "long" else 1 - v + 1e-9
            g = "F" if side == "long" and c in bad else next(k for k, cut in GRADES if x >= cut)
            good, against = [], [bad[c]] if side == "long" and c in bad else []
            for name, says in SAYS.items():
                if np.isnan(q := float(groups[name][c])):
                    continue
                if max(q, 1 - q) >= STRONG:
                    (good if (q > .5) == (side == "long") else against).append(says[0 if q > .5 else 1].format(f"{min(max(q, 1 - q), .99):.0%}"))
            coins[c][side] = {"place": int(place[side][c]), "of": len(p), "grade": g, **{k: chance[side][g][k] for k in ("beats", "wins")},
                              "why": good, "against": against}
    return {"day": f"{day:%Y-%m-%d}", "of": len(p), "coins": coins}


def today(now: float | None = None) -> dict[str, Any]:
    """The newest ranking, made once a day and kept in data/cache/screener/coin_rank/. Raises when the facts are missing or too old."""
    D, first = facts(), pd.Timestamp(now or time.time(), unit="s", tz="UTC").floor("D") - pd.Timedelta(days=OLD)
    day = D["close"].index[-1]
    if day < first:
        raise RuntimeError(f"the newest coin facts are of {day:%Y-%m-%d}")
    path = DIR / f"{day:%Y-%m-%d}.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    got = build(D)
    DIR.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(got, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)
    for old in sorted(DIR.glob("20*.json"))[:-30]:
        old.unlink(missing_ok=True)
    return got


def place(row: dict[str, Any]) -> float:
    """Where a tagged setup stands, 0 (best) to 1. Nothing known counts as the middle, as in the lab's score."""
    r = row.get("coin_rank")
    return r["place"] / r["of"] if r else .5


def tag(rows: list[dict[str, Any]], coins: list[dict[str, Any]] | None, now: float | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """(the setups, best-ranked coin first, and what to say about the order). Each setup gets `coin_rank`, or None; each coin of the limit plans gets
    {"long", "short"}, and its place in the list stays: the plans of one coin have two places. No row is added or dropped."""
    try:
        got, error = today(now), None
    except Exception as e:  # noqa: BLE001 - without a ranking the scan stands in its old order and says so
        log.warning("coin ranking: %s: %s", type(e).__name__, e)
        got, error = {"day": None, "of": 0, "coins": {}}, f"No coin ranking today, so the old order stands ({str(e)[:120] or type(e).__name__})."
    of = lambda symbol: got["coins"].get(symbol.split(":")[-1].removesuffix(".P"))
    for r in rows:
        r["coin_rank"] = (of(r["symbol"]) or {}).get(r["side"])
    for c in coins or []:
        c["coin_rank"] = of(c["symbol"])
    return sorted(rows, key=place), {
        "day": got["day"], "of": got["of"], "error": error,
        "note": error or (f"Ordered by the coin ranking of {got['day']}: {got['of']} coins, best long to best short, from who is buying, funding and open "
                          "interest. The chance is that grade's record over the next 7 days with the ranking's own stop and target, not this setup's. "
                          "Coins without a rank sit in the middle.")}
