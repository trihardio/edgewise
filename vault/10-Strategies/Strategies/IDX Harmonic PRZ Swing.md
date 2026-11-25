---
type: strategy
status: spec
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
yaml: strategies/idx-harmonic-prz-swing.yaml
tags: [strategy, swing, idx, harmonic]
source: claude
updated: 2026-11-25
---
# IDX Harmonic PRZ Swing

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concept: [[Harmonic Patterns]].
Strategy Tester: grouped under IDX stocks. Long only, daily bars, swing target +15%.

## Hypothesis
The last four confirmed swings (X, A, B, C) show where point D would complete one of nine harmonic patterns (Gartley,
Bat, Alternate Bat, Butterfly, Crab, Deep Crab, Cypher, Shark, 5-0). That completion zone is the PRZ. When price trades
into a bullish zone and closes in the upper half of its bar, the buyers have reacted, and price should turn up.

## Market fit
IDX stocks on the daily chart, where the vault measured the pattern zones (D-042). A swing needs 10-15% or more, so the
target is +15%. That is more than 10 times the 1.3% round-trip cost on IDX ([[IDX]]). Long only because IDX retail
cannot short. It is meant for the whole exchange ("All IDX" in the tester).

## Rules (signal on bar close, fill at next open)
- Zone: `harmonic_zone('bull', 5)`. The bar trades into the completion zone of any of the nine patterns, projected from
  the last four confirmed 5-bar swings.
- Reaction: `close_loc > 0.5`, where `close_loc = (close - low) / (high - low)`. The bar closes in the upper half of
  its range.
- Trend filter: `close > sma(close,200)`.
- Score only (does not gate, `min_score: 0`): RSI(14) under 40.
- Stop: 2 ATR(14). Target: +15%. Time stop: 60 sessions. Long only.
- Risk: 1% of equity per trade, position capped at 20% (`config/risk.yaml`).
- Costs: market (fees, slippage, IDX lot of 100 shares).
- Swings are confirmed pivots, so no lookahead. The zone is projected only from swings already confirmed.

## Evidence
From [[Harmonic Patterns]] (measured 2026-11-25, D-042; IDX daily, 213 stocks, 2021-11-23 to 2026-11-24, 5-bar swings):
- Only 1.6% of five-swing sequences fit one of the nine patterns within 8%.
- On the share of events that turned first (2 ATR with the pattern before 2 ATR against, within 20 bars), pattern levels
  beat the same levels without a pattern by 7.1 points over the whole period (standard error 2.9).
- The gap is all from the first period: +10.1 points to 2025-05-31, +0.9 points after (standard error 5.8).
- Even where the turn rate was higher, the mean move 10 bars after a pattern level was -0.24% for all patterns. Costs
  are not in those numbers, and a round trip is about 1.3%.
- Verdict in the concept note: a drawing and a way to describe structure, not a signal. No independent, peer-reviewed
  test of harmonic patterns was found.
- The measure used the first touch of the level. This strategy adds a close in the upper half of the bar, a 200-day
  filter and a +15% target. Those parts are untested.

## Status
Not backtested yet. Run it in the Strategy Tester: IDX stocks tab, All IDX, Swing.

## Ideas to refine
Change one thing at a time.
- Target: try +10% against +15%. The measured turns were small moves, so +15% may be rarely reached in 60 sessions.
- Pivot size `n` in `harmonic_zone` (5 now). It sets how big the swings are.
- Stop: 2 ATR now. Try 1.5 or 3 ATR.
- Score: make `rsi(close,14) < 40` a gate instead of a score.
