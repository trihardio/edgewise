---
type: strategy
status: retired
market: us
symbols: [NASDAQ:AAPL, NASDAQ:MSFT, NASDAQ:NVDA, NASDAQ:AMZN, NASDAQ:GOOGL]
timeframe: 1d
yaml: strategies/nasdaq-harmonic-prz-swing.yaml
tags: [strategy, harmonic, fibonacci, nasdaq]
source: claude
updated: 2026-11-25
---
# NASDAQ Harmonic PRZ Swing

**Retired on 2026-12-25 (round 22, D-247):** 2026-12-25 (round 22), do not trade: 3.4% a year with a 20.8% worst fall (522 trades, +0.14R); buying on random days made 6.6%, so the pattern adds nothing. Was: spec

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concept: [[Harmonic Patterns]].
An IDX version exists: `strategies/idx-harmonic-prz-swing.yaml`.

## Hypothesis
A bullish harmonic completion zone (PRZ) in a stock that is still above its 200-day average marks the end of a dip in an
uptrend, not a falling knife. The [[Harmonic Patterns]] note says do not buy the shape. Wait until price is in the zone and
reacts. A close in the upper half of the bar's range is the minimal reaction here. The target is +12%, inside Rassam's
swing range of 10-15%. This is a hypothesis, not a result.

## Market fit
Nasdaq stocks, daily bars, long only. Costs here are no commission (a placeholder) and 2 bps of slippage. The Nasdaq-100
list in the Strategy Tester is today's members, which is survivorship bias that helps a long-only dip buyer. The 200-day
filter keeps the rule out of stocks in a downtrend. Zones form rarely, so expect few trades per stock.

## Rules (signal on bar close, fill at next open)
- Zone: `harmonic_zone('bull', 5)`. The bar trades into the completion zone of any of nine harmonic patterns projected from
  the last four confirmed 5-bar swings, and closes at or above the bottom of the zone.
- Reaction: `close_loc > 0.5`, where `close_loc = (close - low) / (high - low)`. The close is in the upper half of the bar.
- Trend: `close > sma(close,200)`.
- Score only (does not gate, `min_score: 0`): `rsi(close,14) < 40`.
- Long only. No shorts.
- Exit: 2.0 ATR(14) stop, target +12%, time stop 60 bars (60 sessions).
- Sizing: 1% of equity at risk per trade, position at most 20% of equity (`config/risk.yaml` limit). Costs: `market`.
- Tunable: swing size n (5), stop multiple (2.0), target 12%, RSI level 40.

## Evidence
- YAML header: vault measure D-042 (IDX daily plus BTC). Completion zones turned first more often than the same levels
  without a pattern.
- [[Harmonic Patterns]] note, measured on IDX daily (213 stocks, 2021-11-23 to 2026-11-24), not on Nasdaq stocks. The
  event is the first bar that trades into a projected level. The outcome is which comes first within 20 bars: 2 ATR with the
  pattern or 2 ATR against it. No lookahead.
  - Pattern levels turned first 53.1% of the time, against 46.0% for levels without a pattern. The gap is +7.1 points
    (standard error 2.9).
  - The gap was +10.1 points (standard error 3.2) up to 2025-05-31 and +0.9 points (standard error 5.8) after. The note
    says an effect that is there in one period and gone in the next is not something to trade.
  - The mean move 10 bars after a pattern level was still negative (-0.24% for all pattern levels, -0.31% for bullish).
  - Only 1.6% of five-swing sequences fit a pattern within the 8% tolerance. Samples are small, and one good year can
    look like an edge.
- Not measured: this exact rule, the 200-day filter, the close-location test, or any Nasdaq stock.

## Status
Not backtested yet. Run it in the Strategy Tester, NASDAQ stocks tab (Nasdaq-100, Swing). It is not "profitable" until it
passes `config/risk.yaml` `backtest_gates` and a forward test.

## Ideas to refine
Change one thing at a time.
- Target: 12% to 10%, the low end of Rassam's range. Check how many trades hit it before the 60-bar cap.
- Swing size n: 5 to 3 gives more zones and more noise. 8 gives fewer and larger ones.
- Stop: 2.0 ATR to 1.5 or 3.0. The note says the stop belongs outside the zone, not inside its noise.
- RSI: set `min_score: 1` so `rsi(close,14) < 40` must hold, then try 30.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m lemma concepts`).
- `strategies/nasdaq-harmonic-prz-swing.yaml`: [[Time-Series Momentum]] · [[RSI]]
