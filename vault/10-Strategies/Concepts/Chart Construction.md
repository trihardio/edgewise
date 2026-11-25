---
type: concept
status: draft
family: Classical
aliases: ['OHLC', 'OHLCV', 'Timeframe', 'Line Chart', 'Bar Chart', 'Log Scale', 'Linear Scale']
detector: 'none (the bars themselves: open, high, low, close, volume in the DSL)'
tags: [concept, classical, chart]
source: claude
updated: 2026-11-25
---
# Chart Construction

## Definition
Every chart is built from the same six facts per period: **open** (first price), **high**, **low**, **close** (last
price), **volume** (shares traded) and **time** (how long one period is). From CreepyStocks' Part III module (given by
Rassam on 2026-11-25), whose point is that tools and patterns only work on top of reading these correctly.

Three ways to draw them:

| Chart | Shows | Good for | Weak at |
|---|---|---|---|
| Line | closes only, joined | the big trend on weekly or monthly charts, indices, funds | no high or low, so no volatility and no intra-period pressure; not for short-term entries |
| Bar (OHLC) | a vertical line low to high, a tick left for the open, a tick right for the close | all four prices in little space | slower to read; colour does not stand out |
| Candle | the same four prices as a body and two shadows | trend (dominant colour), volatility (shadow length) and pressure (body against shadow) at a glance | nothing extra; it is the same data as a bar |

One period per candle, chosen by style:

| Timeframe | Style | The module's note |
|---|---|---|
| M1 to M15 | scalping | trades of minutes; high risk, full attention |
| M30 to H1 | day trading | in and out the same day; for full-time traders |
| H4 to D1 | swing | hold 2 days to 2 weeks; the most common for retail |
| W1 to MN | position / investing | hold weeks to months |

Rule of thumb from the module: use at least two timeframes, the higher for the trend and the lower for the entry.

**Scale.** The module lists "linear vs log" without explaining it. A linear (arithmetic) axis gives equal space to
equal rupiah moves; a log axis gives equal space to equal percentage moves, so Rp100 to Rp200 looks as large as Rp1,000
to Rp2,000. Over long, large moves the two charts differ, and so do trend lines drawn on them ([[Trend Line]]).

## Objective detection rule
Nothing to detect. In the strategy DSL the bar's `open`, `high`, `low`, `close` and `volume` are plain names; candle
anatomy is in [[Candlestick Patterns]].

## Parameters
Timeframe and scale.

## Variants and where schools disagree
Heikin-Ashi (`ha_close()`), Renko and range bars rebuild the bars from price movement instead of time. Not from the
module.

## Pitfalls
- A daily bar needs a real open. The IDX summary publishes none for many stocks ([[Data Sources]], known quirks).
- Split-adjusted bars are off the tick grid: a pattern measured on adjusted prices must still use the day's traded
  prices for ticks and price limits.
- On IDX the daily "close" is set by the pre-closing auction at 16:00, not by the last continuous trade ([[IDX]]).

## Data required
OHLCV bars.

## Used by
- Everything.
