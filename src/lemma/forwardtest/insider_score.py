"""Insider Scorecard on paper (round 19, us_factory lab): small US stocks right after their own officers and directors bought them.

Every evening the SEC's list of new Form 4 filings is read. A copy of the lab's ins_ev, ev, feat, spread and ridge2
(tests/test_insider_score.py checks it against the lab's own facts and scores):
- Event: open-market purchases near the market price, over $50,000 in 21 sessions, an officer or director among the buyers; price
  $2+, cap under $5bn, turnover $200,000+ a day, a printed price on more than 30% of the last 60 sessions.
- Score: 28 facts known that evening, weighed by a ridge regression for the return over small caps. Fitted each January on earlier
  trades only; the weights of 2026 and 2027 are in config/round19/insider_score.json (made by wiring_us/fit_filings.py).
- Buy the top 5% and 10% at the next open, sell at the close 3, 5 or 10 sessions after the entry session, 5 or 10 slots each. That is
  12 settings, a twelfth of the account each, so none was picked. No second position in a stock, 10 sessions between two buys.
- Cost a side: 0.05% plus the larger of a spread by size and the stock's own spread from its highs and lows (60 sessions). A stock
  without highs and lows pays the median of its size group, as the reviewer repaired it.
Money not in use earns nothing here: the lab's version with SPY under it is not part of the reviewed rule.

The reviewer: this is not a proven edge. The extra return over SPY and small caps is 4.1% a year with t = 1.0, twice the cost loses
9.6% a year, and 2024 to 2026 lost money. The account is here to measure real opening fills in small stocks.

Each of the 12 settings holds its own lots, so a position in the ledger is called "TICKER|hold|top|slots"; `status` adds them up.
The filings are read a few at a time (about 650 an evening, one a second), so the other books on this thread do not wait.
"""

from __future__ import annotations

import json
import logging
import math
import os
import time
from datetime import date
from functools import lru_cache
from itertools import product
from typing import Any

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_filings as uf

log = logging.getLogger(__name__)
MODEL = bot.ROOT / "config/round19/insider_score.json"
CACHE = bot.ROOT / "data/cache/insider_score"  # state.json: what past evenings left; pending.json: tonight's reading; half.json
HOLD, TOP, SLOTS = (3, 5, 10), ("0.9", "0.95"), (5, 10)
SETS = [f"{h}|{t}|{s}" for h, t, s in product(HOLD, TOP, SLOTS)]
BITE = 20            # seconds of reading a tick may take
GIVE_UP = 1800       # seconds before the open: what is due is sold even if the evening's filings are not all read
MIN_BARS = 0.70      # thin stocks miss a day, a late feed misses most: share of tonight's stocks, traded in the last week, that must have the session's bar
PAGES = {"offer": (("424B1", "424B3", "424B4", "424B5"), 15), "reg": (("EFFECT", "S-3", "S-1"), 40), "tenq": (("10-Q", "10-K"), 10),
         "k8": (("8-K",), 5), "d13": (("SC 13D", "SC 13D/A"), 21)}  # filings of the company itself, in the last so many sessions
WANTED = {f for forms, _ in PAGES.values() for f in forms}


@lru_cache(maxsize=1)
def model() -> dict[str, Any]:
    return json.loads(MODEL.read_text(encoding="utf-8"))


def _at(day: Any) -> int:
    """Number of the first session on or after `day`."""
    return int(uf.sessions().searchsorted(pd.Timestamp(day)))


