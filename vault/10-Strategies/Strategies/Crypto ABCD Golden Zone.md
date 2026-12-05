---
type: strategy
status: spec
market: crypto
symbols: [BINANCE:BTCUSDT, BINANCE:ETHUSDT, BINANCE:SOLUSDT]
timeframe: 1h
yaml: strategies/crypto-abcd-golden-zone.yaml
tags: [strategy, harmonic, abcd, fibonacci, crypto, intraday]
source: claude
updated: 2026-11-25
---
# Crypto ABCD Golden Zone

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concepts: [[Golden Zone (Fibonacci)]], [[Harmonic Patterns]] (AB=CD), [[Fibonacci Retracement]].

## Hypothesis
Two Fibonacci tools that agree should be stronger than one. An AB=CD completion marks where a second leg down equals the
first. The 61.8% to 78.6% retracement marks a deep pullback of the last up-leg. When both land on the same bar, buy the
up-close. The target is +4%, inside Rassam's intraday range of 3-5%. This is a hypothesis, not a result.

## Market fit
Crypto majors on hourly bars. It trades 24/7 with no opening hour and no gaps. Long only: the engine tests spot pairs, and
perpetual funding is not modelled. BTC, ETH and SOL share one factor (83% of daily variance in the vault's 8-coin
measure, [[Quant]]), so three coins are about 1.4 independent bets, not three. The YAML starts at 2023-01-01. This rule has
no trend filter.

## Rules (signal on bar close, fill at next open)
- AB=CD: `abcd('bull', 3)`. The bar trades into the AB=CD zone projected from the last confirmed 3-bar swings, and closes
  at or above the bottom of the zone. C has retraced 0.382 to 0.886 of AB. D sits at 1.0 to 1.272 times AB beyond C.
- Golden zone: `in_fib_zone(0.618, 0.786, 3)`. The close is 61.8% to 78.6% back down the last up-leg (last confirmed
  3-bar swing low to the swing high confirmed after it). This is wider than the vault's `golden_zone()`, which is
  0.618 to 0.65.
- Reaction: `close > open` (an up bar).
- Score only (does not gate, `min_score: 0`): `rsi(close,14) < 40`.
- Long only. No shorts.
- Exit: stop -2%, target +4%, time stop 48 hourly bars (2 days).
- Sizing: 1% of equity at risk per trade, position at most 20% of equity (`config/risk.yaml` limit). Costs: `market`.
- Tunable: swing size n (3, used in both zone tests), fib band 0.618-0.786, target 4%, stop 2%.

## Evidence
- YAML header: AB=CD has no independent test the vault could find.
- [[Harmonic Patterns]] note: AB=CD is one of its eleven shapes. Its measured tests cover the nine XABCD patterns on IDX
  daily and BTC, not AB=CD, and not hourly bars. The note says a zone matters only once price reacts. It also says an
  AB=CD is the same picture as an [[Elliott Wave]] zigzag whose wave C equals wave A.
- [[Fibonacci Retracement]] note, measured on BTCUSDT 4h (2019-01-01 to 2026-11-22): there was no spike in pullbacks
  ending at 0.618. Near 0.786 the count was 59 against 50.5 for nearby ratios, inside noise. The note's reading: fib zones
  mark the middle of where pullbacks usually end, not magnets. Any edge must come from confluence plus a trigger and must
  show in a backtest. This strategy is such a confluence, so a backtest is the only test.
- [[Golden Zone (Fibonacci)]] note: the narrow 0.618-0.65 pocket was 0.9% of bars (up-leg) on BTC 1h in 2025. The band
  used here is wider. The note's claim that pullbacks "often turn" there comes from LuxAlgo and CoinGecko pages, not from an
  Edgewise measure. The note lists no strategy that used the zone before this one.
- Not measured: this rule, hourly crypto, how often a +4% move happens inside 48 hourly bars.

## Status
Not backtested yet. Run it with Backtest per coin:
`make backtest s=strategies/crypto-abcd-golden-zone.yaml symbol=BINANCE:ETHUSDT` (repeat for BTCUSDT and SOLUSDT).
It is not "profitable" until it passes `config/risk.yaml` `backtest_gates` and a forward test.

## Ideas to refine
Change one thing at a time.
- Target: 4% to 3%, the low end of Rassam's 3-5% range. Compare how many trades end on the target and how many on the
  48-bar time stop.
- Swing size n: 3 to 5 gives fewer and larger legs. Move both uses (`abcd`, `in_fib_zone`) together.
- Fib band: 0.618-0.786 to the narrow 0.618-0.65 pocket, to see if the narrow zone adds anything.
- RSI level: set `min_score: 1` so `rsi(close,14) < 40` must hold, then try 30.

## Status change (2026-11-28)
- 2026-11-28: `strategies/crypto-abcd-golden-zone.yaml` set to `status: rejected` ([[Decision Log]] D-094): pooled in-sample -0.02R a trade on the Binance top 40; vault/30-Research/2026-11-28 Crypto strategy lab.md.
