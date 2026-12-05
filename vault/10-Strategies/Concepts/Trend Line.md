---
type: concept
status: draft
family: Classical
aliases: ['Trendline', 'Uptrend Line', 'Downtrend Line', 'Ray', 'Info Line', 'Vertical Line', 'Channel', 'Pitchfork']
detector: edgewise.ta.lines:trendline
tags: [concept, classical, trend]
source: claude
updated: 2026-11-28
---
# Trend Line

## Definition
A straight line through swing points that shows the direction of a move.
- **Up trend line:** joins rising lows (higher lows, HL) and sits **under** price. It acts as moving support. The trend
  is up while price makes higher highs and higher lows.
- **Down trend line:** joins falling highs (lower highs, LH) and sits **over** price. It acts as moving resistance. The
  trend is down while price makes lower highs and lower lows.
- As a formula it is the line y = m·x + b: m is the slope (price per bar), x the bar number, b the starting price. The
  module's example: support = 2x + 100, so at bar 10 the line is at 120.

Learned from CreepyStocks, "Mengenal Tools Teknikal" (Part I, 12 pages, given by Rassam on 2026-11-25). The module's
other drawing tools, in its own words on how much they matter:

| Tool | What it does | The module's verdict |
|---|---|---|
| Trend line | joins two or more points; shows direction, moving support/resistance, breakout points | "the simplest tool, and the most important" |
| Ray | a trend line that runs on to the right without end | "not that important", saves redrawing on long timeframes |
| Info line | measures between two points: price change, percent, bars, days, angle | for tidy charts; e.g. AKRA +730 points, +171.13%, 1,226 bars, +13° |
| Horizontal line | a flat price level | "only a flat line, but very important": see [[Support and Resistance]] |
| Vertical line | marks a moment (earnings, a news release, your own entry) | "though it rarely gets used" |
| Next modules | parallel channel, regression trend, flat top/bottom, disjoint channel, pitchfork | named, not taught in Part I |

## Objective detection rule
`trendline(side, n)` (`src/edgewise/ta/lines.py`, DSL name `trendline`):
- `side='up'`: the line through the **last two confirmed swing lows**, only while the second is higher than the first.
- `side='down'`: the line through the last two confirmed swing highs, only while the second is lower.
- The value is the line's price at the current bar; NaN when the last two swings do not slope that way.
- A swing is a fractal of `n` bars on each side, so a line exists only `n` bars after its second point.
- A third touch, as a rule: `low <= trendline('up') + 0.25 * atr() and close >= trendline('up')`.
- A break, as a rule: `close < trendline('up')`. Edwards and Magee ask for a close about 3% beyond the line.

## Parameters
| Name | Default | Notes |
|---|---|---|
| side | 'up' | 'up' = support under price, 'down' = resistance over price |
| n | 5 | swing size; bigger = longer, fewer lines |

