---
type: market
market: forex
tags: [market, forex]
updated: 2026-11-24
---
# Forex: majors, the rupiah and the dollar index

Config: `config/markets.yaml → forex` (market built by another session; check it for the final symbol list).

## Mechanics
- Spot FX is over the counter: no central tape, so no real volume. Yahoo reports volume 0 ([[Data Sources]]); volume indicators are meaningless here.
- Trades 24 hours from Sunday 17:00 to Friday 17:00 New York time (the usual dealer convention; the week rolls over at 17:00 NY, the "FX day" boundary). Not set by one exchange, so cite as convention (unverified against a single official source).
- Quoted in pairs; a pip is usually 0.0001 (0.01 for JPY pairs). Costs are the spread plus swap (rollover); no commission on most retail accounts.
- Stored UTC; session logic in New York time (see Conventions in `CLAUDE.md`).

## Sessions and ICT kill zones (New York time)
| Window | Notes |
|---|---|
| Asian ~19:00-00:00 | Quiet range; JPY, AUD, NZD pairs lead; USD/IDR local hours overlap |
| London kill zone 02:00-05:00 | London open: the usual sweep of the Asian range |
| New York kill zone 07:00-10:00 | US data at 08:30; strongest EUR, GBP, CAD moves |
| London close 10:00-12:00 | Reversals, fixing flows |

ICT kill zones fit FX best because the concepts (Asian range, London sweep, New York reversal) were built on it. See [[ICT]]. Illiquid at the Friday close and the Sunday open: gaps happen.

## Symbols and data
- `FX:EURUSD`, `FX:GBPUSD`, `FX:USDJPY`, `FX:USDCHF`, `FX:AUDUSD`, `FX:NZDUSD`, `FX:USDCAD`, `FX:USDIDR`; dollar index `TVC:DXY`.
- Source: Yahoo (`EURUSD=X` style) through yfinance; free, delayed, no volume. See [[Data Sources]].
- News: the "Forex & commodities" group on the News screen (`config/news.yaml → macro`), tagged by pair.

## What moves FX
Central-bank rates and guidance (Fed, ECB, BoJ, BoE, BI) · rate differentials and Treasury yields · the dollar index (DXY is a euro-heavy basket) · CPI, payrolls, PMIs · risk sentiment (JPY, CHF as havens; AUD, NZD as risk) · commodity prices for AUD, CAD, NOK · intervention and policy surprises. USD/IDR: BI policy, foreign flows into Indonesian bonds and stocks, oil.

## Costs (placeholders until measured)
- Spread: TBD pips per pair (majors tight, USDIDR wide).
- Slippage: TBD, wider at news and rollover.
- Swap: TBD per night; triple on Wednesday rollover.
- Lot: TBD per broker; paper trading only (live execution is OFF).

## Not yet measured
Edge claims for any FX strategy; none exist. Run them through the backtest gates in `config/risk.yaml`.

## Trading it as a CFD
Most retail FX is traded as CFDs: spread, overnight financing (swap) and leverage limits are in [[CFD]].
