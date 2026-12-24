"""Coin picks: rank, grade, honest chance, stop, target and size for every coin, from facts closed at the end of the last UTC day.

The rank is Flow Book v2's own two answers, half each: today's score of the coin and the weight the book already wants to hold. It reads the live module (`lemma.forwardtest.flow_v2`), so it adds no feed.

    D, _ = flow_v2.panel(now)              the facts of the live book
    s = score(D)                           day x coin, 0 (best short) to 1 (best long)
    T = picks(D["close"], s, rules, bans)  one row a coin: side, grade, chance, stop, target, size

Trade as tested: enter at 04:00 UTC after the day closed, hold at most 7 days, the best 10 long and the worst 10 short, the same money on both sides, a new seventh of the account each day.
Never one side alone: the long picks alone lost money in every year the market fell.

    python coin_rank.py        today's list from the live books' caches (read only), and a check against the research score
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "src"))
from lemma.forwardtest import flow_v2 as f2  # noqa: E402

WIDEST = .6  # a short stop is never further away than this: tested, it costs nothing (f7_wild.py), and a coin can rise 18-fold in a week
GRADES = (("A", .97), ("B", .94), ("C", .88), ("D", .75), ("F", 0.))


def score(D: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """D as flow_v2.panel gives it: close, qv, taker, fund, oi, oiv, ls, tta. The groups, sums and slices are flow_v2's."""
    F, close = f2.facts(D), D["close"]
    num, den = np.zeros(close.shape), np.zeros(close.shape)
    for top, share in f2.UNI.items():
        u = f2.universe(close, D["qv"], top).to_numpy() & ~np.isnan(F["tk7"])
        G = {}
        for g, names in f2.GROUPS.items():
            r = [(-1 if g in f2.MINUS else 1) * f2._rank(np.where(u, F[k], np.nan)) for k in names]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)  # a coin outside the slice has no rank at all
                G[g] = np.nan_to_num(f2._rank(np.nanmean(r, axis=0)))
        for names in f2.SETS:
            num += np.nan_to_num(f2._rank(np.where(u, sum(G[g] for g in names), np.nan))) * share / len(f2.SETS)
        den += u * share
    with np.errstate(invalid="ignore"):
        now = pd.DataFrame(np.where(den > 0, num / den, np.nan), close.index, close.columns)
    vol = close.pct_change(fill_method=None).rolling(30, min_periods=20).std().clip(lower=.01)
    want = (f2.grid(D).reindex(index=close.index, columns=close.columns) * vol).where(now.notna())  # undo the inverse-volatility size
    place = lambda x: x.rank(axis=1, pct=True)
    return place(place(now) + place(want))


def usual_move(close: pd.DataFrame, mix: list) -> pd.Series:
    """The usual 7-day move (log) of each coin at the last close: the app's one-week range, src/lemma/brief/horizons.py."""
    r2 = np.log(close.clip(lower=1e-12)).diff() ** 2
    a, b, rest = mix
    long = r2.ewm(halflife=756, min_periods=20).mean() if rest == "slow" else r2.expanding(20).mean()
    return np.sqrt(7 * (a * r2.ewm(alpha=.06, min_periods=20).mean() + b * r2.ewm(halflife=63, min_periods=20).mean() + (1 - a - b) * long)).iloc[-1]