## Variants and where schools disagree
- **How many points.** Two points draw a line; the third touch confirms it (Edwards and Magee; StockCharts: "at least
  three points must be connected before the line is considered a valid trend line"). The module's Part III says the same
  from the other side: a bullish candle at a line touched for the third time or more is the entry.
- **What a break is.** Edwards and Magee: a close beyond the line by about 3% of the price; an intraday poke that closes
  back "may be disregarded". StockCharts: a break "should not be the final arbiter".
- **Linear or log scale.** A straight line on a linear (arithmetic) chart is a curve on a log chart, and the other way
  round. A log scale shows equal percentages as equal distances, so on long moves the two charts give different lines.
  `trendline()` is linear.
- **Wicks or closes** as the points.
- **Relatives:** a *parallel channel* is the trend line plus a parallel line through the opposite extreme. A *linear
  regression channel* (Raff) fits the least-squares line through closes and sets the width by the furthest high or low;
  one spike makes it very wide. *Andrews' pitchfork* uses three points: the median line runs from point 1 through the
  midpoint of points 2 and 3, which also set the width. The *Schiff* variants move the starting point halfway toward
  point 2. The app has `linreg_slope(x, n)` for the regression slope; channels and pitchforks are not coded.
- The trend itself has an older definition in [[Dow Theory]].

## Pitfalls
- A line through two swings always exists somewhere. It only means something once a third touch tests it, and it is only
  **known** after the second swing is confirmed. Drawing it from an unconfirmed low is lookahead.
- Which two swings? The eye picks the pair that fits what happened next. The detector always takes the last two.
- Lines differ between linear and log charts, and between daily and weekly bars, so two people rarely trade the same line.

## Measured (2026-11-25): does price respect the line?
`scripts/research/ta_modules/m3_lines_pivots.py`. The event is the first bar that comes back to within 0.25 ATR of a
line after it exists (the third touch). Entry for the returns is the next open; excess is against all liquid bars of
the same day. No costs.

IDX daily, 2021-11-23 to 2026-11-24, liquid stock-days with a published open. All such bars: mean 5-bar return -0.17%, up after 5 bars 43.7%.

| Line | The bar | Events | 5 bars | 5-bar excess over that day's liquid bars | t | 10-bar excess | t | Up after 5 |
|---|---|---|---|---|---|---|---|---|
| Rising line under price (support) | closes on its side (held) | 1,499 | -0.46% | -0.22% | -1.2 | +0.00% | +0.0 | 43.4% |
| Rising line under price (support) | closes through (broke) | 604 | -0.23% | -0.03% | -0.1 | -0.27% | -0.6 | 46.7% |
| Falling line over price (resistance) | closes on its side (held) | 1,463 | -0.09% | +0.04% | +0.2 | +0.27% | +0.9 | 42.9% |
| Falling line over price (resistance) | closes through (broke) | 589 | +0.01% | -0.01% | -0.0 | -0.29% | -0.6 | 40.7% |

First return to a rising line: 71.3% of 2,103 bars closed on the line's side.
First return to a falling line: 71.3% of 2,052 bars closed on the line's side.

Reading it: about 7 in 10 first returns close on the line's side, which sounds like "the line held". But what happens
**after** is no different from any other liquid stock that day: no excess is more than 1.2 standard errors from zero, for holds
and for breaks, for support and for resistance. On IDX daily a trend-line touch or break, taken alone, said nothing
about the next 5 or 10 sessions. No quantitative study of trend-line bounces or breaks was found on the web either.

## Chart drawing rule (2026-11-28, D-091)
The line the charts draw is no longer "the last two swings". `src/edgewise/ta/chartlines.py` (tests:
`tests/test_chartlines.py`) picks it the way a hand does. `trendline()` above is unchanged and stays the causal detector
for the strategy DSL.

- **Anchors:** confirmed swing lows only (5 bars each side), over every bar on disk.
- **Tangent:** from an anchor, the line to the later swing low with the smallest rise per bar, so every other swing low
  is on it or above it. A line that runs through a bar between its two anchors is dropped.
- **Counts as a line:** it rises, and it has three touches at least 20 bars from first to last, or two touches at least
  60 bars apart. A touch is a swing low within half the typical bar range (the median true range as % of the close).
- **Broken:** a close more than a quarter of the typical bar range below it. A line broken in the last 30 bars is still
  drawn, cut at the break, grey and dashed.
- **Shown:** per side, the holding line with the most touches (then the longest) that is within 8 typical bar ranges of
  the last close, plus the newest broken one. Resistance is the mirror on the swing highs (falling lines only).
- **Channel:** the parallel line through the farthest bar on the other side, only if two opposite swings touch it and it
  is within 8 bar ranges of the price.

The thresholds (0.5, 0.25, 20, 60, 30, 8) were set by eye on 12 IDX charts on 2026-11-28. They are not backtested, and
the table above still stands: on IDX daily a touch or a break alone said nothing about the next 5 or 10 sessions. The
line is a reading aid. It can move when a new swing confirms; it never uses an unconfirmed swing.

## Data required
OHLC bars, any market.

## Used by
- [[IDX Daily Brief]] stock charts draw the same line (`src/edgewise/brief/drawings.py`). No strategy uses `trendline()` yet.
- Since 2026-11-28 the brief's stock charts, the IHSG chart and the Stock analysis chart draw the line of the chart drawing
  rule above (`src/edgewise/research/structure_map.py`), not the two-swing line.

## Sources (opened 2026-11-25)
- [StockCharts ChartSchool, trend lines](https://chartschool.stockcharts.com/table-of-contents/chart-analysis/trend-lines)
- Edwards and Magee, *Technical Analysis of Stock Trends*, 10th edition, as quoted from an online copy (two-point line,
  third-touch confirmation, the 3% close rule). The "3% and two days" rule often credited to John Murphy could not be
  tied to a source.
- [StockCharts, Raff regression channel](https://chartschool.stockcharts.com/table-of-contents/chart-analysis/chart-annotation-tools/raff-regression-channel) ·
  [Andrews' pitchfork](https://chartschool.stockcharts.com/table-of-contents/chart-analysis/chart-annotation-tools/andrews-pitchfork) ·
  [TradingView, Schiff pitchfork](https://in.tradingview.com/support/solutions/43000518140-schiff-pitchfork-drawing-tool/)
