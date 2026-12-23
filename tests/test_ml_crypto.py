"""The two learned crypto books (forwardtest/ml_crypto.py) against the round 19 lab's own facts and weights, and a full day on fake Binance."""
import json

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import flow_v2 as f2
from lemma.forwardtest import ml_crypto as m
from lemma.screener import crypto

FIXTURE = bot.ROOT / "tests/fixtures/round19/ml_crypto.npz"  # made by scripts/research/round19/wiring_ml/parity.py fixture
DAY = pd.Timestamp("2026-11-20", tz="UTC")
TODAY = pd.Timestamp("2026-12-22", tz="UTC")
HOUR = 3_600_000


@pytest.fixture(scope="module")
def lab():
    with np.load(FIXTURE) as z:
        return {k: z[k] for k in z.files}


def frames(lab):
    days = pd.date_range(end=DAY, periods=m.DAYS, freq="D")
    return {k[2:]: pd.DataFrame(v.astype(float), days[-len(v):], list(lab["coins"])).reindex(days) for k, v in lab.items() if k[:2] == "D:"}


def day_row(lab):
    return {k: lab[f"row:{k}"] for k in ("X", "levels", "rank", "vol")} | {"day": DAY, "coins": pd.Index(lab["row:coins"])}


def test_facts_are_the_labs(lab):
    F = m.coin_facts(frames(lab))
    names = m.fixed()[0]["facts"]
    assert len(names) == 58
    for i, k in enumerate(names):
        np.testing.assert_allclose(F[k].loc[DAY], lab["facts"][:, i], rtol=2e-4, atol=1e-7, err_msg=k)


def test_ml_versions_are_the_labs(lab):
    cells = [str(c) for c in lab["mix_cells"]]
    row, waves = day_row(lab), m.fixed()[1]
    got = m.mixes(row, cells, m.model("2026Q4"), waves)
    for c, want in zip(cells, lab["mix"], strict=True):
        w = got[c].reindex(row["coins"], fill_value=0.0)
        assert w.abs().sum() > 0.9 and w.abs().max() <= m.CAP
        np.testing.assert_allclose(w, want, atol=1e-7, err_msg=c)


def test_picker_versions_are_the_labs(lab):
    cells = [str(c) for c in lab["pick_cells"]]
    row = day_row(lab)
    got = m.picks(row, cells, m.model("2026Q4"))
    for c, want in zip(cells, lab["pick"], strict=True):
        np.testing.assert_allclose(got[c].reindex(row["coins"], fill_value=0.0), want, atol=1e-7, err_msg=c)


def test_each_version_has_its_numbers():
    cfg = m.fixed()[0]
    assert {y: (len(p[m.BOOK]), len(p[m.PICKER])) for y, p in cfg["picks"].items()} == {"2026": (20, 10), "2027": (20, 10)}
    # January still holds December's choices, so the quarter before a new year needs both years' versions
    for q, years in {"2026Q4": ("2026", "2027"), "2027Q1": ("2027",)}.items():
        for y in years:
            assert set(cfg["picks"][y][m.BOOK]) <= set(m.model(q))
            assert {f"{c.split('_')[0]}_{c.split('_')[1]}:cut" for c in cfg["picks"][y][m.PICKER]} <= set(m.model(q))


def test_a_quarter_without_a_model_stops(lab):
    with pytest.raises(RuntimeError, match="no model for 2027Q2: run wiring_ml/train.py 2027Q2"):
        m.model("2027Q2")
    D = {k: v.set_axis(pd.date_range(end="2027-03-31", periods=m.DAYS, freq="D", tz="UTC")) for k, v in frames(lab).items()}
    with pytest.raises(RuntimeError, match="no model for 2027Q2"):  # 31 March is the first day traded with the new quarter's model
        m.books(D)


COINS = ["BTCUSDT", *(f"C{i:02}USDT" for i in range(45))]  # the last one was listed today: no closed bar


