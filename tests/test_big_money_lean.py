"""Big Money Lean on paper (forwardtest/big_money_lean.py) against the reviewer's rebuild in round20/review_insider_crypto."""
import json
from pathlib import Path

import httpx
import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import big_money_lean as bm
from lemma.forwardtest import bot

DAY = pd.Timedelta(days=1)
with np.load(Path(__file__).parent / "fixtures" / "round20" / "big_money_lean.npz") as f:
    Z = {k: f[k] for k in f.files}
DAYS = pd.date_range(str(Z["first"]), periods=int(Z["n"]), tz="UTC")
COINS, SHOW = [str(c) for c in Z["coins"]], Z["show"]
MEMBER, CAN = (np.unpackbits(Z[k])[:len(DAYS) * len(COINS)].reshape(len(DAYS), -1).astype(bool) for k in ("member", "can"))
HIS = {v: {k: pd.DataFrame(Z[f"{v}_{k}"].astype(float), DAYS, COINS) for k in bm.KEYS} for v in ("binance", "gate")}
RAW = json.loads(str(Z["raw"]))


def cut(a, b, move=0):
    """His values of rows a to b. move=1: each day shows the value of the day after it, which is the mistake."""
    return {v: {k: d.shift(-move).iloc[a:b] for k, d in x.items()} for v, x in HIS.items()}


@pytest.mark.parametrize("half", list(bm.PICKS))
def test_the_reviewers_weights_come_out_again(half):
    """160 real coins, eight days of December 2026, from values since 10 October: his weights, which he ran from November 2023 on."""
    for i, t in enumerate(SHOW):
        got, want = bm.weights(cut(0, t + 1), MEMBER[:t + 1], CAN[:t + 1], bm.PICKS[half])[-1], Z[f"want_{half}"][i]
        assert np.abs(want).sum() > 0.98 and got == pytest.approx(want, abs=1e-6), DAYS[t]


def test_the_half_year_of_the_fill_decides():
    assert bm.pick(pd.Timestamp("2026-12-31", tz="UTC")) == bm.PICKS["2026-07-01"]
    assert bm.pick(pd.Timestamp("2027-01-01", tz="UTC")) == bm.pick(pd.Timestamp("2027-08-01", tz="UTC")) == bm.PICKS["2027-01-01"]


# ── the clock ──
@pytest.mark.parametrize("sym", list(RAW))
def test_binance_stamps_the_end_and_gate_the_start(sym, monkeypatch):
    """What both venues really answered on 23 December 2026, against the archive the review used: the same day and not the one beside it."""
    monkeypatch.setattr(bm, "read", lambda url, **p: RAW[sym][url.rsplit("/", 1)[1]])
    monkeypatch.setattr(bm, "ask", lambda path, **p: RAW[sym][p["interval"]])
    last = pd.Timestamp("2026-12-21", tz="UTC")
    for venue, got in (("binance", bm.binance(sym)), ("gate", bm.gate(sym, last - 3 * DAY, last))):
        assert last in got and last + 2 * DAY not in got
        his = pd.DataFrame({k: HIS[venue][k][sym] for k in bm.KEYS})
        days = [d for d in got if d <= last]
        live = np.array([got[d] for d in days])
        gap = {side: np.median(np.abs(live / his.loc[[d + side * DAY for d in days]].to_numpy() - 1)) for side in (-1, 0, 1)}
        assert len(days) >= 4 and gap[0] < (0.005 if venue == "binance" else 1e-6)  # his archive ends at 23:55, the live value is of 00:00
        assert min(gap[-1], gap[1]) > 3 * gap[0] and min(gap[-1], gap[1]) > 0.01


def test_a_day_early_is_a_false_fortune():
    """The mistake the clock guards against: the same rule on values one day early makes a fortune in the same ten weeks."""
    made = {}
    for move in (0, 1):
        w = bm.weights(cut(0, len(DAYS), move), MEMBER, CAN, bm.PICKS["2026-07-01"])[7:-2]
        made[move] = float(np.prod(1 + (w * Z["ret"][7:-2]).sum(1)) - 1)
    assert made[1] > made[0] + 0.2


