---
type: concept
status: draft
family: Classical
aliases: ['Pivot', 'Floor Pivots', 'Classical Pivot', 'R1', 'S1', 'Camarilla', 'Woodie', 'DeMark Pivot', 'ATR Bands']
detector: edgewise.ta.library:pivots_classic
tags: [concept, classical, levels]
source: claude
updated: 2026-11-25
---
# Pivot Points

## Definition
Support and resistance levels **computed** from the previous period's high (H), low (L) and close (C), instead of read
off the chart. The classical ("floor") set, as the CreepyStocks Part I module gives it (given by Rassam on 2026-11-25):

- P = (H + L + C) / 3
- R1 = 2P − L · S1 = 2P − H
- R2 = P + (H − L) · S2 = P − (H − L)

The module's example: H 150, L 100, C 120 gives P 123.33, R1 146.67, S1 96.67 (the slide prints 146.66 and 96.66, cut
off, not rounded). TradingView's help page gives the same five formulas under the name "Traditional".

The module's two other ways to compute a level:
- **ATR levels:** resistance = close + k × ATR, support = close − k × ATR, with k "usually 1 or 2". Its example: close
  200, ATR(14) 10, k 1.5 gives 215 and 185.
- **Trend-line level:** y = m·x + b ([[Trend Line]]).

## Objective detection rule
- `pivot('p'|'r1'|'s1'|'r2'|'s2'|'r3'|'s3', 'D'|'W')`: classical pivots from the prior day or week
  (`pivots_classic`). R3 = H + 2(P − L) and S3 = L − 2(H − P), which is TradingView's "Traditional" R3. Its "Classic"
  set uses a different R3, P + 2(H − L).
- ATR levels need no function: `close + 1.5 * atr(14)` and `close - 1.5 * atr(14)`. The app's `atr` is Wilder's
  smoothed average; the module writes ATR as a simple average of the true range. They differ slightly.

## Parameters
| Name | Default | Notes |
|---|---|---|
| period | 'D' | 'D' for intraday charts, 'W' for daily charts |
| k (ATR levels) | 1 to 2 | the module's range |

## Variants and where schools disagree
All from the previous period's bar. Formulas as on TradingView's "Pivot Points Standard" help page:

