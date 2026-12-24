"""The order of the IDX swing picks and the honest chance beside each one ("New Three", round 22, lab picks_idx).

    tag(rows)         a finished IDX swing scan in the new order, each row with its `stock_rank`, and a note about the order
    ranking(session)  every liquid stock of that session, best first (saved once a session)

It changes the order and adds the chance. No setup is dropped or added, and grade, plan and size stay as the scan made them.

Six scores after the close: the ranking of `idx_neural`, the weight the Vote Book's sixty voters give a stock, and four small forests on
24 facts from daily bars and foreign buying (place in the day, extra return over the day, chance to be in the day's best tenth, chance
to beat costs; all for 20 sessions from the next open). A stock's place is the number of scores that put it in the day's best 5%, ties by
the mean of the six. Grade A = four or more, B = three, C = one or two, D = none, F = none and in the lower two fifths of the extra
return. What each grade earned from 2013 to 2026 sits in `config/round22/idx_new_three.json`.

Read before trusting it: grade A was up 53 times in 100 over 20 sessions, after costs. That says nothing about a setup's own stop and
target, and nothing was found for holds of a day, so the intraday list keeps its order. Trust the grade, not the exact place: with
other forests of the same kind only 4 of 9 names stayed among the first three.

The voters' file and the books' daily bars are only read here, because a scan runs in its own process beside the bot. The forests are
refitted each January with `scripts/research/round22/picks_idx/lean.py models <year>` and brought in by `wire_idx_order.py`.
"""

from __future__ import annotations

import json
import logging
import uuid
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.screener import CACHE

log = logging.getLogger(__name__)
CONFIG = Path(__file__).resolve().parents[3] / "config" / "round22"
SAVED = CACHE / "idx_order"
FACTS = ("calmstr", "r20", "r5", "r1", "high", "atr", "rvol", "v20", "stretch", "foreign", "m60", "m120", "m252", "low", "eff60", "vt",
         "up20", "max20", "ma200", "still", "old", "breadth", "x20", "regime")
GOALS = ("rank", "ret", "top", "up")
SAYS = {"neural": "the neural ranking", "vote": "the Vote Book's voters", "rank": "the model of who beats the other stocks",
        "ret": "the model of the extra return", "top": "the model of who ends in the best tenth", "up": "the model of who earns more than the costs"}
MIN_VALUE, MIN_PRICE, BEST = 1e9, 60, 0.95
SESSIONS = 800          # what the neural facts and the voters read
STALE_DAYS = 7          # when a session cannot be ranked yet, a ranking up to this old still orders the list


