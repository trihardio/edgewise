---
type: concept
status: draft
family: Orderflow
aliases: ['TPO', 'Time Price Opportunity', 'Initial Balance', 'IB', 'Single Prints', 'Day Types']
detector: none (figure code in scripts/concept_figures.py:session)
tags: [concept, orderflow, amt]
source: claude
updated: 2026-11-24
---
# Market Profile (TPO)

## Definition
J. Peter Steidlmayer's chart, developed at the CBOT in the 1980s and taught in James Dalton's *Mind Over Markets*. Time is
split into 30-minute periods, each with a letter (A, B, C…). Every price row a period traded gets that period's letter, a
**TPO** (time price opportunity). The result is a distribution of *time* at price, the time twin of the
[[Volume Profile]].
- **TPO POC / value area:** the row with the most letters; ~70% of all letters around it.
- **Initial balance (IB):** the range of the first hour (periods A + B). **Range extension:** trading beyond the IB later.
- **Single prints:** rows touched by only one period: a fast, one-sided move that left little time there.
- **Excess / tail:** single prints at an extreme, a sign the auction rejected that price. A **poor high/low**: no tail,
  several letters flat at the extreme. Read as an unfinished auction, likely revisited.
- **Day types** (Dalton): normal, normal variation, trend, double-distribution trend, neutral, non-trend. Sources give
  different numeric cut-offs; check *Mind Over Markets* before relying on one.

## Objective detection rule
1. Periods: 30 minutes from the session open. Letters A–Z, then a–z.
2. Rows of fixed size. For each period, mark every row between its low and high.
3. TPO POC = most letters; value area = 70% of letters, grown from the POC like [[Volume Profile]].
4. IB = max(high) and min(low) of periods A and B; extension up/down = session high > IB high / low < IB low.
5. Single print = a row strictly between the session extremes with exactly one letter.
6. Day type by extension (simple form): none → normal / non-trend; one side → normal variation / trend; both → neutral.

## Parameters
| Name | Default | Notes |
|---|---|---|
| period | 30 min | |
| session | exchange session | US RTH 09:30–16:00 New York; IDX in Asia/Jakarta; crypto: UTC day (convention) |
| IB length | 2 periods | |
| value share | 0.70 | |

## Variants and where schools disagree
Day-type thresholds (how far an extension must go), TPO vs volume value areas, whether to include overnight / pre-market.
For IDX the lunch break splits the session; treat the two sessions as one profile or two, and say which.

## Pitfalls
- The final profile is only known at the close: use the developing profile or the previous session's (no lookahead).
- Crypto has no opening auction, so "initial balance" on a UTC day is a convention, not market structure.

## Measured (2026-11-20, BINANCE:BTCUSDT, UTC day, $100 rows)
- IB (00:00–01:00 UTC) **61,950–62,255**, only **6.3%** of the day's 4,861 range: a narrow IB.
- Range extension on **both** sides: up to 62,639.52 in period C, down to 57,778.35 in period m. The simple rule says
  "neutral". But the day was one-directional after 15:00 UTC and closed near the low (58,951.51). The taxonomy fits 24/7
  crypto poorly.
- **10 single-print rows.** 7 are from period **e** (15:00–15:30 UTC, the selloff: $60,500–61,200). The other 3 are
  tails at the extremes: C (01:00 UTC) at the high, m (19:00 UTC) near the low.
- TPO POC 61,750 vs volume POC 59,050 (see [[Volume Profile]]).

![[assets/concepts/session-profile-btc.png]]

## Data required
OHLCV on 30-minute (or finer) bars. All markets.

## Used by
- Not used by a strategy yet.

Related: [[Auction Market Theory]] · [[Orochi Framework]]
