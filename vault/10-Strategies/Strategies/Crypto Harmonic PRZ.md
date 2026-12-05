---
type: strategy
status: spec
market: crypto
symbols: [BINANCE:BTCUSDT, BINANCE:ETHUSDT, BINANCE:SOLUSDT]
timeframe: 4h
yaml: strategies/crypto-harmonic-prz.yaml
tags: [strategy, harmonic, fibonacci, crypto]
source: claude
updated: 2026-11-25
---
# Crypto Harmonic PRZ

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concept: [[Harmonic Patterns]]. Also uses [[RSI]] and [[Candlestick Patterns]].

## Hypothesis
A bullish harmonic completion zone (PRZ) with an oversold RSI marks the end of a dip. The [[Harmonic Patterns]] note says do
not buy the shape. Wait until price is in the zone and reacts. A close in the upper half of the bar's range is the minimal
reaction here. The target is +10%, the low end of Rassam's swing range of 10-15%. This is a hypothesis, not a result.

## Market fit
Crypto majors on 4h bars. It trades 24/7 with no opening gaps. Long only: the engine tests spot pairs, and perpetual
funding is not modelled. BTC, ETH and SOL share one factor (83% of daily variance in the vault's 8-coin measure,
[[Quant]]), so three coins are about 1.4 independent bets, not three. Zones form rarely, so expect few trades per coin. This
rule has no trend filter, so it buys dips in downtrends too.

## Rules (signal on bar close, fill at next open)
- Zone: `harmonic_zone('bull', 5)`. The bar trades into the completion zone of any of nine harmonic patterns projected from
  the last four confirmed 5-bar swings, and closes at or above the bottom of the zone.
- Reaction: `close_loc > 0.5`, where `close_loc = (close - low) / (high - low)`. The close is in the upper half of the bar.
- Oversold: `rsi(close,14) < 40`.
- Score only (does not gate, `min_score: 0`): a bullish candle, `candle('engulfing_bull') or candle('hammer')`.
- Long only. No shorts.
- Exit: 2.0 ATR(14) stop, target +10%, time stop 60 bars (10 days).
- Sizing: 1% of equity at risk per trade, position at most 20% of equity (`config/risk.yaml` limit). Costs: `market`.
- Tunable: swing size n (5), stop multiple (2.0), target 10%, RSI level 40.

## Evidence
- YAML header: vault measure D-042 (IDX daily plus BTC). Completion zones turned first more often than the same levels
  without a pattern.
- [[Harmonic Patterns]] note, the event is the first bar that trades into a projected level. The outcome is which comes
  first within 20 bars: 2 ATR with the pattern or 2 ATR against it. No lookahead. The target and stop of this strategy
  are different, so the result does not transfer directly.
  - IDX daily (213 stocks, 2021-11-23 to 2026-11-24): pattern levels turned first 53.1% against 46.0% without a pattern.
    The gap is +7.1 points (standard error 2.9). It was +10.1 up to 2025-05-31 and +0.9 (standard error 5.8) after.
  - BTCUSDT 4h, 2019-01-01 to 2026-11-21, the market and timeframe of this strategy: 64 of 1,802 five-swing sequences
    (3.6%) fit a pattern. The gap was +2.3 points with a standard error of 6.9, from 58 and 994 decided events. That is
    inside noise. On BTCUSDT 1d it was -17.7 points (standard error 12.7) from 13 and 152 events.
  - On IDX the mean move 10 bars after a pattern level was still negative (-0.24% for all pattern levels).
  - Samples are small, and one good year can look like an edge.
- Not measured: this exact rule, the RSI filter, the close-location test, ETH or SOL.

## Status
Not backtested yet. Run it with Backtest per coin:
`make backtest s=strategies/crypto-harmonic-prz.yaml symbol=BINANCE:ETHUSDT` (repeat for BTCUSDT and SOLUSDT).
It is not "profitable" until it passes `config/risk.yaml` `backtest_gates` and a forward test.

## Ideas to refine
Change one thing at a time.
- Target: 10% to 8%, or 12%. Check how many trades hit it before the 60-bar cap.
- Swing size n: 5 to 3 gives more zones and more noise. 8 gives fewer and larger ones.
- RSI level: 40 to 30, or 50. It is the only filter on the dip itself.
- Trend filter: add `close > ema(close,200)`, as the [[NASDAQ Harmonic PRZ Swing]] twin does with the 200-day average.

## Status change (2026-11-28)
- 2026-11-28: `strategies/crypto-harmonic-prz.yaml` set to `status: rejected` ([[Decision Log]] D-094): pooled in-sample -0.17R a trade on the Binance top 40; vault/30-Research/2026-11-28 Crypto strategy lab.md.
