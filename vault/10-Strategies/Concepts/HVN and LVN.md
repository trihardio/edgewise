---
type: concept
status: draft
family: Orderflow
aliases: ['HVN', 'LVN', 'High Volume Node', 'Low Volume Node', 'Volume Nodes']
detector: 'none in the DSL (reference code: scripts/concept_figures.py:node_rows)'
tags: [concept, orderflow, volume-profile]
source: claude
updated: 2026-11-24
---
# HVN and LVN (volume nodes)

## Definition
In a [[Volume Profile]], a **high volume node (HVN)** is a peak: a price band where a lot traded, so the market *accepted*
that price and both sides did business there. A **low volume node (LVN)** is a trough between peaks: a price the market
passed through quickly and *rejected*. In [[Auction Market Theory]] terms, an HVN is value and an LVN is the edge between
two areas of value.

How traders use them (the folklore, tested below):
- An **HVN** is a magnet and a balance area: price slows down, chops and rotates there. It works as support or resistance
  when approached from outside.
- An **LVN** is a "fast lane": price moves quickly through it toward the next HVN. A level that holds at an LVN marks
  a rejection. Stops go beyond an LVN; targets sit at the next HVN.

## Objective detection rule (as Edgewise measures it)
1. Composite profile of the bars *before* the decision (here: the previous 30 days of 1h bars), 80 rows over its range.
   Each bar's volume is spread evenly over the rows its high–low touched.
2. Smooth over 3 rows.
3. HVN = a peak of the smoothed profile, LVN = a trough, each with prominence ≥ 15% of the profile's maximum
   (`scipy.signal.find_peaks`).
4. "At a node" = the price sits in the node's row or one row either side.

## Parameters
| Name | Default | Notes |
|---|---|---|
| window | 30 days | composite; a session profile gives fewer, noisier nodes |
| rows | 80 | finer rows find more, smaller nodes |
| prominence | 15% of max | the main dial: lower finds every wiggle |
| zone | ±1 row | |

## Variants and where schools disagree
Volume nodes vs TPO nodes ([[Market Profile]]: single prints act like an LVN in time). Session vs composite vs anchored
profiles. "Node" (a single peak or trough) vs "area" (a band). Peaks found by eye vs by a prominence rule: by eye is not
testable.

## Pitfalls
- **Lookahead:** a profile that includes the bars being tested shows nodes that did not exist yet. Always build it from
  the past (as here) or from the previous session.
- Every result moves with rows, window and prominence. Report the settings with the result.

## Measured (2026-11-24): is an LVN a fast lane?
BINANCE:BTCUSDT 1h, 2024-01-31 → 2026-11-22, 24,645 bars. Each day's nodes come from the 30 days before it. For every
bar: how far price went from the bar's open, over that bar and over the next 4 bars, in ATRs (ATR known at the open).

| Bar opens… | Bars | That bar | Next 4 bars |
|---|---|---|---|
| at an HVN | 4,101 (16.6%) | 0.51 ATR | **1.09** ATR (±0.04) |
| elsewhere | 17,935 (72.8%) | 0.52 | 1.06 (±0.02) |
| at an LVN | 1,395 (5.7%) | 0.52 | **1.02** ATR (±0.06) |

**No fast lane.** Price did *not* travel further after opening at an LVN than at an HVN. The difference runs the other
way: −0.07 ATR, t = −1.99, borderline, and only one of many possible definitions. Treat it as "no effect". The
folklore may still hold for something this test does not measure, such as how long price takes to *cross* the whole
LVN band, or nodes on a session profile instead of a 30-day composite. A strategy that leans on LVNs has to show its own
edge in a backtest.

![[assets/concepts/hvn-lvn-btc.png]]

## Data required
OHLCV (approximate) or trades; any market. On forex, Yahoo volume is 0, so volume nodes don't exist there. Use TPO
(time) nodes instead.

## Used by
- Not used by a strategy yet. Candidate DSL functions `hvn()` / `lvn()` (causal, with the test above as their check).

Related: [[Volume Profile]] · [[Delta Flow Profile]] · [[Auction Market Theory]] · [[Orochi Framework]]
