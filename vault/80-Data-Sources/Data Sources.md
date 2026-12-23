---
type: system
tags: [data]
updated: 2026-12-11
---
# Data Sources

Candidates to evaluate in Phase 1. **Pricing, limits and terms change. Verify before relying on any.**
Start free, upgrade only where data quality blocks a decision.

| Need | Candidates | Notes |
|---|---|---|
| US + IDX OHLCV / fundamentals | yfinance; Polygon; Finnhub; FMP | yfinance is unofficial, fine for prototyping |
| IDX disclosures / ownership | IDX website disclosures; KSEI reports | Scraping may be needed; respect terms |
| IDX broker summary | Broker platforms / paid vendors | Often unavailable via API. Bandarmology depends on it. |
| Crypto CEX OHLCV, trades, order book, funding | ccxt (Binance, Bybit, OKX, Coinbase); Binance public data archive | Trade-level data enables real orderflow |
| DEX pairs / new launches | DexScreener; GeckoTerminal; Birdeye | Memecoin scanner |
| On-chain holders / transfers / wallets | Etherscan-family; Helius (Solana); Dune; Arkham/Nansen (paid labels) | Wallet labels are the expensive part ; free stack in use since 2026-12-05: [[On-chain Data Sources]] (D-167) |
| Contract risk | On-chain reads (mint/freeze authority, LP), honeypot checkers | Combine sources |
| News | NewsAPI; Finnhub news; CryptoPanic; RSS from primary sources | Dedupe aggressively |
| US filings | SEC EDGAR (Form 4, 13F, 8-K) | Free; User-Agent required |
| Macro / calendar | Central bank sites; economic calendar providers; earnings calendars | Bank Indonesia + Fed first |
| Charts in UI | TradingView Lightweight Charts | Open source |
| TradingView signals | TradingView alerts → webhook | See D-003 |
| Maps in the UI (D-134) | NASA GIBS tiles: `VIIRS_Black_Marble` (2016) and `BlueMarble_ShadedRelief_Bathymetry`; Natural Earth 1:110m outline | GIBS is free with no key; both layers answered 200 with CORS open on 2026-12-01. Fetched only while the World screen shows Night or Satellite. The outline is public domain and kept in the app (via world-atlas 2.0.2). Pictures, not market data. |
| Live prices (US, forex, futures, indices), US options with IV and Greeks, macro, economic calendar (2026-12-05) | [[LSE Data]] (London Strategic Edge, `lse-data` 3.0.3), free plan with a key | Off until `LSE_API_KEY` is set; no IDX; 60 calls a minute, one download at a time, 12.5M rows a day, ten years; CME and Nasdaq TotalView are paid. Personal use only, no redistribution. Live relay `/api/live/ws`, bot tools `lse_*`. Backtests do not read it. |
| Prediction-market odds (2026-12-05) | Polymarket public APIs: `gamma-api.polymarket.com` (events), `clob.polymarket.com/prices-history` | Free, no key; plain "Lemma" client. Quant > Models > Cross-venue and the `quant.crossvenue` tool. See the quirk below and [[Cross-venue mispricing]]. |
| Crypto order book and trades (2026-12-05) | Binance public websockets: spot `wss://stream.binance.com:9443/stream?streams=<sym>@depth20@100ms/<sym>@aggTrade`; USDT-M futures depth on `fstream.binance.com/public`, trades on `fstream.binance.com/market` | Free, in the browser. Top 20 levels as whole snapshots (not deltas), no order ids: Level 3 for stocks needs a paid feed. Quant > Models > Order flow ([[Order flow and market microstructure]]). |
| IDX hourly and 1-minute history (2026-12-11, D-186) | Kaggle `muamkh/ihsgstockdata` (Yahoo-sourced, CC BY-NC 4.0, no login: `kaggle.com/api/v1/datasets/download/muamkh/ihsgstockdata?fileName=hourly/BBCA.csv` redirects to a signed file) | Hourly 2020-04-16 to 2023-01-06 (806 stocks), minutes 2021-11-01 to 2023-01-06 (787), unadjusted daily 2001-2023 (not fetched). Research only, in `data/cache/kaggle_ihsg/` (3.5 GB, not in git); fetch with `scripts/research/idx_round13/fetch_kaggle.py`, load with `kaggle_bars.py`. Not adjusted for dividends. The list is the January 2023 listing (no delisted names). |
| Binance delisting notices (2026-12-07, D-173) | Binance announcement feed, undocumented public CMS API: `www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=161` (list) and `.../article/detail/query?articleCode=<code>` (text) | Free, no key; answers a plain client. Catalog 161 ("Delisting") starts 2022-02-17; 447 notices on 2026-12-07. `data/binance_notices.py`, read at most once a minute; feeds `delisting_notice()`. Rate limit unknown. See the quirk below |

