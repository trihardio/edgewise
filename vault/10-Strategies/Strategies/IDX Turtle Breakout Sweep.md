---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
code: strategies/idx-turtle-breakout-sweep.yaml
tags: [strategy, breakout, ict, idx]
source: claude
updated: 2026-11-28
---
# IDX Turtle Breakout Sweep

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

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/idx-turtle-breakout-sweep-v2.yaml`: [[High-Volume Return Premium]] · [[Volatility Estimators]]
- `strategies/idx-turtle-breakout-sweep.yaml`: [[High-Volume Return Premium]] · [[Volatility Estimators]]