# ── a real tick ──
class Venues:
    """Binance and Gate as they stood at 04:02 UTC of the day after `day`, with the reviewer's values and each venue's own stamps."""

    def __init__(self, day):
        self.day, self.empty, self.down, self.closed, self.asked = day, set(), set(), set(), []

    def value(self, venue, sym, d, k):
        x = HIS[venue][k][sym].get(d, np.nan)
        return x if np.isfinite(x) else None

    def read(self, url, **p):
        sym, k = p["symbol"], bm.KEYS[bm.PATHS.index(url.rsplit("/", 1)[1])]
        self.asked.append(sym)
        days = [d for d in DAYS if self.day - 29 * DAY <= d <= self.day - (DAY if sym in self.empty else 0 * DAY)]
        return [{"timestamp": int((d + DAY).timestamp() * 1000), "longShortRatio": str(v)} for d in days if (v := self.value("binance", sym, d, k))]

    def gate(self, request):
        path, p = request.url.path.rsplit("/", 1)[1], dict(request.url.params)
        sym = next(s for s in COINS if bm.on_gate(s) == p.get("contract", path))
        self.asked.append(sym)
        if sym in self.down:
            return httpx.Response(502)
        if all(self.value("gate", sym, d, "ttp") is None for d in DAYS):
            return httpx.Response(400, json={"label": "CONTRACT_NOT_FOUND"})
        if not p:
            gone = sym in self.closed or self.value("gate", sym, self.day, "ttp") is None
            return httpx.Response(200, json={"status": "delisted" if gone else "trading", "in_delisting": gone})
        return httpx.Response(200, json=self.stats(sym, p))

    def stats(self, sym, p):
        row = lambda stamp, d: {"time": int(stamp.timestamp())} | {n: self.value("gate", sym, d, k) for n, k in zip(bm.GATE_KEYS, bm.KEYS, strict=True)}
        start = pd.Timestamp(int(p["from"]), unit="s", tz="UTC")
        if p["interval"] == "1h":
            hour = self.day + pd.Timedelta(hours=23)
            assert start.hour == 23
            return [] if sym in self.closed | self.empty and start == hour else [row(start, start.floor("D")), row(start + pd.Timedelta(hours=1), start.floor("D") - DAY)]
        # as seen on 23 December: the newest days can still show the picture of their first minute, the end of the day before
        return [row(d, d if d < self.day else d - DAY) for d in DAYS if start <= d <= self.day + DAY and self.value("gate", sym, d, "ttp") is not None]


