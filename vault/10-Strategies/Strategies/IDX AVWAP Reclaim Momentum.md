---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
code: strategies/idx-avwap-reclaim-momentum.yaml
tags: [strategy, vwap, momentum, idx]
source: claude
updated: 2026-11-28
---
# IDX AVWAP Reclaim Momentum

Built 2026-11-28 (D-093). [[VWAP]] (the month's anchored VWAP) + quant ([[Time-Series Momentum]], [[Market Breadth]]).

## Hypothesis
A close back above the month's anchored VWAP means the month's average buyer is back in profit; in a stock that rose
over the year and a market above 60% breadth, that reclaim tends to continue.

## Rules (signal on bar close, fill at next open)
- Hard: `crosses_above(close, avwap('M'))`, close above the 50-day, `breadth(50) > 0.6`, 12-month gain above 25%.
- At least 2 of 4: foreign net buying over 20 sessions ≥ 5% of value, 50-day above 200-day, relative volume above 1.2,
  ATR rank under 67.
- Stop 3 ATR(14). Exits: chandelier trail or close below the 200-day; 60-session cap. No partial or break-even: both
  lowered the in-sample demo (+56% to +44%).

## Evidence
In-sample: 251 trades, +0.68R, PF 2.57, demo +56.3%. The agent found `foreign_net` has almost no history before 2022,
so the foreign item rarely scores: this is mostly momentum plus breadth. Out-of-sample: see [[Strategy Grades]].
