---
type: research
status: draft
market: idx
tags: [research, idx, strategy-design, breadth, foreign-flow, sectors]
source: claude
updated: 2026-11-26
---
# Four new IDX ideas, event study (2026-11-26)

The current IDX strategies all need broad market participation ([[Market Breadth]] above 50%) and all stand aside today
(breadth 13.2% on 2026-11-25). Rassam asked whether anything pays in the other regimes, and whether foreign flow or
sector strength adds an edge. Four fixed designs, one declared variant each, no tuning. Code:
`scripts/research/idx_new_ideas.py`. Follows [[2026-11-26 Why known setups fail on IDX]] and uses [[Sector Contribution]]
labels. A null result counts.

## Verdict
- **1. Foreign accumulation: passes the fixed bar, but only just, and it is fragile.** Out of sample: +2.70% mean net per
  trade, 345 trades, 136 stocks. In sample: +0.34%. Excess over the control (every liquid stock above its 50-day average
  on the same days) +1.33 pp, 95% interval -2.32 to +4.60. So it beat the control on the point estimate, but the
  interval includes zero. Over the whole liquid universe: +2.99 pp (interval +0.41 to +5.83). Median trade -4.2%, 26%
  win rate, mean R +0.12. One month carries it: without 2025-08 the out-of-sample mean is +1.13% (below the +1.5% bar)
  and the excess over the control +0.43 pp. By year: 2025 +6.9%, 2026 -5.4%. It is not a regime tool: it fires in
  every breadth band, and below 35% breadth the out-of-sample mean is -3.7% (still +1.8 pp over the control, n = 68).
  Variant (breadth above 40%): out of sample +3.96% (n = 295), in sample +1.79%, excess over control +1.82 pp
  (interval -2.75 to +5.49). Worth a forward test. Not an edge yet.
- **2. Washout recovery: fails.** Out of sample -2.93% (n = 72), in sample +2.10%. Excess over control -0.13 pp
  (interval -1.88 to +1.56). All 72 out-of-sample trades come from 3 entry months in 2026 (24 in one month). The washout
  state itself is rare: 3% of sessions, 40 signal dates in five years. Variant (above the 200-day average): -1.86%
  out of sample (n = 126), +1.22 pp over control with interval -3.52 to +3.36.
- **3. Strong sector in a weak market: fails (in sample).** In sample -1.69% (n = 229). Out of sample +8.94% (n = 110)
  looks good but the control did +5.34% on the same days: excess +3.16 pp, interval -4.89 to +15.03. Result carried
  by 2025 (+11.4%); 2026 -12.3% (n = 16). Variant (same signal with market breadth ABOVE 50%): in sample +3.57%, out of
  sample +1.02%, excess over control -0.19 pp out of sample. Sector breadth adds nothing measurable on top of market
  breadth.
- **4. Leaders that held: fails.** In sample -2.28% (n = 475), out of sample -6.92% (n = 77). Excess over control -0.82 pp
  (interval -3.24 to +4.04). The variant is worse (-8.54%, n = 50). Strong leaders in a weak market lose money too.
- **Answer to the question:** in weak-breadth regimes nothing here shows a proven edge. The control (just buy liquid
  stocks above their 50-day average) loses in sample for ideas 1, 3 and 4 (-0.7%, -1.2%, -2.1%) and the ideas do not
  clearly beat it. Foreign flow is the only input with a small, repeated positive sign against its control in both
  samples (+0.69 pp in, +1.33 pp out), and neither interval is clear of zero out of sample.

## What was measured
- **Data:** the Brief's cached exchange panel (`stock.context()`): 982 IDX tickers, 1,202 sessions, 2021-11-23 to
  2026-11-25. Daily open, high, low, close are split-adjusted. Same panel as [[2026-11-26 Stop on close and scale-in on IDX]].
- **Universe each day:** the Brief's liquidity mask (mean 111 stocks a day, 61 in 2021 when the mask had only 27 sessions of history). The task
  said 88 to 95; the measured figure is 111.
- **Breadth:** share of all stocks with a price and a 50-session average that close above it, from 2022-02 on (first
  50 sessions have no average): 1,153 sessions. Sector breadth is the same inside each sector (today's IDX-IC label applied to the
  whole history), only when at least 8 stocks in the sector have a price.