@pytest.fixture
def live(tmp_path, monkeypatch):
    t = int(DAYS.get_loc(pd.Timestamp("2026-12-20", tz="UTC")))
    v = Venues(DAYS[t])
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(bm, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(bm, "read", v.read)
    client = httpx.Client(transport=httpx.MockTransport(v.gate))
    monkeypatch.setattr(bm, "_client", lambda: client)
    monkeypatch.setattr(bm.fb, "coins", lambda: [c for c, on, v in zip(COINS, CAN[t], HIS["binance"]["ls"].iloc[t + 1], strict=True) if on and v > 0])
    monkeypatch.setattr(bm.fb, "prices", lambda: dict.fromkeys(COINS, 2.0))
    monkeypatch.setattr(bm.fb, "paid", lambda held, since, now: {s: [] for s in held})
    months = {f"{DAYS[i]:%Y-%m}": [c for c, on in zip(COINS, MEMBER[i], strict=True) if on] for i in range(len(DAYS))}
    bm._keep(json.dumps(months), "members.json")
    bm.target.cache_clear()
    yield v
    bm.target.cache_clear()


def held():
    return pd.Series({p["symbol"][8:-2]: p["weight"] for p in bm.status()["positions"]}, dtype=float).reindex(COINS, fill_value=0.0)


def test_a_tick_trades_his_weights(live):
    """A new computer with nothing on disk: 30 days from the venues' answers give his weights of 20 December but for coins already in their band."""
    now, t = (live.day + DAY).timestamp(), DAYS.get_loc(live.day)
    bm.tick(now + 3 * 3_600)
    assert not live.asked and bm.status()["state"] == "waiting"           # not before 04:00 UTC
    bm.tick(now + bm.OPEN)
    s = bm.status()
    assert s["error"] is None and s["state"] == "running" and (s["rule"], s["tier"], s["venue"], s["halt_pct"]) == (bm.RULE, "WIN", "crypto", bm.HALT)
    want = bm.weights(cut(0, t + 1), MEMBER[:t + 1], CAN[:t + 1], bm.PICKS["2026-07-01"])[-1]
    early = bm.weights(cut(0, t + 1, 1), MEMBER[:t + 1], CAN[:t + 1], bm.PICKS["2026-07-01"])[-1]
    assert np.abs(held() - want).sum() < 0.01 and np.abs(held() - early).sum() > 0.05
    asked = len(live.asked)
    bm.tick(now + bm.OPEN + 60)
    assert len(live.asked) == asked and len(bm.status()["days"]) == 1            # one rebalance a day
    live.day += DAY                                                         # the next day asks for the new day only
    bm.tick(now + 86_400 + bm.OPEN)
    assert bm.status()["error"] is None and len(bm.status()["days"]) == 2
    d = pd.read_parquet(bm.CACHE / "ratios.parquet")
    assert not d.duplicated(["venue", "sym", "day"]).any() and d["day"].max() == live.day


@pytest.mark.parametrize("fault", ["empty", "down"])
def test_a_missing_answer_leaves_the_positions_alone(live, fault):
    now = (live.day + DAY).timestamp()
    bm.tick(now + bm.OPEN)
    before = held()
    coin = before[before < 0].index[0]
    live.day += DAY
    getattr(live, fault).add(coin)
    bm.tick(now + 86_400 + bm.OPEN)
    s = bm.status()
    assert (coin in s["error"] if fault == "empty" else "answers are missing" in s["error"])
    assert len(s["days"]) == 1 and held().equals(before)
    getattr(live, fault).clear()                                            # it answers at the next try, and only it is asked again
    live.asked.clear()
    bm.tick(now + 86_400 + bm.OPEN + bm.fb.RETRY + 1)
    assert bm.status()["error"] is None and len(bm.status()["days"]) == 2 and set(live.asked) & set(before[before != 0].index) == {coin}


@pytest.mark.parametrize("what", ["prices", "coins"])
def test_a_short_list_from_binance_closes_nothing(live, what, monkeypatch):
    now, whole = (live.day + DAY).timestamp(), getattr(bm.fb, what)()
    bm.tick(now + bm.OPEN)
    before = held()
    live.day += DAY
    for part in ([], list(whole)[:40]):
        monkeypatch.setattr(bm.fb, what, lambda part=part: {s: 2.0 for s in part} if what == "prices" else part)
        bm.target.cache_clear()
        bm.tick(now + 86_400 + bm.OPEN)
        assert ("no price for" if what == "prices" else "of the coins trade") in bm.status()["error"] and held().equals(before)
        now += bm.fb.RETRY + 1


def test_an_empty_first_answer_is_not_a_missing_coin(live, monkeypatch):
    """On a new computer there is no value of the day before to compare with: Gate is asked whether it lists the coin, Binance does."""
    coin = next(c for c in ("SOLUSDT", "XRPUSDT") if c in bm.fb.coins())
    monkeypatch.setattr(bm, "read", lambda url, **p: [] if p["symbol"] == coin else live.read(url, **p))
    bm.tick((live.day + DAY).timestamp() + bm.OPEN)
    assert f"{coin} on binance" in bm.status()["error"] and bm.status()["state"] == "waiting"


def test_a_coin_gate_took_down_is_left_out(live):
    now = (live.day + DAY).timestamp()
    bm.tick(now + bm.OPEN)
    before, coin = held(), held().idxmin()
    live.day += DAY
    live.closed.add(coin)
    bm.tick(now + 86_400 + bm.OPEN)
    assert bm.status()["error"] is None and 0 > held()[coin] > before[coin] / 2  # only the versions that hold 3 days still have it


def test_the_members_are_last_months_most_traded(tmp_path, monkeypatch):
    month, traded = pd.Timestamp("2026-12-01", tz="UTC"), {"AUSDT": 5.0, "BUSDT": 9.0, "CUSDT": 7.0, "DUSDT": 1.0, "USDCUSDT": 99.0}
    rows = {s: [[int(d.timestamp() * 1000), *[0] * 6, str(q if d.month == 11 else 1e9)] for d in pd.date_range("2026-11-01", "2026-12-05", tz="UTC")]
            for s, q in traded.items()}
    info = [{"symbol": s, "contractType": "PERPETUAL", "quoteAsset": "USDT", "onboardDate": 0, "status": "SETTLING" if s == "CUSDT" else "TRADING"} for s in traded]
    monkeypatch.setattr(bm, "CACHE", tmp_path)
    monkeypatch.setattr(bm, "TOP", 2)
    monkeypatch.setattr(bm.cn, "get", lambda path: {"symbols": info})
    monkeypatch.setattr(bm.cn, "klines", lambda s, interval, start, limit: rows[s][:limit])
    full = rows["DUSDT"]
    rows["DUSDT"] = full[:29]                                               # the last day of November is missing
    with pytest.raises(RuntimeError, match="not complete: DUSDT"):
        bm.members(month)
    rows["DUSDT"] = full
    assert bm.members(month) == ["BUSDT", "CUSDT"]                          # a coin that has stopped since keeps its place, USDC has none
    monkeypatch.setattr(bm.cn, "get", None)
    assert bm.members(month) == ["BUSDT", "CUSDT"]                          # kept on disk
