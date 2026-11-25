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
