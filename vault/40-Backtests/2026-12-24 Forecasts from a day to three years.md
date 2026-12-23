---
type: backtest
strategy: "Forecasts from a day to three years (brief/horizons.py)"
symbols: [IDX:COMPOSITE, SP:SPX, BINANCE:BTCUSDT, BINANCE:ETHUSDT, COMEX:GC1!, FX:USDIDR]
timeframe: 1d
period: 1962-01-02 → 2026-12-23 (markets tested on 2013-2026, crypto on 2020-2026, IDX stocks from July 2024, coins from July 2022)
engine: walk-forward quantile and logistic study, block bootstrap
verdict: ranges pass, direction fails
tags: [backtest, forecast, range, direction, ihsg, crypto, world, stocks, coins]
source: claude
updated: 2026-12-24
---
# 2026-12-24 Forecasts from a day to three years

**Verdict: the app can say how far a market, stock or coin may move by a date, and how often it rose over that time
before. It cannot say which way. No direction signal showed an edge on any span, for markets, IDX stocks or coins.** Asked by Rassam on 2026-12-24: "better market
predictions for IDX, crypto and world: where each goes over the next days, weeks, months and years", and the same for stock and coin
analysis.

Rules written before any result, with every later change dated: `scripts/research/horizons/PREREG.md`. Code: `src/lemma/brief/horizons.py`,
`src/lemma/research/stock_horizons.py`, `coin_horizons.py`. Fitted numbers: `config/horizons/`. Decision: D-240. Related: [[Range Forecast]],
[[2026-12-08 Weekly direction model]], [[2026-12-09 IDX brief backtest]].

## What it does
- **Range:** the usual move over the span, scaled by how much the market moves now. Recent days count most up to a month; the
  whole history counts for a year or more. A market's own past is mixed with similar markets, because decades hold few separate years.
- **Chance of a rise:** the share of past spans that rose. It is a base rate, not a forecast.
- **Direction signals tested:** 1, 3 and 12-month trend, distance from the 200-day average, 5-year move (value), volatility, the US yield
  curve, the VIX. Stocks add IHSG trend, breadth, foreign buying, momentum rank and profit. Coins add funding, premium, Bitcoin's trend and breadth.

## Markets, test years
Gain = lower average quantile loss than (a) the plain range of past moves, (b) recent volatility alone. `*` = above noise (90% block bootstrap).
"Share useful" = the past share of rises beat a flat 50% on the test.

