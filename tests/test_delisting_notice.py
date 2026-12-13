"""Binance delisting notices (data/binance_notices.py) and delisting_notice() in the strategy DSL (crypto round 10):
which coins a notice names, that a refusal is never stored, and that the signal sits on the bar whose next open is the
first one at least 5 minutes after the notice, using no notice published after that bar's close. Offline."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgewise.data import binance_notices as bn
from edgewise.data.market import synthetic
from edgewise.strategies import expr as ex
from edgewise.strategies.expr import Evaluator
from edgewise.strategies.spec import build_signals, load_spec

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "strategies" / "crypto-delisting-notice-short.yaml"


# ── the parser ───────────────────────────────────────────────
def test_spot_notice_names_its_coins_and_the_perp_it_settles():
    text = ("Binance will delist ABC and XYZ.\nBinance Futures will close all positions and conduct an automatic "
            "settlement on the ABCUSDT USDⓈ-M perpetual contract at 2026-10-20 09:00 (UTC).")
    got = bn.classify("Binance Will Delist ABC, XYZ on 2026-10-28", text)
    assert got == [("spot", "ABC"), ("spot", "XYZ"), ("perp", "ABCUSDT")]


def test_futures_notice_reads_the_settlement_sentence_and_the_list_format():
    sentence = ("Binance Futures will close all positions and conduct an automatic settlement on the USDⓈ-M "
                "1000PEPEUSDT and QRSUSDT perpetual contracts at 2026-10-23 09:00 (UTC).")
    assert bn.classify("Binance Futures Will Delist 1000PEPEUSDT and QRSUSDT USDⓈ-M Perpetual Contracts (2026-10-23)",
                       sentence) == [("perp", "1000PEPEUSDT"), ("perp", "QRSUSDT")]
    listed = ("Binance Futures will delist the following:\n2026-10-05 09:00 (UTC): USDⓈ-M AAAUSDT Perpetual Contract\n"
              "2026-10-05 09:30 (UTC): USDⓈ-M BBBUSDT Perpetual Contract\nUsers are not allowed to open new positions.\n"
              "2026-10-06 09:00 (UTC): CCCUSDT is unrelated")
    assert bn.classify("Binance Futures Will Delist Multiple USDⓈ-M Perpetual Contracts (2026-10-05)", listed) == [
        ("perp", "AAAUSDT"), ("perp", "BBBUSDT")]


def test_a_usdt_contract_whose_coin_ends_in_b_is_not_taken_for_a_busd_contract():
    title = "Binance Futures Will Delist PTBUSDT and MITOUSDT USDⓈ-M Perpetual Contracts (2026-10-23)"
    text = "an automatic settlement on the PTBUSDT and MITOUSDT perpetual contracts at 2026-10-23 09:00 (UTC)"
    assert bn.WANTED.search(title) and not bn.SKIPPED.search(title)
    assert bn.classify(title, text) == [("perp", "PTBUSDT"), ("perp", "MITOUSDT")]
    busd = "Binance Futures Will Delist USDⓈ-M ANCBUSD Perpetual Contract"
    assert bn.SKIPPED.search(busd) and bn.classify(busd, "settlement on ANCBUSD at 2022-05-13 09:00 (UTC)") == []


@pytest.mark.parametrize("title, text", [
    ("Delisting of USDT-Margined BLZ Perpetual Contract Postponed", "settlement of BLZUSDT at 2022-08-30 09:00 (UTC)"),
    ("Binance Futures Will Delist COIN-M ABCUSD Perpetual Contracts", "settlement on ABCUSD at 2026-01-01 09:00 (UTC)"),
    ("Binance Futures Will Delist USDⓈ-M ABCUSDT Perpetual Contract",
     "to support the rebranding plan, settlement on ABCUSDT at 2026-04-14 09:00 (UTC)"),
    ("Notice of Removal of Spot Trading Pairs - 2026-11-20", "ABC/BTC, XYZ/ETH"),
    ("Binance Will Extend the Monitoring Tag to Include ABC on 2026-10-01", "ABC"),
])
def test_what_is_not_a_coin_delisting_names_nothing(title, text):
    assert bn.classify(title, text) == []


def test_coin_of_a_contract():
    assert [bn.coin(x) for x in ("1000PEPEUSDT", "PEPE", "1MBABYDOGEUSDT", "BTCUSDT", "USDT")] == [
        "PEPE", "PEPE", "BABYDOGE", "BTC", "USDT"]


# ── reading and caching ──────────────────────────────────────
@pytest.fixture
def feed(tmp_path, monkeypatch):
    """A fake Binance: `arts` is the list page, `bodies` the notice texts by code; `calls` records the URLs asked."""
    state = {"arts": [], "bodies": {}, "calls": [], "refuse": False}
    monkeypatch.setattr(bn, "DIR", tmp_path / "ann")
    monkeypatch.setattr(bn, "LIST", tmp_path / "ann" / "delisting-list.json")
    monkeypatch.setattr(bn, "SEED", tmp_path / "none.json")
    monkeypatch.setitem(bn._memo, "at", -1e18)

    class Answer:
        def __init__(self, data):
            self.data = data

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return json.dumps(self.data).encode()

    def urlopen(req, timeout):
        url = req.full_url
        state["calls"].append(url)
        if state["refuse"]:
            return Answer({"code": "100001", "message": "Too many requests", "data": None})
        if "list/query" in url:
            return Answer({"code": "000000", "data": {"catalogs": [{"articles": state["arts"]}]}})
        code = url.rsplit("=", 1)[1]
        return Answer({"code": "000000", "data": state["bodies"][code]})

    monkeypatch.setattr(bn.urllib.request, "urlopen", urlopen)
    return state


def _notice(feed, id_, code, title, ms, body, publish=None):
    feed["arts"].append({"id": id_, "code": code, "title": title, "releaseDate": ms})
    feed["bodies"][code] = {"title": title, "publishDate": publish or ms, "body": f"<p>{body}</p>"}


def test_delistings_by_coin_at_the_later_of_the_two_times_and_bodies_read_once(feed):
    _notice(feed, 1, "aa", "Binance Will Delist ABC, XYZ on 2026-10-28", 1_790_000_000_000, "Binance will delist.",
            publish=1_790_000_030_000)
    _notice(feed, 2, "bb", "Binance Futures Will Delist 1000ABCUSDT USDⓈ-M Perpetual Contracts (2026-11-02)",
            1_790_500_000_000, "an automatic settlement on the 1000ABCUSDT perpetual contract at 2026-11-02 09:00 (UTC)")
    _notice(feed, 3, "cc", "Notice of Removal of Spot Trading Pairs - 2026-11-20", 1_790_600_000_000, "ABC/BTC")
    got = bn.delistings(now=0.0)
    assert got == {"ABC": [1_790_000_030.0], "1000ABCUSDT": [1_790_500_000.0], "XYZ": [1_790_000_030.0]}
    assert sum("detail/query" in u for u in feed["calls"]) == 2  # the pair-removal notice is never opened
    assert bn.delistings(now=30.0) is got and len(feed["calls"]) == 3  # kept for a minute
    bn.delistings(now=100.0)
    assert sum("detail/query" in u for u in feed["calls"]) == 2  # texts come from disk now


def test_a_refusal_sent_as_http_200_is_not_stored_and_known_notices_stand(feed):
    _notice(feed, 1, "aa", "Binance Will Delist ABC on 2026-10-28", 1_790_000_000_000, "Binance will delist.")
    assert bn.delistings(now=0.0) == {"ABC": [1_790_000_000.0]}
    feed["refuse"] = True
    _notice(feed, 2, "bb", "Binance Will Delist XYZ on 2026-11-28", 1_791_000_000_000, "Binance will delist.")
    assert bn.delistings(now=100.0) == {"ABC": [1_790_000_000.0]}
    assert not (bn.DIR / "bb.json").exists()
    feed["refuse"] = False
    assert set(bn.delistings(now=200.0)) == {"ABC", "XYZ"}


def test_a_notice_whose_text_cannot_be_read_gives_no_coin(feed):
    _notice(feed, 1, "aa", "Binance Will Delist ABC on 2026-10-28", 1_790_000_000_000, "Binance will delist.")
    feed["bodies"]["aa"]["title"] = "Another notice"  # the detail answer is not this notice
    assert bn.delistings(now=0.0) == {}


# ── the DSL function ─────────────────────────────────────────
def _bars(n=200, symbol="BINANCE:ABCUSDT.P"):
    df = synthetic("ABC", "1h", n=n, start="2026-10-01")
    df.attrs["symbol"] = symbol
    return df


def _at(df, text):
    return pd.Timestamp(text, tz=df.index.tz).timestamp()


@pytest.mark.parametrize("notice, bar", [
    ("2026-10-03 10:20", "2026-10-03 10:00"),   # entry 11:00, the first hourly open 5 minutes after it
    ("2026-10-03 10:55", "2026-10-03 10:00"),   # exactly 5 minutes before 11:00 still enters at 11:00
    ("2026-10-03 10:57", "2026-10-03 11:00"),   # under 5 minutes before 11:00: entry 12:00
    ("2026-10-03 10:00", "2026-10-03 10:00"),
])
def test_signal_is_the_bar_before_the_first_open_five_minutes_after_the_notice(monkeypatch, notice, bar):
    df = _bars()
    monkeypatch.setattr(ex, "_notice_times", lambda s: [_at(df, notice)])
    got = Evaluator(df).eval("delisting_notice()")
    assert list(df.index[got.to_numpy(bool)]) == [pd.Timestamp(bar, tz=df.index.tz)]


def test_no_value_uses_a_notice_published_after_the_bar_closed(monkeypatch):
    df = _bars()
    notices = [_at(df, t) for t in ("2026-10-02 03:10", "2026-10-04 15:59", "2026-10-06 00:30")]
    state = {"cut": None}
    monkeypatch.setattr(ex, "_notice_times", lambda s: [t for t in notices if state["cut"] is None or t <= state["cut"]])
    whole = Evaluator(df).eval("delisting_notice()")
    assert int(whole.sum()) == 3
    for k in range(20, len(df), 7):
        state["cut"] = df.index[k].timestamp() + 3600  # only notices published by bar k's close exist
        part = Evaluator(df.iloc[: k + 1]).eval("delisting_notice()")
        assert part.equals(whole.iloc[: k + 1])
        state["cut"] = None


def test_only_binance_perps_and_no_signal_across_a_gap_in_the_bars(monkeypatch):
    monkeypatch.setattr(bn, "delistings", lambda: {"ABC": [_at(_bars(), "2026-10-03 10:20")]})
    for symbol, hits in (("BINANCE:ABCUSDT.P", 1), ("BINANCE:1000ABCUSDT.P", 1), ("BYBIT:ABCUSDT.P", 0),
                         ("BINANCE:ABCUSDT", 0), ("BINANCE:XYZUSDT.P", 0)):
        assert int(Evaluator(_bars(symbol=symbol)).eval("delisting_notice()").sum()) == hits
    df = _bars()
    halted = df[(df.index < "2026-10-03 08:00") | (df.index >= "2026-10-04 00:00")]  # no bars when the notice came
    halted.attrs["symbol"] = "BINANCE:ABCUSDT.P"
    assert int(Evaluator(halted).eval("delisting_notice()").sum()) == 0


@pytest.mark.parametrize("notice, signal, last_closed", [
    ("2026-10-05 10:20", "2026-10-05 10:00", "2026-10-05 09:00"),
    ("2026-10-05 10:57", "2026-10-05 11:00", "2026-10-05 09:00"),  # the 10:00 bar holds the notice: not in the ATR
])
def test_the_strategy_shorts_that_bar_with_a_stop_of_twice_the_mean_true_range_before_the_notice(
        monkeypatch, notice, signal, last_closed):
    df = _bars()
    monkeypatch.setattr(ex, "_notice_times", lambda s: [_at(df, notice)])
    spec = load_spec(SPEC)
    sig = build_signals(spec, df)
    i = df.index.get_loc(pd.Timestamp(signal, tz=df.index.tz))
    j = df.index.get_loc(pd.Timestamp(last_closed, tz=df.index.tz)) + 1
    assert list(np.flatnonzero(sig["short_entry"].to_numpy(bool))) == [i]
    pc = df["close"].shift(1)
    tr = pd.concat([df["high"] - df["low"], (df["high"] - pc).abs(), (df["low"] - pc).abs()], axis=1).max(axis=1)
    assert sig["stop_dist_short"].iloc[i] == pytest.approx(2 * tr.iloc[j - 24:j].mean())
    assert spec.long is None and spec.exit["time_stop_bars"] == 72


def test_the_scan_plan_has_no_target_so_the_paper_order_gets_none(monkeypatch):
    """A missing `target` in a strategy file means 2R (spec.target_distance); the tested rule has no target at all."""
    from edgewise.screener import scan
    df = _bars()
    monkeypatch.setattr(ex, "_notice_times", lambda s: [df.index[-1].timestamp() + 20 * 60])  # in the last closed bar
    (found,) = scan.evaluate(load_spec(SPEC), df, ("long", "short"))
    assert found["side"] == "short" and found["fired"] and (found["met"], found["total"]) == (1, 1)
    assert found["plan"]["target_note"]  # the broker places a setup with this note without a target (place_setups)
    assert found["plan"]["stop"] > found["plan"]["entry"]


def test_notice_atr_is_empty_off_the_signal_bar_and_with_too_few_bars(monkeypatch):
    df = _bars()
    monkeypatch.setattr(ex, "_notice_times", lambda s: [_at(df, "2026-10-01 20:20"), _at(df, "2026-10-05 10:20")])
    got = Evaluator(df).eval("notice_atr(24)")
    assert list(df.index[got.notna().to_numpy()]) == [pd.Timestamp("2026-10-05 10:00", tz=df.index.tz)]


def test_a_futures_notice_reaches_only_the_contract_it_names(monkeypatch):
    """Round 15 W3: the 2026-04 notice named BOBUSDT; 1000000BOBUSDT is another contract."""
    monkeypatch.setattr(bn, "delistings", lambda: {"BOBUSDT": [5.0], "PEPE": [7.0]})
    assert ex._notice_times("BINANCE:BOBUSDT.P") == [5.0]
    assert ex._notice_times("BINANCE:1000000BOBUSDT.P") == []
    assert ex._notice_times("BINANCE:1000PEPEUSDT.P") == [7.0]  # a spot notice reaches its coin's perps
