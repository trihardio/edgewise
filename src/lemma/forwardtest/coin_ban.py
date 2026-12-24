"""The coin do-not-hold list on paper: three live coin books again, without the coins that are dear to borrow or about to unlock (round 21, lab vetoes).

Big Money Lean, Flow Book v2 and the Winner Picker each get a second account here, beside the unchanged book. An account takes the live book's own
target for the same day (`big_money_lean.target`, `flow_v2.target`, `ml_crypto.target`: read, never written) and applies the reviewer's ban step,
`scripts/research/round21/review_vetoes/c1_util.py` and c3_books.py (tests/test_coin_ban.py gives his weights again):
- A coin gets no LONG weight while OKX's loan rate, as the mean of a UTC day, was over 100% a year on any of the last three closed days, or while its
  DefiLlama schedule adds over 10% to the unlocked supply in the 60 days after yesterday, counted from the day the schedule was first served.
- The freed money goes to the book's other longs in proportion, each at most doubled. Shorts stay as they are.
- The limits are chosen every January: `config/round21/coin_ban.json`. A year without a choice stops with an error.

Loan rates: OKX's public history, hourly. A coin that is not on OKX's lending list has no rate and no borrow flag, as in the test. The test had rates
of 80 coins, only in weeks after negative funding; here every long on the list is read. Unlocks: `unlock_short.py`'s daily read of DefiLlama. The
test left out coins whose schedule had no known first day (ONDO, SIGN); they are public now and count: 140 coins against 76. So more is banned
here than was tested. A feed that is late, short or missing raises an error and nothing is traded until it is back.
What was read, and which coins each account left out, is kept in `data/cache/coin_ban/<UTC day>.json`.

An account trades after its live book has traded that day (or was stopped for good), so both stand on the same target. Costs, funding and the
account are flow_book.py's, one rebalance a UTC day on its own 100,000 USDT.
"""

from __future__ import annotations

import json
import os
import time
from collections.abc import Callable
from typing import Any

import pandas as pd

from lemma.forwardtest import big_money_lean as bm
from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import flow_v2 as f2
from lemma.forwardtest import ml_crypto as ml
from lemma.forwardtest import unlock_short as u

LEAN, FLOW, PICKER = "crypto-big-money-lean-ban", "crypto-flow-book-v2-ban", "crypto-winner-picker-ban"
FILES = {LEAN: "big_money_lean_ban.json", FLOW: "flow_v2_ban.json", PICKER: "ml_picker_ban.json"}
LIVE = {LEAN: bm.FILE, FLOW: f2.FILE, PICKER: ml.FILES[ml.PICKER]}
DAY = pd.Timedelta(days=1)
BASE: dict[str, Callable[[float], pd.Series]] = {
    LEAN: lambda now: bm.target(_today(now) - DAY), FLOW: lambda now: f2.target(now), PICKER: lambda now: ml.target(now, ml.PICKER)}
# 1.25 x the reviewer's worst falls of 16.9, 6.7 and 14.5%, at least 15; frozen 2026-12-24, before the first trade
HALT = {LEAN: 21.0, FLOW: 15.0, PICKER: 18.0}
WINDOW = "2024-01 to 2026-12-22, list chosen each January"
TESTED = {
    LEAN: {"sharpe": 1.93, "year_pct": 52.0, "max_drawdown_pct": 16.9, "window": WINDOW,
           "note": "The unchanged book made 48.4% on the same days. The list added 0.2, 1.0 and 6.0 points in 2024, 2025 and 2026: without 2026 it "
                   "is noise. Plan on the unchanged book's 10 to 30% a year plus 1 to 3 points."},
    FLOW: {"sharpe": 2.76, "year_pct": 51.8, "max_drawdown_pct": 6.7, "window": WINDOW,
           "note": "The unchanged book made 49.4% on the same days, without the live book's volatility target. The list added 1.8, 1.0 and 1.9 points "
                   "by year. Plan on the unchanged book's 25 to 30% a year plus about 2 points."},
    PICKER: {"sharpe": 2.25, "year_pct": 39.5, "max_drawdown_pct": 14.5, "window": WINDOW,
             "note": "The unchanged book made 37.3% on the same days. The list added 1.0, 0.9 and 2.7 points by year, all of it from unlocks. Plan on "
                     "the unchanged book's figure, at most 26% a year, plus 1 to 2 points."}}