- **Split by time:** in sample = first 70% of sessions (841), up to 2025-05-28; out of sample = from 2025-06-02. A trade
  belongs to the sample of its entry day. Parameters were fixed before any result was seen. The script was run twice; the second run added the best-month and
  breadth-band diagnostics and fixed the interval seeding. No rule or parameter changed between the runs.
- **Rules common to all four:** entry at the next session's open (skipped if that open is not a traded price, 1 to 31
  signals per idea). One open trade per stock and idea. Exit = first of: touch of entry - 3 x ATR(14) (a gap through
  it fills at the open); first close below the 50-session average from the close of the 6th session on (index 5), exit at
  the next open; close of the 60th session. A stop on the same day as a trend signal wins, because it happens
  before that close. Trades whose 60-session window runs past the last bar are skipped (the last 59 sessions are not
  tested). R = net return divided by 3 ATR / entry.
- **The four signals (fixed):** (1) foreign net value over 20 sessions at least 5% of 20-session traded value, net positive
  on at least 12 of 20 sessions, close above the 50-session average, fresh signal; variant adds breadth above 40%.
  (2) breadth below 20% on at least one of the last 10 sessions, breadth at least 8 pp above its 10-session low,
  breadth below 50%, stock above its 20-session average and in the top quintile of 60-session return among liquid stocks,
  fresh; variant replaces the stock part with close above the 200-session average (100 if the history is shorter).
  (3) breadth below 50%, own-sector breadth above 50%, highest close of 60 sessions; variant has market breadth above 50%.
  (4) breadth below 35%, above both the 50- and 200-session averages (100 if short), 20-session average traded value above its
  60-session average, highest close of 20 sessions, fresh; variant adds the top quintile of 60-session return.
- **Universe benchmark:** equal-weight liquid universe (liquid on the signal day), from the same entry open to the same
  exit date, at the exit's own price (the open for a trend exit, the close otherwise), same 0.6% cost.
- **Control:** for each entry date of an idea, every liquid stock above its 50-session average on the signal day,
  same exits, no one-trade lock. Each idea trade is compared with the mean of the control on its own entry date.
  The task asked for the control on ideas 2, 3 and 4; it is also shown for idea 1 because the passing rule needs it.
  The control rows below use each date once.
- **Intervals:** 95% bootstrap of the mean, resampling entry months, 2,000 draws, seed 7. With 3 to 16 entry months
  out of sample, these are rough. I read "does not sit mostly below zero" as: point estimate above zero and interval
  midpoint above zero.
- **Costs:** 0.6% per round trip (0.40% fees + 2 x 10 bps slippage).
- **Not modelled:** tick size, the daily price limits (a stop or a gap fill may not be possible at the stated price),
  lot size, partial fills, suspensions (a suspended stock shows a flat bar), taxes, borrowing. Entries and exits assume
  the stock can be traded at the open or the stop.
- **Foreign-flow data:** `fbuy` and `fsell` in the panel are shares, not rupiah (the task said rupiah). Net value =
  (fbuy - fsell) x unadjusted close, the same proxy the Brief uses. Units check: the median foreign buy value is 20%
  of traded value, and the foreign share of volume rises from 13% to 27% over the period, which is plausible. On liquid
  cells the figure is present 100% of the time every year (all cells: 78% in 2021, 81%, 89%, 95%, 98%, 98%). A zero may
  mean no figure; both buy and sell are zero on only 0.1 to 0.3% of liquid stock-days. Foreign figures for day t are
  published after the close, so the signal at the close of t trades at the open of t+1.
- **Checks run:** a simulator self-test (stop gap, stop at the limit, trend exit before and after session 5, stop and
  trend on the same day, time exit); a causality test (all signals built from the first 900 sessions equal the same
  rows built from all 1,202).

Foreign-flow coverage, liquid stock-days:

| year | liquid stock-days | foreign figure present | median foreign share of volume |
|---|---|---|---|
| 2021 | 1718 | 100.0% | 13.4% |
| 2022 | 29604 | 100.0% | 17.3% |
| 2023 | 24589 | 100.0% | 20.2% |
| 2024 | 23580 | 100.0% | 23.8% |
| 2025 | 27379 | 100.0% | 23.3% |
| 2026 | 26295 | 100.0% | 27.1% |

## Idea 1: foreign accumulation

Columns: excess vs universe is against the equal-weight liquid universe; excess vs control is against the matched control.