## Known quirks (append as you find them)
- **yfinance reads a date-only `start` as midnight in the exchange's zone and refuses the whole request past its window**
  (found 2026-11-28, D-095): asking IDX 1h/4h from `now - 729 days` as `YYYY-MM-DD` became 00:00 Jakarta (17:00 UTC
  the day before), 730 days + 7 h back, and Yahoo answered "The requested range must be within the last 730 days" with
  0 bars. The chart's older-bars page read that as "no history" and stopped: ALII 4h ended at 2025-11-04 although Yahoo
  has 1h bars from 2024-11-29. `api/app.py _start_for` now clamps one day inside each intraday limit. Daily and
  weekly go back to the listing (checked: BBRI 2003-11-10, AAPL 1980-12-12, ALII 2024-02-07); Binance pairs start at
  the Binance listing (BTCUSDT 2017-08-17, 1d and 4h), not the coin's launch. Stock bars under 1d stop at Yahoo's
  limits (≈729 days for 1h-4h, ≈58 for 5m-30m, ≈6 for 1m-3m); no free source serves older IDX intraday bars.
- **Muting the `yfinance` logger hid Yahoo's error reasons** (found 2026-11-28, D-094): `data/market.py` reads why a
  download failed from yfinance's log, and the Screener, the Brief and the heatmap set that logger to CRITICAL against
  delisted-ticker noise. After any of them ran, a rate limit read as "no data" and batches did not stop (D-078). The
  capture now lowers the logger to ERROR for the length of each download.
- **Binance spot lists tokenized stocks and yield coins as USDT pairs** (2026-11-28): NVDAB, MSTRB, SOXLB, SPCXB, RWUSD
  ranked in the top 40 by volume. Coins are told apart by having a Binance USDT-M perpetual with `underlyingType` COIN
  (`fapi/v1/exchangeInfo`; INDEX and PREMARKET contracts exist too). Futures name some coins in thousands (1000PEPE =
  PEPE on spot). `data/crypto_universe.py`.
- **Two names for one coin in Lemma:** the crypto table and charts use the perpetual (`BINANCE:BTCUSDT.P`), batches
  and the movers list the spot pair (`BINANCE:BTCUSDT`); strip `.P` before matching (screener/scan.py pump flags).
- **Per-stock analysis sources (2026-11-25):** 19 `www.idx.id` endpoints checked live (company profile, financial-report
  xlsx, calendar, special notation, monitoring board, UMA, suspension, >1%/>5% holder files, free-float files, index
  constituents, broker list) plus Yahoo quirks for USD reporters (BUMI: `priceToBook` 30,999, no `Operating Cash Flow` row
  for direct-method filers). Details: [[IDX Stock Analysis Sources]].
- **Google News RSS returns at most 100 headlines per query** (2026-11-25): one `when:90d` query for BUMI reached back only
  one month. Lemma asks week by week past 7 days (13 queries for 90 days; no BUMI week hit 100). 13 at once drew a rate
  limit, so at most 3 run in parallel. A search for the ticker alone misses most news ("AAPL" vs "Apple"): ask for both.
- **"BUMI" also finds Bumi Atsiri (BUAT), another company**: a headline that names neither the ticker in capitals nor the
  company's core name ("Bumi Resources") is flagged `about: false` and left out of summaries (196 of 549 for BUMI).
- **Rassam's Mac resolves names through a local proxy (127.0.2.2, a VPN or relay app) that sometimes drops lookups** for
  some hosts (news.google.com and bing.com failed while www.idx.id resolved, 2026-11-25); the next try a second later
  worked. `news._pull` retries a network error once after 1.5 s; a total failure is reported, never cached as "no news".