@lru_cache(maxsize=1)
def tested() -> dict[str, Any]:
    return json.loads((CONFIG / "idx_new_three.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def models() -> dict[str, np.ndarray]:
    with np.load(CONFIG / tested()["models"]) as z:
        return {k: z[k] for k in z.files}


# ── the scores ──
def units(p: dict[str, Any]) -> pd.DataFrame:
    """What to multiply a day's share count by to count it in today's shares: a 1:5 split must not look like five times the trading."""
    real = p["R"].ffill()
    action = p["prev"].where(p["prev"] > 0) / real.shift(1)  # the exchange's reference price is not the last close: a split or rights issue
    return action.where((action - 1).abs() > 1e-4, 1.0).fillna(1.0).cumprod()


def facts(p: dict[str, Any]) -> pd.DataFrame:
    """The 24 facts of the last session's liquid stocks. `p`: C, H (dividends reinvested, NaN without a trade), R (quoted close),
    V (shares), prev (reference price), X (IHSG), net and val (foreign net buying and traded value, rupiah)."""
    C, H, V, X = p["C"], p["H"], p["V"].fillna(0), p["X"]
    cf = C.ffill(limit=20)
    value = (p["R"] * V).fillna(0)
    v20 = value.rolling(20).median()
    liquid = (v20 >= MIN_VALUE) & (p["R"] >= MIN_PRICE) & C.notna()
    names = liquid.columns[liquid.iloc[-1]]
    r1, lr = cf / cf.shift(1) - 1, np.log(cf / cf.shift(1))
    shares = V * units(p)
    last = lambda f: f.iloc[-1][names]
    place = lambda f: last(f).rank(pct=True)
    out = {"calmstr": place((cf / cf.shift(252) - 1) / r1.rolling(250, min_periods=200).std()), "r20": place(cf / cf.shift(20) - 1),
           "r5": place(cf / cf.shift(5) - 1), "r1": last(r1), "high": last(cf / H.rolling(250, min_periods=120).max()),
           "atr": last(r1.abs().rolling(20).mean()), "rvol": last(shares / shares.rolling(20).mean().shift(1)), "v20": last(v20),
           "stretch": last(cf / cf.rolling(50).mean() - 1),
           "foreign": last((p["net"].rolling(20, min_periods=15).sum() / p["val"].rolling(20, min_periods=15).sum())
                           .reindex(index=C.index, columns=C.columns)),
           **{f"m{n}": last(cf / cf.shift(n) - 1) for n in (60, 120, 252)},
           "low": last(cf / cf.rolling(250, min_periods=120).min() - 1),
           "eff60": last(np.log(cf / cf.shift(60)).abs() / lr.abs().rolling(60).sum()),
           "vt": last(value.rolling(20).mean() / value.rolling(120, min_periods=60).mean()),
           "up20": last((lr > 0).astype(float).rolling(20).mean()), "max20": last(lr.rolling(20).max()),
           "ma200": last(cf / cf.rolling(200).mean() - 1), "still": last((V <= 0).astype(float).rolling(60).mean()),
           "old": last((C.notna().cumsum() >= 750).astype(float))}
    ma50 = cf.rolling(50, min_periods=50).mean()
    known = (ma50.notna() & cf.notna()).iloc[-1]
    breadth = float(((cf > ma50).iloc[-1] & known).sum() / known.sum()) if known.sum() >= 60 else np.nan
    x, s50, s200 = X.iloc[-1], X.rolling(50).mean().iloc[-1], X.rolling(200).mean().iloc[-1]
    regime = 1.0 if x > s200 and s50 > s200 else -1.0 if x < s200 and s50 < s200 else 0.0
    return pd.DataFrame(out).assign(breadth=np.float32(breadth), x20=np.float32(x / X.shift(20).iloc[-1] - 1), regime=regime)[list(FACTS)]


def trees(x: np.ndarray, m: dict[str, np.ndarray]) -> np.ndarray:
    """Mean raw output of a saved forest for rows `x`. A missing value takes the branch the trees learned for it."""
    s, row = np.zeros(len(x)), np.arange(len(x))
    for t in range(m["feature"].shape[0]):
        at = np.zeros(len(x), int)
        for _ in range(int(m["depth"])):
            f = m["feature"][t, at]
            v = x[row, np.maximum(f, 0)]
            left = np.where(np.isnan(v), m["missing_left"][t, at], v <= m["cut"][t, at])
            at = np.where(f < 0, at, np.where(left, m["left"][t, at], m["right"][t, at]))
        s += m["value"][t, at]
    return s / float(m["forests"])


def learned(x: pd.DataFrame) -> pd.DataFrame:
    a, z = x[list(FACTS)].to_numpy(float), models()
    return pd.DataFrame({g: trees(a, {k.split("__")[1]: v for k, v in z.items() if k.startswith(g + "__")}) for g in GOALS}, x.index)


def rank(neural: pd.Series, vote: pd.Series, four: pd.DataFrame) -> pd.DataFrame:
    """One session's liquid stocks, best first. `vote` is the voters' weight and is ranked only among the stocks a voter holds, as tested."""
    pos = lambda s: s.reindex(four.index).rank(pct=True)
    s = pd.DataFrame({"neural": pos(neural), "vote": pos(vote.where(vote > 0)), **{g: four[g].rank(pct=True) for g in GOALS}}).fillna(0.0)
    best = s >= BEST
    t = pd.DataFrame({"votes": best.sum(axis=1), "mean": s.mean(axis=1), "by": [[k for k in s if row[k]] for _, row in best.iterrows()]})
    t["grade"] = np.select([t.votes >= 4, t.votes == 3, t.votes >= 1, s["ret"] >= 0.4], ["A", "B", "C", "D"], "F")
    return t.iloc[np.argsort(-(t["votes"] + t["mean"]).to_numpy(), kind="stable")]


# ── the app's feeds ──
def _bars(session: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """The IDX books' daily bars up to `session`. Their file is not written from here: two processes writing it could damage it."""
    from lemma.forwardtest import idx_panel

    path = idx_panel.CACHE / "bars.parquet"
    if not path.exists():
        raise RuntimeError("the IDX books have not stored their daily bars yet")
    bars = pd.read_parquet(path)
    if bars["day"].max() < session:
        bars = idx_panel._update(bars, session - pd.Timedelta(days=int(SESSIONS * 1.55) + 20), session)
    p = idx_panel._wide(bars, session, SESSIONS)
    if p["index"]["close"].isna().any():
        raise RuntimeError("the IHSG history has a gap")
    return p


def _foreign(days: pd.DatetimeIndex) -> dict[str, pd.DataFrame]:
    """Foreign net buying and traded value in rupiah, from the exchange's summaries the brief stores."""
    from lemma.brief import data

    x = pd.read_parquet(data.CACHE / "idx_official.parquet", columns=["date", "code", "close", "value", "fbuy", "fsell"],
                        filters=[("date", ">=", days[-25]), ("date", "<=", days[-1])]).drop_duplicates(["date", "code"], keep="last")
    x["net"] = (x["fbuy"] - x["fsell"]) * x["close"]
    wide = {k: x.pivot(index="date", columns="code", values=c).astype(float).add_suffix(".JK") for k, c in (("net", "net"), ("val", "value"))}
    return {k: f.set_axis(pd.DatetimeIndex(f.index).as_unit("ns")).reindex(days) for k, f in wide.items()}


def _votes(m: dict[str, Any], session: pd.Timestamp) -> pd.Series:
    """The weight of each stock with the Vote Book's voters at this close. Their file is the Vote Book's: read, played on in memory."""
    from lemma.forwardtest import idx_vote as iv

    saved = iv.FIXED["seed"]
    if iv.STATE.exists():
        kept = json.loads(iv.STATE.read_text(encoding="utf-8"))
        if kept["seed"] == saved["day"] and pd.Timestamp(kept["day"]) <= session:
            saved = kept
    return pd.Series(iv.target(iv.play(saved, m, iv.signals(m))["books"], session.year), dtype=float)


def compute(session: pd.Timestamp) -> dict[str, Any]:
    from lemma.forwardtest import idx_neural as nn
    from lemma.forwardtest import idx_vote as iv

    p = _bars(session)
    m = iv.frames(p, nn.exchange(p))
    x = facts(m | _foreign(m["C"].index))
    t = rank(nn.score(nn.facts(m, nn.FIXED["sectors"])), _votes(m, session).reindex(x.index).fillna(0.0), learned(x))
    return {"session": session.date().isoformat(), "stocks": len(t),
            "rows": {s.removesuffix(".JK"): {"place": i, "grade": r.grade, "votes": int(r.votes), "by": r.by} for i, (s, r) in enumerate(t.iterrows(), 1)}}


def ranking(session: pd.Timestamp) -> dict[str, Any]:
    """The session's ranking, from the file when it was made before."""
    session = pd.Timestamp(session).normalize()
    path = SAVED / f"{session.date()}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    made = compute(session)
    SAVED.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.stem}-{uuid.uuid4().hex}.tmp")
    tmp.write_text(json.dumps(made), encoding="utf-8")
    tmp.replace(path)
    for old in sorted(SAVED.glob("????-??-??.json"))[:-10]:
        old.unlink(missing_ok=True)
    return made


def _latest(session: pd.Timestamp) -> tuple[dict[str, Any] | None, str]:
    """This session's ranking, else the newest one of the days before it, and why the session has none."""
    try:
        return ranking(session), ""
    except Exception as e:  # the list stands without its order, and says so
        log.warning("IDX order for %s not made", session.date(), exc_info=True)
        why = f"{type(e).__name__}: {str(e)[:120]}"
    for path in sorted(SAVED.glob("????-??-??.json"), reverse=True):
        if pd.Timedelta(0) <= session - pd.Timestamp(path.stem) <= pd.Timedelta(days=STALE_DAYS):
            return json.loads(path.read_text(encoding="utf-8")), why
    return None, why


# ── the list he sees ──
def shown(r: dict[str, Any] | None, made: dict[str, Any]) -> dict[str, Any]:
    """What a row shows: the grade, how often such stocks were up after 20 sessions, and why it got the grade."""
    if r is None:
        return {"grade": None, "day": made["session"],
                "why": [f"No chance measured: it trades under Rp {MIN_VALUE / 1e9:g} bn a day, costs under Rp {MIN_PRICE}, or did not trade."]}
    past, n = tested()["grades"][r["grade"]], r["votes"]
    why = [f"{n} of 6 scores put it in the day's best 5%: {', '.join(SAYS[k] for k in r['by'])}." if n else
           "None of the 6 scores puts it in the day's best 5%" + (", and its expected extra return is in the lower two fifths." if r["grade"] == "F" else "."),
           f"Stocks with this grade were up {past['up20_pct']} times in 100 after 20 sessions, {past['mean20_pct']:+.1f}% on average after costs."]
    return {"grade": r["grade"], "place": r["place"], "of": made["stocks"], "votes": n, **past, "day": made["session"], "why": why}


def place(row: dict[str, Any]) -> int:
    """For sorting: IDX swing rows by their stock's place, unranked ones last; 0 for every row this order does not touch."""
    r = row.get("stock_rank")
    return r.get("place") or 10_000 if r else 0


def tag(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """(the scan's rows sorted by their stock's place, each with `stock_rank`, and what to say about the order). The rows of one stock
    keep the scan's order among themselves, so the Brief and the bot still read the same first row of each stock."""
    made, why = _latest(pd.Timestamp(max(r["bar_time"] for r in rows), unit="s").normalize()) if rows else (None, "no setups")
    if made is None:
        return rows, {"day": None, "of": 0, "error": why, "note": f"In the scan's own order, without a chance: no stock ranking ({why})."}
    day = pd.Timestamp(made["session"])
    ranked = [r | {"stock_rank": shown(made["rows"].get(r["symbol"].split(":")[-1]), made)} for r in rows]
    return sorted(ranked, key=place), {
        "day": made["session"], "of": made["stocks"], "error": why or None,
        "note": f"Ordered by how many of six scores agree on the stock (ranking of {day.day} {day:%B}{', the last one made' if why else ''}). The chance "
                "is how often such stocks were up 20 sessions after buying at the next open, after costs, 2013 to 2026. It does not judge the "
                "setup's own stop and target."}