| sample | n | stocks | mean net % | median % | win | mean R | hold | excess vs universe % [95% CI] | excess vs control % [95% CI] |
|---|---|---|---|---|---|---|---|---|---|
| in-sample | 826 | 170 | +0.34 | -3.54 | 26% | -0.03 | 21.1 | +1.56 [+0.34, +2.79] | +0.69 [-0.57, +2.01] |
| out-of-sample | 345 | 136 | +2.70 | -4.23 | 26% | +0.12 | 20.3 | +2.99 [+0.41, +5.83] | +1.33 [-2.32, +4.60] |
| variant in-sample | 347 | 143 | +1.79 | -3.04 | 32% | +0.09 | 24.6 | +2.57 [+1.02, +4.05] | +1.43 [+0.04, +2.82] |
| variant out-of-sample | 295 | 128 | +3.96 | -4.30 | 29% | +0.20 | 21.4 | +4.08 [+1.45, +6.90] | +1.82 [-2.75, +5.49] |
| control in-sample | 24923 | | -0.70 | -4.21 | 25% | -0.08 | 22.0 | | |
| control out-of-sample | 13861 | | +2.21 | -5.43 | 28% | +0.14 | 21.8 | | |

By entry year:

| year | n | stocks | mean net % | mean R | excess vs universe % | excess vs control % |
|---|---|---|---|---|---|---|
| 2021 | 0 | 0 | | | | |
| 2022 | 281 | 110 | -0.69 | -0.09 | +1.63 | -0.19 |
| 2023 | 222 | 98 | +1.38 | +0.02 | +3.24 | +2.91 |
| 2024 | 253 | 104 | +0.63 | +0.01 | +1.04 | +0.06 |
| 2025 | 259 | 114 | +6.91 | +0.38 | +2.76 | -0.08 |
| 2026 | 156 | 94 | -5.41 | -0.41 | +1.00 | +2.85 |

By market breadth at the signal close:

| breadth band | n all | mean net % all | excess vs control % all | n OOS | mean net % OOS | excess vs control % OOS |
|---|---|---|---|---|---|---|
| < 35% | 531 | -0.51 | +0.55 | 68 | -3.68 | +1.80 |
| 35-50% | 362 | +1.42 | +0.83 | 117 | +5.88 | +1.43 |
| above 50% | 278 | +3.51 | +1.56 | 160 | +3.10 | +1.07 |

## Idea 2: washout recovery

| sample | n | stocks | mean net % | median % | win | mean R | hold | excess vs universe % [95% CI] | excess vs control % [95% CI] |
|---|---|---|---|---|---|---|---|---|---|
| in-sample | 76 | 59 | +2.10 | -4.11 | 36% | +0.05 | 23.3 | -2.21 [-4.45, +0.03] | -1.48 [-4.68, +0.94] |
| out-of-sample | 72 | 57 | -2.93 | -5.15 | 31% | -0.12 | 20.1 | -1.46 [-2.36, -0.05] | -0.13 [-1.88, +1.56] |
| variant in-sample | 155 | 103 | +2.93 | -1.03 | 42% | +0.16 | 20.3 | -0.58 [-2.64, +1.48] | -0.51 [-1.67, +0.11] |
| variant out-of-sample | 126 | 86 | -1.86 | -3.50 | 36% | -0.05 | 15.9 | -0.99 [-1.93, +1.33] | +1.22 [-3.52, +3.36] |
| control in-sample | 643 | | +2.14 | -2.70 | 36% | +0.14 | 26.8 | | |
| control out-of-sample | 705 | | -5.12 | -6.99 | 22% | -0.27 | 20.2 | | |

By entry year:

| year | n | stocks | mean net % | mean R | excess vs universe % | excess vs control % |
|---|---|---|---|---|---|---|
| 2021 | 0 | 0 | | | | |
| 2022 | 0 | 0 | | | | |
| 2023 | 30 | 29 | -7.40 | -0.66 | -4.84 | -3.98 |
| 2024 | 21 | 20 | +6.13 | +0.49 | +1.21 | -1.87 |
| 2025 | 25 | 23 | +10.12 | +0.52 | -1.93 | +1.86 |
| 2026 | 72 | 57 | -2.93 | -0.12 | -1.46 | -0.13 |

## Idea 3: strong sector in a weak market

