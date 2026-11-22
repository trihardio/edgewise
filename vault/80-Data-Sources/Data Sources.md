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
- 