- **The exchange's daily summary has no opening price for many stocks** (measured 2026-11-25 on `www.idx.id`
  `GetStockSummary`). `OpenPrice` is 0 on 94% of traded rows through Q3 2024 (only about 45 large names have one), 44%
  in Q1 2025 and about 24% now; among stocks trading Rp10bn or more a day it is 60 to 70% before 2025 and 2 to 4% since.
  High, low and close are always given. Never read a zero open as "did not trade": check volume. Lemma fills the
  open from Yahoo's bar rescaled to the exchange's close (within half a tick on 99.7% of 299,560 rows with both) and
  flags the rest (`open_known` in `src/lemma/brief/data.py`). Reading a zero as "no trade" flattened 36% of liquid
  bars and went unnoticed for a day ([[IDX Brief Picks]], correction of 2026-11-25).
- **Yahoo blanks option quotes overnight** (measured 2026-11-24 on `^NDX`): bid and ask were present at 23:30 UTC, 2.5
  hours after the US close, and all zero by 05:40 UTC. Its `impliedVolatility` column is then a placeholder (0.002 to
  0.5). Last-trade prices cannot replace the quotes: 2 of 16 expiries had enough trades in the session's last 90 minutes.
  Fix in `src/lemma/quant/vol.py`: save each live surface, serve the saved one with its time (D-037).
- **Yahoo's option `impliedVolatility` is jagged even with live quotes** (a 44% value between 28% neighbours on a
  144-day `^NDX` expiry): it comes from last trades. Solve from the bid/ask midpoint instead. `^SPX` chains had too few
  two-sided quotes to fit put-call parity.
- **FRED and ALFRED time out for scripts** (`fredgraph.csv`, `alfred…/downloaddates`, 2026-11-24): no keyless route. The
  free FRED API key would open credit spreads (ICE BofA OAS) and release dates. Until then: yields and real yields come
  from the US Treasury's daily CSV (works without a key), volatility indices from Yahoo.
