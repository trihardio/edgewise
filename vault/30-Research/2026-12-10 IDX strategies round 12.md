---
type: research
market: idx
tags: [research, backtest, idx, round-12, meta-labeling, exits, earnings-drift, cross-section]
source: claude
updated: 2026-12-10
---
# IDX strategies, round 12: meta-labeling, managed exits and two new families (2026-12-10)

Asked by Rassam on 2026-12-10 (overnight, through the lead, workstream W2): "improve all strategies and make all of them
profitable with high win rate. look at all positions, all profits and losses, look at chart move and confluences and
use knowledge to strengthen and make the trades a lot better" and "i want it to have a lot and huge changes from
previous models". The IDX paper account has one open trade and no closed one, so "all positions" here means every
backtest trade of the six alive IDX daily strategies (5,490 closed trades, 2010-2026). Paper only. Nothing here is a
proven edge. Tables: [[2026-12-10 IDX round 12 meta-labeling, exits and new families]]. Rules fixed before any
result: `scripts/research/idx_round12/PREREG.md`.

## Verdict
- **No version passed its pre-registered rule, so no strategy file changes.** v10 and Alt v4 keep the forward test
  (D-165); the others keep their status.
- **Meta-labeling (the new model) fails.** Walk-forward 2013-2026, 4,436 trades: the model's top 60% average +0.600R
  and win 39.0%, against +0.535R and 35.2% for all; but total R falls 30% (P4) and the bootstrap of the gain includes
  zero (5th percentile -0.018R). The module stays (`src/edgewise/quant/metalabel.py`, market-agnostic); no model file
  is wired into the scan.
- **Managed exits fail on all six** (36 versions). A third off at +1R with break-even lifts the win rate to 46-54% on
  every strategy but halves the trade and the account (v10: 37.0% → 54.2% wins, +0.634R → +0.384R, demo +459% →
  +226%, entries 2018-2026). No holdout look was due.
- **New family N1, a weekly book ranked by a learned score: fails** (Sharpe 0.80, drawdown 34.8%; with the breadth
  gate Sharpe 0.86 and a negative excess in 2019-2026). It did beat the equal-weight universe by 5.2 points a year.
- **New family N2, drift after the earnings-announcement return (first IDX test, idx.id filing dates): fails its
  holdout gate narrowly.** Held-out 2024-2026: 535 trades, +0.148R, profit factor 1.23 (gate 0.15R and 1.3), against
  a control of -0.004R. With one tick of slippage +0.081R. A real but small effect, not a strategy.