# ── the rule ──
def history(b: pd.DataFrame, upto: int) -> dict[str, np.ndarray]:
    """One stock on the 320 sessions up to `upto`: price as printed `p`, growth index `g`, daily return `r`, turnover `dv`."""
    days = uf.sessions()[upto - 319:upto + 1]
    b = b[(b.index >= days[0]) & (b.index <= days[-1])]
    prev = b["close"].shift(1)
    div = b["div"].fillna(0).where(lambda x: x < 0.5 * prev, 0.0)  # the lab leaves out a payment of half the price or more
    ret = ((b["close"] + div) / prev - 1).fillna(0)
    late = b["split"].where(b["split"] > 0, 1.0)[::-1].cumprod()[::-1].shift(-1).fillna(1.0)  # splits still to come after each day
    f = pd.DataFrame({"p": b["close"] * late, "r": ret, "dv": b["close"] * b["volume"]}).reindex(days)
    r = f["r"].fillna(0).to_numpy()
    return {"p": f["p"].to_numpy(), "pf": f["p"].ffill(limit=10).to_numpy(), "r": r, "dv": f["dv"].to_numpy(),
            "g": np.cumprod(1 + np.clip(r, -0.999, 9))}


def half_spread(b: pd.DataFrame, day: pd.Timestamp) -> float:
    """Abdi and Ranaldo's half-spread from closes, highs and lows of the 60 bars before the last one."""
    b = b[(b.index <= day) & (b["high"] > 0) & (b["low"] > 0)].tail(62)
    c, mid = np.log(b["close"].to_numpy()), (np.log(b["high"].to_numpy()) + np.log(b["low"].to_numpy())) / 2
    x = ((c[:-1] - mid[:-1]) * (c[:-1] - mid[1:]))[-60:]
    return math.sqrt(max(4 * np.nanmean(x), 0)) / 2 if len(x) > 20 else math.nan


def side(mc: float, dv20: float, hs: float) -> float:
    """What one side loses to the spread; the 0.05% fee is the account's own."""
    usual = 0.005 if mc < 1e8 or dv20 < 5e5 else 0.0025 if mc < 3e8 or dv20 < 2e6 else 0.001 if mc < 1e9 or dv20 < 1e7 else 0.0003
    m = model()["no_high_low"]
    return max(usual, hs if np.isfinite(hs) else m["half"][int(np.searchsorted(m["caps"], mc))])