| Family | Span | Forecasts | Separate periods | Gain over (a) | Gain over (b) | 80% range held | Direction right | Always the commoner side | Share useful |
|---|---|---|---|---|---|---|---|---|---|
| Stock indexes | 1 day | 45,105 | 3644 | +3.8% * | +0.0% * | 80% | 53.3% | 53.3% | yes |
| Stock indexes | 1 week | 9,010 | 727 | +3.7% * | +0.3% | 83% | 56.1% | 56.1% | yes |
| Stock indexes | 1 month | 8,967 | 172 | +3.3% * | +0.5% | 85% | 58.3% | 58.3% | yes |
| Stock indexes | 3 months | 4,429 | 56 | +3.3% * | +1.0% | 88% | 62.6% | 62.6% | yes |
| Stock indexes | 1 year | 4,182 | 13 | +2.5% * | +0.7% | 91% | 69.7% | 69.7% | yes |
| Stock indexes | 3 years | 3,529 | 3 | +0.2% | +5.3% | 94% | 82.0% | 82.0% | yes |
| US yields | 1 day | 14,041 | 3641 | +6.3% * | -0.0% | 80% | 52.5% | 52.5% | no |
| US yields | 1 week | 2,805 | 727 | +7.8% * | +0.1% | 83% | 51.6% | 51.6% | no |
| US yields | 1 month | 2,791 | 172 | +7.7% * | -0.5% | 85% | 50.6% | 54.1% | no |
| US yields | 3 months | 1,380 | 56 | +5.7% * | -0.5% | 83% | 54.2% | 54.7% | no |
| US yields | 1 year | 1,304 | 13 | +0.1% | +1.8% | 91% | 47.2% | 58.8% | no |
| US yields | 3 years | 1,103 | 3 | +2.3% | +5.3% | 76% | 35.9% | 64.1% | no |
| Currencies | 1 day | 25,210 | 3645 | +2.4% * | -0.2% | 81% | 50.2% | 50.7% | no |
| Currencies | 1 week | 5,035 | 727 | +2.1% * | +0.3% * | 81% | 51.1% | 51.1% | no |
| Currencies | 1 month | 5,012 | 172 | +2.2% * | +0.9% * | 82% | 52.4% | 52.0% | no |
| Currencies | 3 months | 2,479 | 56 | +1.5% * | +1.7% * | 82% | 49.8% | 51.3% | no |
| Currencies | 1 year | 2,346 | 13 | +4.8% * | +11.5% * | 88% | 48.5% | 56.7% | no |
| Currencies | 3 years | 1,992 | 3 | +14.1% * | +23.0% * | 91% | 49.2% | 57.8% | no |
| Commodities | 1 day | 21,073 | 3643 | +3.0% * | +0.2% * | 81% | 51.2% | 51.2% | no |
| Commodities | 1 week | 4,209 | 727 | +2.6% * | +0.3% | 81% | 51.1% | 52.1% | no |
| Commodities | 1 month | 4,190 | 172 | +1.7% * | +1.0% * | 82% | 50.7% | 51.6% | no |
| Commodities | 3 months | 2,070 | 56 | +0.3% * | -0.1% | 80% | 52.3% | 52.5% | no |
| Commodities | 1 year | 1,956 | 13 | +1.0% | +1.4% | 80% | 52.4% | 52.2% | no |
| Commodities | 3 years | 1,654 | 3 | +4.2% | +4.2% | 83% | 58.8% | 63.2% | no |
| Bitcoin, Ethereum, Solana | 1 day | 7,421 | 2546 | +3.0% * | +0.0% * | 79% | 49.6% | 50.6% | no |
| Bitcoin, Ethereum, Solana | 1 week | 1,481 | 362 | +3.4% * | +1.5% * | 79% | 50.4% | 50.7% | no |
| Bitcoin, Ethereum, Solana | 1 month | 1,467 | 83 | +5.5% * | +4.0% * | 77% | 50.7% | 52.5% | no |
| Bitcoin, Ethereum, Solana | 3 months | 714 | 26 | +7.5% * | +0.6% | 83% | 51.0% | 55.3% | no |
| Bitcoin, Ethereum, Solana | 1 year | 1,762 | 10 | replaced | replaced | 76% | - | - | no |
| Bitcoin, Ethereum, Solana | 3 years | 1,324 | 2 | replaced | replaced | 73% | - | - | no |

- **Up to 3 months the ranges beat the plain range of past moves in every family.** At 1 and 3 years they are about equal to it.
- **Against recent volatility alone the gain is small**, and above noise mainly for currencies, crypto and 1-month commodities.
- **Stock-index ranges from 1 month up were too wide in 2013-2026** (held 85% to 94%), but too narrow before 2013 at 1 and 3 years (72% to 74%). They were left
  as they are, and the page prints both figures.
- **For stock indexes the past share of rises is worth reading.** For yields, currencies, commodities and crypto it told no more than a coin flip.
- **Bitcoin, Ethereum and Solana at 1 and 3 years** use volatility alone, centred on today's price. The fitted 3-year range held 39% and put Bitcoin's low above
  today's price. This was changed after the test was read, so it is unproven.