PICKS: dict[str, dict[str, float]] = json.loads((bot.ROOT / "config/round21/coin_ban.json").read_text(encoding="utf-8"))["picks"]
CACHE = bot.ROOT / "data" / "cache" / "coin_ban"
OKX = "https://www.okx.com/api/v5/finance/savings"
HOLD = 3             # closed days a dear loan counts
MIN_LENT = 150       # OKX lends 179 coins; a list this short is a broken answer
MIN_FILES = 100      # unlock schedules of coins with a perp; 24 December 2026 had 177
MIN_HOURS = 20       # hourly rates yesterday must have, its last hour among them
PAUSE = 0.17         # OKX allows 6 of these requests a second


def _today(now: float) -> pd.Timestamp:
    return pd.Timestamp(now, unit="s", tz="UTC").floor("D")


def bare(sym: str) -> str:
    return u.PREFIX.sub("", sym.removesuffix("USDT"))


# ── the rule ──
def pick(now: float) -> dict[str, float]:
    year = str(_today(now).year)
    if year not in PICKS:
        raise RuntimeError(f"no do-not-hold list was chosen for {year}: run scripts/research/round21/wire_coin_ban.py")
    return PICKS[year]


def growth(f: dict[str, Any], day: int, ahead: int) -> float | None:
    """Unlocked supply `ahead` days after epoch day `day` over that day's, minus 1. After its last row a schedule stays as it is."""
    i = day - f["start"]
    if day < f["seen"] or not 0 <= i < len(f["s"]) or f["s"][i] <= 0:
        return None
    return f["s"][min(i + ahead, len(f["s"]) - 1)] / f["s"][i] - 1


def why(rates: list[float], grown: float | None, rule: dict[str, float]) -> str | None:
    """The reason a coin may not be held long, or None. rates: the daily means of the last HOLD closed days that have one."""
    if rates and max(rates) > rule["borrow"]:
        return f"borrowing costs {max(rates):.0%} a year"
    if grown is not None and grown > rule["jump"]:
        return f"{grown:.0%} more supply unlocks within {rule['days']} days"
    return None


def ban(w: pd.Series, bad: set[str]) -> pd.Series:
    """`w` without its longs in `bad`; the freed money goes to the other longs in proportion, each at most doubled."""
    long = w.clip(lower=0)
    keep = long.where(~w.index.isin(bad), 0.0)
    more = min(long.sum() / keep.sum(), 2.0) if keep.sum() > 0 else 1.0
    out = keep * more + w.clip(upper=0)
    return out[out.abs() > 1e-9]


# ── the feeds ──
def _okx(path: str, **params: Any) -> list[dict[str, Any]]:
    for wait in (1, 3, None):
        time.sleep(PAUSE)
        try:
            r = bm._client().get(f"{OKX}/{path}", params=params)
            r.raise_for_status()
            got = r.json()
            if got["code"] != "0" or not got["data"]:
                raise RuntimeError(f"OKX {path} {params}: code {got['code']}, {len(got['data'])} rows")
            return got["data"]
        except Exception:
            if wait is None:
                raise
            time.sleep(wait)
    raise AssertionError


def lent() -> list[str]:
    """The coins OKX lends today."""
    names = sorted({r["ccy"] for r in _okx("lending-rate-summary")} - {""})
    if len(names) < MIN_LENT:
        raise RuntimeError(f"OKX listed only {len(names)} coins to borrow")
    return names


def loan(coin: str, today: pd.Timestamp) -> list[float]:
    """The daily mean loan rate of the last HOLD closed days, newest first. A coin lent since yesterday has fewer."""
    rows = _okx("lending-rate-history", ccy=coin, limit=100)  # 100 hours: three closed days and today
    s = pd.Series([float(r["lendingRate"]) for r in rows], pd.to_datetime([int(r["ts"]) for r in rows], unit="ms", utc=True))
    if (s.index[s.index < today].max() != today - pd.Timedelta(hours=1)) or (s.index.floor("D") == today - DAY).sum() < MIN_HOURS:
        raise RuntimeError(f"OKX's loan rate of {coin} is not complete for {today - DAY:%Y-%m-%d}")
    mean = s.groupby(s.index.floor("D")).mean()
    return [float(mean[d]) for k in range(1, HOLD + 1) if (d := today - k * DAY) in mean.index]


