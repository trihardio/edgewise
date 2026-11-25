---
type: concept
status: draft
family: Indicators
aliases: ['Bollinger Band extreme', 'Z-score', 'Range fade', 'Overextension']
detector: DSL zscore(x,n), bb_lower/bb_upper(x,n,k), rsi(x,n), range_pos(n), avwap('D'), adx(n), efficiency(x,n)
tags: [concept, indicators, mean-reversion]
source: claude
updated: 2026-11-24
---
# Mean Reversion Extremes

## Definition
Price stretched far from its recent mean tends to revert when the market is ranging (low trend strength). Win rate is
high because the target (the mean) is nearer than the stop; the cost is the occasional large loss when a trend starts.

## Objective detection rule (all causal, evaluated on bar close, fill at next open)
- Stretch (long): `zscore(close,20) < -2` or `close < bb_lower(close,20,2)` or `rsi(close,14) < 30` or `range_pos(50) < 0.1`.
  Short mirrors it (`> +2`, `bb_upper`, `rsi > 70`, `range_pos > 0.9`).
- Reclaim confirmation (cuts knife-catching): `close > bb_lower(close,20,2)` after `prev(close,1) < bb_lower(...)`.
- Range regime filter (all must hold): `adx(14) < 20` and `efficiency(close,30) < 0.3`; trend filter alternative:
  fade only in the direction of `ema(close,200)` slope.
- Target: mean = `sma(close,20)` or `avwap('D')`; exit with `exit_when: close >= sma(close,20)`, plus `time_stop_bars`.
- Stop: `{type: atr, length: 14, mult: 1.5}` or beyond the sweep extreme.

## Parameters
| Name | Default | Notes |
|---|---|---|
| z / k | 2.0 | 2.5 gives fewer, deeper stretches |
| lookback n | 20 | |
| ADX ceiling | 20 | below 20 = weak trend (Wilder: under 20-25) |
| stop mult | 1.5 x ATR(14) | |

## Variants and where schools disagree
Bollinger (SD of price) vs Keltner (ATR) vs VWAP sigma bands (see [[VWAP]]). RSI 30/70 vs 20/80. Quant desks use z-score of
returns; chartists use bands. This project uses price z-score and bands, both from the DSL.

## Pitfalls
- Trend days: bands walk and RSI stays pinned ([[RSI]] note). The regime filter is the main protection.
- Win rate and expectancy are different: 70% wins at 0.3R target vs 1R stop breaks even before fees; after
  about 0.24% round-trip cost on BTC the target must clear the cost by a wide margin. Always report expectancy in R and at 2x costs.
- Mean reversion edges decay; test out-of-sample and walk-forward before trusting a win rate.

## Measured
Not measured yet on BTC 15m-4h. No existing Edgewise strategy tests it (vol squeeze breakout is the opposite bet and graded F).

## Data required
OHLCV bars, any timeframe.

## Used by
- Not used by a strategy yet.
