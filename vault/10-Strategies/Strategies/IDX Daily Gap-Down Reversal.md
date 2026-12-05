---
type: strategy
status: rejected
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:TLKM, IDX:ASII, IDX:BMRI]
timeframe: 1d
code: strategies/idx-daily-gap-down-reversal.yaml
tags: [strategy, reversal, gap, short-hold, idx]
source: claude
updated: 2026-11-28
---
# IDX Daily Gap-Down Reversal

Built 2026-11-28 in [[2026-11-28 IDX strategies round 6, long window]]. The daily form of [[IDX Intraday Gap-Down
Reversal]]: the hourly versions only have about 720 days of Yahoo 1h bars, one falling market. "Intraday" in Rassam's
words is a trade of days to about 3 weeks (D-064), so this is a daily-bar trade held at most 15 sessions.

## Hypothesis
On IDX the US night shows up in the opening gap ([[IDX]]). When a stock in an uptrend opens at least 1.5% below the prior
close and still closes above its open, the gap sellers were absorbed during the day; in a market where most stocks are
rising the dip should be bought over the next days.

## Rules (signal on the daily close, fill at the next open; long only)
- Opened at least 1.5% below the prior close, closed above the open.
- Close above the 50-day average, 50-day above the 200-day; [[Market Breadth]] above 50%.
- At least 2 of 3: volume above 1.2x its 20-day average, 12-month gain over 25%, ATR not in the top third of its year.
- Stop 3 ATR(14), no target, out at the open after 15 sessions.
Rules ported from the hourly file with daily windows, not tuned.

## Result: rejected (2026-11-28)
| Set | Trades (a year) | Exp R | PF | Win % | Demo (DD) | Hit +3% |
|---|---|---|---|---|---|---|
| Design 2018-2026, soft exit from session 5 (D-064) | 469 (53) | +0.07 | 1.27 | 63.5 | +9.5% (11.9%) | 38.2% |
| Design 2018-2026, hard 15 sessions (this file) | 444 (50) | +0.26 | 1.72 | 45.9 | +20.7% (17.0%) | 39.0% |
| Holdout 2009-2017 | 146 (16) | +0.02 | 1.05 | 43.8 | -3.8% (13.1%) | 26.7% |
| of which 2015-2017 | 41 (14) | +0.05 | 1.12 | 39.0 | -2.8% (8.6%) | 26.8% |

The design result is 2025 (149 trades at +0.68R); without 2025 it is about +0.04R. Holdout batch F. The whole-window batch
grades it B, but that out-of-sample (mid-2021-2026) is inside the design set, so it says nothing. `status: rejected`.
Yahoo's open is a copy of the close on most bars before 2015, so there the rule fires only on the bars with a real open
(105 trades in 2009-2014); the clean holdout is 2015-2017.
Lesson: on IDX a daily gap-down bought in an uptrend and a broad market does not pay after costs outside 2025.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/idx-daily-gap-down-reversal.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[Volatility Estimators]]