| sample | n | stocks | mean net % | median % | win | mean R | hold | excess vs universe % [95% CI] | excess vs control % [95% CI] |
|---|---|---|---|---|---|---|---|---|---|
| in-sample | 229 | 127 | -1.69 | -5.48 | 28% | -0.10 | 27.5 | +0.84 [-1.66, +4.27] | -0.23 [-2.81, +3.16] |
| out-of-sample | 110 | 89 | +8.94 | -8.63 | 33% | +0.63 | 28.7 | +4.71 [-3.71, +15.48] | +3.16 [-4.89, +15.03] |
| variant in-sample | 203 | 133 | +3.57 | -5.15 | 33% | +0.26 | 29.8 | +2.37 [-0.09, +4.15] | +1.77 [-1.53, +4.75] |
| variant out-of-sample | 336 | 179 | +1.02 | -8.73 | 25% | +0.05 | 23.8 | +1.81 [-3.60, +6.60] | -0.19 [-5.93, +3.47] |
| control in-sample | 7213 | | -1.24 | -4.19 | 25% | -0.11 | 21.9 | | |
| control out-of-sample | 3553 | | +5.34 | -4.15 | 33% | +0.32 | 24.6 | | |

By entry year:

| year | n | stocks | mean net % | mean R | excess vs universe % | excess vs control % |
|---|---|---|---|---|---|---|
| 2021 | 0 | 0 | | | | |
| 2022 | 109 | 77 | -2.36 | -0.19 | +1.62 | -0.33 |
| 2023 | 65 | 59 | -2.04 | -0.22 | +0.06 | -0.33 |
| 2024 | 45 | 44 | +0.02 | +0.30 | +0.27 | -0.76 |
| 2025 | 104 | 85 | +11.37 | +0.80 | +5.25 | +4.05 |
| 2026 | 16 | 16 | -12.28 | -0.89 | -1.68 | -2.18 |

## Idea 4: leaders that held

| sample | n | stocks | mean net % | median % | win | mean R | hold | excess vs universe % [95% CI] | excess vs control % [95% CI] |
|---|---|---|---|---|---|---|---|---|---|
| in-sample | 475 | 188 | -2.28 | -6.34 | 24% | -0.22 | 24.2 | -0.17 [-2.36, +2.34] | -0.49 [-2.41, +1.59] |
| out-of-sample | 77 | 67 | -6.92 | -8.22 | 18% | -0.28 | 21.4 | -0.84 [-4.35, +1.65] | -0.82 [-3.24, +4.04] |
| variant in-sample | 290 | 163 | -2.09 | -8.66 | 25% | -0.19 | 25.4 | +0.10 [-3.22, +3.93] | -0.40 [-3.42, +2.90] |
| variant out-of-sample | 50 | 49 | -8.54 | -12.03 | 14% | -0.30 | 21.4 | -3.08 [-6.95, +0.11] | -2.16 [-6.36, +2.53] |
| control in-sample | 11492 | | -2.05 | -4.62 | 22% | -0.18 | 20.3 | | |
| control out-of-sample | 1444 | | -6.08 | -6.65 | 19% | -0.29 | 15.7 | | |

By entry year:

| year | n | stocks | mean net % | mean R | excess vs universe % | excess vs control % |
|---|---|---|---|---|---|---|
| 2021 | 0 | 0 | | | | |
| 2022 | 125 | 95 | -2.92 | -0.32 | +0.16 | -0.95 |
| 2023 | 169 | 111 | -1.80 | -0.13 | +0.21 | +0.06 |
| 2024 | 130 | 97 | -1.60 | -0.21 | +0.53 | +0.20 |
| 2025 | 58 | 43 | -2.35 | -0.16 | -4.43 | -2.97 |
| 2026 | 70 | 61 | -8.59 | -0.39 | -0.17 | -0.60 |

Pass table (main designs):

| idea | IS n | IS mean net % | OOS n | OOS mean net % | OOS mean R | OOS excess vs control % | CI lo | CI hi | pass |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 826 | +0.34 | 345 | +2.70 | +0.12 | +1.33 | -2.32 | +4.60 | True |
| 2 | 76 | +2.10 | 72 | -2.93 | -0.12 | -0.13 | -1.88 | +1.56 | False |
| 3 | 229 | -1.69 | 110 | +8.94 | +0.63 | +3.16 | -4.89 | +15.03 | False |
| 4 | 475 | -2.28 | 77 | -6.92 | -0.28 | -0.82 | -3.24 | +4.04 | False |

## How often each regime occurs

Share of sessions by market breadth:

