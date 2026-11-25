---
type: market
market: commodity
tags: [market, commodities]
updated: 2026-11-24
---
# Commodities: metals, energy, grains, softs

Config: `config/markets.yaml → commodity` (built by another session; check it for the final symbol list).

## Mechanics
- Traded as futures. Yahoo gives continuous front-month series, which jump at each roll ([[Data Sources]]). There is no spot XAUUSD on Yahoo.
- **CME Globex metals and energy** (gold, silver, copper, WTI, natural gas): Sunday 18:00 to Friday 17:00 New York time, with a daily halt 17:00-18:00. Some sources give a 17:15 Friday close for CL and GC; the sources disagree, check the contract spec. Sources: https://www.cmegroup.com/trading-hours.html, https://futures.stonex.com/blog/money-never-sleeps-futures-trading-hours-run-23-5 (secondary).
- **Brent** is on ICE Futures Europe: 01:00-23:00 London time Monday to Friday, with a Sunday evening open; ICE pages disagree by an hour on the Sunday time (https://www.ice.com/products/219/specs). Convert to New York time yourself.
- Grains (CBOT) have their own shorter sessions (unverified; check CME).
- Data on Yahoo is delayed 10 minutes ([[Data Sources]]).

## Sessions in New York time
| Window | Notes |
|---|---|
| 18:00 Sun to 17:00 Fri | CME Globex metals/energy, halt 17:00-18:00 daily |
| 08:30 | US data releases move gold and the dollar |
| Wednesday 10:30 | EIA weekly crude inventories (unverified time, check the EIA schedule) |

ICT kill zones (London 02:00-05:00, New York 07:00-10:00) apply to gold and oil as well, since flows follow London and US hours; weaker evidence than for FX (unverified, measure it).

## Symbols and data
- `COMEX:GC1!` gold (XAU, Yahoo `GC=F`), `COMEX:SI1!` silver, `NYMEX:CL1!` WTI, `NYMEX:BZ1!` Brent, `NYMEX:NG1!` natural gas, `COMEX:HG1!` copper, plus platinum, palladium, grains and softs.
- Source: Yahoo via yfinance, free. Binance and Bybit `XAUUSDT.P` / `XAGUSDT.P` perps track spot gold and silver.
- News: "Forex & commodities" group (`config/news.yaml → macro`).

## What moves commodities
- **Gold, silver:** real yields, the dollar ([[Forex]], DXY), central-bank buying, geopolitical risk, ETF flows.
- **Oil:** OPEC+ decisions, EIA weekly inventories, geopolitics, demand and China, the dollar.
- **Natural gas:** weather, storage reports, LNG exports; very seasonal.
- **Copper:** China demand and industrial cycle.
- **Grains and softs:** weather, crop reports, seasonality, planting and harvest.
- Seasonality: gas peaks in winter heating and summer cooling; gasoline-led oil demand in summer; grains by crop calendar.

## Costs (placeholders until measured)
- Commission and exchange fees per contract: TBD.
- Slippage and tick value per contract: TBD (CME contract specs).
- Roll gaps: not a cost but a distortion in continuous series; handle before backtesting.
- Margin: TBD; paper trading only (live execution is OFF).

## Not yet measured
No strategy has an edge claim here; run backtests through the gates in `config/risk.yaml`.

## Trading it as a CFD
A XAUUSD or oil CFD quotes spot, not these futures: see [[CFD]] for the measured gold futures–spot gap and how to shift levels.
