---
type: strategy
status: retired
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
code: strategies/idx-turtle-breakout-sweep.yaml
tags: [strategy, breakout, ict, idx]
source: claude
updated: 2026-11-28
---
# IDX Turtle Breakout Sweep

**Retired on 2026-12-25 (round 22, D-247):** 2026-12-25 (round 22), do not trade: 10.5% a year with a 29.5% worst fall (1,127 trades, +0.36R); version 2 of the same idea made 15.2%, and the Foreign Tide paper account covers it. Was: backtesting

Built 2026-11-28 (D-093). Classical (Turtle 55-day breakout) + ICT ([[Liquidity Sweep]] of a recent low) + quant
([[Market Breadth]], [[Time-Series Momentum]]).

## Hypothesis
A close above the 55-day high is the Turtle entry. When the stock swept a prior low shortly before (stops taken, then
reclaimed), the breakout starts from a flushed base, which an ICT reader calls a draw on liquidity after a sweep.

## Rules (signal on bar close, fill at next open)
- Hard: close above yesterday's 55-day high, `breadth(50) > 0.5`, close above the 200-day average.
- At least 4 of 5: a `sweep_low(10)` in the last 40 bars, 12-month gain above 25%, relative volume above 1.5,
  50-day above 200-day, ATR rank under 67.
- Stop 3 ATR(14). Exits: chandelier trail (3 ATR(22)) or close below the 200-day; 60-session cap.
- `exit.manage`: sell a third at +4R, stop to break-even after +2R.

## Evidence
In-sample: 322 trades, +0.50R, PF 2.03, demo +84.1% (+93.3% without the partial; kept under the 90% rule, D-093).
Out-of-sample: see [[Strategy Grades]].

## Round 6: long window and a clean holdout (2026-11-28)
Source: [[2026-11-28 IDX strategies round 6, long window]]. v1 on the 2009-2017 holdout (no round saw it): 557 trades, +0.43R, PF 1.99, win 45%,
demo +43.6% (DD 11.1%), 2015-2017 alone +0.30R; holdout batch C (96 out-of-sample trades, one short of the gate);
whole-window grade C. It holds up.

v2 (`strategies/idx-turtle-breakout-sweep-v2.yaml`, no partial at +4R) won on the design set (demo +98% → +109%) and
lost on the holdout (+43.6% → +41.0%, inside the demo's noise). By the rule fixed in advance it is not a replacement:
`status: rejected`. Removing the 60-session cap lowered the design demo (+75%).

## Round 12 (2026-12-10): no rule change
Measured in [[2026-12-10 IDX strategies round 12]] (tables: [[2026-12-10 IDX round 12 meta-labeling, exits and new families]]).
- **Managed exits** (entries 2018-2026, beside the plain version): none kept. A third off at +1R with break-even raises
  the win rate from 38.4% to 51.5% (break-even 39.5%) but cuts the trade from +0.394R to +0.289R and
  the demo account from 90.25% to 57.28%. A 20-session soft time stop: 47.1% wins, +0.250R, demo 112.21%.
- **One IDX tick of slippage a side** instead of 10 bps (median tick 57.1 bps of price), entries 2018-2026:
  +0.392R becomes +0.301R, win 38.3% becomes 32.6%, demo 90.25% becomes
  68.45%; whole-window gates fail with ticks. Only stocks the live scan lists (Rp 1 bn a day):
  638 trades, +0.388R with ticks.
- **Meta-model filter** (walk-forward 2013-2026, failed overall): here +0.366R on 1124 trades against
  +0.421R on the 824 it would take; demo 108.58% against 114.4%. Not wired.
- **Entries in 2026** (closed by 2026-11-27): 160 trades, 23.8% wins, -0.298R a trade.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m lemma concepts`).
- `strategies/idx-turtle-breakout-sweep-v2.yaml`: [[High-Volume Return Premium]] · [[Volatility Estimators]]
- `strategies/idx-turtle-breakout-sweep.yaml`: [[High-Volume Return Premium]] · [[Volatility Estimators]]