| year | sessions | breadth < 20% | 20-35% | 35-50% | above 50% | washout condition (idea 2 market leg) | median breadth |
|---|---|---|---|---|---|---|---|
| 2022 | 225 | 0% | 61% | 39% | 0% | 0% | 32% |
| 2023 | 239 | 3% | 66% | 28% | 3% | 3% | 32% |
| 2024 | 237 | 0% | 58% | 16% | 25% | 2% | 31% |
| 2025 | 236 | 3% | 27% | 34% | 36% | 3% | 46% |
| 2026 | 216 | 40% | 22% | 12% | 26% | 9% | 29% |
| all | 1153 | 9% | 47% | 26% | 18% | 3% | 33% |

Breadth sat below 35% for 56% of sessions and above 50% for 18%. The washout condition of idea 2 held on 3% of
sessions. In sample the market spent almost no time below 20% (2022 to 2025), so idea 2 had 76 in-sample trades and
all of its out-of-sample trades come from 2026, the one year with a real washout (40% of sessions below 20%).

Signal counts (raw signal on stock-days and distinct dates; trades after the one-trade-per-stock rule):

| idea | main stock-days | main dates | variant stock-days | variant dates | trades main IS/OOS | trades variant IS/OOS | main signals on the last session |
|---|---|---|---|---|---|---|---|
| 1 | 1825 | 862 | 1027 | 328 | 826/345 | 347/295 | 1 |
| 2 | 213 | 40 | 359 | 32 | 76/72 | 155/126 | 0 |
| 3 | 1103 | 268 | 2509 | 206 | 229/110 | 203/336 | 0 |
| 4 | 1330 | 472 | 793 | 394 | 475/77 | 290/50 | 1 |

## What it does not show
- **Five years only**, and one out-of-sample stretch (2025-06 to 2026-11). 2025 carried the best results (ideas 1 and 3);
  2026 reversed them.
- **One out-of-sample regime.** For idea 2 all trades fall in 2026 and 3 entry months; for idea 3, 10 months; idea 1, 16.
- **Liquid stocks only** (Brief mask). Nothing here says anything about small caps.
- **Today's sector labels** on all history; sector breadth is therefore not point-in-time.
- **Multiple ideas and variants were tested** (8 designs, plus year and breadth cuts): some false positives are
  expected. Idea 1 clears the +1.5% bar by 1.2 pp, and one month decides it.
- **Trades overlap in time.** Stocks move together, so the effective number of independent observations is closer to
  the number of entry months than to the number of trades. The intervals use months; they are still approximate.
- **Mean over median.** The median trade is negative in every row of every table (-1.0% to -12.0%) and the win rate is 14 to 42%. The mean
  comes from a few large winners; a small account sees long losing runs.
- **Prices cannot always be had.** No tick size, no limit-up or limit-down, no suspension handling.

## What to build
- **Idea 1 only, and as a candidate for a forward test, not as a proven edge.** It passes the rule fixed in advance
  (out of sample +2.70% > +1.5%, n = 345; in sample +0.34% > 0; excess over control +1.33 pp, interval midpoint above
  zero), but the interval includes zero, one month carries it, and without that month it misses the bar. Rule to codify:
  - signal at the close of t: foreign net value (fbuy - fsell) x unadjusted close, summed over 20 sessions, at least 5% of
    the stock's 20-session traded value; foreign net positive on at least 12 of the 20 sessions; close above the 50-session
    average; the same condition false on t-1; stock in the liquid mask;
  - entry next open; stop entry - 3 x ATR(14), touch; exit at the next open after the first close below the 50-session
    average once at least 5 sessions have passed; close of the 60th session;
  - declared variant to forward-test beside it: the same with market breadth above 40%.
  - Inputs a rule engine working on one stock's bars would additionally need: daily foreign buy and sell **shares** and the
    unadjusted close (to value the flow) and daily traded value, from the exchange summaries (not Yahoo bars); the liquidity
    mask (a cross-section of median traded value); breadth only for the variant (the `breadth(50)` function already exists).
    The main design needs no sector breadth and no cross-sectional rank.
- **Ideas 2, 3 and 4: do not build.** If revived later they would need breadth (exists), sector breadth (a new market-wide
  input from all stocks and the sector map) and a cross-sectional return rank (idea 2 and the variant of idea 4).
- **Next test that would settle idea 1:** the same rule on a longer history than the panel's 2021-11 start, and a forward test from today, counting results by entry month.

See also [[Market Breadth]], [[Sector Contribution]], [[2026-11-26 Why known setups fail on IDX]].
