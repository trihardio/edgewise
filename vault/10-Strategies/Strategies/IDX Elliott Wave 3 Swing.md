---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
yaml: strategies/idx-elliott-wave3-swing-v11.yaml
tags: [strategy, swing, idx, elliott, fibonacci]
source: claude
updated: 2026-11-30
---
# IDX Elliott Wave 3 Swing

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concepts: [[Elliott Wave]], [[Fibonacci Retracement]].
Strategy Tester: grouped under IDX stocks. Long only, daily bars, swing target +20%.

## Hypothesis
Wave 1 is the last confirmed up-leg. Wave 2 pulls back 50% to 78.6% of it and holds. Wave 3 starts when price closes
above the wave-1 high. Wave 3 is usually the longest wave, so it carries the biggest target of the new set (+20%).

## Market fit
IDX stocks on the daily chart. A swing needs a move of 10-15% or more, and wave 3 aims for 20%. That is about 15 times
the 1.3% round-trip cost on IDX ([[IDX]]), so costs do not eat the target. Long only because IDX retail cannot short.
It is meant for the whole exchange ("All IDX" in the tester). The five default symbols are only a starting set.

## Rules (signal on bar close, fill at next open)
- Wave 2 test: `highest(in_fib_zone(0.5, 0.786, 5), 15) > 0`. Within the last 15 bars, price traded into the 50% to
  78.6% retracement zone of the last confirmed up-leg (5-bar pivots).
- Wave 3 trigger: `bos_up(5)`. The close breaks the last confirmed 5-bar swing high.
- Trend filter: `sma(close,50) > sma(close,200)`.
- Score only (does not gate, `min_score: 0`): volume above 1.3x the 20-day average.
- Stop: `close - swing_low(5) + 0.2 * atr(14)`, which puts it 0.2 ATR under the last confirmed 5-bar swing low (the
  wave-2 low).
- Target: +20%. Time stop: 60 sessions. Long only.
- Risk: 1% of equity per trade, position capped at 20% (`config/risk.yaml`).
- Costs: market (fees, slippage, IDX lot of 100 shares).
- Swings are confirmed pivots, so no lookahead. A swing is known 5 bars after it forms.

## Evidence
- [[Elliott Wave]]: no published test shows wave counts predict returns. The vault uses waves to name structure, not as
  a signal. The concept note adds that most Elliott indicators repaint, and that the last pivot is only confirmed after
  price reverses.
- This strategy does not count five waves. It tests two things only: a 50-78.6% pullback, then a break of the last swing
  high.
- [[Fibonacci Retracement]] measured on BTC 4h (2019 to 2026): pullbacks did not stop at 0.618 more often than at nearby
  ratios. 0.5 and 0.786 sat slightly above their neighbours, within noise. The vault reads fib zones as the middle of
  where pullbacks usually end, not as magnets. Any edge has to come from the trigger and a backtest.
- Not measured on IDX stocks.

## Status
Not backtested yet. Run it in the Strategy Tester: IDX stocks tab, All IDX, Swing.

**2026-11-25 update: backtesting.** v2 (`strategies/idx-elliott-wave3-swing-v2.yaml`) is the candidate. It passes 2 of
the 3 pooled gates and misses profit factor by 0.02 (1.28 vs 1.30). v1 fails 2 of 3.

## Changelog
- 2026-11-25 · v2 · one change: a maximum stop distance, `stop_pct < 10` (stop = wave-2 low minus 0.2 ATR, as % of price).
  Why: in the v1 All-IDX batch (job `aefad6cf1033`), stop-outs averaged -16.6% (gaps -23.0%) against the +20% target.
  Winners paid only +1.27R, under `config/risk.yaml → min_reward_risk` 2.0. With stops under 10%, +20% is at least 2R.
