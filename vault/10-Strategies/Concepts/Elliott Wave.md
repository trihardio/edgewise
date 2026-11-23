---
type: concept
status: draft
family: Classical
aliases: ['Elliott Wave Principle', 'EW', 'Impulse', 'ABC Correction']
detector: none (zigzag pivots in scripts/concept_figures.py:zigzag)
tags: [concept, classical, elliott]
source: claude
updated: 2026-11-24
---
# Elliott Wave

## Definition
R. N. Elliott (1930s), codified by Frost & Prechter, *Elliott Wave Principle* (1978): trends advance in a **5-wave
impulse** (1-2-3-4-5; waves 1, 3, 5 with the trend) and correct in **3 waves** (A-B-C). The pattern repeats at every
degree: each wave contains smaller waves.

**The three hard rules for an impulse** (Frost & Prechter; worded here from secondary summaries, which agree):
1. Wave 2 never retraces beyond the start of wave 1.
2. Wave 3 is never the shortest of waves 1, 3 and 5.
3. Wave 4 never enters the price territory of wave 1. Exception: diagonal triangles.

Everything else is a **guideline**, not a rule: alternation (waves 2 and 4 differ in form), wave 3 often the extended wave
(1.618 × wave 1 is a common target), wave 5 ≈ wave 1 when wave 3 extends, corrections often end near the previous
wave 4, and [[Fibonacci Retracement]] ratios between waves.

## Objective detection rule (draft)
1. Pivots from a zigzag with threshold x% (a high is confirmed once price falls x% from it, and the mirror).
2. Bullish impulse candidate = 6 consecutive alternating pivots p0 (low) … p5 (high) with:
   - `p2 > p0` (rule 1), `p4 > p1` (rule 3), `p3 > p1` and `p5 > p3` (higher highs),
   - `len3 = p3 − p2` is not the smallest of `len1 = p1 − p0`, `len3`, `len5 = p5 − p4` (rule 2).
3. Corrective A-B-C after p5: 3 pivots, with C beyond A.
Bearish mirrors it.

## Parameters
| Name | Default | Notes |
|---|---|---|
| zigzag | 5% (4h crypto) | the count depends on it entirely |
| degree | one timeframe | multi-degree counting is not codified |

## Variants and where schools disagree
Which wave you are in is the whole debate. Two analysts with the same rules often hold different counts; most published
counts are revised as price moves. Diagonals, extensions, truncations and complex corrections (flats, triangles,
combinations) add exceptions.

## Pitfalls
- **Hindsight:** the last pivot is only confirmed once the zigzag reverses by x%. Any "wave 5 complete" signal is late by
  that move.
- Most Elliott indicators **repaint** as new pivots appear. A backtest must only use pivots confirmed at the time.
- No peer-reviewed evidence of predictive power was found; Edgewise has not tested it. Treat it as a way to label
  structure, not an edge.

## Data required
OHLCV, any market.

## Used by
- Rassam's own TradingView script "Fib + Elliott Wave Strategy" (not exported: copy its Pine source into
  `config/tradingview/pine/` to port it, see `config/tradingview/README.md`).
- Not used by an Edgewise strategy yet.
