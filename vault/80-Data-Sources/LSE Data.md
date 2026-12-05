---
type: system
tags: [data, live, us, forex, commodity, options, macro]
status: active
source: claude
updated: 2026-12-05
---
# LSE Data

London Strategic Edge's market data, read through the `lse-data` 3.0.3 Python client (MIT, pinned in `pyproject.toml`).
In Lemma it is two things: the **live-price source** for US stocks, forex, futures and indices on the Chart screen, and
a **bot tool** for candles, US options chains and flow, macro series and the economic calendar. Off until Rassam sets a
free key; with no key nothing changes (Yahoo, Binance and the 60 s quote refresh, as before). Part of [[Data Sources]].

## What it covers
Sources: the client's README and `docs/api.md` (GitHub `londonstrategicedge/lse-data`, read 2026-12-05).

- **Free plan ("Global Markets Free")**: `us_stocks`, `uk_stocks`, `ca_stocks`, `eu_stocks`, `forex`, `crypto`, `futures`,
  `indices`, `commodities`, `us_options` (chains with implied volatility and Greeks, options flow), macro series, bond
  yields and the reference collections (economic calendar, insider trades, dividends, splits, COT, fundamentals).
- **Paid only**: CME Globex (`cme`) and Nasdaq TotalView (`nasdaq`, Level 2 and 3). Lemma does not use them
  (Rassam's rule: free data only). Trades, quotes, orders and book exist on the paid feeds only.
- **No IDX at all.** IDX keeps Yahoo and the 60 s quote poll.
- Streaming: live ticks only (replay was removed on 25 October 2026). US, forex and the rest on
  `wss://data-ws.londonstrategicedge.com`; crypto, London and European shares on `wss://london-ws.londonstrategicedge.com`.

## Free-plan limits
| Limit | Figure | What Lemma does (`src/edgewise/data/lse.py`) |
|---|---|---|
| Calls a minute | 60, every call counted, failed ones too | its own counter refuses the 61st call in a minute before LSE answers 429; every HTTP call of the client is counted, retries included |
| Downloads at once | one per key, every plan | one LSE read at a time; a second caller waits up to 15 s, then falls back |
| Rows a day | 12,500,000 (reset 00:00 UTC); 2,500,000 per export | small in-memory reads only (`candles`, at most 5,000 bars), never `export()` |
| Data a week | 12.5 GiB (reset Monday 00:00 UTC), 50 Mbit/s | same |
| History | ten years | longer histories stay with Yahoo / Binance |
| Live sockets | a plan's connections are counted on each socket | one upstream socket for the whole app, shared by every tab |

Answers are cached a minute (macro and calendar an hour). A 429 is raised, never slept on inside a request.

## Licence terms
The client is MIT; that gives no rights in the data. Data fetched with an LSE key may be used for one's own research,
trading and model training, including commercially. It **may not be redistributed, resold or made available to third
parties**, in bulk or through any competing feed, download service or interface (README "Licence";
https://londonstrategicedge.com/terms). Lemma is local-only (127.0.0.1), so this holds as long as the app is never
exposed to others. Do not publish screenshots of raw LSE tables or export files built from them.

## How Lemma uses it
- **Live relay** `src/edgewise/api/live.py`: `WebSocket /api/live/ws` relays ONE upstream LSE stream to every tab
  (union of their symbols, ref-counted), at most 4 ticks a second per symbol, reconnecting with a 2 s to 5 min backoff.
  `GET /api/live/status` says whether it is on. The browser side is `ui/src/lib/livefeed.ts` (`useLiveTicks`,
  `useLiveBar`, `useLiveLast`): BINANCE: symbols stay on Binance's own sockets, IDX and other venues on the 60 s poll.
- **Origin check**: browsers always send Origin on a websocket handshake; a foreign one (or `null`) is refused before
  accepting (close 1008; uvicorn answers the handshake 403). A missing Origin is a local non-browser client and is let in,
  as app.py does for http. app.py's TrustedHostMiddleware covers the websocket scope too (Host check against DNS rebinding).
- **Bars** `lse.bars(symbol, tf)`: LSE first when a key is set and LSE lists the symbol and timeframe, else
  `load_ohlcv`; returns the source name to show ("LSE Data", "Yahoo Finance", "Binance"). **Backtests never read LSE**:
  `data/market.py` is unchanged.
- **Bot tools**: `lse_candles`, `lse_options_chain`, `lse_options_flow`, `lse_series`, `lse_economic_calendar`; each
  answers a dict, `{"error": ...}` without a key, and never raises.

## Symbol mapping (TradingView style to LSE)
| Lemma | LSE market, symbol |
|---|---|
| `NASDAQ:` / `NYSE:` / `AMEX:` / `ARCA:` / `BATS:` / `US:` AAPL | `us_stocks`, AAPL |
| `FX:EURUSD`, `OANDA:EURUSD` | `forex`, `EUR_USD` (the stream is asked for `EUR/USD`) |
| `BINANCE:BTCUSDT` (spot) | `crypto`, `BTCUSDT`; perpetuals (`.P`) and other venues: none |
| `COMEX:GC1!` and other front-month futures | none: LSE names its 33 futures by word (GOLD, CRUDEOIL, NATGAS…) and its continuous series sits on a later month, so the lookup misses on purpose and Yahoo stays (measured 2026-12-06, below) |
| `TVC:DXY` | looked up in `indices` the same way |
| `IDX:` | none |

## Known quirks (append as you find them)
- **Verified with Rassam's key, 2026-12-06 (a Saturday, D-170).** The relay connected upstream and sent AAPL 344.86
  (bid 344.86, ask 344.98) and EUR/USD 1.08261, Friday's last prints, equal to the candle closes; the upstream dropped to
  0 symbols when the tab closed; a foreign Origin got 403. Options chain: 2,458 NVDA contracts with IV and Greeks.
  Tick `volume` on a shut market is unmeasured (119 on AAPL's last print); recheck on a trading day.
- **A trading day is stored only after it ends.** Asking for today answers 404 ("No stored data … a trading day is
  stored after it ends"); an intraday read that runs to now comes back ending at the last stored day, a day or more
  old, with no error. `lse.bars` therefore skips LSE for intraday reads that reach today (they go to Binance or
  Yahoo) and keeps it for past sessions and daily or weekly bars. Before this the live correlation matrix showed 26 of
  30 symbols a day and a half stale and took 47 s; after, 4.2 s.
- **The free plan keeps 10 years of history**, from 5 Dec 2016 ("Global Markets Standard includes the whole archive").
  A longer ask is refused 403 and `lse.bars` falls back (GARCH's EUR/USD from 2010 reads Yahoo).
- **Futures are not TradingView's front month.** On 2026-12-04 LSE's daily closes against Yahoo's `=F` front month:
  GOLD 3821 vs 3783.3 (1.0%), SILVER 46.505 vs 45.683 (1.8%), COPPER 5.676 vs 5.578 (1.7%), CORN 465.5 vs 444.5 (3.5%),
  CRUDEOIL 83.07 vs 83.15. Rows carry no contract month; corn runs since 2010 under one name. A later-month series is
  a different instrument, so `*1!` symbols stay on Yahoo.
- **Crypto prices equal Binance, volume does not.** BTCUSDT 1m on 2026-12-04 23:58: o/h/l/c equal to Binance's; volume
  14,033,126,000 against Binance's 241.1 BTC (10.94M USDT). Never use LSE crypto volume.
- **The options tape is today's by default** (empty on a weekend or before the open); `lse.options_flow` takes
  `start`/`end` for a past session. **The economic calendar sorts oldest first**: with no dates it returned December
  2016, so the tool now reads from today on.
- **A daily candle's `timestamp` is its first traded minute**, not the session: AAPL's 1 October 2026 candle reads
  `2026-10-01 04:02:00` (pre-market). Its `date` column is the session; `lse.bars` stamps daily and weekly bars with it,
  at 00:00 UTC, as Yahoo's daily bars are.
- **US intraday candles and ticks may include extended hours**; Yahoo's do not. The chart and watchlist only count
  regular-session ticks (09:30-16:00 New York) for US stocks.
- **Adjustment differs**: LSE adjusts for splits only; Yahoo (`auto_adjust=True`) also for dividends. Prices from the two
  are not interchangeable in one series.
- **Forex and commodities are priced from quotes, not trades**: candles exist, the trade slice does not; an empty
  volume cell reads 0.
- **The client's `connect()` reconnects at once after a clean close**; Lemma runs its own loop with a backoff instead.
- **COMEX:GC1! is a futures contract.** A spot row in LSE's `commodities` market is a different instrument (basis) and
  is never shown under a futures symbol.

## Enable it
1. Get a free key at https://londonstrategicedge.com/data.
2. Put `LSE_API_KEY=...` in `.env` (see `.env.example`).
3. Run `make api-reload`. `GET /api/live/status` then answers `"lse": true`.