def unlocks(now: float, ahead: int) -> dict[str, float]:
    """{coin: growth of its unlocked supply in the `ahead` days after yesterday}, from the files unlock_short.py read today."""
    perps = {bare(s): s for s in reversed(fb.coins())}
    name = f"days/{_today(now):%Y-%m-%d}.json"
    if not u._load(name):  # its account is stopped or has not run yet: this is the same read
        u.flagged(now, perps)
    slugs, coins = sorted(u._load(name) or {}), u.CONFIG["coins"] | (u._load("coins.json") or {})
    if len(slugs) < MIN_FILES:
        raise RuntimeError(f"only {len(slugs)} unlock schedules were read today")
    px, spot = fb.prices(), {x["id"]: x["current_price"] for x in u._gecko([coins[s][0] for s in slugs])}
    out: dict[str, float] = {}
    for s in slugs:
        coin, price = coins[s][1], spot.get(coins[s][0])
        sym = perps.get(coin)
        if sym in px and price and not u.SAME_COIN[0] < px[sym] / u._lot(sym) / price < u.SAME_COIN[1]:
            continue  # another coin with the same ticker
        f = u._load(f"now/{s}.json")
        if f is None:
            raise RuntimeError(f"the unlock schedule {s} is not on disk")
        if (g := growth(f, int(now // 86_400) - 1, ahead)) is not None:
            out.setdefault(coin, round(g, 6))
    return out


# ── the day's flags, kept by date ──
def _load(day: pd.Timestamp) -> dict[str, Any]:
    path = CACHE / f"{day:%Y-%m-%d}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _save(day: pd.Timestamp, got: dict[str, Any]) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{day:%Y-%m-%d}.{os.getpid()}.tmp"
    tmp.write_text(json.dumps(got, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, CACHE / f"{day:%Y-%m-%d}.json")


def flags(now: float, syms: list[str]) -> dict[str, str]:
    """{perp: why it may not be held long} among `syms`. Every feed is read once a day; a failed read goes on where it stopped."""
    day, rule = _today(now), pick(now)
    got = _load(day) or {"day": f"{day:%Y-%m-%d}", "rule": rule, "borrow": {}, "removed": {}}
    if "unlock" not in got:
        got["unlock"] = unlocks(now, int(rule["days"]))
    if "lent" not in got:
        got["lent"] = lent()
    _save(day, got)
    try:
        for c in sorted({bare(s) for s in syms} & set(got["lent"]) - set(got["borrow"])):
            got["borrow"][c] = [round(x, 5) for x in loan(c, day)]
    finally:
        _save(day, got)
    said = {s: why(got["borrow"].get(bare(s), []), got["unlock"].get(bare(s)), rule) for s in syms}
    return {s: x for s, x in said.items() if x}


# ── the accounts ──
def target(now: float, name: str) -> pd.Series:
    """The live book's weights of this moment without the banned longs."""
    w = BASE[name](now)
    bad = flags(now, list(w.index[w > 0]))
    out = ban(w, set(bad))
    px, held = fb.prices(), bot._read(FILES[name], {}).get("positions", {})
    # flow_book closes a coin without a price: right for a dead coin, wrong for a list that came back short
    if (lost := {*out.index, *held} - set(px)) and (lost := sorted(lost & {*out.index, *fb.coins()})):
        raise RuntimeError(f"no price for {', '.join(lost[:5])}")
    got = _load(_today(now))
    got["removed"][name] = bad
    _save(_today(now), got)
    return out


def ready(now: float, name: str) -> bool:
    """Has the live book traded today? Its target is then read and in memory. A book stopped for good no longer trades, but still has a target."""
    L = fb.BLANK | bot._read(LIVE[name], {})
    if L["killed"]:
        return name != LEAN or now % 86_400 >= bm.OPEN
    return L["last"] is not None and int(L["last"] // 86_400) == int(now // 86_400)


def tick(now: float | None = None) -> None:
    now = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    for name, file in FILES.items():
        if fb.due(fb.BLANK | bot._read(file, {}), now) and ready(now, name):
            fb.tick(now, file, lambda t, name=name: target(t, name), None, HALT[name])


def status() -> list[dict[str, Any]]:
    """`removed_today`: how many coins the list took out of the account's longs today, None before today's trade; `removed`: which and why."""
    got = _load(_today(time.time())).get("removed", {})
    return [fb.status(file, name, TESTED[name]) | {"tier": "MOONSHOT", "venue": "crypto", "halt_pct": HALT[name], "removed": got.get(name, {}),
                                                    "removed_today": len(got[name]) if name in got else None}
            for name, file in FILES.items()]
