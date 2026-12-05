from types import SimpleNamespace

from edgewise.backtest import service


def test_result_ids_stay_readable_for_futures_and_fx():
    """A saved backtest must be readable back: read_result() only accepts [A-Za-z0-9._-] ids."""
    spec = SimpleNamespace(slug="ema-pullback", timeframe="1h")
    for symbol, want in [("BINANCE:BTCUSDT", "BINANCE-BTCUSDT"), ("BYBIT:SOLUSDT.P", "BYBIT-SOLUSDT.P"),
                         ("COMEX:GC1!", "COMEX-GC1_"), ("FX:EURUSD", "FX-EURUSD"), ("IDX:BBRI", "IDX-BBRI")]:
        rid = service.result_id(spec, symbol)
        assert rid == f"ema-pullback__{want}__1h"
        assert service._ID.fullmatch(rid)


def test_result_ids_keep_chinese_coin_names_apart():
    """Binance lists perps such as 牛来USDT and 龙虾USDT: one "_" per character gave both the same saved result."""
    spec = SimpleNamespace(slug="ema-pullback", timeframe="1h")
    ids = [service.result_id(spec, f"BINANCE:{c}USDT.P") for c in ("牛来", "龙虾")]
    assert ids == ["ema-pullback__BINANCE-牛来USDT.P__1h", "ema-pullback__BINANCE-龙虾USDT.P__1h"]
    assert all(service._ID.fullmatch(i) for i in ids)
    assert not service._ID.fullmatch("../牛来")
