---
type: system
tags: [data]
updated: 2026-11-23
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
| On-chain holders / transfers / wallets | Etherscan-family; Helius (Solana); Dune; Arkham/Nansen (paid labels) | Wallet labels are the expensive part |
| Contract risk | On-chain reads (mint/freeze authority, LP), honeypot checkers | Combine sources |
| News | NewsAPI; Finnhub news; CryptoPanic; RSS from primary sources | Dedupe aggressively |
| US filings | SEC EDGAR (Form 4, 13F, 8-K) | Free; User-Agent required |
| Macro / calendar | Central bank sites; economic calendar providers; earnings calendars | Bank Indonesia + Fed first |
| Charts in UI | TradingView Lightweight Charts | Open source |
| TradingView signals | TradingView alerts → webhook | See D-003 |

## Known quirks (append as you find them)
- **Yahoo has no premarket volume** (measured 2026-11-23, NY premarket): the gainers table's "Volume" is a full-session
  volume (KYMR 1.279M = its 2026-11-20 volume) and 1-minute premarket bars carry volume 0. Its "Change %" before the
  open IS the premarket move vs the previous close (`marketState` PRE, `preMarketChangePercent`).
- **Yahoo gainers price cell is rounded** (crypto shows "0.03"); exact price = `fulldayChange × (1 + 100 / fulldayChangePercent)`
  from the cell's `fin-streamer data-value`s. `?start=0&count=100` returns 100 rows.
- **Yahoo chart API (query1/query2) answers 429** to plain curl under load; yfinance (cookie + crumb) still works.
- **Benzinga quote pages return HTTP 403** to curl AND to Claude Code's WebFetch (2026-11-23). Google News RSS
  (`news.google.com/rss/search?q=…`) returns 200 with same-day headlines.
- **Nasdaq's site API** (`api.nasdaq.com`) needs forged browser Origin/Referer headers; blocked as unauthorized access, not used.
- **Binance asset tags**: the product list behind binance.com's markets page tags bStocks / tCommodities / stablecoins
  (undocumented endpoint, cached daily, hand-kept fallback list in `config/universe/crypto.yaml`).
- **TradingView Desktop + CDP**: launching any Electron app from a Claude Code shell needs `env -u ELECTRON_RUN_AS_NODE`,
  or it starts as Node ("bad option: --remote-debugging-port"). TradingView quits on its own now and then; the debug port
  is gone until it is relaunched with the flag. Its eval tool does not await promises (store results on `window`, read back).
 
- **yfinance prices are dividend/split-adjusted** (`auto_adjust=True` in `data/market.py`): older bars sit below what
  traded. BBCA's 52-week high reads 8,033 adjusted (2026-11-24), which is not a price that ever printed; recent bars match
  Stockbit exactly. Levels and 52-week figures from far back carry this offset.
- **Daily bars are stamped 00:00 UTC on their own date.** Format their dates in UTC: in New York time they fall on the
  day before (`ui/src/home/QuotePanel.tsx`).
- **No free order book, running trade, broker or foreign-flow data for IDX/US** (yfinance has none). Home shows free
  substitutes instead (D-018). Binance's public REST has a crypto order book, but Home keeps one layout for all markets.
- **Binance klines carry taker-buy volume** (field 9, `taker_buy_base_asset_volume`): real per-bar delta =
  `2 × taker_buy − volume`, free, every timeframe (checked 2026-11-24). ccxt's `fetch_ohlcv` drops the field, and
  Bybit's kline has no such field. aggTrades `m = true` means the buyer was the maker, i.e. an aggressive **sell**;
  `startTime`/`endTime` must be within 1 hour, then page with `fromId`. See [[Delta]].
- **IDX ARA/ARB rules change often** (ARB cut April 2025, 7% from 2026-10-19, symmetric from 2027-01-01). Bands live in
  `config/markets.yaml` with `valid_until`; news sites (bisnis.com, ajaib.co.id) answer 403 to WebFetch, so check
  search snippets or BEI directly.
