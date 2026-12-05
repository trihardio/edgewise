---
type: research
market: idx
tags: [research, backtest, idx, holdout, long-window]
source: claude
updated: 2026-11-28
---
# IDX strategies, round 6: long window and a clean holdout

Asked by Rassam on 2026-11-28 (through the lead): improve every live IDX strategy and step back where the method was
the problem. Five rounds ([[2026-11-28 IDX strategies round 5]] and D-084 to D-093) tuned on bars from 2018, so their
out-of-sample years (2024-2026) were one falling market and are now spent. Paper only. Nothing here is a proven edge.

## Protocol (written before any holdout look)
- **Data.** Yahoo daily bars, All IDX (838 stocks, today's listing), junk filter on, window 2009-01-01 to 2026-11-28
  (end exclusive, cached on disk). One engine pass per stock over the whole window, the same code a stock batch runs
  (`batch.stock_spec` with the swing caps, `engine.run`, clean-filter entry rules, pump-reviewed stocks skipped).
  Harness: `scripts/research/idx_round6_harness.py`.
- **Two sets, split by entry date** (the lead's correction, 2026-11-28):
  - **Design set: entries 2018-01-01 to 2026-11-27.** Every strategy was tuned on these years in rounds 1-5, so they
    are spent. All selection in this round happens here.
  - **Holdout: entries 2009-01-01 to 2017-12-31.** No IDX strategy rule was fitted on these years (index-level time-series
    tests on IHSG 2010-2023 touched them, stock-level rules did not). One look per frozen version, after selection.
- **Official batches per frozen version:** `batch --start 2009-01-01 --end 2018-01-01` (the holdout window; its own 70/30
  split puts its out-of-sample at about 2015-2017) and then `batch --start 2009-01-01 --end 2026-11-28` (the whole
  window; its out-of-sample is about mid-2021-2026, partly design data). The whole-window batch runs last, so it is the
  grade the app shows (a rerun of the same strategy, universe, mode and filter replaces the older one).
- **Per calendar year** the note shows trades, expectancy and the demo return of a fresh Rp 100 M account that takes only
  that year's entries (years can be compared; it is not the compounded path).
- **Ranking** (Rassam, 2026-11-28): demo-account return first, then drawdown, then grade, then win rate, with trades per
  year next to it. Grade C at least is the aim; B or A preferred; not forced.

### Pre-declared selection rule (design set only)
A variant V of a parent P is kept if all four hold on the design set:
1. demo return(V) ≥ demo return(P);
2. expectancy(V) ≥ expectancy(P) − 0.05R;
3. trades per year(V) ≥ 0.6 × trades per year(P), and at least 100 design trades (no confluence stacking until setups
   stop firing);
4. if P passes the grade's "carried by a few stocks" tests (stock-resampled 5th percentile > 0R, without the best 5%
   of stocks > 0R), V passes them too.
Several kept variants of one parent: the highest design demo wins; within 5% (relative) the lower demo drawdown, then
the higher win rate. Every variant run is counted below (deflated Sharpe).

### Pre-declared holdout reading (one look per frozen version)
- An unchanged strategy **holds up** if its holdout trades (all 2009-2017 entries) clear the pooled gates: at least 100
  trades, expectancy ≥ +0.15R, profit factor ≥ 1.3.
- A new version **replaces** its parent only if, on the holdout, demo return ≥ the parent's and expectancy ≥ the
  parent's − 0.05R. Otherwise the parent stays and the version is set `status: rejected` with the reason.
- A new strategy (no parent) stays a forward-test candidate if holdout expectancy > 0 over at least 30 trades and it
  grades C or better; else rejected.

## Data checks before any test
- **Yahoo's IDX open field is a copy of the close before 2015.** On liquid stocks (20-day median value ≥ Rp 5 bn) the
  share of bars with open = close is 72% (2009), 89-92% (2010-2012), 38% (2013), 57% (2014), and 9-13% from 2015 on.
  BBRI 2011 85%, TLKM 2011 100%, BUMI 2009-2012 98-100%. High and low look real on liquid stocks (flat bars 0.1-1.7%).
  Illiquid bars are 38-49% flat in 2009-2013 against 9-15% from 2018. The engine fills at the next open, so before 2015
  most fills happen at the next session's close, and any rule that reads `open` (gaps, candle bodies) is wrong there.
  Measured on the design set by copying close into open (`--no-open`): 52-Week v8 demo +408% → +238%, Alt v3 +183% →
  +64%, Calm v3 +276% → +322%, Elliott W3 v8 +57% → +110%, Squeeze +119% → +73%, Turtle +98% → +63%; Elliott ABC v2 makes
  no trade at all. The direction differs by strategy, so **2015-2017 is the clean part of the holdout** and 2009-2014 is
  shown separately.
- **Filler rows** (volume 0 and high = low; dropped since `market._drop_idx_filler`): 30% of rows in 2009, about 5% in
  2010-2013, 23-28% in 2014-2018, 15-20% in 2019-2020, under 6% from 2021.
- **The breadth table started 2016-06-28**, so `breadth(50)` read NaN, which blocks every entry, before 2016-09: five of
  the eight scoped strategies could not trade the holdout at all. Rebuilt from the cached window (`harness breadth
  --write`, same `breadth.compute`, same universe): now 2009-04-23 to 2026-11-27, `above50` from 2009-06-17. Stocks with
  a value: 180 (2009) to 348 (2014), 838 now. The table on disk had been built before the filler fix (119 holidays as
  sessions, 1-7 points off a session), so the rebuild also moved recent values a little (2026-11-27 above50 0.185 →
  0.184, above200 0.201 → 0.171); the next `breadth.ensure` would have done the same from 2016. Backup of the old file:
  scratchpad only.
- **IDX Foreign Accumulation** reads exchange foreign-flow data from 2021-11-23. It has no holdout, so it is left out of
  this round; its 2018-window grade stands.

- **New strategies** (no parent) go to the holdout only if the design set clears the pooled gates of
  `config/risk.yaml` (at least 100 trades, expectancy ≥ +0.15R, profit factor ≥ 1.3). This bar was written down after
  the five daily ports below had run; it is the standing gate, not a number fitted to them.

## Design-set search (frozen 2026-11-28, before any holdout look)
21 variants run, all on the design set. Demo = one Rp 100 M account over all design-set entries (2018-2026, about 9
years), so it is larger than the batch demo of earlier rounds, which took only the 2024-2026 out-of-sample trades.

| # | Variant | Trades | Exp R | PF | Win % | Demo | Demo DD | Kept |
|---|---|---|---|---|---|---|---|---|
| - | 52-Week v8 (parent) | 806 | +0.526 | 1.95 | 36.5 | +407.9% | 16.4% | |
| 1 | v8, no 60-session cap (126) | 794 | +0.600 | 2.08 | 36.0 | +186.1% | 15.8% | no: demo |
| 10 | v8, I1 sector top 3 (post-filter) | 283 | +0.554 | 2.05 | 36.0 | +197.3% | 10.5% | no: demo, trades |
| 13 | v8, I2 continuity (post-filter) | 376 | +0.428 | 1.78 | 36.4 | +148.9% | 15.7% | no |
| - | 52-Week Alt v3 (parent) | 662 | +0.799 | 2.24 | 34.1 | +183.2% | 16.9% | |
| 2 | Alt v3, no 60-session cap | 642 | +1.124 | 2.72 | 33.3 | +135.4% | 18.8% | no: demo |
| 11 | Alt v3, I1 sector top 3 (post-filter) | 206 | +1.288 | 3.18 | 37.4 | +512.1% | 9.1% | no: trades fell to 31% (rule 3) |
| - | Calm Uptrend v3 (parent) | 796 | +0.354 | 2.08 | 22.2 | +276.5% | 9.3% | |
| 3 | Calm v3, no 60-session cap | 783 | +0.403 | 2.23 | 22.1 | +286.5% | 13.2% | **yes → Calm v4** |
| 9 | Calm v3, 52-Week exit (3 ATR(22) trail or below 100-day) | 728 | +0.352 | 1.91 | 29.0 | +225.6% | 9.9% | no: demo |
| 12 | Calm v3, I1 sector top 3 (post-filter) | 267 | +0.343 | 1.99 | 20.2 | +112.7% | 15.2% | no |
| - | Near-High Squeeze (parent) | 460 | +0.421 | 1.82 | 38.5 | +119.5% | 10.0% | |
| 4 | Squeeze, no 60-session cap | 448 | +0.475 | 1.89 | 38.2 | +67.8% | 14.5% | no: demo |
| 14 | Squeeze, I2 continuity (post-filter) | 199 | +0.582 | 2.27 | 42.7 | +73.2% | 9.9% | no: demo, trades |
| - | Turtle Breakout Sweep (parent) | 859 | +0.395 | 1.74 | 38.4 | +98.4% | 9.7% | |
| 5 | Turtle, no 60-session cap | 851 | +0.413 | 1.76 | 38.1 | +75.5% | 9.6% | no: demo |
| 7 | Turtle, no partial at +4R | 859 | +0.444 | 1.83 | 38.4 | +109.0% | 9.6% | **yes → Turtle v2** |
| 8 | Turtle, no partial, no 60-session cap | 851 | +0.468 | 1.86 | 38.1 | +75.7% | 9.5% | no: demo |
| - | Elliott Wave 3 v8 (parent) | 835 | +0.305 | 1.53 | 30.3 | +56.5% | 10.0% | |
| 6 | Elliott W3 v8, no 60-session cap | 822 | +0.444 | 1.76 | 29.1 | +66.7% | 8.7% | **yes → Elliott W3 v10** |
| 15 | Daily gap-down reversal (15 sessions, soft exit from 5) | 469 | +0.072 | 1.27 | 63.5 | +9.5% | 11.9% | no: gates |
| 16 | Daily prior-day high break (same exits) | 4,107 | +0.063 | 1.21 | 59.3 | -3.7% | 17.2% | no |
| 17 | Daily squeeze release (same exits) | 698 | +0.018 | 1.04 | 52.6 | +36.1% | 15.2% | no |
| 18 | Daily RSI-2 snapback (close > 200-day, out on close > 5-day) | 1,897 | -0.016 | 0.90 | 57.5 | +10.4% | 5.4% | no |
| 19 | Daily sweep of the 5-session low, reclaim | 1,236 | -0.024 | 0.91 | 61.7 | -18.0% | 22.4% | no |
| 20 | Daily gap-down reversal, hard 15 sessions only | 444 | +0.256 | 1.72 | 45.9 | +20.7% | 17.0% | **yes → new** |
| 21 | Daily prior-day high break, hard 15 sessions only | 3,292 | +0.185 | 1.47 | 43.6 | +21.6% | 8.8% | **yes → new** |

Not run: Elliott ABC Pullback v2 (183 design trades, +0.126R, carried by a few stocks) and Harmonic PRZ v2 (69 design
trades) have too few trades for a filter to leave a readable sample; they go to the holdout unchanged.
I3 (gold names gated on gold's 200-day): ANTM, MDKA and BRMS give 16 design and 3 holdout trades on 52-Week v8, under
the 30 the research note set, so it is **untestable**, not failed. No return was looked at.

What the search says:
- **Time-stop exits are the biggest winners** in every trend strategy (52-Week v8: 89 trades cut at 60 sessions
  averaging +4.11R, +54%; Calm v3: 52 at +7.15R while its 709 close-below-50-day exits average -0.07R). Removing the cap
  raises expectancy in all six, but the **demo falls** for four of them: longer holds keep the account's 5% open-risk
  room full, so fewer trades are taken. The demo rewards turnover, the R average does not.
- The sector gate on Alt v3 is the strongest single result of the round (demo +183% → +512%) but keeps 31% of the
  trades (23 a year across All IDX against 74). The pre-declared trade rule rejects it, so it got no holdout look. It is
  a question for Rassam: fewer, better trades, at the cost of one more holdout look.
- Short holds on daily bars pay the round trip too often: with the D-064 soft exit (sell on the first close in profit
  from session 5) every port is near zero; letting the 15 sessions run moves the two breakout-type ports above the
  gates. Mean reversion (RSI-2, sweep-reclaim) loses, as before ([[2026-11-27 Quant anomalies on IDX]]).
- Frozen for the holdout: the eight unchanged strategies, Calm v4, Turtle v2, Elliott W3 v10, Daily Gap-Down Reversal,
  Daily Prior-Day High Break (13 looks).

## Results

### Ranking on the holdout (demo return first, then drawdown, grade, win rate)
Holdout = every entry 2009-2017 (harness, the batch's engine and rules). Holdout grade = the official batch
`--start 2009-01-01 --end 2018-01-01` (its own out-of-sample is about 2015-2017, the years with a real open price).
App grade = the whole-window batch, which now sets the grade the app shows.

| # | Strategy | Holdout demo | Demo DD | Exp R | Win % | Trades a year | Holdout grade | App grade (2009-2026) | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Calm Uptrend v4 (new) | +153.8% | 9.4% | +0.38 | 32.9 | 62 | C | C (65.5) | **replaces v3** |
| 2 | Calm Uptrend v3 | +128.3% | 10.3% | +0.34 | 32.8 | 63 | D | C (64.5) | holds up; superseded by v4 |
| 3 | Near-High Squeeze Release | +76.3% | 10.1% | +0.60 | 44.7 | 24 | D (47 trades in 2015-17) | C (56.2) | holds up, thin |
| 4 | 52-Week High Hold v8 | +70.0% | 7.2% | +0.35 | 41.4 | 62 | C | A (84.5) | holds up |
| 5 | Elliott Wave 3 v8 | +47.7% | 17.4% | +0.25 | 33.0 | 34 | F | F (37.9) | passes the pooled rule on 2009-2014 only; 2015-2017 -0.12R |
| 6 | Turtle Breakout Sweep | +43.6% | 11.1% | +0.43 | 44.9 | 62 | C | C (60.4) | holds up |
| 7 | Turtle Breakout Sweep v2 (new) | +41.0% | 11.2% | +0.45 | 44.7 | 62 | C | C (63.2) | rejected: demo below v1 |
| 8 | Elliott Wave 3 v10 (new) | +39.9% | 19.2% | +0.28 | 31.7 | 34 | F | C (44.8) | rejected: demo below v8 |
| 9 | Daily Prior-Day High Break (new) | +36.0% | 14.1% | +0.13 | 48.9 | 216 | F | C (45.8) | rejected: below gates, 2015-17 +0.05R |
| 10 | 52-Week High Hold Alt v3 | +29.5% | 14.6% | +0.25 | 38.2 | 53 | C | A (82.8) | holds up, weaker than v8 |
| 11 | Harmonic PRZ v2 | +6.3% | 3.5% | +0.30 | 42.9 | 2 | D (9 trades) | C (83.4) | too rare to judge |
| 12 | Daily Gap-Down Reversal (new) | -3.8% | 13.1% | +0.02 | 43.8 | 16 | F | B (63.7) | rejected: no holdout edge |
| 13 | Elliott ABC Pullback v2 | -11.5% | 16.4% | -0.32 | 27.8 | 6 | F | D (29.4) | fails |

Trades a year = holdout trades / 9. Short-hold ports reaching +3% a trade on the holdout: Gap-Down 26.7%, Prior-Day High
34.4% (both far under the +10% swing mark the batch counts).

### Every window, per strategy
"2018 window (old)" = the official batch of rounds 1-5 (bars from 2018, out-of-sample 2024-2026, before the filler fix
and the breadth rebuild), graded with today's rule. Trades a year in brackets (design 8.9 years, holdout 9, 2015-2017 3).

| Strategy | Window | Trades (a year) | Exp R | PF | Win % | Demo | Demo DD | Hit +10% | Grade |
|---|---|---|---|---|---|---|---|---|---|
| idx-52w-high-hold-v8 | 2018 window, OOS 2024-26 (old) | 306 | +0.56 | 1.92 | 33.0 | +156.5% | -9.7% | - | A (83) |
|  | Design 2018-2026 | 806 (91) | +0.53 | 1.95 | 36.5 | +407.9% | -16.4% | 23.9% |  |
|  | Holdout 2009-2017 | 555 (62) | +0.35 | 1.74 | 41.4 | +70.0% | -7.2% | 22.3% |  |
|  |   of which 2015-2017 | 139 (46) | +0.23 | 1.49 | 36.7 | +15.2% | -5.7% | 17.3% |  |
| idx-52w-high-hold-alt-v3 | 2018 window, OOS 2024-26 (old) | 241 | +0.64 | 1.92 | 32.0 | +47.7% | -15.1% | - | A (81.3) |
|  | Design 2018-2026 | 662 (74) | +0.80 | 2.24 | 34.1 | +183.2% | -16.9% | 24.2% |  |
|  | Holdout 2009-2017 | 476 (53) | +0.25 | 1.44 | 38.2 | +29.5% | -14.6% | 21.4% |  |
|  |   of which 2015-2017 | 125 (42) | +0.16 | 1.30 | 36.0 | +14.0% | -7.9% | 16.8% |  |
| idx-calm-uptrend-v3 | 2018 window, OOS 2024-26 (old) | 214 | +0.32 | 1.97 | 22.9 | +55.1% | -6.0% | - | C (70.1) |
|  | Design 2018-2026 | 796 (89) | +0.35 | 2.08 | 22.2 | +276.4% | -9.3% | 11.8% |  |
|  | Holdout 2009-2017 | 570 (63) | +0.34 | 2.04 | 32.8 | +128.3% | -10.3% | 14.7% |  |
|  |   of which 2015-2017 | 161 (54) | +0.13 | 1.39 | 23.6 | +26.4% | -6.7% | 11.2% |  |
| idx-calm-uptrend-v4 | Design 2018-2026 | 783 (88) | +0.40 | 2.23 | 22.1 | +286.5% | -13.2% | 11.6% |  |
|  | Holdout 2009-2017 | 554 (62) | +0.38 | 2.19 | 32.9 | +153.8% | -9.4% | 13.7% |  |
|  |   of which 2015-2017 | 158 (53) | +0.18 | 1.54 | 24.1 | +30.6% | -5.3% | 11.4% |  |
| idx-near-high-squeeze-release-momentum | 2018 window, OOS 2024-26 (old) | 234 | +0.35 | 1.66 | 38.0 | +67.5% | -4.2% | - | C (60.8) |
|  | Design 2018-2026 | 460 (52) | +0.42 | 1.82 | 38.5 | +119.5% | -10.0% | 24.8% |  |
|  | Holdout 2009-2017 | 219 (24) | +0.60 | 2.42 | 44.7 | +76.3% | -10.1% | 27.4% |  |
|  |   of which 2015-2017 | 51 (17) | +0.42 | 1.92 | 35.3 | +11.0% | -10.1% | 21.6% |  |
| idx-turtle-breakout-sweep | 2018 window, OOS 2024-26 (old) | 456 | +0.30 | 1.52 | 35.7 | +20.1% | -9.3% | - | C (55.3) |
|  | Design 2018-2026 | 859 (97) | +0.40 | 1.74 | 38.4 | +98.4% | -9.7% | 24.9% |  |
|  | Holdout 2009-2017 | 557 (62) | +0.43 | 1.99 | 44.9 | +43.6% | -11.1% | 24.4% |  |
|  |   of which 2015-2017 | 111 (37) | +0.30 | 1.67 | 36.9 | +9.8% | -5.0% | 20.7% |  |
| idx-turtle-breakout-sweep-v2 | Design 2018-2026 | 859 (97) | +0.44 | 1.83 | 38.4 | +109.0% | -9.6% | 24.1% |  |
|  | Holdout 2009-2017 | 557 (62) | +0.45 | 2.03 | 44.7 | +41.0% | -11.2% | 23.9% |  |
|  |   of which 2015-2017 | 111 (37) | +0.33 | 1.74 | 36.9 | +10.2% | -5.0% | 19.8% |  |
| idx-elliott-wave3-swing-v8 | 2018 window, OOS 2024-26 (old) | 455 | +0.23 | 1.37 | 28.4 | +40.7% | -4.3% | - | D (45) |
|  | Design 2018-2026 | 835 (94) | +0.30 | 1.53 | 30.3 | +56.5% | -10.0% | 22.3% |  |
|  | Holdout 2009-2017 | 309 (34) | +0.25 | 1.48 | 33.0 | +47.7% | -17.4% | 22.0% |  |
|  |   of which 2015-2017 | 70 (23) | -0.12 | 0.81 | 24.3 | -9.0% | -13.6% | 15.7% |  |
| idx-elliott-wave3-swing-v10 | Design 2018-2026 | 822 (92) | +0.44 | 1.76 | 29.1 | +66.7% | -8.7% | 20.4% |  |
|  | Holdout 2009-2017 | 303 (34) | +0.28 | 1.54 | 31.7 | +39.9% | -19.2% | 19.8% |  |
|  |   of which 2015-2017 | 70 (23) | -0.07 | 0.89 | 22.9 | -10.3% | -14.9% | 15.7% |  |
| idx-elliott-abc-pullback-v2 | 2018 window, OOS 2024-26 (old) | 77 | +0.21 | 1.33 | 28.6 | +9.2% | -4.8% | - | C (52.1) |
|  | Design 2018-2026 | 183 (21) | +0.13 | 1.24 | 39.9 | +11.3% | -10.9% | 22.4% |  |
|  | Holdout 2009-2017 | 54 (6) | -0.32 | 0.53 | 27.8 | -11.5% | -16.4% | 13.0% |  |
|  |   of which 2015-2017 | 34 (11) | -0.52 | 0.34 | 14.7 | -11.2% | -14.5% | 5.9% |  |
| idx-harmonic-prz-swing-v2 | 2018 window, OOS 2024-26 (old) | 33 | +0.42 | 1.88 | 42.4 | +11.7% | -2.7% | - | C (72.5) |
|  | Design 2018-2026 | 69 (8) | +0.40 | 1.88 | 39.1 | +16.5% | -5.0% | 29.0% |  |
|  | Holdout 2009-2017 | 21 (2) | +0.30 | 1.58 | 42.9 | +6.3% | -3.5% | 38.1% |  |
|  |   of which 2015-2017 | 10 (3) | +0.40 | 2.09 | 50.0 | +4.0% | -3.4% | 40.0% |  |
| idx-daily-gap-down-reversal | Design 2018-2026 | 444 (50) | +0.26 | 1.72 | 45.9 | +20.7% | -17.0% | 25.0% |  |
|  | Holdout 2009-2017 | 146 (16) | +0.02 | 1.05 | 43.8 | -3.8% | -13.1% | 9.6% |  |
|  |   of which 2015-2017 | 41 (14) | +0.05 | 1.12 | 39.0 | -2.8% | -8.6% | 14.6% |  |
| idx-daily-prior-day-high-break | Design 2018-2026 | 3292 (370) | +0.18 | 1.47 | 43.6 | +21.6% | -8.8% | 20.0% |  |
|  | Holdout 2009-2017 | 1948 (216) | +0.13 | 1.38 | 48.9 | +36.0% | -14.1% | 15.0% |  |
|  |   of which 2015-2017 | 455 (152) | +0.05 | 1.12 | 42.2 | -0.1% | -14.0% | 14.9% |  |

### Official batches (vault reports in 40-Backtests, tagged ", 2009-2017 holdout" and ", 2009-2026 full window")
OOS = the batch's own last 30% of each stock's bars. For the existing strategies the whole-window OOS (mid-2021-2026) is
partly the data they were tuned on; for the new versions it is in their design set. Only the holdout batch is clean.

| Strategy | Batch | OOS trades | Exp R | PF | Win % | Max DD (1% path) | Demo | Demo DD | Gates | Grade | Job | First reason |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| idx-52w-high-hold-v8 | 2009→2018, OOS ≈ 2015-17 | 121 | +0.25 | 1.53 | 38.0 | -8.1% | +10.3% | -5.7% | 6/6 | C (62) | `40d67765e12c` | Capped at C: carried by a few stocks: resampling whole stocks gives -0.01R at the 5th percentile and the 4 bes |
| idx-52w-high-hold-v8 | 2009→2026, OOS ≈ mid-2021-26 | 426 | +0.53 | 1.92 | 34.3 | -17.1% | +172.7% | -11.8% | 6/6 | A (84.5) | `72b63962e207` | All 6 gates pass and the score is 84.5 |
| idx-52w-high-hold-alt-v3 | 2009→2018, OOS ≈ 2015-17 | 105 | +0.19 | 1.36 | 36.2 | -11.9% | +11.7% | -5.9% | 6/6 | C (55.7) | `5334f2528683` | Capped at C: carried by a few stocks: resampling whole stocks gives -0.07R at the 5th percentile and the 4 bes |
| idx-52w-high-hold-alt-v3 | 2009→2026, OOS ≈ mid-2021-26 | 351 | +0.60 | 1.91 | 31.9 | -19.0% | +96.0% | -17.7% | 6/6 | A (82.8) | `c386e7e74967` | All 6 gates pass and the score is 82.8 |
| idx-calm-uptrend-v3 | 2009→2018, OOS ≈ 2015-17 | 138 | +0.12 | 1.36 | 23.2 | -8.1% | +19.6% | -6.0% | 4/6 | D (49) | `8da402b7060a` | Carried by a few stocks: resampling whole stocks gives -0.06R at the 5th percentile and the 3 best stocks left |
| idx-calm-uptrend-v3 | 2009→2026, OOS ≈ mid-2021-26 | 365 | +0.27 | 1.83 | 22.2 | -17.5% | +80.2% | -11.0% | 6/6 | C (64.5) | `90fe1ea21bcb` | Capped at C: carried by a few stocks: resampling whole stocks gives +0.06R at the 5th percentile and the 10 be |
| idx-calm-uptrend-v4 | 2009→2018, OOS ≈ 2015-17 | 136 | +0.17 | 1.55 | 23.5 | -7.9% | +25.2% | -5.1% | 5/6 | C (56) | `7400cac4245c` | Carried by a few stocks: resampling whole stocks gives -0.04R at the 5th percentile and the 3 best stocks left |
| idx-calm-uptrend-v4 | 2009→2026, OOS ≈ mid-2021-26 | 358 | +0.30 | 1.90 | 21.5 | -19.6% | +83.3% | -11.0% | 6/6 | C (65.5) | `a4942267fd30` | Capped at C: carried by a few stocks: resampling whole stocks gives +0.08R at the 5th percentile and the 10 be |
| idx-near-high-squeeze-release-momentum | 2009→2018, OOS ≈ 2015-17 | 47 | +0.32 | 1.67 | 31.9 | -9.6% | +3.4% | -10.0% | 4/6 | D (60.4) | `2280d9d34f11` | Carried by a few stocks: resampling whole stocks gives -0.19R at the 5th percentile and the 3 best stocks left |
| idx-near-high-squeeze-release-momentum | 2009→2026, OOS ≈ mid-2021-26 | 273 | +0.30 | 1.57 | 37.4 | -24.5% | +67.7% | -7.3% | 5/6 | C (56.2) | `4ddea06555a7` | Carried by a few stocks: resampling whole stocks gives +0.08R at the 5th percentile and the 10 best stocks lef |
| idx-turtle-breakout-sweep | 2009→2018, OOS ≈ 2015-17 | 96 | +0.29 | 1.70 | 40.6 | -13.0% | +4.7% | -5.5% | 5/6 | C (66.7) | `b2540f92e857` | Only 96 out-of-sample trades; the gate needs 100 |
| idx-turtle-breakout-sweep | 2009→2026, OOS ≈ mid-2021-26 | 518 | +0.34 | 1.60 | 36.7 | -25.6% | +31.6% | -10.0% | 5/6 | C (60.4) | `c5497216c5aa` | Carried by a few stocks: resampling whole stocks gives +0.16R at the 5th percentile and the 16 best stocks lef |
| idx-turtle-breakout-sweep-v2 | 2009→2018, OOS ≈ 2015-17 | 96 | +0.30 | 1.73 | 40.6 | -13.0% | +4.8% | -5.3% | 5/6 | C (66.7) | `9bc0a8280a69` | Only 96 out-of-sample trades; the gate needs 100 |
| idx-turtle-breakout-sweep-v2 | 2009→2026, OOS ≈ mid-2021-26 | 518 | +0.39 | 1.69 | 36.7 | -28.9% | +33.4% | -10.6% | 5/6 | C (63.2) | `dec1dda9e627` | Carried by a few stocks: resampling whole stocks gives +0.18R at the 5th percentile and the 16 best stocks lef |
| idx-elliott-wave3-swing-v8 | 2009→2018, OOS ≈ 2015-17 | 52 | -0.27 | 0.56 | 23.1 | -20.1% | -5.8% | -11.8% | 2/6 | F (32.6) | `8cfcc3d491f5` | Out-of-sample expectancy -0.27R is not positive |
| idx-elliott-wave3-swing-v8 | 2009→2026, OOS ≈ mid-2021-26 | 486 | +0.16 | 1.25 | 27.0 | -35.4% | +32.3% | -9.2% | 3/6 | F (37.9) | `4f9f1001c399` | The backtest verdict is reject |
| idx-elliott-wave3-swing-v10 | 2009→2018, OOS ≈ 2015-17 | 52 | -0.22 | 0.65 | 23.1 | -18.9% | -5.8% | -11.8% | 2/6 | F (33.2) | `1e7eaba0da29` | Out-of-sample expectancy -0.22R is not positive |
| idx-elliott-wave3-swing-v10 | 2009→2026, OOS ≈ mid-2021-26 | 477 | +0.27 | 1.42 | 25.6 | -48.1% | +4.8% | -12.6% | 5/6 | C (44.8) | `6800b4b2404e` | Carried by a few stocks: resampling whole stocks gives -0.00R at the 5th percentile and the 16 best stocks lef |
| idx-elliott-abc-pullback-v2 | 2009→2018, OOS ≈ 2015-17 | 26 | -0.41 | 0.45 | 19.2 | -14.1% | -6.2% | -9.9% | 1/6 | F (23) | `bcc60a5e8950` | Only 26 out-of-sample trades; under 30 is too thin to trust |
| idx-elliott-abc-pullback-v2 | 2009→2026, OOS ≈ mid-2021-26 | 94 | +0.10 | 1.18 | 35.1 | -15.5% | +18.1% | -5.9% | 1/6 | D (29.4) | `fd49cd55f24f` | Carried by a few stocks: resampling whole stocks gives -0.19R at the 5th percentile and the 4 best stocks left |
| idx-harmonic-prz-swing-v2 | 2009→2018, OOS ≈ 2015-17 | 9 | +0.07 | 1.13 | 33.3 | -4.5% | +0.6% | -4.5% | 2/6 | D (32.3) | `74dd5050ff41` | Only 9 out-of-sample trades; under 30 is too thin to trust |
| idx-harmonic-prz-swing-v2 | 2009→2026, OOS ≈ mid-2021-26 | 41 | +0.51 | 2.21 | 43.9 | -3.8% | +17.1% | -3.8% | 5/6 | C (83.4) | `ca715a0809af` | Only 41 out-of-sample trades; the gate needs 100 |
| idx-daily-gap-down-reversal | 2009→2018, OOS ≈ 2015-17 | 36 | -0.03 | 0.92 | 36.1 | -8.6% | -3.4% | -8.3% | 2/6 | F (26.7) | `1daed03882b7` | Out-of-sample expectancy -0.03R is not positive |
| idx-daily-gap-down-reversal | 2009→2026, OOS ≈ mid-2021-26 | 239 | +0.21 | 1.59 | 48.1 | -17.8% | +19.8% | -9.1% | 6/6 | B (63.7) | `23898ef726db` | All 6 gates pass, but the score 63.7 is under 80 for an A |
| idx-daily-prior-day-high-break | 2009→2018, OOS ≈ 2015-17 | 379 | +0.06 | 1.15 | 42.2 | -32.9% | -7.9% | -16.3% | 2/6 | F (26.3) | `76bf6e2baba6` | The backtest verdict is reject |
| idx-daily-prior-day-high-break | 2009→2026, OOS ≈ mid-2021-26 | 1860 | +0.17 | 1.42 | 42.7 | -61.9% | +15.7% | -7.8% | 5/6 | C (45.8) | `66a6a531a78f` | Out-of-sample max drawdown 61.9% is worse than the 25% limit |

### Per calendar year (trades / expectancy R / demo of a fresh Rp 100 M account on that year's entries)
2009-2017 = holdout, 2018-2026 = design set. No trend strategy trades before 2010 (252-session warm-up).

| Year | 52W v8 | Alt v3 | Calm v3 | Calm v4 | Squeeze | Turtle | EW3 v8 |
|---|---|---|---|---|---|---|---|
| 2009 | - | - | - | - | - | - | 25 / +0.14 / +9% |
| 2010 | 116 / +0.40 / +17% | 88 / +0.45 / +12% | 103 / +0.51 / +26% | 100 / +0.51 / +27% | 64 / +0.82 / +22% | 143 / +0.62 / +25% | 92 / +0.30 / +12% |
| 2011 | 83 / +0.21 / +0% | 56 / +0.10 / +0% | 81 / +0.47 / +10% | 79 / +0.55 / +25% | 22 / +1.58 / +13% | 82 / +0.50 / +8% | 24 / +0.89 / +11% |
| 2012 | 88 / +0.64 / +23% | 85 / +0.34 / +10% | 95 / +0.58 / +10% | 91 / +0.78 / +13% | 30 / +0.52 / +7% | 75 / +0.74 / +5% | 45 / +0.13 / +5% |
| 2013 | 67 / +0.65 / +9% | 49 / +0.99 / +4% | 67 / +0.30 / +22% | 67 / +0.24 / +19% | 19 / +0.62 / +6% | 35 / +0.89 / -5% | 19 / +1.67 / +16% |
| 2014 | 62 / -0.04 / +3% | 73 / -0.35 / -13% | 63 / +0.10 / -1% | 59 / -0.04 / -4% | 33 / -0.14 / +1% | 111 / -0.07 / +1% | 34 / -0.09 / -1% |
| 2015 | 20 / +0.07 / +1% | 21 / +0.23 / +6% | 26 / +0.21 / +7% | 25 / +0.16 / +5% | 4 / +1.46 / +6% | 8 / +0.26 / +2% | 5 / -0.65 / -3% |
| 2016 | 39 / -0.02 / +8% | 47 / +0.22 / +10% | 55 / -0.03 / +1% | 53 / +0.01 / +1% | 24 / +0.02 / -5% | 59 / +0.12 / +2% | 41 / -0.27 / -3% |
| 2017 | 80 / +0.39 / +7% | 57 / +0.08 / -6% | 80 / +0.22 / +10% | 80 / +0.30 / +22% | 23 / +0.65 / +11% | 44 / +0.55 / +6% | 24 / +0.27 / -2% |
| 2018 | 36 / +0.35 / +10% | 32 / +1.13 / +3% | 48 / +0.31 / +16% | 47 / +0.26 / +13% | 22 / -0.08 / -0% | 55 / +0.56 / +4% | 23 / +0.26 / +4% |
| 2019 | 53 / -0.14 / -6% | 61 / -0.40 / -11% | 65 / -0.09 / -0% | 65 / -0.13 / -3% | 22 / -0.21 / -1% | 53 / -0.12 / +6% | 32 / -0.05 / +7% |
| 2020 | 39 / +0.69 / +6% | 44 / +1.01 / +13% | 18 / +0.64 / +12% | 18 / +0.64 / +12% | 19 / +1.98 / +37% | 65 / +0.84 / +21% | 73 / +0.92 / +28% |
| 2021 | 132 / +0.96 / +85% | 83 / +1.74 / +47% | 182 / +0.60 / +24% | 180 / +0.69 / +37% | 81 / +0.49 / +6% | 90 / +0.45 / +13% | 123 / +0.44 / -4% |
| 2022 | 112 / +0.27 / +7% | 87 / +0.34 / +20% | 137 / +0.37 / +46% | 133 / +0.36 / +40% | 20 / +0.30 / +5% | 46 / +0.49 / +7% | 30 / +0.06 / +1% |
| 2023 | 63 / +0.20 / +3% | 62 / +0.47 / -8% | 66 / -0.00 / +1% | 64 / -0.01 / +1% | 17 / -0.38 / -5% | 34 / +0.20 / +3% | 15 / +0.52 / +8% |
| 2024 | 82 / +0.39 / +7% | 76 / +0.06 / -11% | 74 / +0.33 / +19% | 74 / +0.39 / +19% | 47 / +0.61 / +15% | 87 / +0.27 / +5% | 59 / +0.00 / +11% |
| 2025 | 174 / +1.24 / +77% | 133 / +2.34 / +95% | 116 / +0.84 / +50% | 112 / +1.11 / +51% | 164 / +0.64 / +33% | 269 / +0.79 / +22% | 327 / +0.58 / -3% |
| 2026 | 115 / -0.22 / +12% | 84 / -0.56 / -7% | 90 / -0.23 / -3% | 90 / -0.27 / -6% | 68 / -0.16 / +3% | 160 / -0.28 / -4% | 153 / -0.46 / -2% |

| Year | Turtle v2 | EW3 v10 | ABC v2 | PRZ v2 | Gap-Down | PDH |
|---|---|---|---|---|---|---|
| 2009 | - | 24 / +0.10 / +10% | - | - | - | - |
| 2010 | 143 / +0.66 / +24% | 89 / +0.30 / +12% | 8 / -0.26 / -2% | 8 / -0.44 / -4% | 34 / +0.19 / +6% | 458 / +0.25 / +23% |
| 2011 | 82 / +0.47 / +8% | 24 / +0.42 / +5% | 1 / +0.72 / +1% | - | 7 / +0.16 / +1% | 225 / +0.33 / +9% |
| 2012 | 75 / +0.75 / +5% | 45 / +0.38 / +5% | 1 / +2.00 / +2% | 2 / +3.56 / +7% | 12 / -0.21 / -2% | 272 / +0.14 / -6% |
| 2013 | 35 / +1.01 / -6% | 17 / +2.51 / +32% | 3 / +0.18 / +1% | - | 9 / +0.07 / +1% | 149 / +0.12 / +3% |
| 2014 | 111 / -0.10 / +1% | 34 / -0.22 / -6% | 7 / -0.13 / -1% | 1 / -1.23 / -1% | 43 / -0.11 / -6% | 389 / -0.03 / +5% |
| 2015 | 8 / +0.31 / +2% | 5 / -0.65 / -3% | 4 / -1.13 / -4% | 1 / +0.74 / +1% | 2 / +0.09 / +0% | 60 / -0.23 / -1% |
| 2016 | 59 / +0.15 / +2% | 41 / -0.21 / -5% | 18 / -0.58 / -5% | 2 / +0.79 / +2% | 25 / +0.06 / -3% | 233 / +0.03 / -4% |
| 2017 | 44 / +0.58 / +6% | 24 / +0.30 / -2% | 12 / -0.22 / -2% | 7 / +0.24 / +2% | 14 / +0.02 / +0% | 162 / +0.19 / +5% |
| 2018 | 55 / +0.66 / +6% | 23 / +0.07 / +3% | 11 / -0.48 / -5% | 3 / +2.74 / +3% | 27 / +0.03 / -0% | 145 / +0.04 / +3% |
| 2019 | 53 / -0.12 / +6% | 32 / -0.19 / +3% | 18 / +0.19 / +4% | 3 / -0.55 / -2% | 21 / -0.31 / -8% | 205 / +0.01 / +1% |
| 2020 | 65 / +0.92 / +26% | 72 / +0.94 / +16% | 5 / +0.16 / +0% | 5 / +0.85 / +4% | 38 / +0.46 / +4% | 270 / +0.59 / -1% |
| 2021 | 90 / +0.49 / +13% | 122 / +0.64 / -6% | 36 / +0.35 / -6% | 14 / +0.17 / +2% | 74 / +0.16 / -1% | 527 / +0.03 / +4% |
| 2022 | 46 / +0.39 / +7% | 30 / -0.11 / +2% | 10 / +0.84 / +5% | 4 / +0.33 / +1% | 29 / +0.18 / +2% | 150 / +0.13 / -0% |
| 2023 | 34 / +0.19 / +4% | 15 / +0.36 / +7% | 13 / +0.42 / -0% | 5 / -0.78 / -4% | 5 / -0.15 / -1% | 121 / -0.06 / +5% |
| 2024 | 87 / +0.33 / +6% | 59 / +0.40 / +10% | 18 / +0.05 / -3% | 5 / +0.36 / +2% | 32 / +0.23 / +4% | 331 / +0.10 / -3% |
| 2025 | 269 / +0.92 / +22% | 318 / +0.84 / +22% | 50 / +0.26 / +23% | 23 / +0.69 / +9% | 149 / +0.68 / +25% | 1031 / +0.45 / +25% |
| 2026 | 160 / -0.33 / -6% | 151 / -0.46 / -3% | 22 / -0.73 / -3% | 7 / -0.08 / -1% | 69 / -0.34 / -2% | 512 / -0.16 / -8% |

## What changed and why
- **Calm Uptrend v4** (`strategies/idx-calm-uptrend-v4.yaml`) = v3 without the 60-session cap. v3's edge sits in the
  trades still open at 60 sessions (+7.15R on 52 design trades) while its close-below-50-day exits average -0.07R. Design
  demo +276% → +286% (inside the demo's ordering noise), holdout +128% → +154%, expectancy up on both, trades almost the
  same, holdout grade D → C. Recommend replacing v3.
- **Turtle Breakout Sweep v2** (no partial at +4R) and **Elliott Wave 3 v10** (no 60-session cap) won on the design set
  and lost to their parents on holdout demo, so both are `status: rejected`. Turtle v2's gap (+41.0% vs +43.6%) is
  inside the noise; the rule was fixed in advance, so v1 stays.
- **Daily ports of the hourly ideas.** With the D-064 soft exit every port was near zero; with a hard 15-session hold the
  gap-down and prior-day-high ports cleared the gates on the design set, but most of that came from 2025 (without 2025:
  Gap-Down about +0.04R, Prior-Day High about +0.07R on the design set). The holdout confirms it: +0.02R and +0.13R, and
  both are F on the holdout batch. Both are `status: rejected`. Their whole-window app grades (B and C) come from an OOS
  that is inside their design set: do not read them.

## What failed
- Removing the 60-session cap on 52-Week v8, Alt v3, Squeeze and Turtle: higher expectancy, lower demo (capital stays
  tied up). Sector gate on v8 and Calm, continuity gate on v8 and Squeeze: lower demo.
- Elliott Wave 3 (v8 and v10): positive 2009-2014, negative 2015-2017 and in 2026; the holdout batch is F, and its app
  grade fell from D (2018 window) to F (whole window). Elliott ABC Pullback v2 loses on the holdout (-0.32R, 54 trades)
  and its app grade fell from C to D. Harmonic PRZ v2: 21 holdout trades in 9 years across 838 stocks, too rare to judge
  and too rare to be useful (Rassam, 2026-11-28: a strategy with few trades is useless).
- Mean reversion on daily bars (RSI-2, 5-session-low sweep) loses, as in every earlier round.

## What survives 17 years
- **52-Week High Hold v8** holds on data no round has seen: 555 trades, +0.35R, PF 1.74, win 41%, demo +70% with a 7.2%
  drawdown (2015-2017 alone +0.23R, PF 1.49), holdout grade C, whole-window grade A. Its `status: rejected` is still
  Rassam's call; the evidence now supports a forward test.
- **Calm Uptrend v4**, **Near-High Squeeze Release** and **Turtle Breakout Sweep** also hold up; Squeeze has the highest
  expectancy (+0.60R) but 24 trades a year. Alt v3 holds up but is below v8 on every window; it is the same family.
- Every surviving strategy is long-trend with a wide stop, and earns in bull bursts (2010, 2012-2013, 2020-2021, 2025)
  and gives back in falling years (2014, 2019, 2026). On the design set two years (2021, 2025) carry most of it
  (52-Week v8: 343 of 424R; the other 500 trades +0.16R).

## Variants and looks counted
- 21 design-set variants this round (table above), 8 data-sensitivity runs (`--no-open`, not variants), 13 holdout
  looks (one per frozen version; the official holdout batch reads the same trades, so it is not a second look), 13
  whole-window batches. Earlier rounds counted 26 to 67 trials ([[Deflated Sharpe Ratio and Backtest Overfitting]]);
  no IDX strategy survived deflation then, and 21 more trials make that harder. Grades are rankings, not proof.
- No variant was chosen after a holdout look. The pre-declared rules were applied as written, including two cases
  where the call was inside the noise (Calm v4 kept, Turtle v2 rejected).

## Open questions for Rassam
1. 52-Week High Hold v8 is `status: rejected` but is the best broad strategy on both windows. Lift it to a forward test?
2. The sector gate on Alt v3 (top 3 of 11 IDX-IC sectors by 126-session return) tripled the design demo (+183% → +512%)
   but kept 31% of the trades (23 a year). The trade rule rejected it before any holdout look. Building it properly needs a
   new DSL function (`sector_rank`) and costs one more holdout look. Worth it?
3. The Tester maps `kind: intraday` to hourly bars, so a daily-bar short-hold strategy has to be filed as swing.

## Caveats
- **Survivorship.** The universe and the breadth table are today's listing (838 stocks; 298 of them have bars in
  2009). Delisted stocks are missing, which flatters long strategies, more so in the early years.
- **Open = close before 2015** (Data checks above): 2009-2014 fills are mostly at the next close. 2015-2017 is the clean
  part of the holdout and has fewer trades (a weak 2015).
- **Demo account noise.** Same-session entries go in ticker order and the 5% open-risk room is often full, so demo
  returns move by about 20-30% on small changes ([[IDX 52-Week High Hold]], v7 and v8 section, D-084). Two calls this round were inside that noise.
- Tick size, auto-rejection limits, suspensions and liquidity are not modelled (as in every IDX batch). The pump
  reviewer's skip list was made today (some lookahead).
- The rebuilt breadth table changes the app's breadth by a few points against the old file (filler fix).
- **The breadth table will shrink back to 2016.** `breadth.ensure` rebuilds it from `breadth.START` (2016-06-01) once it
  is 20 hours old, so a 2009 rerun after that blocks every pre-2016 entry again. Before rerunning this protocol, run
  `scripts/research/idx_round6_harness.py breadth --write`, or set `START` in `src/edgewise/data/breadth.py` to 2009
  (shared code, not changed here). The harness refuses to run when the table starts after 2009.
- Same-day batch reports of one strategy overwrite each other (the file name has no window); each report here was
  copied to a name tagged with its window and its job relinked to it.
- App grades for every scoped strategy now come from the whole-window batch, which replaced the 2018-window batch
  (a rerun of the same strategy, universe, mode and filter replaces the older one). IDX Foreign Accumulation is not
  rerun (foreign-flow data from 2021-11-23, no holdout), so its 2018-window grade stands.
