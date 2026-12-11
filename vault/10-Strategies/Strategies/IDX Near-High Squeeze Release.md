---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
code: strategies/idx-near-high-squeeze-release-momentum.yaml
tags: [strategy, momentum, volatility, idx]
source: claude
updated: 2026-11-28
---
# IDX Near-High Squeeze Release

Built 2026-11-28 (D-093) by a research agent when Rassam asked for new strategies that combine concepts.
Quant (12-month momentum, market breadth) + classical (Bollinger-inside-Keltner squeeze) + anchoring (near the one-year high).

## Hypothesis
A stock within 10% of its one-year high that has been coiling (a volatility squeeze) and then releases is the
[[52-Week High Anchoring]] effect with a timing trigger: the release marks the end of the base. Only in a market where
most stocks are in uptrends ([[Market Breadth]]) and only in stocks that already rose over the year
([[Time-Series Momentum]]), the two filters that held on IDX before.

## Rules (signal on bar close, fill at next open)
- Hard: the squeeze released on this bar (`prev(squeeze(20),1) and not squeeze(20)`), close ≥ 90% of the 250-day high,
  `breadth(50) > 0.5`, close above the 50-day average, 12-month gain above 25%.
- At least 2 of 4: 50-day above 200-day, relative volume above 1.5, a close above the prior 20-day high, ATR rank under 67.
- Stop 3 ATR(14). Exits: close below `highest(close,22) - 3*atr(22)` (chandelier trail) or below the 200-day average;
  60-session cap. Break-even after +2R (`exit.manage`).

## Evidence
In-sample (All IDX, junk filter, bars to 2026-11-27): 172 trades, +0.61R, PF 2.22, demo +114.5%.
Out-of-sample: see the batch report in [[Strategy Grades]].

## Risks
Shares its filters and exit with the 52-week family, so its trades overlap theirs: not independent evidence. About 4-7
variants were tried per idea; the in-sample figures are optimistic.

## Round 6: long window and a clean holdout (2026-11-28)
Source: [[2026-11-28 IDX strategies round 6, long window]]. Unchanged on the 2009-2017 holdout: 219 trades, +0.60R, PF 2.42, win 44.7%, demo +76.3%
(DD 10.1%); 2015-2017 alone 51 trades at +0.42R. The highest expectancy of the round, but 24 trades a year across All IDX.
Holdout batch D (47 out-of-sample trades in its 2015-2017 slice), whole-window batch C (56.2). It holds up, thinly.
Not kept on the design set: no 60-session cap (demo +119% → +68%), continuity gate (+73%).

## Round 12 (2026-12-10): no rule change
Measured in [[2026-12-10 IDX strategies round 12]] (tables: [[2026-12-10 IDX round 12 meta-labeling, exits and new families]]).
- **Managed exits** (entries 2018-2026, beside the plain version): none kept. A third off at +1R with break-even raises
  the win rate from 38.2% to 53.1% (break-even 39.9%) but cuts the trade from +0.413R to +0.304R and
  the demo account from 99.51% to 68.93%. A 20-session soft time stop: 48.7% wins, +0.284R, demo 142.58%.
- **One IDX tick of slippage a side** instead of 10 bps (median tick 61.2 bps of price), entries 2018-2026:
  +0.409R becomes +0.318R, win 38.1% becomes 32.9%, demo 99.51% becomes
  76.37%; whole-window gates still pass with ticks. Only stocks the live scan lists (Rp 1 bn a day):
  352 trades, +0.328R with ticks.
- **Meta-model filter** (walk-forward 2013-2026, failed overall): here +0.380R on 567 trades against
  +0.547R on the 388 it would take; demo 125.07% against 130.41%. Not wired.
- **Entries in 2026** (closed by 2026-11-27): 67 trades, 28.4% wins, -0.196R a trade.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/idx-near-high-squeeze-release-momentum.yaml`: [[High-Volume Return Premium]] · [[Volatility Estimators]]
