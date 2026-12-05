---
type: strategy
status: spec
market: crypto
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
yaml: strategies/btc-range-reversion.yaml
tags: [strategy, mean-reversion, btc]
source: claude
updated: 2026-11-24
---
# BTC Range Reversion

Built 2026-11-24 because Rassam asked for a high-win-rate BTC strategy on 15m to 4h. Concept: [[Mean Reversion Extremes]].
The designer and edge-critic subagents could not run (API unreachable), so the Strategy Lab lead wrote the spec. It has
not been reviewed by the critic.

## Hypothesis
In a ranging market, breakout chasers and liquidations push price more than 2 SD from the 20-bar mean. Range
traders take the other side and price goes back to the mean. The chasers lose because most breakouts fail when trend
strength is low.

## Rules (signal on bar close, fill at next open)
- Long: the previous close was below `bb_lower(close,20,2)`, this close is back above it, `adx(14) < 20`,
  `efficiency(close,30) < 0.3`, and `sma20` is more than 0.8% above the close (about 3x the round-trip cost). Short is the mirror.
- Exit: close crosses `sma(close,20)`, 2.0 ATR(14) stop, or a 24-bar time stop.
- Tunable: k (2.0–2.5), ADX ceiling (18–25), stop multiple (1.5–2.5), time stop (12–36).

## Result: fails every timeframe (`make backtest`, 2021-01-01 to 2026-11-24, market costs)
| TF | Trades | Win % | Exp R | PF | OOS exp R | 2x-cost exp R |
|---|---|---|---|---|---|---|
| 15m | 284 | 55.63 | -0.16 | 0.64 | -0.21 | -0.33 |
| 1h | 262 | 58.78 | -0.10 | 0.76 | -0.19 | -0.24 |
| 4h | 123 | 56.91 | -0.08 | 0.80 | -0.16 | -0.17 |

Reports: [[2026-11-24 BTC Range Reversion BINANCE-BTCUSDT 1h]], [[2026-11-24 BTC Range Reversion BINANCE-BTCUSDT 4h]],
[[2026-11-24 BTC Range Reversion BINANCE-BTCUSDT 15m]].

## Lesson
A win rate between 55% and 59% does not pay for losers that are bigger than the winners. Exiting at the mean caps the
average win, and the 2 ATR stop takes the full loss whenever a range turns into a trend. Not optimised: tuning 4 parameters
on a PF of 0.6 to 0.8 would be curve-fitting. Next: an HTF trend filter (fade only with the 4h EMA200 slope) or a stop
beyond the sweep extreme. Change one thing at a time.

## Status change (2026-11-28)
- 2026-11-28: `strategies/btc-range-reversion.yaml` set to `status: rejected` ([[Decision Log]] D-094): pooled in-sample -0.16R a trade on the Binance top 40; vault/30-Research/2026-11-28 Crypto strategy lab.md.