- 2026-11-25 · v3 · one change: the 200-day average must be rising, `rising(ma200, 20)`. Tested with the junk filter OFF
  (`filter=none`, as Rassam asked). Why: re-run with the filter off, v2 (job `eafa2ef72360`) passed 5 of 6 gates and failed
  only drawdown (36.4% vs 25%). Its edge sat in 2025 (+0.52R). 2024 (-0.01R) and 2026 (-0.03R) were flat, at a 28-29% win rate.
  Result (job `6aad4a2b0b1f`): expectancy +0.21R → +0.27R, PF 1.31 → 1.40, 2024 -0.01R → +0.17R. Drawdown is still 35.4% (fail).
  Grade C (61.2) vs v2 C (51.7). It is a candidate: it was picked after seeing v2's out-of-sample report.

## Results (All IDX, swing, 1d, from 2018-01-01, OOS = last 30% of each stock)
| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF (OOS) | Avg trade % net | Pooled OOS DD | Gates (pooled) |
|---|---|---|---|---|---|---|---|---|
| v1 | `aefad6cf1033` | 1769 | 49.5 | 0.11 / 0.123 | 1.23 | 1.12 | -89.3% | 1/3 |
| v2 | `191702df7402` | 471 | 35.2 | 0.191 / 0.137 | 1.28 | 1.13 | -38.5% | 2/3 |
| v2, filter off | `eafa2ef72360` | 468 | 35.5 | 0.213 (OOS/IS 1.01) | 1.31 | 1.14 | -36.4% | 5/6 |
| v3, filter off | `6aad4a2b0b1f` | 379 | 36.1 | 0.270 (OOS/IS 1.05) | 1.40 | 1.20 | -35.4% | 5/6 |

## What we learned
- v1's weakness was the payoff, not the entry. The wave-2 low is often 15%+ below the breakout, so a fixed +20% target
  is roughly 1.2R. Capping the stop at 10% raised OOS expectancy from 0.11R to 0.19R and cut the pooled drawdown
  from -89% to -39%.
- In v2, a 2R target would be worse. Only 25 non-target trades ever reached +2R, while the 119 target hits averaged +3.1R.
- Tightening the cap from 10% toward 8% isn't supported. The 8-10% band (about 100 stop-outs against about 60 target hits)
  earns about the same expectancy as tighter stops.
- The edge is concentrated in 2025 (+0.52R). In 2024 (-0.08R) and 2026 (-0.01R) it was flat. It also leans on
  illiquid names: stocks trading ≥ 5 bn a day show -0.01R over 102 trades, and stocks priced under 200 show +0.67R over
  89 trades. Treat both as regime and fill-realism risks.
- The DSL cannot read another symbol, so an IHSG regime filter can't be written yet. A break-even or trailing stop
  also isn't expressible.
- v3 (2026-11-25): a rising 200-day removed the weakest 2024 trades (+0.17R now). It did not fix the drawdown.
  That comes from a 28-trade losing streak: many stocks stop out together in a market-wide drop, which a per-stock filter cannot see.
- With the junk filter off, the edge is in illiquid names. Stocks trading ≥ 5 bn a day: +0.03R over 89 trades (v3).
  Stocks trading < 1 bn a day carry most of the pooled result. Fills at the backtest's 10 bps slippage are unlikely there.
- Rejected for v4, with evidence from v3's trades. A +15% target: only 9 of 222 stop-outs reached +2R first, while 97
  target hits would each lose about 5%. A minimum stop distance: in v2, 29 stop-outs on stops under ~4% cost about 36R,
  but 10 target hits on tight stops paid about 81R.

## Ideas to refine
Change one thing at a time.
- Target: try +15% against +20%. A lower target banks more winners inside 60 sessions.
- Pivot size `n` in `in_fib_zone` and `bos_up` (5 now). A larger `n` gives fewer, cleaner legs.
- Pullback zone: 0.5-0.786 now. Try the narrower 0.618-0.786.
- Volume score: make `rvol(20) > 1.3` a gate instead of a score.

