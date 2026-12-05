---
type: strategy
status: rejected
market: crypto
symbols: [BINANCE:BTCUSDT, BINANCE:ETHUSDT, BINANCE:SOLUSDT]
timeframe: 4h
yaml: strategies/crypto-elliott-wave3.yaml
tags: [strategy, elliott, fibonacci, trend, crypto]
source: claude
updated: 2026-11-25
---
# Crypto Elliott Wave 3

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concepts: [[Elliott Wave]], [[Fibonacci Retracement]]. Related: [[Crypto Trend Donchian]].

## Hypothesis
Crypto trends run long (time-series momentum, see [[Crypto Trend Donchian]]). After a pullback of 50% to 78.6% of the last
up-leg (the Elliott "wave 2"), a close above the last swing high (the start of "wave 3") should continue with the trend.
The 200-bar EMA keeps the rule to coins in an uptrend. The target is +12%, inside Rassam's swing range of 10-15%. This is a
hypothesis, not a result.

## Market fit
Crypto majors on 4h bars. It trades 24/7 with no opening gaps, so a break fills near its level. Long only: the engine tests
spot pairs, and perpetual funding is not modelled. BTC, ETH and SOL share one factor (83% of daily variance in the vault's
8-coin measure, [[Quant]]), so three coins are about 1.4 independent bets, not three.

## Rules (signal on bar close, fill at next open)
- Wave 2: in the last 15 bars (this bar included), at least one close was 50% to 78.6% back down the last up-leg
  (`highest(in_fib_zone(0.5, 0.786, 5), 15) > 0`). The leg runs from the last confirmed 5-bar swing low to the swing high
  confirmed after it.
- Wave 3 trigger: `bos_up(5)`. This close is above the last confirmed 5-bar swing high, and the previous close was not.
- Trend: `close > ema(close,200)`.
- Score only (does not gate, `min_score: 0`): volume above average, `rvol(20) > 1.3`.
- Long only. No shorts.
- Exit: stop at 0.2 ATR(14) under the last confirmed 5-bar swing low (`close - swing_low(5) + 0.2 * atr(14)` is the
  distance from the close). Target +12%. Time stop 90 bars (15 days).
- A swing low is only confirmed 5 bars after it forms. If the wave-2 low is newer than that, the stop sits under an older
  low and is wider.
- Sizing: 1% of equity at risk per trade, position at most 20% of equity (`config/risk.yaml` limit). Costs: `market`.
- Tunable: pivot size n (5, used in three places), zone 0.5-0.786, target 12%, EMA length 200, time stop 90.

## Evidence
- YAML header: no published test shows wave counts predict returns. The vault treats waves as a way to name structure,
  not as a signal.
- [[Elliott Wave]] note: no peer-reviewed evidence of predictive power was found, and Edgewise has not tested it. The
  count depends entirely on the zigzag size (the note's default for 4h crypto is 5%). Counts get revised as price moves.
  This strategy uses only confirmed 5-bar swings, so it does not repaint. It does not check wave 3 length, wave 4 or
  wave 5. It tests only the wave-2 depth and the break.
- [[Fibonacci Retracement]] note, measured on BTCUSDT 4h (2019-01-01 to 2026-11-22), the same market and timeframe: with a
  5% zigzag, 49.8% of legs were retracements (under 1) and 30.6% ended between 0.382 and 0.786. Pullbacks ending near 0.5
  were 50 against 43.5 for nearby ratios, and near 0.786 were 59 against 50.5. That is inside noise, and there was no spike
  at 0.618. The note's reading: fib zones mark the middle of where pullbacks usually end, not magnets. Any edge must come
  from confluence plus a trigger and must show in a backtest.
- [[Crypto Trend Donchian]] note, the trend idea behind the hypothesis: it cites Liu and Tsyvinski (2021) for strong
  time-series momentum in crypto at 1 to 4 week horizons. The 90-bar cap here is 15 days. That strategy's own result was
  strong in-sample and flat out-of-sample, with only 7 to 13 out-of-sample trades per coin.
- Nothing is measured for this rule.

## Status
Not backtested yet. Run it with Backtest per coin:
`make backtest s=strategies/crypto-elliott-wave3.yaml symbol=BINANCE:ETHUSDT` (repeat for BTCUSDT and SOLUSDT).
It is not "profitable" until it passes `config/risk.yaml` `backtest_gates` and a forward test.

## Ideas to refine
Change one thing at a time.
- Target: 12% to 10%, the low end of Rassam's range. Check how many trades hit it before the 90-bar cap.
- Pivot size n: 5 to 8. On 4h, 5 bars each side is 20 hours. A bigger n gives larger legs and a later break. Move all
  three uses (`in_fib_zone`, `bos_up`, `swing_low`) together.
- Trend filter: EMA 200 to EMA 100 (the length [[Crypto Trend Donchian]] uses), or drop it.
- Volume: set `min_score: 1` so `rvol(20) > 1.3` must hold.

## Round 2 (2026-11-28, survivorship-free)
- clean holdout 1,942 trades, +0.01R, PF 1.03, 2x costs -0.03R, demo -44%, grade F. Rejection recommended to the lead. Details: [[2026-11-28 Crypto strategies round 2, survivorship-free]].