- **imf.org returns 403 to scripts** (DataMapper API, Akamai). Do not get round it with a browser User-Agent. DBnomics
  mirrors the IMF's WEO but its newest edition is April 2025 (`WEO:latest` redirects there). The World Bank API is open
  and current (updated 2026-11-11) but has no projections; its central-government debt and budget series are sparse
  (Indonesia's last value is 2009; China and Japan have none).
- **CFTC public reporting works without a key** (Socrata): Legacy `6dca-aqww`, Traders in Financial Futures `gpe5-46if`,
  Disaggregated `72hh-3qpy`. The Disaggregated short column for swap dealers is spelled `swap__positions_short_all`.
- **Forex Factory's weekly export** (`nfs.faireconomy.media/ff_calendar_thisweek.json`) has forecast and previous, no
  actual value, and only the current week (`nextweek` is 404). Fetch it at most hourly.
- **Yahoo has no premarket volume** (measured 2026-11-23, NY premarket): the gainers table's "Volume" is a full-session
  volume (KYMR 1.279M = its 2026-11-20 volume) and 1-minute premarket bars carry volume 0. Its "Change %" before the
  open IS the premarket move vs the previous close (`marketState` PRE, `preMarketChangePercent`).
- **Yahoo gainers price cell is rounded** (crypto shows "0.03"); exact price = `fulldayChange × (1 + 100 / fulldayChangePercent)`
  from the cell's `fin-streamer data-value`s. `?start=0&count=100` returns 100 rows.
- **Yahoo chart API (query1/query2) answers 429** to plain curl under load; yfinance (cookie + crumb) still works.
- **Yahoo blocks the whole machine after many requests in a row, and yfinance hides it** (found 2026-11-26). Eight all-IDX
  1h batches back to back (06:53-07:17, about 6,700 requests) passed; at 07:35 the same ABCD v2 batch failed on all 838
  stocks in 4-14 s, and minutes later even daily `AAPL` failed while Binance answered. `yf.download` never raises: it logs
  `['BBCA.JK']: YFRateLimitError(...)` (or `DNSError`) and returns an empty frame. `data/market.py` now reads that log line:
  a rate-limit or network reason raises `SourceDown`, and a batch stops at once instead of sending the other 837 requests
  (D-078). Signature: every stock fails within seconds with the same error = source down, not a code or date bug. Wait
  15-60 minutes; avoid several all-IDX 1h batches in a row.
- **Benzinga quote pages return HTTP 403** to curl AND to Claude Code's WebFetch (2026-11-23). Google News RSS
  (`news.google.com/rss/search?q=…`) returns 200 with same-day headlines.
- **Nasdaq's site API** (`api.nasdaq.com`) needs forged browser Origin/Referer headers; blocked as unauthorized access, not used.
- **Binance asset tags**: the product list behind binance.com's markets page tags bStocks / tCommodities / stablecoins
  (undocumented endpoint, cached daily, hand-kept fallback list in `config/universe/crypto.yaml`).
- **The Mac's lid closed is not "the app is off"** (found 2026-12-06). With the lid shut, macOS dark-wakes every 15-18
  minutes for 2-20 s (`pmset -g log`); the app's timers fire in those seconds, so the forward bot started scans that froze
  mid-run. A wall-clock "not written for 15 minutes" rule called them stopped, new scans started on top, and at the full
  wake (14:01) five old crypto scans resumed at once, filled the shared Binance budget and the chart and paper fill checks
  were refused. `time.monotonic()` on macOS is `mach_absolute_time()`: it stops during sleep (measured: 36.3 h missing of
  70.6 h uptime) and is one clock for every process, so `screener/scan.py` times stale jobs on it, and a scan the Mac slept
  through more than 60 s runs once more because its first bars are hours old. The forward bot starts no check while
  `ioreg -r -k AppleClamshellState` reads `Yes` ([[Decision Log]] D-172). Signature: runs fail with "The scan stopped
  without finishing" while `pmset -g log` shows Clamshell sleep, and the same jobs later finish as done.
- **TradingView Desktop + CDP**: launching any Electron app from a Claude Code shell needs `env -u ELECTRON_RUN_AS_NODE`,
  or it starts as Node ("bad option: --remote-debugging-port"). TradingView quits on its own now and then; the debug port
  is gone until it is relaunched with the flag. Its eval tool does not await promises (store results on `window`, read back).
- **TradingView drawings come from the web chart, not the Desktop app** (2026-11-24): the Desktop build rejects the debug flag,
  so `scripts/pull_tradingview_drawings.mjs` drives the web chart in a Chrome started with `--remote-debugging-port=9222` and a
  separate profile. TradingView allows one session per account, so close it on every other device first or the pull is logged
  out. Read each drawing's raw `state(false).points` (`time_t` + `offset` + `interval`) and the symbol's `mintick`. The
  on-screen coordinates snap to the visible timeframe (392 drawings first came out with month-start times). Result:
  `config/tradingview/drawings-2026-11-24.json`; the app reads it through `/api/tv-drawings` (D-026).
- **TradingView Desktop: one session per account.** Opening the account on a phone or another browser shows "Session disconnected" on the Mac
  chart (and the other way round); "Connect" ends the other device's session. A drawing deleted through the API reaches the cloud layout only
  after `TradingViewApi.saveChartToServer(cb)` (callback returned ok; `layout_list` still showed the old `modified` date, so reload the other
  device to check). Drawings belong to the exact symbol: `BYBIT:XRPUSDT.P` is not `BINANCE:XRPUSDT.P`. `shape.getPoints()` is empty for some
  shapes (SOL and TAO Fibs, most ETH drawings), so overlap there cannot be confirmed from the API; use a screenshot. Found 2026-11-24.
 
- **yfinance prices are dividend/split-adjusted** (`auto_adjust=True` in `data/market.py`): older bars sit below what
  traded. BBCA's 52-week high reads 8,033 adjusted (2026-11-24), which is not a price that ever printed; recent bars match
  Stockbit exactly. Levels and 52-week figures from far back carry this offset.
- **Daily bars are stamped 00:00 UTC on their own date.** Format their dates in UTC: in New York time they fall on the
  day before (`ui/src/home/QuotePanel.tsx`).
  The same stamp means a daily bar only counts as closed for the Screener's learning loop about 15 h after the real
  IDX close (late, never early, so no lookahead); the hunt's own closed-bar rule is 16:15 Jakarta (`screener/hunt.py`).
- **Perp-only Binance coins** (1000PEPE, EVAA…) have no spot pair, so a spot symbol fails with `BadSymbol`; the hunt then
  reads the perp's own bars (`BINANCE:XUSDT.P` loads through `load_ohlcv`). Found 2026-11-24: 8 of 30 shortlisted coins.
- **Screener tables after a restart** come from `data/cache/screener/<name>.json` (marked stale) until the first rebuild
  ends; crypto fetches 289 five-minute candles for ~520 coins, and the API reloads on every `src/` edit, so a new column
  can be missing from the live table for a minute or more after a code change.
- **No free order book, running trade, broker or foreign-flow data for IDX/US** (yfinance has none). Home shows free
  substitutes instead (D-018). Binance's public REST has a crypto order book, but Home keeps one layout for all markets.
  - **Correction, 2026-11-24 (the line above stays as written):** IDX **foreign-flow data is available for free**: the exchange's own
    daily stock summary on `www.idx.id` lists foreign buy and sell per stock (see the `www.idx.id` entry below, D-038). Order book,
    running trade and **broker** data for IDX are still not free. The US part of that line was not rechecked.
  - **Second correction, 2026-11-25 (lines above stay as written):** the same daily stock summary also carries the **best
    bid and offer queued at the close** (`Bid`, `BidVolume`, `Offer`, `OfferVolume`) for every stock: checked on 2020-11-24,
    2023-11-24, 2025-11-24 and 2026-11-24, about 90% of stocks filled (raw prices, not split-adjusted; one level, no depth,
    no intraday). `GetBrokerSummary` on `www.idx.id` gives **market-wide** totals per broker (88 on 2026-11-24: volume,
    value, trade count; no direction, no per-stock split). Still not free: per-stock broker buy/sell, running trade, L2 depth.
- **`www.idx.id`: the exchange's own daily summaries, free** (found and checked 2026-11-24, D-038). `www.idx.co.id` answers scripts
  with HTTP 403; `www.idx.id` serves the same public site and answers a plain request (client named "Lemma", no login, no special
  headers). **Rassam has not reviewed this source yet**: the endpoints are undocumented and their terms of use were not checked.
  - `/primary/TradingSummary/GetStockSummary?length=9999&start=0&date=YYYYMMDD`: one row per stock listed THAT day (756 on 2021-11-23,
    945 on 2026-11-23, so delisted stocks are in past days): `Previous` (the reference price, already adjusted for splits and rights),
    open, high, low, close, `Volume`, `Value` (rupiah), `Frequency` (trades), `ForeignBuy` and `ForeignSell` (**shares**, not rupiah),
    `ListedShares`, best bid and offer. A holiday returns zero rows.
  - `/primary/TradingSummary/GetIndexSummary?...`: 46 indices; `COMPOSITE` has previous, high, low, close (no open). It fills the days
    where Yahoo's `^JKSE` bar has volume but no close (23 Nov 2026: official close 5,215.85).
  - `/primary/TradingSummary/GetBrokerSummary?...`: each broker's TOTAL value for the day only. No per-stock rows and no buy/sell split,
    so it is not a broker summary in the bandarmology sense.
  - How Lemma uses it (`src/lemma/brief/data.py`): each date fetched once, one request a second, kept in
    `data/cache/brief/idx_official.parquet` and `idx_index.parquet` (1,200 sessions from 2021-11-23, 982 stock codes). Prices are
    back-adjusted with `Previous` (172 corporate-action days); adjusted closes equal Yahoo's on all 1,200 sessions for BBCA and TLKM.
    Cash dividends are not adjusted.
  - Foreign flow in rupiah is a proxy: shares × close. Against news totals: 23 Nov 2026 ours −Rp746B, InvestorTrust −Rp673B; 17 Nov
    −Rp428.5B, Kontan (regular market) −Rp440.13B. Sources also disagree with each other (regular market vs all markets).
  - When the exchange publishes a day's summary after the close was not measured; the brief's writer retries every 20 minutes
    from 16:35 Jakarta until it is there.
  - To stop using it: delete those two parquet files; the brief falls back to Yahoo's bars (no foreign flow, today's listed stocks only).
