---
type: concept
status: draft
family: Orderflow
aliases: ['Delta Profile', 'Volume Delta Profile']
detector: none for strategies (figure code in scripts/concept_figures.py:session); chart indicator in ui/src/chart/deltaflow.ts
tags: [concept, orderflow, volume-profile]
source: claude
updated: 2026-11-29
---
# Delta Flow Profile

## Definition
A [[Volume Profile]] where each price row also shows **who was aggressive there**: buying vs selling volume, or their
difference ([[Delta]]). Rows where one side dominated mark where that side was in control. This is the "Delta Flow
Profile [LuxAlgo]" indicator in Rassam's TradingView favourites (`config/tradingview/README.md`), and the first two
screenshots he shared on 2026-11-24.

**What LuxAlgo's version does** (luxalgo.com library page, read 2026-11-24):
- Two profiles over a lookback, default **360 bars**:
  - **Money Flow:** total activity per row, optionally normalised so the heaviest row = 100%.
  - **Delta:** net buying vs selling per row.
- The buy/sell split is **inferred from bars, not from trades**. The page lists two "Polarity Method" options: "Bar Polarity"
  (from candle sentiment) and "Bar Buying/Selling Pressure" (from high/low data). It does not publish the exact formula;
  the Pine source is open on TradingView.

## Objective detection rule (Edgewise version, real data)
1. Rows: a fixed price step over the profile range.
2. For each bar, split volume into bought (Binance `taker_buy`) and sold (`volume − taker_buy`): real aggressor
   volume, not inferred.
3. Spread each bar's bought and sold volume evenly over the rows its high–low range touched.
4. Row delta = bought − sold; POC, VAH and VAL as in [[Volume Profile]].

## Parameters
| Name | Default | Notes |
|---|---|---|
| range | session / last 360 bars | LuxAlgo default is 360 bars |
| rows | ~60 over the range | $100 rows on BTC in the figure |
| split | real taker volume | the fallback on other venues is a candle-based estimate: label it |

## Variants and where schools disagree
Real (trade or taker-volume) split vs candle-inferred split. Even spreading over the bar range vs putting all volume at
the typical price (that is what Edgewise's `poc()` does). Money flow (price × volume) vs plain volume.

## Pitfalls
- A candle-inferred split assigns all of a green candle's volume to buyers. On the 2026-11-20 day the bar-level estimate
  agreed with real delta's sign only 64% of the time (see [[Delta]]).
- A fixed lookback profile changes every bar; use it as the *developing* profile in backtests, not the final one.

## Measured (2026-11-20, BINANCE:BTCUSDT, UTC day)
38,125.9 BTC traded, net delta **−3,676.3 BTC**. Selling dominated the rows under $61,000, the rows the 15:00 UTC selloff
created. Middle panel:

![[assets/concepts/session-profile-btc.png]]

## Data required
Binance klines (free, real split). Other venues: trades, or an estimate.

## On the Edgewise chart (2026-11-26)
The chart has its own Delta Flow Profile (Indicators menu; `ui/src/chart/deltaflow.ts`, tests in
`ui/tests/deltaflow.test.ts`). It is Edgewise's own code, built from the idea, not from LuxAlgo's source.
- Rows: the high-low range of the last N loaded bars (default 300) cut into equal rows (default 125).
- Money flow of a bar = volume × typical price, spread over the rows its range touches in proportion to the overlap.
- Buying share of a bar, two methods: **bar polarity** (all buying when it closed at or above its open, else all
  selling) and **buying / selling pressure** (where the close sits between the low and the high).
- (Until 2026-11-29, see the last section.) Drawn against the right edge of the pane, under the candles: grey bars for money flow (heavier = longer and
  brighter), a green or red bar inside each row for the net, and a line at the heaviest row, either as it moved bar by
  bar ("developing") or where it ended ("final"). Profile width is a share of the pane.
- This split is a candle estimate on every market, also on Binance: the chart's candle feed carries no taker volume.
  The real-volume rule above is still the better measure where the data exists.
- (Until 2026-11-29; only "Normalized" is still left out.) Left out against the reference: "Normalized" (its formula is not published), row text, price labels, the offset.

## Used by
- Not used by a strategy yet.

## In the app (2026-11-27)
Pick a candle range on the chart (Indicators menu → "Pick a candle range for the profiles…", click the first and last candle; saved per symbol and timeframe) and the profile counts only those candles, shaded on the chart. Without a range it uses the lookback. [[Decision Log]] D-089.

## Settings and place (2026-11-29)
The app now uses Rassam's TradingView settings: 300 bars, 125 rows, width 17, offset 13, grey rows, and only Boxes drawn, so
there is no level line. The profile sits to the right of the last candle. Its width is a share of the **lookback in bars**
(17% of 300 = 51), and its right edge is 80 bars past the last candle, as measured on TradingView. TradingView's
tooltip for Polarity Method: Bar Polarity is up when close > open, and Buying/Selling Pressure is up when
(close - low) > (high - close); both are all or nothing. Ours differs slightly. [[Decision Log]] D-116.
