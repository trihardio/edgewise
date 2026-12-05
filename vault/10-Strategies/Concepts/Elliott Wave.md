---
type: concept
status: draft
family: Classical
aliases: ['Elliott Wave Principle', 'EW', 'Impulse', 'ABC Correction']
detector: none (zigzag pivots in scripts/concept_figures.py:zigzag)
tags: [concept, classical, elliott]
source: claude
updated: 2026-12-06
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

## Added 2026-11-26: the A-B-C-D-E count in the paid reports
Three of the reports in [[Analyst Report Playbook]] label swings A to E along a rising support line and buy "D" for a
move to "E" (GJTL May 2024, WIFI March 2026) or number 1-2-3 with forward arrows (INOV, VIVA). Notes from the read:
- In Elliott's rules A-B-C-D-E is a **triangle**, a sideways correction of five overlapping legs. The reports use the
  letters on a trending zigzag with a projected new high at E, which is not that pattern. The labels are a naming of
  swings, not a rule that can be tested.
- The WIFI report gave three different values for the same count between pages (D at 2,230 and at 1,945; E at 3,430,
  4,690 and 2,450). A count that changes between pages gives no level.
- Outcome: WIFI was stopped out inside its window while the index fell 21%; GJTL was still open and positive at the
  end of its horizon and stopped later ([[2026-11-26 Scorecard of the reference reports' calls]]).
- The usable part is the pair the WIFI report did state: a confirmation level (a close above the 50% retracement)
  and an invalidation level (a close below the wave's start).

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
- The chart's structure map, `elliott` layer (2026-11-29, D-109): `research/structure_map.py:elliott` draws the latest
  six confirmed swings that pass the three rules, labelled (1) to (5). Impulses only, no A-B-C. It searches back
  through the loaded bars, so the count can be an old one. A reading, not a tested signal.

## Added 2026-12-06: what Edgewise measured
Two lines above are out of date: the Pitfalls line "Edgewise has not tested it" and the Used by line "Not used by an
Edgewise strategy yet". Edgewise has no wave counter. Its strategies write wave 3 as a pullback of 50-78.6% of the last
up-leg, then a close above the last swing high, and the ABC pullback as AB=CD in an uptrend (`config/concepts.yaml`,
ids `elliott-wave3` and `elliott-abc`). So these results judge those two entries, not wave counting as a whole.
- **IDX, wave 3 entry: mixed.** On the 2009-2017 holdout v8 and v10 lose in the clean years 2015-2017 (-0.12R and
  -0.07R), and v11 grades C on one look at 2024-2026 (+0.72R, 228 trades). v11's own file says this is not proof of an
  edge: it was not run on 2009-2014, and without its 3 best stocks and 3 best months it makes -0.01R. Sources:
  [[2026-11-28 IDX strategies round 6, long window]], [[IDX Elliott Wave 3 Swing]], [[Decision Log]] D-102,
  `strategies/idx-elliott-wave3-swing-v11.yaml`.
- **IDX, ABC pullback: fails.** Elliott ABC v2 lost 11.5% on the demo account over the 2009-2017 holdout, grade F, and
  was rejected. Source: [[Decision Log]] D-102.
- **Crypto, wave 3 entry: fails.** On point-in-time coin lists with delisted coins, Elliott Wave 3 lost 44% on the demo
  account over the full 4h history, grade F, and was rejected. Sources:
  [[2026-11-28 Crypto strategies round 2, survivorship-free]], [[Decision Log]] D-103.
- **US, wave 3 entry: fails.** On the Nasdaq-100 the first batch grades F: 347 out-of-sample trades, +0.086R, demo
  +6.8%; v2 with break-even after 1R was worse out of sample. Source: [[NASDAQ Elliott Wave 3 Swing]].
- Forex and commodities: not tested.