- **Per-stock broker summary (which broker bought and sold) is still not free.** An Indo Premier page documented by a third party
  (github.com/fzn0x/idx) returned HTTP 502 on two tries and reads a broker's own site: an unverified lead, not used.
- **Market headline feeds that answer a plain request** (fetched 2026-11-24): Bloomberg `https://feeds.bloomberg.com/markets/news.rss`
  (titles and links; articles are paywalled), CNBC `…/id/100003114/device/rss/rss.html`, CNBC Indonesia `/market/rss`, Kontan
  `investasi.kontan.co.id/rss`, IDX Channel, Antara, Katadata, Bloomberg Technoz, WSJ markets, FT markets, and Google News RSS search
  (`site:reuters.com`, `site:bloomberg.com`, "IHSG ditutup"). Reuters has no public feed; Bisnis.com, Investor.id and Investing.com
  pages refuse scripts. The brief's list is `config/brief.yaml → headlines.feeds`.
- **Per-symbol news search** (`news.search`, measured 2026-11-25): Google News RSS (the ticker OR the company name),
  Bing News RSS (`bing.com/news/search?q=…&format=rss`, about 10 newest per query, answers a plain request), and for IDX
  stocks the exchange's own announcements: `www.idx.id/primary/ListedCompany/GetAnnouncement?kodeEmiten=INET&emitenType=*&indexFrom=0&pageSize=100&dateFrom=YYYYMMDD&dateTo=YYYYMMDD&lang=id&keyword=`
  (plain request, JSON: `Replies[].pengumuman.PerihalPengumuman`, `TglPengumuman` in Jakarta time, `attachments[].FullSavePath`
  PDFs; 73 for INET in 90 days). Same caveat as the other `www.idx.id` endpoints: undocumented, terms not checked.
  Yahoo's headline RSS answered HTTP 429 on the first try: not used.