## IDX stocks (test from July 2024, delisted names included)
| Span | Gain over (a) | Gain over (b) | 80% range held | Direction right | Commoner side |
|---|---|---|---|---|---|
| 1 day | +4.9% | +1.2% | 78.5% | 63.6% | 63.6% |
| 1 week | +4.5% | +1.5% | 78.9% | 58.8% | 58.9% |
| 1 month | +4.7% | +3.4% | 76.7% | 56.2% | 56.3% |
| 3 months (few) | +5.9% | +7.1% | 75.1% | 54.8% | 55.5% |
| 1 year (few, stocks still listed) | +8.7% | +12.4% | 78.5% | 43.8% | 56.8% |
| 3 years (few, stocks still listed) | +12.1% | +18.3% | 79.1% | - | - |

Stocks closed unchanged on 22% to 29% of days, so "did not rise" is not "fell". "Will it beat the IHSG" was also tested: no edge.

## Coins (test from July 2022, dead coins included)
| Span | Gain over (a) | Gain over (b) | 80% range held | Direction right | Commoner side |
|---|---|---|---|---|---|
| 1 day | +2.1% | +0.2% | 79.0% | 51.5% | 53.5% |
| 1 week | +1.3% | +0.0% | 80.9% | 55.5% | 56.2% |
| 1 month | +0.7% | +0.2% | 80.0% | 57.5% | 60.7% |
| 3 months | +3.4% | +0.9% | 78.9% | 61.0% | 63.8% |
| 1 year (few) | +17.9% | +12.6% | 85.1% | 57.8% | 71.1% |
| 3 years (few) | +42.0% | +42.8% | 93.6% | - | - |

The 3-year row was measured and then dropped from the page: its top was over 10 times today's price for most coins, and 0.3% of past cases closed above it.

The range swings by year: the 3-month one held 97% in late 2022 and 62% in 2025. "Will it beat Bitcoin" was also tested: no edge.

## Versions tried
Markets: 59 to 62 range settings and 1 direction model for each of 30 family and span pairs. IDX stocks: about 1,400 range settings and 64 direction versions. Coins: 2,950 range fits and 320
direction fits. Details: `REPORT_idx_stocks.md` and `REPORT_coins.md` beside the rules.

## Independent checks
Three agents who had not built the studies rebuilt them with their own code (`scripts/research/horizons/review_*`). No look-ahead was found.

| Study | Rebuilt | What came out weaker | Changed because of it |
|---|---|---|---|
| Markets | 29 of 30 spans match | The gain over recent volatility is noise for stock indexes past 1 day and for yields; past 3 months the gain over plain past moves is mostly pooling | The page states how often each range really held; base rates scored against a coin flip; dates count holidays; two bad 2008 ticks blanked |
| IDX stocks | Ranges and hits match to the second decimal | The 1-day and 1-week gain over recent volatility is pooling. After rounding to price steps the 1-day range holds 84%, not 78.5% | No forecast for a stock that did not trade in the newest session; 1-year range from the group alone |
| Coins | All rows match | With all coins' history in both, the range is no better than recent volatility alone. 1-day coverage moves from 79% to 84% with the days scored | 3 years dropped; history restarts after a token swap |

## A lead for a strategy, not a result
Coins, seen after the test, before fees: each month the calmest fifth beat the wildest fifth by about 3% (perps after funding +2.6%, 90% interval 0.0 to 5.5), positive in all
five test years, but -0.5% on 2019 to mid-2022, with a worst month of -19%. "Chance of beating Bitcoin" as a ranking looked good (+2.6%) and fell
apart when its yearly refresh moved to another month. IDX: ranking by the chance of beating the IHSG had no lead; the top tenth trailed.

## Not tested, or not proven
- 3 years anywhere, and 1 year for stocks and coins: too few separate periods.
- Company valuation (price against earnings) for indexes: no free history long enough was looked for. The 5-year move stood in for value.
- No live record yet. The 1-day and 1-week spans overlap periods read by earlier studies (D-072, D-132, D-176, D-179).