def exchange(calls, late=()):
    """Binance as a function of coin and hour. `late`: coins whose last closed bar is not out."""
    def price(s, h):
        k = COINS.index(s) + 1
        return 10 * k * np.exp(0.2 * np.sin(h / (30 + 7 * k)) + 0.02 * np.sin(h * k))

    def bars(s, step, a, b, limit):
        a = -(-a // (step * HOUR)) * step
        for h in range(a, min(a + step * limit, b // HOUR + 1), step):
            p, q = price(s, h + step - 1), 1e6 * step * (60 - COINS.index(s)) * (1.2 + np.sin(h))
            if s != COINS[-1] and not (s in late and h * HOUR + step * HOUR >= TODAY.timestamp() * 1000):
                yield [h * HOUR, price(s, h - 1), p * 1.01, p * 0.98, p, q / p, 0, q, 5, 0, q * (0.5 + 0.3 * np.sin(h * COINS.index(s)))]

    def get(url, **p):
        calls.append(url.split("/")[-1])
        if url.endswith("exchangeInfo"):
            return {"symbols": [{"symbol": s, "contractType": "PERPETUAL", "quoteAsset": "USDT", "status": "TRADING",
                                 "onboardDate": 1_600_000_000_000} for s in COINS]}
        if url.endswith("ticker/price"):
            return [{"symbol": s, "price": price(s, int(TODAY.timestamp() // 3600))} for s in COINS]
        if url.endswith("fundingRate"):
            at = range(-(-p["startTime"] // (8 * HOUR)) * 8 * HOUR, p.get("endTime", int(TODAY.timestamp() * 1000) + 60_000), 8 * HOUR)
            return [{"symbol": s, "fundingTime": t, "fundingRate": 1e-4 * np.sin(t / 1e8 + COINS.index(s))} for t in at
                    for s in ([p["symbol"]] if "symbol" in p else COINS)]
        step, end = (24 if p["interval"] == "1d" else 1), p.get("endTime", int(TODAY.timestamp() * 1000))
        return list(bars(p["symbol"], step, p.get("startTime", end - (p["limit"] - 1) * step * HOUR), end, p["limit"]))
    return get


@pytest.fixture
def desk(tmp_path, monkeypatch):
    def on(get):
        for mod in (m, fb, f2, crypto):
            monkeypatch.setattr(mod, "_get", get)
    monkeypatch.setattr(bot, "DIR", tmp_path / "ledger")
    monkeypatch.setattr(m, "CACHE", tmp_path / "ml")
    monkeypatch.setattr(f2, "CACHE", tmp_path / "f2")
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    m.targets.cache_clear()
    yield on
    m.targets.cache_clear()


def test_a_real_tick_trades_both_books_once_a_day(desk, tmp_path):
    calls = []
    desk(exchange(calls))
    now = TODAY.timestamp() + 180
    m.tick(now)
    for name, file in m.FILES.items():
        L = json.loads(next((tmp_path / "ledger").rglob(file)).read_text())
        w = pd.Series({s: p["weight"] for s, p in L["positions"].items()})
        assert L["error"] is None and L["last"] == now and 0.05 < w.abs().sum() < 1.3 and (w > 0).any() and (w < 0).any(), name
    assert calls.count("premiumIndexKlines") == len(COINS) - 1                     # one download for the two books
    seen = len(calls)
    m.tick(now + 60)
    assert len(calls) == seen
    for s in m.status():
        assert s["state"] == "running" and s["tier"] == "MOONSHOT" and s["venue"] == "crypto" and len(s["positions"]) > 10
    m.targets.cache_clear()
    m.target(now, m.BOOK)                                                        # every closed bar is on disk now
    assert calls[seen:].count("premiumIndexKlines") == 0


def test_a_late_bar_is_an_error_not_a_guess(desk):
    desk(exchange([], late=("C05USDT",)))
    with pytest.raises(RuntimeError, match="days.parquet: 1 coins did not answer, first C05USDT"):
        m.target(TODAY.timestamp() + 180, m.PICKER)


@pytest.mark.parametrize(("path", "says"), [("fapi/v1/klines", "close of"), ("api/v3/klines", "spot: ")])
def test_empty_answers_are_not_read_as_coins_without_a_price(desk, path, says):
    """Binance answering [] for many coins would otherwise leave them without a price, and the books would close them all."""
    get, mute = exchange([]), set(COINS[5:25])
    desk(lambda url, **p: [] if url.endswith(path) and p["symbol"] in mute else get(url, **p))
    with pytest.raises(RuntimeError, match=says):
        m.target(TODAY.timestamp() + 180, m.BOOK)


def test_a_cold_cache_goes_on_at_the_next_try(desk, monkeypatch):
    desk(exchange([]))
    monkeypatch.setattr(m, "SECONDS", -1.0)
    with pytest.raises(RuntimeError, match="46 coins left to read"):
        m.target(TODAY.timestamp() + 180, m.BOOK)
