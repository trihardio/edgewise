---
type: market
market: us
tags: [market, us]
updated: 2026-11-23
---
# US equities

Config: `config/markets.yaml → us`.

## Mechanics
- Currency **USD** · timezone **America/New_York** (12–13 hours behind Kuala Lumpur, depending on DST)
- Regular session 09:30–16:00 ET; pre-market from 04:00, after-hours to 20:00
- Settlement **T+1** · fractional shares at many brokers
- Pattern-day-trader rules for margin accounts: **VERIFY** current FINRA status with your broker

## Data
- yfinance (unofficial) to start; Polygon / Finnhub / FMP as upgrades
- SEC EDGAR: Form 4 (insider trades, filed within 2 business days), 13F (quarterly, ~45-day lag), 8-K/10-Q/10-K. Requires a descriptive User-Agent (`SEC_USER_AGENT` in `.env`).

## What moves US stocks
FOMC and rates · CPI/PCE/NFP · earnings and guidance · options expiration · index rebalances · sector rotation.

## Strategy notes
- Use split/dividend-adjusted data for backtests; account for survivorship in universe tests.
- ICT kill zones were developed on US index futures, so they are most native here.