- **"High win rate and profitable" was not found together.** These strategies break even at 14-28% wins; their edge
  is the 15% of trades that run past +4R (+4,619R, more than the whole book's +2,944R). Every rule tried that lifts
  the win rate cuts those runners.
- **2026 is a losing year for all six.** Entries in 2026 closed by 2026-11-27: 12-28% wins and -0.09R to -0.60R a
  trade on every strategy (the strategy notes give each).

## What was spent, and how the round worked around it
Every IDX daily rule was tuned on 2018-2026 and looked at on 2009-2017 (2015-2017 three more times), so every cached
year is spent for the existing rules. What could still be measured honestly is the difference a new, fixed layer makes
when the layer never saw the year it is judged on: the meta-model by walk-forward only, the two new families on years
that are new to them (N1 one walk-forward run, N2 a design set and one holdout look), the exits by the round 6 rule
with a holdout look only for kept versions. Survivorship (today's listing) and the pre-2015 open field (a copy of the
close) are as in round 6. The breadth table on disk (rebuilt 2026-12-09) has no `above50` reading on up to 30% of
the sessions of a year in 2009-2018 (none missing in 2014, 2015 or from 2019), so the two strategies gated on `breadth(50)` (Squeeze, Turtle) cannot enter on those days; the trade
counts of v10 (967), Alt v4 (804) and Calm v5 (890) match rounds 8-9 within 2.

## 1. Anatomy: what makes a winner (descriptive, all 5,490 trades)
- **The book lives on its runners.** Winners average +2.83R over a median 47 sessions; losers -0.79R over 11. Trades
  that never reach +0.5R (34%) lose -1,615R; the 844 that reach +4R make +4,619R. Time-stop exits average +3.35R.
  1,100 trades end within 5 sessions at -0.83R.
- **Momentum strength separates, the scan's confirmations do not.** 12-month return of 100% or more: +0.779R (2,254
  trades) against +0.288R for 0-30%. A top-fifth sector by 126-session return: +0.766R against +0.275R for the bottom
  fifth (round 8's sector gate still failed its 2015-2017 look, D-164). At the 250-session high: +0.568R, more than
  15% below it: +0.393R. Three chart confirmations: +0.594R; five or six: +0.494R. "At a level" (OB, FVG, demand,
  support, golden zone) is worse with than without (+0.451R against +0.641R), and so is "structure" (+0.449R against
  +0.575R). More confluence flags do not mean a better trade here.
- **Regime:** IHSG above its 200-day: +0.569R (4,748); below: +0.327R (742). Breadth does not order the trades: under
  35% +0.551R, 65% or more +0.427R.
- **Liquidity:** the most liquid stocks (Rp 20 bn a day or more) make the least, +0.300R. 1,010 backtest trades (18%)
  are in stocks trading under Rp 1 bn a day, which the live scan never lists; on the stocks it does list (entries
  2018-2026) every strategy still passes the whole-window gates with one tick of slippage.
- **Triple-barrier label against the result:** 1,061 of 2,008 winners hit +2R before the stop within 20 sessions and
  942 touched neither in 20 sessions (the slow ones); 1,947 of 3,482 losers hit the stop first.

## 2. Meta-labeling (new model, built for this round)
- **Built:** `src/edgewise/quant/metalabel.py`: triple-barrier and strategy-exit labels, purged and embargoed k-fold
  and walk-forward splits, an L2 logistic regression by Newton steps (numpy), calibration and Brier, the JSON model
  file (format in the module docstring), causal features at the signal bar (`bar_features`, `sector_ranks`) and
  `apply_at_entry`. Seven tests (`tests/test_metalabel.py`), one plants a future change and checks the features at
  the bar before it do not move.
- **Test:** the six strategies pooled, 23 features plus the strategy, the penalty chosen inside each training window
  by purged 5-fold cross-validation, take the top 60% by the training window's out-of-fold quantile.
- **Result:** P2, P3, P5, P6, P7 pass; P1 (bootstrap) and P4 (total R) fail. By period the gain is +0.002R (2013-2017),
  +0.144R (2018-2021), +0.151R (2022-2026). Per strategy the filter raises the average trade on five of six but lowers
  the demo account on three (v10 +568% → +427%, Calm v5 +824% → +146%, Elliott W3 +1,518% → +991%). The penalty chosen was always 100 or
  1,000: little survives regularisation. On the whole sample, the strongest standardised weights are the strategy
  itself, IHSG's 20-session return (+), closeness to the 52-week high (+), a 5-session run-up (-), the volume flag (+)
  and a weak sector (-).

## 3. Managed exits (asked twice before, D-119; done here on every IDX strategy)
X1 a third off at +1R and break-even; X2 half off at +2R and break-even at +1R; X3 SL+ ladder; X4 early take-profit
(RSI(14) above 80 at +2R or more); X5 soft time stop at 20 sessions; X6 a 15% take-profit. Kept by the round 6 rule:
none of 36. The 15% take-profit makes 32-51% of trades reach +10% (Rassam's swing target) but leaves +0.08R to
+0.13R a trade. The soft time stop is the least bad (Squeeze and Turtle: more account, less per trade).

## 4. One tick of slippage (the lead's request, 2026-12-10)
The engine charges 10 bps a side on IDX; a tick is a median 48-61 bps of price at these entries. Repriced with one
tick a side, entries 2018-2026 lose 0.08-0.09R a trade (v10 +0.632R → +0.549R, Alt v4 +0.982R → +0.894R, Calm v5
+0.563R → +0.476R, Elliott W3 +0.749R → +0.660R, Squeeze +0.409R → +0.318R, Turtle +0.392R → +0.301R). Five of six
still pass the whole-window gates; Turtle fails on drawdown with either cost. No round 12 finalist exists to reprice.

## 5. New families (checked against the ledgers first)
- **N1, weekly top-10 book by a ridge score** on 14 ranked features, refitted each January, sold below rank 30,
  costs on every trade: CAGR 11.9% against 6.7% for the equal-weight universe, Sharpe 0.80, drawdown 34.8%; 758
  trades, 45.4% wins, +2.25% a trade. With the breadth gate: CAGR 8.9%, drawdown 19.5%, Sharpe 0.86. Both fail. The
  learned weights favour closeness to the 52-week high and penalise distance above the 50-day average.
- **N2, earnings-announcement drift:** 23,470 filings fetched from `www.idx.id` (reports from 2019; earlier years
  return none). Design 2019-07 to 2023: one of nine cells passes (3% beat, 60 sessions: 690 trades, +0.175R, PF 1.32,
  +2.28% a trade against +0.62% for the control). Holdout 2024-01 to 2026-11, one look: +0.148R, PF 1.23. Fails by
  0.002R and 0.07 PF; with ticks it is half that.
- **Not run, with the reason:** dividend run-up (round 8 scout, under the swing target), index inclusion (no free
  history), forced-selling rebounds (losers keep losing on IDX: [[2026-11-27 Quant anomalies on IDX]],
  [[2026-11-26 Four new IDX ideas, event study]]).

## Choices made while Rassam slept (recommended option, change if he asks)
- Foreign Accumulation and the eight hourly strategies left out of the meta-model (no history before 2021-11; hourly
  data spent, D-093).
- Fundamentals flags left out of every model (not point-in-time; aid only, D-092, D-159).
- The breadth table was used as it is on disk, not rebuilt (another tab owns it); its gaps are stated above.
- No model file and no scan change, because the meta-model failed the rule written before the run.

## Not tested
A meta-model as a position sizer (only the filter was pre-registered); exits on the intraday strategies; N2 with a
real earnings surprise (no point-in-time consensus); N1 with lot rounding; fills at a locked lower limit; delisted
stocks.

## Files
`scripts/research/idx_round12/` (PREREG, collect, anatomy, meta, exits, ticks, xsbook, ear, report; specs/ holds the
36 exit versions); results in `data/results/research/idx_round12/`.

## Related
[[Triple Barrier and Meta-Labeling]] · [[Earnings Surprise and Drift]] · [[2026-12-05 IDX strategies round 7, trade anatomy]]
· [[2026-12-05 Strategies round 8, new sources and structure]] · [[2026-12-05 Quant concepts round 9]] · [[IDX 52-Week High Hold]]
· [[IDX 52-Week High Hold Alt]] · [[IDX Calm Uptrend]] · [[IDX Elliott Wave 3 Swing]] · [[IDX Near-High Squeeze Release]]
· [[IDX Turtle Breakout Sweep]]