def facts(day: pd.Timestamp, rows: list[dict[str, Any]], state: dict[str, Any], bars: sb.Bars,
          companies: dict[str, dict[str, Any]]) -> pd.DataFrame:
    """Every stock with an event on the evening of `day`, with the 28 facts. Adds the evening's purchases to `state`.

    rows: purchases as `us_filings.purchases` gives them plus `sym`; companies: {cik: {"filings", "covers"}}.
    """
    k = _at(day + pd.Timedelta(days=1))  # the entry session
    d, entry, S = k - 1, str(uf.sessions()[k].date()), uf.sessions()
    past = {s: history(b, d) for s, b in bars.items()}
    good = []
    for r in sorted(rows, key=lambda x: x["kd"]):
        h = past.get(r["sym"])
        if h is None or not r["val"] > 0 or not r["ed1"]:
            continue
        k0 = int(S.searchsorted(pd.Timestamp(r["ed1"]), side="right")) - 1
        a = min(max(_at(r["ed0"]), k0 - 10), k0)
        seen = h["pf"][a - d - 1 + 320:k0 - d + 320] if a - d + 319 >= 0 else np.array([])
        if not np.isfinite(seen).any() or not np.nanmin(seen) * 0.93 < r["px"] < np.nanmax(seen) * 1.07:
            continue
        p = h["pf"][-1]
        good.append(r | {"p": p, "gap": p / r["px"] - 1, "traded": np.isfinite(h["p"][-60:]).mean(),
                         "hc": r["sh"] / max(r["own"] - r["sh"], 1) if np.isfinite(r["own"]) else math.nan,
                         "lag": min(max((pd.Timestamp(r["kd"]).tz_localize(None) - pd.Timestamp(r["ed1"])).days, 0), 60)})
    state["recent"] = [x for x in state["recent"] if _at(x[0]) >= k - 21]
    out = {}
    for cik in dict.fromkeys(r["cik"] for r in good):
        mine = [r for r in good if r["cik"] == cik]
        state["recent"] += [[entry, cik, r["ins"], r["val"], r["off"], r["ten"], r["dir"]] for r in mine]
        h, p, q = past[mine[0]["sym"]], mine[-1]["p"], [x for x in state["recent"] if x[1] == cik]
        if not p >= 1 or not mine[0]["traded"] > 0.3:
            continue
        fresh = []
        for r in mine:
            who = f"{cik}|{r['ins']}"
            fresh.append(k - _at(state["bought"][who]) if who in state["bought"] else 999)
            state["bought"][who] = entry
        c, dv, r60 = companies.get(cik, {}), h["dv"][-20:], h["r"][-60:]
        filed = {n: sum(k - back <= int(S.searchsorted(pd.Timestamp(x), side="right")) <= k for f, x in c.get("filings", []) if f in forms) > 0
                 for n, (forms, back) in PAGES.items()}
        out[cik] = {"sym": mine[0]["sym"], "p": p, "mc": uf.shares(c.get("covers", []), S[k]) * p, "val30": sum(x[3] for x in q),
                    "nins": len({x[2] for x in q}), "noff": len({x[2] for x in q if x[4]}), "nod": len({x[2] for x in q if x[4] or x[6]}),
                    "fresh": min(max(fresh), 999), "ceo": any(r["ceo"] for r in mine), "ten": all(r["ten"] for r in mine),
                    "gap": min(r["gap"] for r in mine), "hc": np.nanmax([r["hc"] for r in mine] + [-1]), "lagd": min(r["lag"] for r in mine),
                    **{f"m{w}": h["g"][-1] / h["g"][-1 - w] - 1 for w in (21, 126, 252)},
                    "sd60": r60[r60 != 0].std() if (r60 != 0).sum() > 10 else math.nan,
                    "dv20": np.nanmedian(dv) if np.isfinite(dv).any() else math.nan, **filed}
    f = pd.DataFrame.from_dict(out, orient="index")
    if len(f):
        f = f[(f.p >= 2) & ~(f.dv20 < 2e5) & (f.val30 > 5e4) & (f.mc < 5e9) & (f.nod >= 1)].copy()
        f["hc"] = f.hc.where(f.hc >= 0)
    count = pd.Series([state["events"].get(str(x.date()), 0) for x in S[k - 259:k]], dtype=float).rolling(10).sum()
    small = past["IWM"]["g"]
    state["events"][entry] = state["events"].get(entry, 0) + len(f)
    return inputs(f, math.log(small[-1] / small[-22]),
                  float(np.log1p(count.iloc[-1]) - np.log1p(count.rolling(250, min_periods=60).mean().iloc[-1])))


def inputs(f: pd.DataFrame, iwm21: float, breadth: float) -> pd.DataFrame:
    """The lab's 28 columns, its own expressions."""
    if not len(f):
        return f

    def ln(x: pd.Series) -> pd.Series:
        return np.log(x.clip(lower=1e-9))

    pm = f.val30 / f.mc
    x = pd.DataFrame({
        "pm": ln(pm), "mc": ln(f.mc), "val": ln(f.val30), "nod": f.nod.clip(1, 6), "nins": ln(f.nins), "noff": f.noff.clip(0, 4),
        "fresh": (f.fresh > 250) * 1.0, "ceo": f.ceo * 1.0, "ten": f.ten * 1.0, "gap": f.gap.clip(-0.1, 0.1), "gapa": f.gap.clip(-0.1, 0.1).abs(),
        "m21": f.m21.clip(-0.5, 0.5), "m126": f.m126.clip(-0.7, 1), "m252": f.m252.clip(-0.8, 1.5), "sd": ln(f.sd60).fillna(-3.5),
        "hc": ln(f.hc.clip(1e-4, 10)), "lag": f.lagd.clip(0, 5), "p": ln(f.p), "nodpm": f.nod.clip(1, 6) * ln(pm),
        "sm3": ((f.nod >= 3) & (f.mc < 1e9)) * 1.0, "fr3": ((f.nod >= 3) & (f.fresh > 250)) * 1.0, **{n: f[n] * 1.0 for n in PAGES},
        "iwm21": iwm21, "breadth": breadth}, index=f.index).fillna(0)
    return f.join(x[model()["facts"]].add_prefix("x_"))


