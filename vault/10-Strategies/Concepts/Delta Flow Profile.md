---
type: concept
status: draft
family: Orderflow
aliases: ['Delta Profile', 'Volume Delta Profile']
detector: none (figure code in scripts/concept_figures.py:session)
tags: [concept, orderflow, volume-profile]
source: claude
updated: 2026-11-24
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

## Used by
- Not used by a strategy yet.
