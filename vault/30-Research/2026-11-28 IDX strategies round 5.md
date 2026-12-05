---
type: research
market: idx
tags: [research, backtest, idx, grading]
source: claude
updated: 2026-11-28
---
# IDX strategies, round 5: grade rule, "most of them", partial exits, three new combinations

Asked by Rassam on 2026-11-28: every IDX strategy at B or better, filter low-confluence trades, entries that meet
most (not all) conditions, partial take-profits, break-even and trailing stops, better intraday return, new strategies
that combine quant, ICT and classical ideas. Decision: [[Decision Log]] D-093.

## Method
- One frozen window (bars to 2026-11-27, `batch --end 2026-11-28`, cached on disk), All IDX, junk filter on.
- A research harness runs the official engine per stock (same `stock_spec` + `run_backtest` as a batch) and prints
  in-sample figures only. It reproduced the official 52-Week v8 batch exactly (306 OOS trades, +0.564R, demo +156.47%).
- Every choice was made on in-sample trades. Each new version then got one official batch: the out-of-sample look.
  11 looks this round, on top of the earlier rounds (D-075, D-076, D-079, D-084).

## The grade rule (why nothing reached B before)
On IDX 158 of 216 stocks trade once out of sample in a 52-Week batch, so "half the stocks positive" was the win rate
under another name (37% of stocks positive, 33% win rate). It capped every trend strategy at C whatever its edge.
Replaced by two tests of what the rule meant (`backtest/grade.py → clustered`): resample whole stocks 2,000 times
(5th percentile of the pooled expectancy > 0R) and leave out the best 5% of stocks (still > 0R).
[[Market Breadth]] and fat tails still decide: three strategies with all six gates are capped by the second test.

## Partial exits, break-even, trailing (in-sample, `exit.manage` in the engine)
- Trend swings (52-Week, Elliott W3, Calm): every partial cut the demo return; a 1R/2R ladder halved it
  (52-Week v8 +116% → +58%). Their edge is a few +40% winners; selling early sells them. Break-even at 2R costs
  little (−5%). They already trail with a 3 ATR chandelier on the close.
- Hourly: break-even at 1R raised the demo on five of eight (ORB +16% → +27%, PDH +55% → +73%).
- Out of sample none of the managed hourly versions beat its parent (table below).

## "Most, not all" and the confluence floor (in-sample)
Quality filters moved into the confluence list with a two-thirds floor; setup triggers and `breadth(50)` stayed
hard. On swings it doubled the trades and pushed the pooled drawdown past 25%. A higher floor (min_score + 1)
helped Elliott W3, ORB, RSI-2 and VWAP in sample. Out of sample all four did worse than their parents.

## Out-of-sample results (official batches)
| Strategy | Version | OOS trades | OOS R | Demo | Grade | Kept |
|---|---|---|---|---|---|---|
| 52-Week High Hold | v8 (unchanged) | 306 | +0.56 | +156.5% | A | yes |
| 52-Week High Hold Alt | v3 (unchanged) | 241 | +0.64 | +47.7% | A | yes |
| Near-High Squeeze Release (new) | v1 | 234 | +0.35 | +67.5% | C (6/6 gates; −0.003R without the best 9 stocks) | yes |
| Turtle Breakout After Sweep (new) | v1 | 456 | +0.30 | +20.1% | C (drawdown 26.5%) | yes |
| AVWAP Reclaim Momentum (new) | v1 | 701 | +0.04 | +15.8% | F | rejected |
| Elliott Wave 3 | v9 vs v8 | 365 vs 455 | +0.18 vs +0.23 | +35.3% vs +40.7% | F vs D | v8 |
| Gap-Down Reversal | v4 vs v3 | 54 vs 51 | +0.25 vs +0.36 | +5.7% vs +8.9% | C vs C | v3 |
| Opening Range Break | v4 vs v3 | 41 vs 66 | +0.15 vs +0.33 | +1.3% vs +4.5% | D vs C | v3 |
| Prior-Day High Break | v4 vs v3 | 64 vs 62 | +0.12 vs +0.19 | +6.0% vs +3.7% | D vs C | v3 |
| RSI-2 Snapback | v4 vs v3 | 29 vs 93 | +0.08 vs +0.15 | −3.5% | D vs D | v3 |
| Prior-Day Low Sweep | v4 vs v3 | 121 vs 119 | +0.08 vs +0.15 | −7.0% | F vs D | v3 |
| VWAP Reclaim | v4 vs v3 | 106 vs 205 | +0.09 vs +0.16 | −0.6% vs +7.9% | F vs C | v3 |
| ABCD Reversal | v4 vs v3 | 12 vs 4 | −0.47 vs +0.19 | −5.4% | F vs D | v3 |

PDH v4 had the higher demo (+6.0% against +3.7%) but failed one more gate and lost expectancy: not a replacement.

## What this says
- In-sample gains on the hourly set did not survive: 7 of 7 managed or re-floored hourly versions did worse out of
  sample. The hourly test window is seven months of a falling market; 1h history is capped at 720 days by Yahoo.
- The one combination that held is the near-high squeeze (52-week anchoring + volatility release + 12-month momentum
  + breadth). It shares filters and exits with the 52-Week family, so it is not independent evidence.
- Mean reversion (z-score dip in an uptrend with an ICT discount zone) lost money in sample, as before.
- No B was reached by changing a strategy. The two A grades come from the corrected rule on unchanged strategies.