def scores(f: pd.DataFrame, year: int) -> dict[int, np.ndarray]:
    """One score a hold, with the weights of the year of the entry session."""
    years = model()["years"]
    m = years[str(max(int(y) for y in years if int(y) <= year))]
    x = f[[f"x_{n}" for n in model()["facts"]]].to_numpy(float)
    return {h: (x - np.array(m[str(h)]["mean"])) / np.array(m[str(h)]["sd"]) @ np.array(m[str(h)]["w"]) for h in HOLD}


def choose(f: pd.DataFrame, entry: pd.Timestamp, state: dict[str, Any], bars: sb.Bars) -> list[dict[str, Any]]:
    """Tonight's stocks above a cut-off, each with the holds and shares of the ranking it may be bought for."""
    if not len(f):
        return []
    sc, years, out = scores(f, entry.year), model()["years"], []
    m = years[str(max(int(y) for y in years if int(y) <= entry.year))]
    for i, (cik, r) in enumerate(f.iterrows()):
        fit = []
        for h, t in product(HOLD, TOP):
            kept = state["kept"][f"{h}|{t}"]
            if sc[h][i] > m[str(h)]["cut"][t] and (cik not in kept or _at(entry) - _at(kept[cik]) >= 10):
                kept[cik] = str(entry.date())
                fit.append(f"{h}|{t}")
        if fit:
            hs = half_spread(bars[r.sym], entry - pd.Timedelta(days=1))
            out.append({"sym": r.sym, "for": fit, "score": {str(h): float(sc[h][i]) for h in HOLD}, "half": side(r.mc, r.dv20, hs),
                        "why": f"{int(r.nins)} insider{'s' * (r.nins > 1)} bought ${r.val30:,.0f} in a month, "
                               f"{100 * r.val30 / r.mc:.2g}% of the company"})
    return out


# ── reading the filings, a few a tick ──
def _load(name: str, default: Any) -> Any:
    try:
        return json.loads((CACHE / name).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def _save(name: str, data: Any) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{name}.tmp"
    tmp.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, CACHE / name)


def memory() -> dict[str, Any]:
    """What earlier evenings left. A lost file starts again from the lab's last evening and reads every one since."""
    return _load("state.json", None) or json.loads(json.dumps(model()["state"])) | {"picks": [], "entry": None}


def ticker(tk: str, known: list[str]) -> str:
    """The SEC list's spelling of the share the filing names, else the company's first share."""
    def plain(x: str) -> str:
        return "".join(c for c in x if c.isalpha())

    return next((s for s in known if plain(s) == plain(tk)), known[0])


def fetch(syms: list[str], day: pd.Timestamp) -> sb.Bars:
    got = {s: b.loc[:day] for s, b in sb.yahoo([*syms, "IWM"], day - pd.Timedelta(days=480)).items()}
    week = uf.sessions()[_at(day) - 5]
    alive = [s for s, b in got.items() if len(b) and b.index[-1] >= week]
    if "IWM" not in alive or got["IWM"].index[-1] != day or sum(got[s].index[-1] == day for s in alive) < MIN_BARS * len(alive):
        raise RuntimeError(f"Yahoo does not have the {day.date()} bars yet")
    if len(got) < 0.7 * len(set(syms)):
        raise RuntimeError(f"Yahoo answered for only {len(got)} of {len(set(syms))} stocks")
    return got