## v4 tried and not kept (2026-11-26, D-072)
One change from Elliott's own guideline that wave 3 is the strongest wave: the breakout bar's range must be more than
1.2x the 14-bar average (`range_norm(14) > 1.2`). LQ45, daily, costs in:

| Version | In-sample trades | In-sample expectancy | Out-of-sample trades | Out-of-sample expectancy | Stocks positive |
|---|---|---|---|---|---|
| v3 | 75 | −0.04R | 31 | −0.16R | 5 of 18 |
| v4 | 51 | +0.31R | 19 | −0.34R | 4 of 14 |

v4 looked better in-sample and was worse out of sample: the in-sample gain was noise on 51 trades. Rejected
(`strategies/idx-elliott-wave3-swing-v4.yaml`, status rejected). On LQ45 neither version has an edge; v3's C grade
comes from the All IDX run, carried by a few stocks.

## v5 (2026-11-26): thrust rule removed, replaces v4
- 2026-11-26 · v5 · one change: `range_norm(14) > 1.2` removed (v5 = v3's rules). Learned from batches `eb74f5b71341`
  (All IDX) and `d8e6d1a639ab` (LQ45), both `filter=clean`. In both, v4 fell apart out of sample (+0.17R → -0.03R;
  +0.31R → -0.34R). v4 was archived (`data/cache/strategy-trash/idx-elliott-wave3-swing-v4-20261126-045313.yaml`).
  v5 passes more gates on All IDX (2 vs 1). On LQ45 it passes fewer (1 vs 2), but both LQ45 samples are thin (32 and 18 trades).

| Version | Universe | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled OOS DD | 2x costs R | Gates |
|---|---|---|---|---|---|---|---|---|---|
| v4 | All IDX | `e7c4d0468378` | 124 | 29.8 | -0.055 / 0.171 | 0.92 | 31.6% | -0.014 | 1/6 |
| v5 | All IDX | `09113b9ee5ac` | 190 | 33.2 | 0.122 / 0.060 | 1.17 | 33.8% | -0.024 | 2/6 |
| v4 | LQ45 | `afcfef04c87d` | 18 | n/a | -0.298 | 0.54 | n/a | n/a | 2/6 |
| v5 | LQ45 | `ab1fd3721e1a` | 32 | n/a | -0.183 | 0.73 | n/a | -0.04 | 1/6 |

What we learned (v5):
- The thrust filter cut trades and the out-of-sample result. Taking it out raised All IDX OOS expectancy from -0.05R to +0.12R.
- v5's OOS/IS ratio of 2.03 passes only because in-sample is weak (+0.06R). That is not a sign of strength.
- The edge is still one year: 2025 +0.45R (72 trades); 2024 -0.18R (59); 2026 +0.02R (59). Liquid names (≥ 5 bn a day)
  are -0.09R over 85 trades. Stop-outs: 119 of 190 OOS trades, -1.08R each. Target hits: 46 at +3.10R.
- In v4's pooled trades, 19 of about 71 stop-outs had been +1R first. A break-even stop could save some of them, but the DSL can't express one.
- Do not trade it. Failed gates: PF 1.17 (needs 1.3), expectancy 0.12R (needs 0.15), drawdown 33.8% (max 25), and 2x costs at -0.02R.

## v6 tried and not kept (2026-11-26, D-075)
- 2026-11-26 · v6 · one change: four trend-strength checks join the volume one, at least 3 of 5 must hold (`min_score`
  0 → 3): 200-day up 3.5% in 20 sessions, close 20% above the 200-day, 120-day gain over 30%, breakout bar over 1.4 ATR.
  Asked by Rassam: drop trades with only 1-2 confluences matched.
- Result (All IDX, junk filter on): worse than v5, so v5 stays the current file and v6 was archived.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | Demo account | 2x costs R | Gates |
|---|---|---|---|---|---|---|---|---|---|---|
| v5 | `09113b9ee5ac` | 190 | 33.2 | 0.122 / 0.060 | 1.17 | 33.8% | +21.0% | +3.0% | -0.024 | 2/6 |
| v6 | `26788bdf75b9` | 51 | 23.5 | 0.098 / 0.425 | 1.12 | 14.0% | +2.8% | -11.6% | 0.179 | 2/6 |

What we learned (v6):
- The floor fitted in-sample (+0.43R on 71 trades) and gave +0.10R out of sample: the entry has no edge to concentrate.
- v6 grades D only because 51 trades fail the trade-count gate ("iterate" instead of "reject"). Not an improvement.
- Two confluence sets were tried (own in-sample picks: +0.04R OOS as a filter estimate; the shared trend set: this run).
  Three out-of-sample looks are used up for this idea. Details: [[2026-11-26 IDX strategy refit, confluence floor]].

## v7 (2026-11-26): re-concept for IDX (D-076)
- 2026-11-26 · v7 · the trigger is kept; around it: breadth gate (over 50%), at least 3 of 5 strength checks, 3 ATR stop, no target, exit on a close under the 50-day average; `stop_pct < 10`, `ma50 > ma200` and `rising(ma200, 20)` dropped. Why: [[2026-11-26 Why known setups fail on IDX]]
  (the market's breadth decides whether a long entry pays; tight stops and fixed targets sell IDX's few large winners).
- v1 archived (Tester archive, restorable). All IDX (838 stocks), swing, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v5 | `09113b9ee5ac` | 190 | 33.2 | 0.122 / 0.060 | 1.17 | 33.8% | +21.0% | +19.4% | +3.0% | -0.024 | 2/6 | F |
| v7 | `fe0edd00e3c4` | 477 | 24.9 | 0.215 / 0.465 | 1.37 | 45.9% | +114.8% | +105.9% | +25.0% | 0.270 | 4/6 | D |

What we learned (v7):
- Demo account +3.0% → +25.0% (drawdown 16.3% → 8.1%); out-of-sample expectancy 0.122R → 0.215R on 190 → 477 trades; grade F → D.
- Failed gates now: max_drawdown_pct, min_oos_to_is_ratio. By entry year: 2024 -0.10R (41), 2025 0.51R (301), 2026 -0.35R (135).
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.

## v8 (2026-11-26): round 3 (D-079)
- 2026-11-26 · v8 · the exit is the 52-Week family's: 4 ATR(22) under the 22-session high close, or a close under the 100-day average (was a close under the 50-day). Entry rules and confluences otherwise as v7. Evidence and the conditions that did
  not hold: [[2026-11-26 Why known setups fail on IDX]], section "Round 3".
- v8 replaces v7 (v7 in the Tester archive). All IDX (838 stocks), swing, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | Demo DD | 2x costs R | Stocks positive | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v7 | `fe0edd00e3c4` | 477 | 24.9 | 0.215 / 0.465 | 1.37 | 45.9% | +114.8% | +105.9% | +25.0% | 8.1% | 0.270 | 29.4% | 4/6 | D |
| v8 | `37ce3204d1e1` | 459 | 28.5 | 0.262 / 0.505 | 1.42 | 31.8% | +163.7% | +156.8% | +34.4% | 5.5% | 0.320 | 33.8% | 5/6 | C |

What we learned (v8):
- Demo account +25.0% → +34.4% (drawdown 8.1% → 5.5%); out-of-sample expectancy 0.215R → 0.262R on 477 → 459 trades; win rate 24.9% → 28.5%; grade D → C.
- Failed gates: max_drawdown_pct. Stocks with a positive result: 33.8% (the cap at C lifts at 50% with a positive median stock).
- Candidate only: found in-sample by a research agent, looked at out of sample at most twice, then run once as an official batch. No forward test yet.

## Round 6: long window and a clean holdout (2026-11-28)
Source: [[2026-11-28 IDX strategies round 6, long window]]. v8 on the 2009-2017 holdout: 309 trades, +0.25R, demo +47.7%, but all of it from 2009-2014
(fills at the next close there: Yahoo's open is a copy of the close); 2015-2017 alone 70 trades at -0.12R. Holdout batch
F; the whole-window batch (now the app grade) is F as well (was D on the 2018 window).

v10 (`strategies/idx-elliott-wave3-swing-v10.yaml`, no 60-session cap) won on the design set (demo +57% → +67%) and lost
on the holdout (+47.7% → +39.9%, 2015-2017 -0.07R): `status: rejected`. Recommendation: retire the strategy or keep it as
an F watch; no version holds up on the clean years.

## v11 (2026-11-30): grade C

`strategies/idx-elliott-wave3-swing-v11.yaml` has v10's wave pattern, confluences and exits. It drops the market-breadth
gate and adds trend and calm filters: the price and the 50-day average above a rising 200-day average, a 12-month gain
over 40%, and ATR% in the lower half of its last 250 days. It was found by a search of about 41,000 versions of several IDX
strategies on entries from 2015 to 2023, and its rules were frozen before its one look at 2024-26.
Full results: [[2026-11-30 Crypto strategies round 4, fewer stop-outs]], part D.

| | v11 | v10 (rejected) |
|---|---|---|
| **Look at 2024-01 to 2026-11:** grade, trades a year | C, 78.4 | C, 181.2 |
| Win rate (break-even) | 28.5% (15.3%) | 26.8% (18.0%) |
| Average (2x costs) | +0.721R (+0.658R) | +0.411R (+0.365R) |
| Demo account, drawdown | **+113.7%**, 9.6% | +31.4%, 6.4% |
| **App batch, 2009-2026, all IDX, last 30% out of sample:** grade (score) | **C (76.2)** | C (44.8) |
| Out-of-sample average, trades | +0.60R, 251 | +0.27R, 477 |
| Gates | 6 of 6 | drawdown fails (48.1%, the limit is 25%) |

**Why not a B:** it depends on a few stocks. Without its 9 best ones, the app batch's out-of-sample average is -0.17R. Over
2024-26, it makes -0.01R without its 3 best stocks and 3 best months, and it lost 0.09R a trade in 2026. It wins about
28% of its trades, well below Rassam's 60% target (2026-11-30).

**What is not clean:** v10 was tuned on 2018-26, so neither test is on unseen data. The batch's out-of-sample part also
includes years used to choose v11 (2019-23). v10 failed its separate 2009-2017 test, and v11 has had no such test: those
years are only in the batch's in-sample part, where many 2010-14 bars have an open equal to their close. The list holds
only companies listed today. A forward test decides.

## Round 12 (2026-12-10): no rule change
Measured in [[2026-12-10 IDX strategies round 12]] (tables: [[2026-12-10 IDX round 12 meta-labeling, exits and new families]]).
- **Managed exits** (entries 2018-2026, beside the plain version): none kept. A third off at +1R with break-even raises
  the win rate from 29.7% to 46.3% (break-even 31.1%) but cuts the trade from +0.757R to +0.387R and
  the demo account from 692.04% to 137.77%. A 20-session soft time stop: 41.4% wins, +0.447R, demo 363.01%.
- **One IDX tick of slippage a side** instead of 10 bps (median tick 57.4 bps of price), entries 2018-2026:
  +0.749R becomes +0.660R, win 29.5% becomes 28.1%, demo 692.52% becomes
  584.51%; whole-window gates still pass with ticks. Only stocks the live scan lists (Rp 1 bn a day):
  397 trades, +0.612R with ticks.
- **Meta-model filter** (walk-forward 2013-2026, failed overall): here +0.771R on 609 trades against
  +1.121R on the 282 it would take; demo 1517.66% against 990.68%. Not wired.
- **Entries in 2026** (closed by 2026-11-27): 77 trades, 13.0% wins, -0.094R a trade.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/idx-elliott-wave3-swing-v10.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[Market Breadth]]
- `strategies/idx-elliott-wave3-swing-v11.yaml`: [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[Volatility Estimators]]
