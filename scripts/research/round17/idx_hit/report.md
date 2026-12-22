# Round 17, IDX hit-rate lab: report (2026-12-22)

## Verdict
**Yes: both frozen rules won more than 65% of their trades in 2020-2026 and made money after costs.** The money still comes from two bull years. Without
2021 and 2025 both rules win 62-65% of trades and lose about 1.3% a trade. A high win rate did not protect the account in 2022, 2024 or 2026.

| Sealed, entries 2020-01 to 2026-12 | A, calm breakout | B, market dip, calm leader |
|---|---|---|
| Win rate (break-even) | **69.2% (54.6%)** | **67.5% (52.4%)** |
| Net a trade, 1x / 2x costs | +6.70% / +5.03% | +7.30% / +5.70% |
| 5th percentile of the mean, by entry day / by month | +3.39 / +1.49 | +1.32 / about 0 |
| Trades a year (all signals / what one account can hold) | 149 / 86 | 63 / 43 |
| Average win / average loss / median trade | +20.9% / -25.2% / +2.4% | +23.0% / -25.4% / +2.4% |
| Account, 1% risk, 3 a sector: a year / Sharpe / worst drawdown | 17.6% / 1.26 / **-26.1%** | 12.5% / 1.03 / -24.8% |
| Account at 2x costs, a year | 12.5% | 10.1% |
| Account with the 5% open-risk cap of `risk.yaml` | 8.5% / 0.97 / -17.1% | 5.2% / 0.70 / -19.0% |
| Control, net a trade (win rate) | random stock, same day: +2.5% (64.1%) | same leaders, random days: +4.9% (66.4%) |
| Frozen pass rule (6 items) | **not passed**: 1 to 5 met, drawdown over 25% | **passes all 6**, narrowly |

I trust A more than B, although B is the one that passes. A rests on 534 entry days, B on 36. 13.5% of random-day draws do as well as B. On the
exchange's own data from 2022-12 (delisted stocks included) A wins 65.6% and nets +3.2% (5th percentile -1.3); B wins 63.2%, nets +1.4%, and -0.2% at 2x.

By entry year: trades, win% (break-even%), net a trade, then the account's calendar year.

| | A | account | B | account |
|---|---|---|---|---|
| 2020 | 73, 78 (57), +8.6 | +13.7 | 38, 87 (48), +20.2 | +10.5 |
| 2021 | 233, 70 (39), +19.0 | +86.6 | 95, 72 (37), +24.4 | +56.3 |
| 2022 | 176, 69 (71), -0.5 | +11.0 | 85, 64 (68), -1.6 | +4.4 |
| 2023 | 43, 60 (67), -2.1 | -10.6 | none | -0.6 |
| 2024 | 162, 69 (69), -0.2 | +0.7 | 117, 61 (71), -2.9 | +4.8 |
| 2025 | 264, 77 (53), +12.1 | +68.4 | 64, 86 (54), +18.3 | +43.2 |
| 2026 | 77, 39 (74), -14.8 | -14.2 | 32, 31 (70), -20.0 | -16.5 |

Same years, same tier, from the first lab: v10 made 35.0% a year with 37.7% wins, drawdown 21.8% (tuned on 2018-26). Holding the tier -0.8%, IHSG -2.7%.

## The rules (FREEZE.md has the exact text and the code hash)
Stocks trading Rp 1 bn a day or more. Gate: IHSG above its 200-day average and the 50-day above the 200-day.
- **A (2 conditions):** close at a new 250-day high; ATR% in the lower two thirds of the stock's own year.
- **B (3 conditions):** first close with IHSG 2% under its 5-day high; stock in the top fifth by 12-month return over volatility; the same ATR condition.
- **Trade:** buy the next open, stop 6 ATR, sell a third at +2.5 ATR, then the rest has its stop at cost, out after 120 sessions.

The stop is far: 26-28% under the entry at the median, against a first target of 11-12%. One trade in twenty lost more than 40%. Size must come from the stop.

## What each point of win rate costs (design 2005-2019, rule A's entry, same stop and time limit)
| Exit | Win (break-even) | Net a trade | at 2x | Account a year | Drawdown |
|---|---|---|---|---|---|
| Nothing sold early | 50.4% (32.2%) | +10.1% | +8.5% | 20.0% | -25.6% |
| All at 6 ATR | 61.5% (52.0%) | +3.5% | +2.0% | 12.9% | -25.0% |
| All at 4 ATR | 68.1% (61.5%) | +2.1% | +0.6% | 10.0% | -22.1% |
| A third at 4 ATR | 69.7% (52.8%) | +6.1% | +4.6% | 16.1% | -23.2% |
| **A third at 2.5 ATR (frozen)** | **75.3% (60.9%)** | **+4.3%** | **+2.8%** | **15.1%** | **-24.0%** |
| Half at 2.5 ATR | 76.6% (64.6%) | +3.6% | +2.1% | 13.4% | -22.4% |
| All at 2.5 ATR | 75.9% (72.8%) | +0.9% | -0.5% | 6.0% | -23.5% |
| Half at 1 ATR | 77.1% (69.5%) | +1.4% | -0.1% | 7.5% | -20.1% |
| All at 1.5 ATR | 81.6% (81.9%) | -0.1% | -1.5% | -0.7% | -50.0% |
| All at 1 ATR | 84.8% (86.3%) | -0.3% | -1.7% | -4.4% | -55.2% |