def collect(session: pd.Timestamp, stop: float) -> bool:
    """Read on until the clock (time.monotonic) says `stop`. True once every filing public by the evening of `session` is scored."""
    S, P = memory(), _load("pending.json", {})
    try:
        while S["through"] < str(session.date()):
            if "day" not in P:
                days = uf.index_days(date.fromisoformat(S["through"]), session.date())
                if not days and len(USFederalHolidayCalendar().holidays(session, session)):  # the SEC is closed, New York is not
                    S |= {"through": str(session.date()), "picks": [], "entry": None}
                    _save("state.json", S)
                    break
                if not days:
                    raise RuntimeError(f"the SEC's list for {session.date()} is not out yet")
                known, by = uf.listed(session.date()), {}
                for _, cik, _, path in uf.day_index(days[0], {"4"}):
                    by.setdefault(path.split("/")[-1], [path, False])[1] |= cik in known
                P = {"day": str(days[0]), "files": [p for p, want in by.values() if want], "rows": [], "companies": {}}
            known = uf.listed(session.date())
            while P["files"]:
                if time.monotonic() > stop:
                    return False
                r = uf.purchases(uf._get(P["files"][0]).decode("latin-1"))
                if r and r["cik"] in known:
                    P["rows"].append(r | {"sym": ticker(r["tk"], known[r["cik"]]), "ceo": ceo(r["title"])})
                P["files"].pop(0)
            for cik in dict.fromkeys(r["cik"] for r in P["rows"]):
                q = [x for x in S["recent"] if x[1] == cik]
                mine = [r for r in P["rows"] if r["cik"] == cik]
                if cik in P["companies"] or not sum(x[3] for x in q) + sum(r["val"] for r in mine) > 5e4 or not (
                        any(x[4] or x[6] for x in q) or any(r["off"] or r["dir"] for r in mine)):
                    continue
                if time.monotonic() > stop:
                    return False
                P["companies"][cik] = {"filings": [x for x in uf.company(cik)["filings"] if x[0] in WANTED][:400],
                                       "covers": uf.covers(cik)[-12:]}
            day = uf.sessions()[uf.sessions().searchsorted(pd.Timestamp(P["day"]), side="right") - 1]
            entry, bars = uf.after(day), fetch([r["sym"] for r in P["rows"]], day)
            picks = choose(facts(day, P["rows"], S, bars, P["companies"]), entry, S, bars)
            old = str(uf.sessions()[_at(entry) - 270].date())
            S |= {"through": P["day"], "picks": picks, "entry": str(entry.date()),
                  "events": {d: n for d, n in S["events"].items() if d >= old},
                  "bought": {w: d for w, d in S["bought"].items() if d >= old}}
            _save("state.json", S)
            P = {}
        return True
    finally:
        _save("pending.json", P)


# ── the account ──
def decide(session: pd.Timestamp, ledger: dict[str, Any]) -> list[dict[str, Any]]:
    """Sell every lot at the close of its last session; buy tonight's stocks at the open, the better score first."""
    entry, S, held, out = uf.after(session), memory(), ledger["positions"], []
    for key, p in held.items():
        h = int(key.split("|")[1])
        if uf.after(p["day"], h) <= entry:
            out.append({"sym": key, "at": "close", "sell": 1.0, "why": f"{h} sessions are over"})
    if S["through"] < str(session.date()):
        log.warning("insider score: the filings of %s were not all read, so nothing is bought", session.date())
        return out
    picks, half = S["picks"] if S["entry"] == str(entry.date()) else [], _load("half.json", {})
    for name in SETS:
        h, top, slots = name.split("|")
        mine = {k.split("|")[0]: p.get("weight", 0.0) for k, p in held.items() if k.partition("|")[2] == name}
        n, room, full = len(mine), 1 - len(SETS) * sum(mine.values()), 1 / int(slots)
        for e in sorted((e for e in picks if f"{h}|{top}" in e["for"]), key=lambda e: -e["score"][h]):
            size = min(full, room)
            if n >= int(slots) or e["sym"] in mine or size <= 0.3 * full:
                continue
            key, n, room = f"{e['sym']}|{name}", n + 1, room - size
            half[key] = e["half"]
            out.append({"sym": key, "at": "open", "buy": round(size / len(SETS), 6),
                        "why": f"{e['why']}; score in the top {round(100 - 100 * float(top))}%, sold after {h} sessions"})
    using = set(held) | {o["sym"] for o in out}
    _save("half.json", {k: v for k, v in half.items() if k in using})
    return out


