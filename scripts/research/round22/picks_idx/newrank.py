"""The new order for the IDX picks: which stocks to show first, the grade, and the honest chance beside each one. Paper only, nothing here places an order.

    facts(p)            24 facts of every stock and session from daily bars alone (sessions x stocks; row t is known at the close of t)
    learned(X, models)  four scores of boosted trees, pure numpy, no extra package
    rank(...)           one session: how many of the six scores put a stock in the day's best 5%, grade A to F, best first
    live(session)       today's table from the app's own feeds (Yahoo bars, the exchange's daily summary, the neural nets, the Vote Book's voters)

Six scores: the neural ranking (`forwardtest/idx_neural.py`), the weight the Vote Book's sixty voters give a stock (`idx_vote.py`), and four learned here: place within the day, extra return over the
day, chance to end in the day's best tenth, chance to beat costs, all for 20 sessions from the next open. Refit the four each January with `lean.py models <year>`.

A = four or more of six in the best 5%; B = three; C = one or two; D = none; F = none, and in the lower two fifths of the learned extra return. Tested: `chance.json`, 2013 to 2026, after costs.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
FACTS = ("calmstr", "r20", "r5", "r1", "high", "atr", "rvol", "v20", "stretch", "foreign", "m60", "m120", "m252", "low", "eff60", "vt", "up20", "max20", "ma200", "still", "old", "breadth", "x20", "regime")
GOALS = ("rank", "ret", "top", "up")
MIN_VALUE, MIN_PRICE, BEST = 1e9, 60, 0.95


def facts(p: dict[str, Any], take: Any = lambda f: f.iloc[-1]) -> tuple[dict[str, Any], pd.DataFrame]:
    """`p`: C, H (dividends reinvested, NaN on a day without a trade), R (quoted close), V (shares), X (IHSG close), net and val (foreign net buying and traded value in rupiah). Returns the facts and who is liquid.
    `take` cuts each fact at once (the last session for live use), so a long history does not fill the memory."""
    C, H, V, X = p["C"], p["H"], p["V"].fillna(0), p["X"]
    cf = C.ffill(limit=20)
    value = (p["R"] * V).fillna(0)
    v20 = value.rolling(20).median()
    liq = (v20 >= MIN_VALUE) & (p["R"] >= MIN_PRICE) & C.notna()
    r1, lr = cf / cf.shift(1) - 1, np.log(cf / cf.shift(1))
    pct = lambda f: f.where(liq).rank(axis=1, pct=True)
    out = {"calmstr": take(pct((cf / cf.shift(252) - 1) / r1.rolling(250, min_periods=200).std())), "r20": take(pct(cf / cf.shift(20) - 1)), "r5": take(pct(cf / cf.shift(5) - 1)), "r1": take(r1),
           "high": take(cf / H.rolling(250, min_periods=120).max()), "atr": take(r1.abs().rolling(20).mean()), "rvol": take(V / V.rolling(20).mean().shift(1)), "v20": take(v20), "stretch": take(cf / cf.rolling(50).mean() - 1),
           "foreign": take((p["net"].rolling(20, min_periods=15).sum() / p["val"].rolling(20, min_periods=15).sum()).reindex(index=C.index, columns=C.columns))}
    for n in (60, 120, 252):
        out[f"m{n}"] = take(cf / cf.shift(n) - 1)
    out["low"] = take(cf / cf.rolling(250, min_periods=120).min() - 1)
    out["eff60"] = take(np.log(cf / cf.shift(60)).abs() / lr.abs().rolling(60).sum())
    out["vt"] = take(value.rolling(20).mean() / value.rolling(120, min_periods=60).mean())
    out["up20"] = take((lr > 0).astype(float).rolling(20).mean())
    out["max20"] = take(lr.rolling(20).max())
    out["ma200"] = take(cf / cf.rolling(200).mean() - 1)
    out["still"] = take((V <= 0).astype(float).rolling(60).mean())
    out["old"] = take((C.notna().cumsum() >= 750).astype(float))
    ma50 = cf.rolling(50, min_periods=50).mean()
    known = ma50.notna() & cf.notna()
    breadth = ((cf > ma50) & known).sum(axis=1) / known.sum(axis=1).where(known.sum(axis=1) >= 60)
    s50, s200 = X.rolling(50).mean(), X.rolling(200).mean()
    regime = pd.Series(np.where((X > s200) & (s50 > s200), 1.0, np.where((X < s200) & (s50 < s200), -1.0, 0.0)), X.index)
    for k, s in (("breadth", breadth), ("x20", X / X.shift(20) - 1), ("regime", regime)):
        out[k] = take(pd.DataFrame(np.broadcast_to(s.to_numpy("float32")[:, None], C.shape), C.index, C.columns))
    return out, liq


def trees(x: np.ndarray, m: dict[str, np.ndarray]) -> np.ndarray:
    """Mean raw output of a saved forest for rows `x`. Missing values take the branch the trees learned for them."""
    s = np.zeros(len(x))
    for t in range(m["feature"].shape[0]):
        at = np.zeros(len(x), int)
        for _ in range(int(m["depth"])):
            f = m["feature"][t, at]
            v = x[np.arange(len(x)), np.maximum(f, 0)]
            left = np.where(np.isnan(v), m["missing_left"][t, at], v <= m["cut"][t, at])
            at = np.where(f < 0, at, np.where(left, m["left"][t, at], m["right"][t, at]))
        s += m["value"][t, at]
    return s / float(m["forests"])


def learned(x: np.ndarray, models: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    return {g: trees(x, {k.split("__")[1]: v for k, v in models.items() if k.startswith(g + "__")}) for g in GOALS}


def rank(neural: pd.Series, vote: pd.Series, four: pd.DataFrame, market: float) -> pd.DataFrame:
    """One session's liquid stocks, best first. `neural` and `four`: higher is better; `vote`: the voters' weight (0 = nobody holds it); `market`: share of stocks over their 50-day average."""
    names = four.index
    pos = lambda s: s.reindex(names).rank(pct=True)
    s = pd.DataFrame({"neural": pos(neural), "vote": pos(vote.where(vote > 0)), **{g: four[g].rank(pct=True) for g in GOALS}}).fillna(0.0)
    t = pd.DataFrame({"votes": (s >= BEST).sum(axis=1), "mean": s.mean(axis=1), "ret": s["ret"]})
    t["grade"] = np.select([t.votes >= 4, t.votes == 3, t.votes >= 1, t.ret >= 0.4], ["A", "B", "C", "D"], "F")
    table = {(r["new_grade"], r["market"][:4]): r for r in json.loads((HERE / "chance.json").read_text(encoding="utf-8"))["rows"]}
    say = lambda g: table.get((g, "weak" if market < 0.4 else "fair"))
    for k in ("up20", "win20", "loss20", "mean20", "plus10_first", "minus10_first"):
        t[k] = [say(g)[k] for g in t.grade]
    t["order"] = t.votes + t["mean"]
    return t.sort_values("order", ascending=False).drop(columns=["order", "ret"])


def live(session: pd.Timestamp) -> pd.DataFrame:
    """Reads the app's own feeds. The Vote Book's file is only read, never played forward here."""
    from lemma.brief import data as brief_data
    from lemma.forwardtest import idx_ban, idx_neural, idx_panel
    p = idx_panel.load(session)
    w = idx_neural.exchange(p)
    m = idx_neural.total_return(p, w)
    keep = [c for c in m["C"].columns if len(c) == 7]
    o = brief_data.official_panel()
    foreign = lambda f: f.rename(columns=lambda c: f"{c}.JK").reindex(index=m["C"].index, columns=keep)
    X, liq = facts({**{k: m[k][keep] for k in "CHRV"}, "X": m["X"], "net": foreign((o["fbuy"] - o["fsell"]) * o["raw_close"]), "val": foreign(o["value"])})
    names = liq.columns[liq.iloc[-1]]
    x = np.column_stack([X[k][names].to_numpy(float) for k in FACTS])
    with np.load(HERE / "models_2027.npz") as z:
        four = pd.DataFrame(learned(x, dict(z)), names)
    day = idx_neural.facts(m, idx_neural.FIXED["sectors"] if "sectors" in idx_neural.FIXED else {})
    want, _ = idx_ban._votes(session)
    vote = pd.Series({k if k.endswith(".JK") else f"{k}.JK": v for k, v in want.items()}, dtype=float).reindex(names).fillna(0.0)
    return rank(idx_neural.score(day), vote, four, float(X["breadth"].iloc[0]))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(HERE.parents[3] / "src"))
    print(live(pd.Timestamp(sys.argv[1])).head(12).round(2).to_string())