def picks(close: pd.DataFrame, s: pd.DataFrame, rules: dict, bans: set[str] = frozenset(), n: int = 10) -> pd.DataFrame:
    """The last day's table. The stop sits where 1 coin-week in 50 reached, the target where 1 in 20 did. `size`: share of one daily slice for the best n and the worst n, half a side,
    less money on coins that move more. A banned coin is never a long. `beats`: chance to do better than the usual coin over the week; `wins`: chance to make money after costs."""
    p, move, px = s.iloc[-1].dropna(), usual_move(close, rules["mix"]), close.iloc[-1]
    rows = []
    for side, x in (("long", p[[c for c in p.index if c not in bans]]), ("short", 1 - p + 1e-9)):
        lg = side == "long"
        for c, v in x.sort_values(ascending=False).items():
            g = next(k for k, cut in GRADES if v >= cut)
            up, dn = min(np.expm1(rules["up95" if lg else "up98"] * move[c]), 9 if lg else WIDEST), -np.expm1(rules["dn98" if lg else "dn95"] * move[c])
            rows.append(dict(coin=c, side=side, grade=g, place=float(v), price=px[c], stop=px[c] * (1 - dn if lg else 1 + up), target=px[c] * (1 + up if lg else 1 - dn), move7=float(move[c]), **rules["chances"][side][g], size=0.))
    T = pd.DataFrame(rows)
    for _, x in T.groupby("side"):
        x = x.nlargest(n, "place")
        w = 1 / x.move7.clip(lower=.05)
        T.loc[x.index, "size"] = (w / w.sum() / 2).to_numpy()
    return T


def _caches() -> dict[str, pd.DataFrame]:
    """D from the caches the live coin books keep (the bot writes them, this only reads)."""
    root = HERE.parents[3] / "data/cache"
    d = pd.read_parquet(root / "ml_crypto/days.parquet")
    D = {k: d.pivot(index="day", columns="sym", values=k).astype(float) for k in ("close", "qv", "taker")}
    m = pd.read_parquet(root / "flow_v2/metrics.parquet").drop_duplicates(["sym", "day"], keep="last")
    D |= {"fund": pd.read_parquet(root / "flow_v2/funding.parquet").astype(float)} | {k: m.pivot(index="day", columns="sym", values=k).astype(float) for k in ("oi", "oiv", "ls", "tta")}
    ix, cols = pd.date_range(D["close"].index[0], D["close"].index[-1], freq="D"), D["close"].columns
    return {k: v.reindex(index=ix, columns=cols) for k, v in D.items()}


def _bans(cols: pd.Index) -> set[str]:
    """Round 21's do-not-hold list as the live accounts read it: borrow over 100% a year on one of the last three days, or unlocks over 10% of the supply in 60 days."""
    b = json.loads(sorted((HERE.parents[3] / "data/cache/coin_ban").glob("*.json"))[-1].read_text(encoding="utf-8"))
    bad = {k for k, v in b["borrow"].items() if max(v) > b["rule"]["borrow"]} | {k for k, v in b["unlock"].items() if isinstance(v, int | float) and v > b["rule"]["jump"]}
    return {c for c in cols if c.removesuffix("USDT") in bad or c.removesuffix("USDT").removeprefix("1000") in bad}


if __name__ == "__main__":
    rules = json.loads((HERE / "rules.json").read_text(encoding="utf-8"))
    D = _caches()
    day = D["close"].index[-1]
    print("facts closed on", day.date(), "| coins with", {k: int(v.iloc[-1].notna().sum()) for k, v in D.items()})
    s = score(D)
    old = pd.DataFrame(np.load(HERE / "data/flowmix_score_clean.npy"), pd.date_range("2020-01-01", "2026-12-21"), pd.read_parquet(HERE / "data/coins.parquet").key)
    for t in ("2026-12-15", "2026-12-21"):
        a = pd.concat([s.loc[s.index.strftime("%Y-%m-%d") == t].iloc[0].rename(lambda c: "binance:" + c), old.loc[t]], axis=1).dropna()
        same = [len(set(f(a.iloc[:, 0], 10).index) & set(f(a.iloc[:, 1], 10).index)) for f in (pd.Series.nlargest, pd.Series.nsmallest)]
        print(t, "live caches against the research score:", len(a), "coins, rank correlation", round(float(a.rank().corr().iloc[0, 1]), 3), "| shared coins of the best 10 and the worst 10:", same)
    bans = _bans(D["close"].columns)
    print("not to be held:", sorted(bans))
    T = picks(D["close"], s, rules[str(day.year)], bans)
    pd.set_option("display.width", 220)
    print(T[T["size"] > 0].drop(columns=["move7"]).round(4).to_string(index=False))
    T.to_csv(HERE / "today.csv", index=False)
