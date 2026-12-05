"""Forex and commodity markets: Yahoo ticker map, prefixes, search aliases, cost tiers, risk market, heatmap, snapshot."""

import pandas as pd
import pytest

from edgewise.backtest.engine import Costs
from edgewise.data import heatmap, instruments, snapshot, symbols
from edgewise.data.market import DataError
from edgewise.portfolio import risk
from edgewise.strategies.spec import StrategySpec


@pytest.mark.parametrize("sym,yahoo", [
    ("IDX:BBRI", "BBRI.JK"), ("NASDAQ:BRK.B", "BRK-B"), ("FX:EURUSD", "EURUSD=X"), ("TVC:DXY", "DX-Y.NYB"),
    ("COMEX:GC1!", "GC=F"), ("NYMEX:CL1!", "CL=F"), ("ICEUS:KC1!", "KC=F")])
def test_yahoo_symbol(sym, yahoo):
    assert instruments.yahoo_symbol(sym) == yahoo


@pytest.mark.parametrize("bad", ["FX:XXXYYY", "COMEX:ZZ1!", "BINANCE:BTCUSDT"])
def test_yahoo_symbol_rejects_unknown(bad):
    with pytest.raises(DataError):
        instruments.yahoo_symbol(bad)


def test_catalogue_is_complete_and_unique():
    fx, cm = instruments.rows("forex"), instruments.rows("commodity")
    assert len(fx) == 16 and len(cm) == 18  # FX:USDMXN added 2026-12-05 for the Quant correlation matrix
    allsyms = [r["symbol"] for r in fx + cm]
    assert len(set(allsyms)) == len(allsyms)
    assert {r["group"] for r in fx} == {"Majors", "Crosses", "Asia & EM", "Dollar index"}
    assert {r["group"] for r in cm} == {"Metals", "Energy", "Agriculture"}
    assert all(instruments.MARKET_OF_PREFIX[r["symbol"].split(":")[0]] == r["market"] for r in fx + cm)
    assert instruments.is_macro("FX:EURUSD") and not instruments.is_macro("IDX:BBRI")
    assert symbols.PREFIX_MARKET["COMEX"] == "commodity" and symbols.PREFIX_MARKET["TVC"] == "forex"


ITEMS = [{"symbol": "BINANCE:BTCUSDT", "ticker": "BTCUSDT", "name": "Bitcoin", "market": "crypto", "base": "BTC"},
         {"symbol": "BINANCE:OILUSDT", "ticker": "OILUSDT", "name": "Oil Token", "market": "crypto", "base": "OIL"}] + [
    {"symbol": r["symbol"], "ticker": r["symbol"].partition(":")[2], "name": r["name"], "market": r["market"],
     "aliases": r["aliases"]} for m in instruments.FILES for r in instruments.rows(m)]


@pytest.mark.parametrize("q,first", [
    ("xau", "COMEX:GC1!"), ("xauusd", "COMEX:GC1!"), ("gold", "COMEX:GC1!"), ("xag", "COMEX:SI1!"),
    ("silver", "COMEX:SI1!"), ("oil", "NYMEX:CL1!"), ("wti", "NYMEX:CL1!"), ("usoil", "NYMEX:CL1!"),
    ("brent", "NYMEX:BZ1!"), ("ukoil", "NYMEX:BZ1!"), ("natgas", "NYMEX:NG1!"), ("gas", "NYMEX:NG1!"),
    ("copper", "COMEX:HG1!"), ("dxy", "TVC:DXY"), ("dollar index", "TVC:DXY"), ("eurusd", "FX:EURUSD"),
    ("btc", "BINANCE:BTCUSDT")])
def test_search_aliases_rank_first(q, first):
    assert symbols.search(q, [], items=ITEMS)[0]["symbol"] == first


def _spec(market, sym, **raw):
    return StrategySpec(name="t", path=None, market=market, symbols=[sym], timeframe="1h", start=None, end=None,
                        indicators={}, long=None, short=None, exit={}, risk={}, costs="market",
                        spec_note=None, status="idea", raw=raw)


@pytest.mark.parametrize("market,sym,bps", [
    ("forex", "FX:EURUSD", 1), ("forex", "FX:EURJPY", 2), ("forex", "FX:USDIDR", 10), ("forex", "TVC:DXY", 1),
    ("commodity", "COMEX:GC1!", 2), ("commodity", "NYMEX:CL1!", 3), ("commodity", "CBOT:ZC1!", 5)])
def test_costs_per_tier(market, sym, bps):
    c = Costs.from_spec(_spec(market, sym))
    assert (c.slippage_bps, c.buy_fee_pct, c.lot_size) == (bps, 0.0, 0.0)


def test_unknown_instrument_gets_the_worst_tier():
    assert Costs.from_spec(_spec("forex", "FX:NOPE")).slippage_bps == 10


def test_risk_market_of():
    assert [risk.market_of(s) for s in ("FX:EURUSD", "TVC:DXY", "COMEX:GC1!", "CBOT:ZC1!", "IDX:BBRI",
                                        "BINANCE:BTCUSDT", "NASDAQ:AAPL")] == [
        "forex", "forex", "commodity", "commodity", "idx", "crypto", "us"]
    assert snapshot.market_of("NYMEX:CL1!") == "commodity" and snapshot.market_of("FX:USDJPY") == "forex"


def test_heatmap_forex_and_commodity_offline(monkeypatch):
    monkeypatch.setattr(heatmap, "fetch_changes", lambda syms: {s: (101.0, 100.0) for s in syms[:-1]})
    for mkt, groups in (("forex", ["Majors", "Crosses", "Asia & EM", "Dollar index"]),
                        ("commodity", ["Metals", "Energy", "Agriculture"])):
        d = heatmap.build(mkt)
        assert d["market"] == mkt and d["size_by"] == "equal" and d["currency"] == "USD" and d["source"]
        assert [g["name"] for g in d["groups"]][:len(groups) - 1] == groups[:len(groups) - 1]
        t = d["groups"][0]["items"][0]
        assert t["size"] == 1 and t["change_pct"] == 1.0 and set(t) == {"symbol", "ticker", "name", "size",
                                                                         "change_pct", "last"}
        assert len(d["missing"]) == 1  # the one symbol the fake download left out


def test_forex_snapshot_has_no_fake_volume():
    idx = pd.date_range("2026-01-01", periods=30, freq="D", tz="UTC")
    df = pd.DataFrame({"open": 1.1, "high": 1.2, "low": 1.0, "close": 1.1, "volume": 0.0}, index=idx)
    s = snapshot.build("FX:EURUSD", df, {})
    assert s["market"] == "forex" and s["limits"] is None
    assert s["stats"]["volume"] is None and s["stats"]["rel_volume"] is None and s["stats"]["value_est"] is None
    assert all(h["v"] is None and h["rel_volume"] is None for h in s["history"])