def slip(key: str, price: float) -> float:
    """The half-spread of the evening of the order, both ways, as in the test. A lot whose file is lost pays the dearest group's."""
    return price * _load("half.json", {}).get(key, model()["no_high_low"]["half"][0])


def prices(keys: list[str], since: pd.Timestamp) -> sb.Bars:
    got = sb.yahoo([k.split("|")[0] for k in keys], since)
    return {k: got[k.split("|")[0]] for k in keys if k.split("|")[0] in got}


BOOK = sb.Book(rule="us-insider-scorecard", file="insider_score.json", venue="us", decide=decide, halt_pct=53, tier="MOONSHOT",
               tested={"year_pct": 8.6, "sharpe": 0.53, "max_drawdown_pct": 41, "window": "2013 to 2026-12-21",
                       "note": "dead companies in, nothing earned on idle money, as here; with T-bills on it 9.8%, Sharpe 0.59. Not a proven edge: loses 11% a "
                               "year at twice the spread"},
               equity0=100_000.0, ready=6.5, slip=slip, bars=prices)  # the SEC's list is out about 6 hours after the close


def tick(now: float | None = None) -> None:
    t = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    session, L = sb.session_due(BOOK, t), sb.BLANK | bot._read(BOOK.file, {})
    if sb.L_done(L) or t < L["next_try"] or L["checked"] == str(session.date()) or bot.lid_closed():
        return
    read = session not in uf.sessions()
    if not read and t < sb.next_open(BOOK, session):
        wait = _load("wait.json", {"until": 0.0})
        if t >= wait["until"]:
            try:
                read = collect(session, time.monotonic() + BITE)
                if wait["until"]:
                    _save("wait.json", {"until": 0.0, "error": None})
            except Exception as e:  # shown by status and tried again
                log.exception("insider score: reading the filings failed")
                _save("wait.json", {"until": t + sb.RETRY, "error": f"{type(e).__name__}: {str(e)[:150]}"})
    if read or t > sb.next_open(BOOK, session) - GIVE_UP:
        sb.tick(BOOK, now)


def status() -> dict[str, Any]:
    """The account with the lots of the 12 settings added up by stock."""
    s, by = sb.status(BOOK), {}
    for p in s["positions"]:
        q = by.setdefault(p["symbol"].split("|")[0], {"qty": 0.0, "paid": 0.0, "got": 0.0, "weight": 0.0, "lots": 0, "stop": None})
        for c in ("qty", "paid", "got", "weight"):
            q[c] += p.get(c, 0.0)
        q |= {"lots": q["lots"] + 1, "price": p["price"], "day": min(q.get("day", p["day"]), p["day"])}
    orders: dict[tuple[str, str, str], dict[str, Any]] = {}
    for o in s["orders"]:
        kind = "buy" if "buy" in o else "sell"
        q = orders.setdefault((o["sym"].split("|")[0], o["at"], kind), o | {"sym": o["sym"].split("|")[0], kind: 0.0, "lots": 0})
        q |= {kind: q[kind] + o[kind], "lots": q["lots"] + 1}
    for (sym, _, kind), q in orders.items():
        if kind == "sell":  # lots that end tomorrow, as a share of the lots held
            q["sell"] = round(q["lots"] / by[sym]["lots"], 4) if sym in by else 1.0
    positions = [{"symbol": k, **q, "entry": round(q["paid"] / q["qty"], 4)} for k, q in by.items()]
    return s | {"error": s["error"] or _load("wait.json", {}).get("error"), "orders": list(orders.values()),
                "positions": sorted(positions, key=lambda p: -p["weight"]),
                "trades": [t | {"sym": t["sym"].split("|")[0], "hold": int(t["sym"].split("|")[1])} for t in s["trades"]]}


def ceo(title: str) -> bool:
    """Chief executive or finance chief."""
    return any(x in title for x in ("CEO", "CFO", "CHIEF EXECUTIVE", "CHIEF FINANCIAL"))
