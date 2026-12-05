---
type: strategy
status: rejected
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:TLKM, IDX:ASII, IDX:BMRI]
timeframe: 1d
code: strategies/idx-daily-prior-day-high-break.yaml
tags: [strategy, breakout, short-hold, idx]
source: claude
updated: 2026-11-28
---
# IDX Daily Prior-Day High Break

Built 2026-11-28 in [[2026-11-28 IDX strategies round 6, long window]]. The daily form of [[IDX Intraday Prior-Day High
Break]] (hourly history on Yahoo is about 720 days). A daily-bar trade held at most 15 sessions, Rassam's "intraday"
(days to about 3 weeks, D-064).

## Hypothesis
In an uptrend and a broad market (more than half of IDX stocks above their 50-day average), the first close above the
prior day's high marks buyers taking over after a pause; the move should carry for days, not hours.

## Rules (signal on the daily close, fill at the next open; long only)
- The close crosses above the prior day's high.
- Close above the 50-day average, 50-day above the 200-day; [[Market Breadth]] above 50%.
- At least 2 of 3: volume above 1.2x its 20-day average, 12-month gain over 25%, ATR not in the top third of its year.
- Stop 3 ATR(14), no target, out at the open after 15 sessions.
Rules ported from the hourly file with daily windows, not tuned.

## Result: rejected (2026-11-28)
| Set | Trades (a year) | Exp R | PF | Win % | Demo (DD) | Hit +3% |
|---|---|---|---|---|---|---|
| Design 2018-2026, soft exit from session 5 (D-064) | 4,107 (461) | +0.06 | 1.21 | 59.3 | -3.7% (17.2%) | 33.9% |
| Design 2018-2026, hard 15 sessions (this file) | 3,292 (370) | +0.19 | 1.47 | 43.6 | +21.6% (8.8%) | 33.7% |
| Holdout 2009-2017 | 1,948 (216) | +0.13 | 1.38 | 48.9 | +36.0% (14.1%) | 34.4% |
| of which 2015-2017 | 455 (152) | +0.05 | 1.12 | 42.2 | -0.1% (14.0%) | 29.9% |

The design result leans on 2025 (1,031 trades at +0.45R; without it about +0.07R); the holdout's positive part is 2010-2011,
when fills were mostly at the next close. Below the 0.15R gate on the holdout, holdout batch F (verdict reject). The
whole-window grade C comes from an out-of-sample inside the design set. `status: rejected`.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/idx-daily-prior-day-high-break.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[Volatility Estimators]]
