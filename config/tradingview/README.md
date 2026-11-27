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
| `drawings-2026-11-27.json` | **Every** saved drawing: 6,133 on 916 symbols (crypto 5,200+, IDX 700, US, forex, commodities, indices), read 2026-11-27 from TradingView's own chart storage with `node scripts/pull_tradingview_drawings.mjs <out> --all` (TradingView Desktop with CDP on 9222; no symbol switching; count checked against TradingView's drawings index, 6,133 of 6,133). Tick sizes filled by `scripts/fill_tradingview_ticks.py` (exchange tick via ccxt, matched TradingView on 13 of 13; IDX price band at today's close; US 0.01; forex) with `tickSource`; 38 delisted symbols have none, so their 15 position drawings are not drawn. Newest file, so `/api/tv-drawings` serves it. |
| `drawing-templates-2026-11-27.json` | Rassam's 45 named drawing templates (the "Template" menu of each drawing's settings) on 10 tools: trend line 16 (BOS, CHoCh, MSS, OB, TP1-3…), rectangle 12 (Demand, Supply, FVG, IFVG, ORDER BLOCK…), fib retracement 4, horizontal line and ray, parallel channel, trend-based fib extension, Elliott impulse, long and short position. Read once with GET requests from TradingView Desktop; used by the chart's drawing dialogs. Refresh with `node scripts/pull_tradingview_templates.mjs config/tradingview/drawing-templates-<date>.json` while TradingView Desktop runs with CDP on port 9222. |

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
