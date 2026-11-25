---
type: concept
status: stub
family: Classical
aliases: ['Dow', 'Higher Highs and Higher Lows']
detector: 'none (trend by swings, see edgewise.ta.structure:bos_up / bos_down and edgewise.ta.lines:trendline)'
tags: [concept, classical, trend]
source: claude
updated: 2026-11-25
---
# Dow Theory

## Definition
The oldest statement of what a trend is. The CreepyStocks harmonic module points to its own "DOW" module (not given
yet) as the base for trend lines, AB=CD and Elliott counts, so the tenets are noted here from outside sources.

Six tenets, as summarised by Hamilton, Rhea and Schaefer:
1. The market has three movements: primary (months to years), secondary (weeks to months), minor (days).
2. A primary trend has three phases: accumulation, public participation, distribution.
3. The market discounts all news.
4. The averages must confirm each other (originally the Industrials and the Railroads).
5. Volume confirms the trend.
6. A trend stays in force until a definite signal says it has ended.

In practice the working definition is the one the Part I module uses for trend lines: an uptrend is higher highs and
higher lows; a downtrend is lower highs and lower lows ([[Trend Line]]).

## Objective detection rule
Not coded as "Dow Theory". The pieces exist: confirmed swings (`swing_high`, `swing_low`), a break of the last swing
(`bos_up`, `bos_down`, the break of structure in [[SMC]]), and the line through the last two swings (`trendline`).

## Parameters
Swing size n: which movement (primary, secondary, minor) you are reading.

## Variants and where schools disagree
[[Elliott Wave]] counts the same swings in finer detail. SMC's market structure is the same idea on intraday bars
([[SMC]]).

## Pitfalls
- "Until a definite signal" has no number. Each reader's swing size gives a different trend.
- Evidence: Cowles (1934) found the Dow Theory's calls returned about 12% a year from 1902 to 1929 against 15.5% for
  buy and hold (read on Wikipedia only, not from the paper).

## Data required
OHLC bars; volume for tenet 5.

## Used by
- Nothing directly.

## Sources (opened 2026-11-25)
- [Wikipedia, Dow theory](https://en.wikipedia.org/wiki/Dow_theory) ·
  [StockCharts ChartSchool, Dow Theory](https://chartschool.stockcharts.com/table-of-contents/market-analysis/dow-theory)
