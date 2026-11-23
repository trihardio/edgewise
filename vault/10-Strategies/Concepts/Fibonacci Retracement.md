---
type: concept
status: draft
family: Classical
aliases: ['Retracement', 'Fib', 'Fibonacci Levels', 'Fib Extension']
detector: edgewise.ta.library:fib_level / fib_ext; edgewise.ta.zones:fib_retrace / fib75
tags: [concept, classical, fibonacci]
source: claude
updated: 2026-11-24
---
# Fibonacci Retracement

## Definition
After a swing leg from A to B, a **retracement** is the counter-move back toward A. It is measured as a fraction of the
leg: level(r) = B − r × (B − A). Common ratios: 0.236, 0.382, **0.5**, 0.618, 0.786. 0.5 is not a Fibonacci ratio, but
everyone draws it. **Extensions** (1.272, 1.618, 2.0) project targets beyond B. A **retracement** stays inside the leg
(ratio < 1); a **reversal** goes past A.

## Objective detection rule
- `fib(level, n, direction)`: retracement of the last n-bar high–low range.
- `fib_retrace(n)`: retracement of the last confirmed swing leg (fractal n). `fib_ext(level, n)` for targets.
- Zones already coded: [[Golden Zone (Fibonacci)]] `golden_zone()`, [[Fib 0.75 Area]] `fib75()`, OTE 62–79%
  `in_fib_zone(0.62, 0.79)` ([[Optimal Trade Entry]]).

## Parameters
| Name | Default | Notes |
|---|---|---|
| swing | fractal n = 5 | which leg you measure decides everything |
| levels | 0.382 / 0.5 / 0.618 / 0.786 | |

## Variants and where schools disagree
Wick-to-wick vs body-to-body legs. Which swing is "the" leg. ICT's OTE (0.62–0.79, 0.705 sweet spot) vs the classical
golden pocket (0.618–0.65). Elliott counts use ratios between waves ([[Elliott Wave]]).

## Pitfalls
- The leg's end (B) is only known once the swing is confirmed; drawing fibs from an unconfirmed high is lookahead in a
  backtest.
- With five levels between 0.236 and 0.786, *some* level is always near any pullback's end. That makes fibs feel
  accurate after the fact.

## Measured (2026-11-24): do pullbacks stop at Fibonacci levels?
BINANCE:BTCUSDT 4h, 2019-01-01 → 2026-11-22. Legs from a zigzag; ratio = next leg ÷ previous leg.

| Zigzag | Legs | Median ratio | Retracements (< 1) | Ending 0.382–0.786 |
|---|---|---|---|---|
| 5% | 1,537 | 1.00 | 49.8% | 30.6% |
| 10% | 331 | 1.05 | 48.9% | 27.5% |

Pullbacks ending within ±0.02 of each level, against the average of the same-width windows 0.06 below and above
(5% zigzag):

| Level | At the level | Nearby average |
|---|---|---|
| 0.382 | 26 | 26.5 |
| 0.5 | 50 | 43.5 |
| 0.618 | 52 | 52.5 |
| 0.786 | 59 | 50.5 |

**No spike at 0.618.** 0.5 and 0.786 sit slightly above their neighbours, within noise (√50 ≈ 7). On BTC 4h, pullbacks do
not stop at Fibonacci levels more often than at nearby ratios. Fib zones mark "the middle of where pullbacks usually end",
not magnets. Any edge from them has to come from confluence plus a trigger, and must show up in a backtest.

![[assets/concepts/retracement-depths-btc.png]]

## Data required
OHLCV, any market.

## Used by
- [[Breakout Retest Discount]] (and v2) and [[ICT Sweep CISD POI]] (and v2) use the Fibonacci functions
  (`strategies/*.yaml`).