- **Binance klines carry taker-buy volume** (field 9, `taker_buy_base_asset_volume`): real per-bar delta =
  `2 × taker_buy − volume`, free, every timeframe (checked 2026-11-24). ccxt's `fetch_ohlcv` drops the field, and
  Bybit's kline has no such field. aggTrades `m = true` means the buyer was the maker, i.e. an aggressive **sell**;
  `startTime`/`endTime` must be within 1 hour, then page with `fromId`. See [[Delta]].
- **IDX ARA/ARB rules change often** (ARB cut April 2025, 7% from 2026-10-19, symmetric from 2027-01-01). Bands live in
  `config/markets.yaml` with `valid_until`; news sites (bisnis.com, ajaib.co.id) answer 403 to WebFetch, so check
  search snippets or BEI directly.
- **Yahoo's newest IDX session can have a NaN close with volume** (found 2026-11-24, for the 23 Nov 2026 session of IDX:AYAM).
  The research pack takes that session's close from the last 1-minute bar (520 at 16:10) and says so in its `notes`.
- **Yahoo 1-minute bars for IDX cover about 95% of the day's volume** (the closing auction is missing), and Yahoo keeps only 7 days
  of 1-minute bars. The pack's flow section is built from them, so it is a stand-in (D-032).
- **Crypto position cost uses Yahoo `<COIN>-USD`** (all-venue daily volume in USD ÷ close = coins; `circulatingSupply` as the share
  count). It is dropped when Yahoo's price differs from the venue's by over 5% (reused tickers); `1000PEPE`-style tickers are scaled ×1000.
  PEPE has no Yahoo match, so it has no cost section. Bybit candles have no taker-buy split, so Bybit symbols have no flow section.
  See [[Position Cost Distribution]].
