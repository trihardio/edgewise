---
type: market
market: crypto
tags: [market, crypto]
updated: 2026-11-23
---
# Crypto: majors, alts, memecoins

Config: `config/markets.yaml → crypto`.

## Mechanics
- 24/7, stored in **UTC**. Weekends are thinner and more prone to manipulation.
- **CEX** (Binance, Bybit, OKX, Coinbase via ccxt): spot + perpetual futures
- **Perps**: funding payments (interval varies by venue and contract), open interest, liquidations
- **DEX** (Solana, Ethereum, Base, BSC): pools, LP, slippage, MEV/sandwich risk
- Same coin, different venues → different prices and wicks. Backtest on the venue you trade.

## Tiers
| Tier | Examples | Notes |
|---|---|---|
| Majors | BTC, ETH, SOL | Deep liquidity, ETF/macro-driven, orderflow data available |
| Alts | Mid/small caps on major CEXs | Unlocks and narratives dominate; thinner books |
| Memecoins | New DEX launches | Lottery tickets: rug risk, snipers, bundled wallets, extreme slippage; capped by the `memecoins` bucket in `config/risk.yaml` |

## "Insider" data = public on-chain data
Holders and concentration, whale transfers, exchange in/outflows, smart-wallet behaviour, team/treasury
wallet moves, contract permissions (mint/freeze authority, LP lock). Public data only.

## What moves crypto
BTC dominance and macro liquidity · ETF flows · unlocks · listings/delistings · hacks/exploits ·
regulation · funding/OI extremes and liquidation cascades · narrative rotation.