| Set | Pivot | Levels |
|---|---|---|
| Traditional (classical) | (H+L+C)/3 | as above |
| Fibonacci | (H+L+C)/3 | R1/S1 = P ± 0.382(H−L), R2/S2 = P ± 0.618(H−L), R3/S3 = P ± (H−L) |
| Camarilla | (H+L+C)/3 | R1..R4 = C + 1.1(H−L)/12, /6, /4, /2; S1..S4 the same below C |
| Woodie | (H + L + 2 × today's open)/4 | R1 = 2P − L, S1 = 2P − H; uses the current open, so it is known only after the open |
| DeMark | X/4, where X = H+L+2C if open = close, 2H+L+C if close > open, 2L+H+C otherwise | one level each side: R1 = X/2 − L, S1 = X/2 − H |

Only the classical set is coded.

## Pitfalls
- A daily pivot needs the previous day's **final** high, low and close: for IDX, after the 16:15 post-closing session.
- Pivot levels are a function of yesterday's range. In a quiet market they sit close together, so price "respects" one
  of them almost every day. That is arithmetic, not information (see the measurement).
- On IDX the computed level is rarely on the tick grid; round it to a real price before using it in an order.

## Measured (2026-11-25): are the levels special prices?
`scripts/research/ta_modules/m3_lines_pivots.py`. A level "rejects" when the day opens on its near side, trades at it,
and closes back on the near side. Each level is compared with two dummy levels a quarter of yesterday's range nearer and
further. If the formula marked a special price, its rejection rate would stand above the dummies' average.

**IDX daily, liquid stocks, 2021-11-23 to 2026-11-24.** 120,975 days.

| Level | Day trades at it | Of those, closes back (rejects) | Dummy level a quarter-range nearer | Dummy a quarter-range further | Level minus the dummies' average |
|---|---|---|---|---|---|
| R1 | 39.3% of days | 54.3% | 56.7% | 51.6% | +0.1 points |
| R2 | 18.4% of days | 50.6% | 51.6% | 49.4% | +0.1 points |
| S1 | 42.1% of days | 49.3% | 47.4% | 50.1% | +0.6 points |
| S2 | 18.0% of days | 50.2% | 49.6% | 50.4% | +0.2 points |

Whole day inside S1 to R1: 25.2% of days. Inside S2 to R2: 65.4%. Close above the pivot P: 44.3%; when the open is above P: 58.0%.

| ATR band around yesterday's close | Close stays inside | Whole day (high and low) stays inside |
|---|---|---|
| close ± 1.0 × ATR(14) | 87.6% | 75.2% |
| close ± 1.5 × ATR(14) | 95.6% | 91.2% |
| close ± 2.0 × ATR(14) | 98.1% | 96.3% |

**BINANCE:BTCUSDT 1d, 2019-01-01 to 2026-11-21.** 2,868 days.

| Level | Day trades at it | Of those, closes back (rejects) | Dummy level a quarter-range nearer | Dummy a quarter-range further | Level minus the dummies' average |
|---|---|---|---|---|---|
| R1 | 41.5% of days | 48.9% | 51.4% | 44.4% | +1.0 points |
| R2 | 19.2% of days | 44.6% | 49.4% | 47.0% | -3.6 points |
| S1 | 39.9% of days | 54.3% | 56.5% | 53.2% | -0.6 points |
| S2 | 19.4% of days | 57.6% | 54.6% | 55.4% | +2.6 points |

Whole day inside S1 to R1: 28.6% of days. Inside S2 to R2: 62.7%. Close above the pivot P: 53.7%; when the open is above P: 63.0%.

| ATR band around yesterday's close | Close stays inside | Whole day (high and low) stays inside |
|---|---|---|
| close ± 1.0 × ATR(14) | 88.2% | 75.4% |
| close ± 1.5 × ATR(14) | 95.2% | 90.5% |
| close ± 2.0 × ATR(14) | 97.7% | 95.6% |

Reading it:
- R1, S1, R2 and S2 reject about half the time, and so do the dummy levels next to them. On IDX every gap is under one
  point across 120,975 stock-days. **The classical pivot formula does not mark a price where reversals are more likely**
  than a quarter-range away.
- What the levels do give is a **range forecast**: on IDX the whole day stayed inside S2 to R2 on about two days in
  three, and inside S1 to R1 on one in four.
- ATR bands do that job more plainly: yesterday's close ± 1.5 × ATR(14) held the whole day on 91.2% of IDX stock-days and
  90.5% of BTC days; ± 2 × ATR on 96.3% and 95.6%. This is the honest use of the module's ATR formula: a size for stops and targets, not a
  place where price turns. The [[IDX Daily Brief]] forecasts the IHSG's next-day range in the same spirit and checks it out of sample.
- "Close above P when the open is above P" is higher only because the open already sits above the level.

Outside evidence is thin and not peer-reviewed. Bulkowski reports standard pivots "work" 51% to 60% of the time on
1-minute bars of 55 stocks, with no random baseline. A futures study on mypivots.com found pivot bands "only marginally
more probable areas for reversal ... than a random system" (ES: random 34.2%, day high in a band 34.6%).

## Data required
OHLC bars; for daily pivots on intraday charts, the prior day's bar.

## Used by
- No strategy uses `pivot()`. The [[IDX Daily Brief]]'s S1/S2 and R1/R2 are swing levels ([[Support and Resistance]]), not these formulas.

## Sources (opened 2026-11-25)
- [TradingView help, Pivot Points Standard](https://www.tradingview.com/support/solutions/43000521824-pivot-points-standard/) (all formula sets)
- [StockCharts ChartSchool, pivot points](https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/pivot-points)
- [Bulkowski, pivot points](https://thepatternsite.com/PivotPoints.html) · [mypivots.com, do pivot points work](https://www.mypivots.com/article/details/35/do-pivot-points-work) (each a single source)
