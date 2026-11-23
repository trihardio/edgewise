# TradingView export (one-time, 2026-11-23)

Rassam's own TradingView setup, read once from TradingView Desktop through the TradingView MCP (Chrome DevTools
Protocol on localhost:9222) so Edgewise can copy it on its own free stack (Lightweight Charts + Yahoo / Binance data).
Edgewise does not read TradingView at runtime; Rassam is on TradingView's free plan.

| File | What |
|---|---|
| `settings-snapshot-2026-11-23.json` | 125 synced UI settings (`TVSettings`): chart colours (`chartproperties`), candle style, favourite drawing tools (`chart.favoriteDrawings`), favourite intervals (`IntervalWidget.quicks`), favourite indicators (`studyMarket.favorites`), per-tool defaults (`linetool*`). 30 keys about trading, orders, paper trading, email and sessions were left out on purpose (`skipped_keys`). |
| `watchlists-and-indicators-2026-11-23.json` | Both watchlists ("Crypto", 12 symbols; an unnamed colour-flagged list, 23 symbols) and the 13 favourite indicators with their names. |
| `watchlist-2026-11-23.json` | The watchlist open in the right panel at export time ("Crypto"). |
| `layouts-2026-11-23.json` | Saved chart layouts (1). |
| `drawings-2026-11-23.json` | The 16 drawings on the chart that was open (BYBIT:ETHUSDT.P, 1D). |
| `drawings-2026-11-24.json` | All 450 drawings on the 13 symbols of the "Crypto" watchlist (and the layout's RENDER), with raw time and price per point and each symbol's tick size. Served by `/api/tv-drawings` and drawn read-only on the Chart and Home charts. Refresh with `scripts/pull_tradingview_drawings.mjs`. |

Not exported: the source of Rassam's own script "Fib + Elliott Wave Strategy" (`USER;1d1a94a80e…`). TradingView
closed before the read. Copy it from TradingView's Pine editor into `config/tradingview/pine/` if Edgewise should port it.

Key values, for quick reference:
- Chart: background rgba(15,15,15,1), grid rgba(74,74,74,0.06), crosshair #9598A1, scale text #B2B5BE, timezone Asia/Jakarta.
- Candles: up #D4D4D4 (body and wick), down #F23645, borders off.
- Favourite intervals: 1m 3m 5m 15m 30m 1h 2h 3h 4h 1D 1W.
- Favourite drawings (toolbar order): Rectangle, Trend line, Fib retracement, Brush, Parallel channel, Ray, Path,
  Long position, Short position, Elliott impulse, Text, Elliott correction, Horizontal line, Circle, Horizontal ray, Price range.
- Favourite indicators: Accumulation/Distribution, RSI, VWAP, Volume (built in); Smart Money Concepts, Fair Value Gap,
  ICT Concepts, Delta Flow Profile, Volume Profile [LUX] (LuxAlgo); IT Foundation v.0.3.1; Volume Profile / Fixed Range;
  Market Structure Break & Order Block (community); Fib + Elliott Wave Strategy (his own).