- **Stockbit / TradingView IDX volume is in lots (100 shares); Yahoo's is in shares.** CreepyStocks-style money figures marked "M" are
  millions of **lots × price**, so ×100 for rupiah (AYAM 23 Nov 2026: gross flow 189.09M ≈ 380K lots × ~498 = Rp18.9B against ~Rp19.4B
  traded; Big Money 5D 242.78M = Rp24.3B). RVOL: volume ÷ the 20-session average **including today** (TradingView's Volume MA) matches
  exactly (38,000,200 ÷ 35,930,740 = 1.0576).
- **Forex and commodities on Yahoo (checked 2026-11-24 with yfinance in `.venv/bin/python`; see [[Forex]] and [[Commodities]]):**
  - **No spot gold.** `XAUUSD=X` returns 0 bars; gold is COMEX front-month futures `GC=F` (87 hourly bars over 5 days). Lemma maps `COMEX:GC1!` to it.
  - **Roll gaps.** Continuous front-month series (`GC=F`, `CL=F`, `SI=F`, ...) are not back-adjusted: price jumps at each contract roll (contango or backwardation), so a long daily backtest includes fake gaps. The largest 1d moves in `GC=F` over 2 years were 10.8% (2026-01-30), 6.1% and 5.9%; not all are rolls (unverified which). Check the roll dates before trusting a gap.
  - **FX volume is 0.** `EURUSD=X` hourly volume sums to 0, so volume, VWAP-by-volume, volume profile and RVOL mean nothing on FX (spot FX has no central tape). `GC=F` does carry volume (941,381 over 5 days of hourly bars).
  - **CME data is delayed.** yfinance `info["exchangeDataDelayedBy"]` is 10 (minutes) for `GC=F` (exchange CMX) and `CL=F`, 0 for `EURUSD=X`. This matches CME's own policy of quotes delayed at least 10 minutes (https://www.cmegroup.com/trading/about-quotes.html, https://www.cmegroup.com/market-data/delayed-quotes.html). Fine for research and forward tests, not for tick-accurate entries.
  - **Intraday history limits (`GC=F`; `EURUSD=X` similar):** 1m accepted for 8 days, refused for 60d (0 bars); 5m accepted for 60d (13,690 bars from 2026-09-15), refused for 90d; 1h accepted for 730d (13,764 bars from 2024-07-03), refused for 800d. `EURUSD=X` 1h for 730d gave 17,294 bars. Deeper history needs another source.
  - **Daily bar quality by year (Yahoo, counted 2026-11-26 for [[Range Forecast]]).** Flat bars (High = Low) carry no range and are dropped, never read as zero range. `GC=F`: 90 to 121 flat bars a year from 2001 to 2007, 1 to 38 a year from 2008 to 2017, 35 in 2018, 28 in 2019, 2 in 2020, none from 2021, so gold starts 2020. `^JKSE`: every bar flat from 1990 to 1994 and 103 of 246 in 1995, so IHSG starts 1996. `^GSPC`: every bar flat from 1928 to at least 1938 (the count I read stopped there; the first clean year was not pinned down); Lemma uses it from 1990, where the check found no bad year. `CL=F`: 2 bars in 2020 with a price at or below zero (the negative-oil days), dropped. `NQ=F`: 6 bars in 2003 with High or Low inside the open-close span. `ES=F`, `RTY=F`, `^NDX`, `BTC-USD`: clean. Yahoo's last `^JKSE` daily bar was one session behind on 2026-11-26 01:15 WITA (last bar 2026-11-24).
  - **Crypto venues list gold and silver perps.** Binance and Bybit list `XAUUSDT.P` and `XAGUSDT.P` perpetuals that track spot gold and silver, with real volume and funding (listing seen in exchange product lists, not re-checked here: unverified). A 24/7 proxy for spot XAU/XAG; funding applies.
  - **Bybit's linear perps are not all coins (checked 2026-11-28, D-097).** `GET /v5/market/instruments-info?category=linear`
    returned 839 trading USDT perpetuals: 404 coins (`symbolType` ""), 110 "innovation" coins, 251 US stocks (`stock`,
    `marketRegion` US: AAPL, AAL…), 66 ETFs (`ETF`: SOXL, ARKK…), 4 commodities (XAU, XAG, CL, BZ) and 4 FX (EURUSD, USDJPY…).
    Keep coins with `symbolType` in ("", "innovation") and no `marketRegion`. Binance's USDT-M list does the same through
    `underlyingType` (keep COIN; drop INDEX, PREMARKET and TradFi contracts).
  - **Bybit answers a burst with an error body, not an HTTP error.** Scanning ~500 coins at 4 requests at once, 27 kline
    calls came back without `result.list` (rate limit, retCode 10006); the same symbol loaded fine alone. Retry after a
    short wait (`screener/scan.py crypto_bars`: 0.5 s, 1.5 s, 3 s) instead of treating it as no data.
  - **Charting library, not data, but it bites the same way: lightweight-charts 5.3.0 (latest on npm, 2026-11-28).** In log
    mode `priceScale.getVisibleRange()` returns prices but `setVisibleRange()` stores its input as log-space values without
    converting, and `applyOptions({mode})` switches mode without converting the range. Setting a price range on a log scale
    blanked the chart (Shift + scroll). Work in the raw log-space values (read in Normal mode, set, switch back), as
    `components/PriceChart.tsx` does, and re-check when the library is upgraded.
  - **LSE Data (2026-12-05, from its docs; no key yet, so nothing measured live).** A daily candle's `timestamp` is its
    first traded minute (AAPL 1 Oct 2026 reads 04:02, pre-market); use its `date` column for the session. US candles and
    ticks may include extended hours (Yahoo's do not). LSE adjusts for splits only, Yahoo also for dividends. Forex and
    commodities are priced from quotes (no trade slice). The stream's forex spelling and the meaning of a tick's
    `volume` are unverified. The client's own `connect()` reconnects at once after a clean close. Details: [[LSE Data]].
  - **Polymarket (2026-12-05, measured).** In `gamma-api.polymarket.com/events?slug=…`, `outcomes`, `outcomePrices` and
    `clobTokenIds` are JSON text inside the JSON; YES is the outcome named "Yes"; unfunded placeholder markets have no
    price. `clob.polymarket.com/prices-history?market=<yesToken>&startTs&endTs&fidelity=60`: `interval=max` returns only
    about the last 30 days unless fidelity ≥ 720; a 30-day startTs/endTs window is refused with 400, 14-day windows
    work; a response can append a stray present-time point. 174 requests, 8 in parallel, drew no 429. Whether `p` is a
    midpoint or the last trade is unverified.

- **Binance announcement feed (2026-12-07, D-173).** The list's `releaseDate` and a notice's own `publishDate` differ by
  up to 36 s on 15 of 130 notices; the later one is used. Notice bodies come as a JSON node tree (new) or HTML (old).
  A perp delisting can hide inside a spot notice ("Binance Futures will close all positions ... settlement on ..."),
  and some futures notices list one contract a line. A title filter on "BUSD" also matches USDT contracts whose coin
  ends in B (PTBUSDT, DGBUSDT): match `BUSD(?!T)`. Monitoring Tag notices are in catalog 49 (28 of the 29 titles on 2026-12-05), not 161. A spot delisting
  notice moves the price about 15% in its first minute (59 notices before 2025, perp 1m bars), so polling cannot
  catch that part.

- **IDX intraday bars from Yahoo (2026-12-11, D-186, [[2026-12-11 Strategies round 13]]).** (1) The first hourly bar
  of a session (09:00 Jakarta) has volume 0 on most days although it traded: 79% of 09:00 bars in the 2020-2023 Kaggle
  set, 91% of BBCA's in the live cache. Never build a rule on that bar's volume. (2) The Kaggle files hold a fixed grid
  of 8 rows a day; the 12:00 and 16:00 rows are filler, and a few prints are bad (a low of 1 in the 15:00 bar of
  2022-06-24 on 128 stocks; rows of zeros on illiquid names in December 2022). `kaggle_bars.py` drops them. (3) From
  2020-03-30 to 2023-01-06 the bars show the pandemic clock: trades 09:00-11:29 and 13:30 to about 14:49, closing print
  at 15:00, on all five weekdays (6 hourly bars a day). The live cache has 7 and a 16:00 closing bar. (4) **Daily opens
  are unreliable:** the app's Yahoo daily open differs from the first traded minute by more than one tick on 21-23% of
  stock-days in 2021-11 to 2023-01 (BBCA 16 of 293 days, TLKM 34 of 277); 39% of the mismatches on liquid names are
  copies of the prior close. Daily highs are off by more than a tick on 8% of liquid days.
- **Yahoo damaged 22 December 2026** (found 2026-12-23, D-233): no ^JKSE bar at all, and no close for every US name asked (14 of 14), then no bar at all once the next session had opened. The hourly
  bars were complete. `forwardtest/stock_book.py` repairs both for the paper books; other readers of Yahoo's daily bars drop such a day.
- **The files in `data/cache/round11_positioning/` tell the future by existing** (found 2026-12-23): a coin has them only for months in the top 100 and the month before. Never use
  them past rank 100, and treat a missing value as neutral. Details: [[2026-12-23 Strategies round 20]].
- **Sources new with round 20's paper books** (2026-12-24, D-234; all free, no key):
  - Telegram's public channel pages `t.me/s/<channel>` (Lookonchain, OnchainLens, ai_9684xtpa) for Team & Fund Exit: about 20 posts a page.
  - Gate's futures statistics for Big Money Lean. **Gate stamps a day with its start, Binance's live long/short ratio with its end.** Reading a value one day early gives a false +151% a year.
  - Wikimedia page views for Watched Winners: 10 requests a minute without contact details, so a day's 480 articles take about an hour.
  - Taiwan: daily prices from `www.twse.com.tw` and `www.tpex.org.tw`, monthly sales from the open data files on `mopsfin.twse.com.tw`. Do not read `mopsov.twse.com.tw`: its
    robots.txt closes it to scripts (the lab had missed that).
  - ESPN's public team pages and `api.jolpi.ca` for the matches and races of Kick-off Short. Binance's public margin list gives borrow limits, not whether a coin is left to borrow.
  - Bybit's stated date of an announcement is often midnight; its publish time was 19 hours later in the median of 50.
