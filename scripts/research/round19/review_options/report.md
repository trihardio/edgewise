# Review of the options lab (round 19, 2026-12-22)

**Verdict on "Volatility regime options book": WEAKER, but real.** I rebuilt it from the raw Deribit prints with my own code before opening the
lab's. It makes **17.0% a year, Sharpe 0.94, worst drop 20.3%** (lab: 18.6%, 0.96, 21.3%). Weekly returns match the lab's at 0.995.
I found no future data. The lab's costs are too low on options of 14 days and longer. The tier WIN stands; plan on 12% to 17%, not 18.6%.

| After costs, 1x | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 to 22 Dec | Per year | Sharpe | Max drop |
|---|---|---|---|---|---|---|---|---|---|
| Lab's file | 9.1 | 9.2 | 20.4 | 17.5 | 20.9 | 35.7 | 18.6 | 0.96 | 21.3 |
| **Rebuilt, today's quoted spreads** | 6.4 | 8.4 | 18.2 | 17.4 | 19.5 | 33.6 | **17.0** | **0.94** | **20.3** |
| Filled only at real prints after 12:00, buys at the hour's high, sells at its low | 4.9 | 6.2 | 15.8 | 14.6 | 19.7 | 26.3 | 14.4 | 0.84 | 21.1 |
| Those prints, minus another half of the half-spread | 2.3 | 4.3 | 14.6 | 9.4 | 17.9 | 24.7 | 12.0 | 0.73 | 21.3 |
| Those prints, minus the whole half-spread | -0.4 | -1.7 | 13.4 | 7.6 | 14.9 | 23.0 | 9.2 | 0.59 | 21.6 |
| 2x costs (lab: 12.9%) | -2.1 | 0.5 | 11.9 | 9.9 | 12.5 | 26.7 | 9.6 | 0.61 | 21.1 |

Without 2026: 13.9% a year, or 6.4% at 2x costs. The corrected daily returns are in `returns_vol_regime_corrected.csv`.

## Gaps between the two builds
- **Spread (the main gap).** On 22 December the live half-spread is about 5 bp of the index near the money at every length, and 2 to 5 bp on the wings.
  The lab charges 5.7 bp for both legs of a 14-day straddle, about 2.9 bp each. Its 7-day costs are fair. With no spread at all I get 21.6%.
- **Open trades left out.** The lab's tape ends at the 18 December expiry, so trades still open are missing, and some long trades were matched to an
  earlier expiry than the rule picks. I fetched the 25 December to 29 January expiries. December becomes -2.3% (lab -3.9%); 2026 rises 1.6 points in my build.
- **Strikes.** The lab rounds to a strike grid; I use strikes that were listed at that time. 9,511 trades compared: correlation 0.991.

## Attempts to break it
- **Was the signal chosen with hindsight?** The lab's own main worry. I let each January pick among 18 signals (five look-backs; ramp, hard switch or
  reversed; always on, only buy, only sell) from earlier years. It picked the right direction every year and made 19.0% a year, Sharpe 1.01.
- **Years before DVOL existed** (July 2019 to December 2020, all 13 structures): +0.5%, then +54.9%. 2020 is one large crash and one large rally.
- **Random timing:** 150 shifted signals gave a median of -1.6% a year and a best of 6.5%. Always on: -0.8%.
- **Neighbours:** every look-back from 90 to 730 days gave 15% to 18%. A hard switch at the median gave 22%. A signal one day late 18%, one week late 9%.
- **Market exposure:** beta 0.02. Holding both coins at the same volatility made 7.8%.
- **Few big wins:** the best 20 of 313 weeks earned more than the whole profit, normal for buying options. t is 2.1. Resampled, 5% of histories earn less than 4% a year.
- **One coin alone is not steady:** BTC only 10.6% (2022 -7.1%, 2025 -9.6%); ETH only 21.4% (flat in 2023).
- **Data:** all 391 Fridays priced for both coins, 12.5 of 13 structures on average. Delivery price and perpetual never differ by more than 3.1%.

## What the lab did not say: account size
The smallest order is 0.1 BTC or 1 ETH on coin-settled options (about $4,500 for BTC), and 0.01 BTC or 0.1 ETH on USDC-settled ones.
- **Coin-settled:** $10,000 makes 3.0% a year, because most orders round to zero. $50,000 makes 12.1%. The full result needs about $100,000.
- **USDC-settled:** wider spreads today (5.5 to 8 bp). $5,000 makes 9.8%, $10,000 makes 14.2%, $25,000 makes 14.6%. This assumes USDC options
  traded at the coin-settled volatility throughout; I did not check their own price history.

## Not checked
Margin calls and coin collateral, tax, the SOL result, the Cboe result, the V36 numbers, the 2x leverage table, and quotes on any other day.
The spread table is one snapshot in a holiday week, stretched back with the lab's kind of early-year markup (1.1x in 2023 to 2x in 2019).

## Run
`extract.py`, `fetch_open.py`, `extract.py open`, `quotes.py`, `book.py`, `run.py` (main table), `stress.py`, `gap.py` (lab comparison), `size.py`, `last.py` (returns file).