From 50% to 75% wins costs about 5 points of yearly return, or 0.2 a point. Past about 77% the trade stops making money. An 85% win rate is easy to make and
loses. Rule B's curve has the same shape (out/curve.csv). With v10's own five-condition entry: 40.6% wins and +3.6% as it is, 64.3% and +2.1% sold whole at 4 ATR with
a 5 ATR stop, 72.4% and +2.3% with half sold at 2 ATR (out/r2_1bn.txt).

## Route tree
| Route | Result | Why |
|---|---|---|
| 1 Pullback in a leader | dead: 240 versions, 1 above the floor in both halves and negative at 2x | the bounce is real (+0.6% to +1.7% in 5 sessions after 3 to 4 red days) but a round trip costs 1.4% |
| 2 v10 entry, other exits | alive, led to A | three of v10's five conditions were not needed with these exits: 36 trades a year became 87 |
| 3 Crash in a stock trading Rp 20 bn+ | dead | all 21 cells are negative at 20 sessions in odd quarters; only 2 of 42 exits are above zero there, by 0.2% at most |
| 4 Leaders bought weekly | alive but weaker | 68-72% wins; random tier stocks bought the same day win 69% too. The exit makes the win rate, the entry makes the money |
| 5 Dividend run-up, or buying after the ex-date | set aside, kill rule not strictly met | run-up in 2%+ payers nets +1.8% in both halves with the slow exit, against +0.9% for random stocks with that exit; the quick exit loses; nothing after the ex-date |
| 6 Market dip, buy leaders | alive, became B | same leaders on random days made less in all 200 design draws; the quick rebound exit loses, the later run pays |

## Checks
- Design against sealed: A 75.3% / +4.29% to 69.2% / +6.70%; B 74.8% / +7.59% to 67.5% / +7.30%.
- Chosen on odd quarters, held on even: A 76.2% / +4.1% and 73.9% / +4.5%; B 74.6% / +6.4% and 74.9% / +8.7%.
- 631 versions in versions.csv, 607 before the freeze, 24 for the curve after it (design only). Not in the file: 224 map cells and the route 3, 5 and 6 maps. Best-of-631 luck needs t 3.1; design
  t by entry day is 5.2 (A) and 3.8 (B), sealed 3.0 and 1.9.
- No lookahead: 20 decision days recomputed on cut data, every stock, 0 mismatches. The account and trade simulators agree on every matched trade.
- Concentration, sealed: ten names hold 76% (A) and 98% (B) of the summed gain. Without the ten best entry days A nets +1.1%, B -4.1%. In stocks over Rp 100 bn a day A makes -0.4%.
- Half of B's trades are in stocks A also buys or holds, so the two are not independent. Both together: 68.4% wins, +5.8%, 17.4% a year, drawdown -25.9%.

## Limits
- The sealed years are not clean. Earlier labs read them, and v10, tuned on 2018-26, supplied the new-high and ATR conditions and the gate. They are now spent for A and B.
- Design years hold only stocks that still trade. Most opens before 2015 copy the close, so fills there are a session late, and targets never fill on the entry day.
- The rules break `min_reward_risk: 2.0` in `config/risk.yaml` (the first target is 0.42 of the stop distance). The account does not model the 15% drawdown halt or the daily loss limit.
- Every leg pays a tick, the resting sell too, so 1x is slightly strict. Real queue position and partial fills are not tested.
- The gate has been shut since 2026-03-02 and breadth is 0.19: neither rule would trade today.

## Suggestion to the lead
Paper-test A as an unpassed test and B beside it, judged in R, with the win rate shown next to the break-even rate. Neither replaces v10: v10 earns about twice as much
with half the win rate. If Rassam wants to see wins, A is the price list: about 17 points of yearly return under v10 on 2020-26.

## Files
`scripts/research/round17/idx_hit/`: ROUTES.md, FREEZE.md, versions.csv, sim.py, sig.py, part.py, rule.py, sealed.py, post.py, r1 to r6b, d1 to d4, out/sealed.json, out/sealed_A.parquet,
out/sealed_B.parquet, out/curve.csv.
versions.csv was rewritten once with quoted names (the logger in sim.py leaves commas unquoted; sim.py stays as frozen so the hash still checks).
