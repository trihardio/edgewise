# picks_coins: working notes

## Plan (24 December 2026, 15:20)
1. Score the coin picks as given: journal (22 crypto picks from ONE scan on 23 Nov), the crypto bot's paper trades (read only),
   and a replay of the swing screener (Donchian, Squeeze, Crash Rebound, Listing Decay) with its own trade grade.
   Intraday strategy was already replayed in round 15 (122,052 trades, -0.10R / -0.14R); every-coin limit plans in
   `vault/30-Research/2026-12-05 Bot level-limit plans, 2020-2026 backtest.md` (707,093 intraday, 73,814 swing plans: no edge).
2. Rank coins by the scores of Flow Book v2, Big Money Lean, Winner Picker, funding, minus the do-not-hold list.
   Weights come from `round21/vetoes/coin_books.py` BOOKS loaders; ban flags from `round21/review_vetoes/data/flags.pkl`.
3. Do chart patterns add anything on top of the score?
4. Stops and targets from measured ranges (`src/lemma/brief/horizons.py`) against the present ones.
5. Deliver `coin_rank.py` (ranking) and the honest chance for each grade.

## Found so far
- `brief/crypto.py` gives no coin picks: only a bull/bear verdict for BTC and alts. The coin picks he sees are the Screener's rows
  and its limit plans.
- Latest scans: swing 29 rows (2 fired), intraday 21 rows; every row is D or F because the strategies are retired.
- 284 crypto trades the bot really took from the screener (28 Nov to 20 Dec 2026, 18 days): strategy setups -0.29R (35 long) and -0.48R (30 short);
  level-limit plans -0.07R (117 long) and +0.28R (102 short, 12 days). Grade D rows -0.33R (68 trades, 15 days). `a1_given.py`.
- Store built: `b1_panel.py` (872 perps, dead ones cut at their last trade; December for the 420 most traded). Same closes as the round 19 reviewer's panel.
- Scores built: `b3_scores.py`. First rank test `c2_ic.py`: 7-day rank correlation: buying against open interest 7.1% (t 7.8), Flow 4.9% (t 7.1),
  taker 3.7%, funding 4.4%, Winner Picker 3.5%, low volatility 9.5% (but no better average: wild coins have the big winners). Lean: best minus worst tenth +2.0% a week.
- TRAP confirmed: merely HAVING a long/short file ranks +1.7% (t 4.5) at 7 days, 3.5% in 2024 and 2026. Use the top 100 of the month before (causal) for those facts.
- `c3_books.py`, `c4_chain.py` (342 versions: 19 score mixes x top 100/200 x 5/10/20 coins a side x 3/7/14 days, real unit-held shorts, real costs, memecoins 1%):
  yearly chooser 47.6% a year, Sharpe 1.66, worst fall 29% (2022 35, 2023 18, 2024 -3, 2025 100, 2026 124); all versions averaged 35.6%, 1.56, 20.6%.
  Best mix: Flow score of today + weight Flow Book v2 wants ("flow+floww"): 1.89 on average of its 18 versions. Adding Lean or Winner Picker does not help; adding
  low volatility hurts; Winner Picker's bottom as shorts goes bankrupt (coins that jump).
- `c5_robust.py` on flow+floww, top 200, 10 a side, 7 days (2022 on): 74.7% a year, Sharpe 2.06, fall 29%; 2x costs 56.1%; a day late 69.5%; without its 10 best coins 43.4%;
  causal top 100 only 62.9% (1.81); taker flow alone 56.8% (1.54). Coins with a file minus market only +1.6% a year, so the has-a-file trap is small here.
  LEGS: long picks alone -1.3% a year (2022 -76%, 2025 -42%); short picks alone 67.6% but -54% in 2023 and a 79% fall. Against the market: longs +18% (0.85), shorts +45% (2.35).
  So a coin pick is only worth following in pairs (long the best, short the worst) or hedged.
- Sameness: same bet as Flow Book v2 (weekly correlation 0.71, daily 0.50).
- `g1_grades.py` HONEST CHANCE per grade (2022 to Dec 2026, 1,808 days, about 260 separate weeks, 7-day hold, all costs): best 3% of coins as a long beats the median coin
  56% of the time and makes money 47%; as a short 56% and 57%; the average long +1.0% a week (t 1.3), short +1.6% (t 2.6). Outside the best 6% the edge is gone (51%).
  By year long A beat the median 57/52/59/56/52%, short A 58/57/55/53/58%. What was told each January was off by 0 to 5 points.
- `s1_stack.py` (18 fits of 20 facts, refitted each January): a fit for "beats the median coin" lifts the hit rate from 56 to 60.7% and LOSES 23 to 100% of the money (it shorts wild coins,
  one of which jumps). Fits for the average return: 8 to 34% a year, Sharpe 0.4 to 0.9: worse than plain flow+floww. ACCURACY UP, MONEY DOWN. Keep flow+floww.
- `a2_replay.py`: screener conditions, chart checks and patterns of every coin and day in data/pat_0..3.npz.
- `p1_patterns.py`: 48 patterns, screener strategies and chart checks x 3 and 7 days = 96 tests against same-day coins of the same rank: 0 pass the luck bar (|t| 3.4). Buying RSI under 30
  is -1.0% a week worse than its peers (t -2.3), shorting RSI over 70 -2.8% (t -2.0). Best on top of the ranking: squeeze breakout fired +2.8% (t 2.0), too few to believe.
- `a3_rows.py` SCREENER SWING ROWS AS SHOWN, 2022 to 2026: 32,870 picks on 1,646 days, own stop (22% away) and 2R target, 30 days: target hit 24%, stop 50%, won 35%,
  -0.05R and -1.7% a pick (2022 -0.24R, 2023 +0.21, 2024 -0.03, 2025 -0.16, 2026 -0.04). Same-day random coin with the same stop: -0.08R. The screener's score does not sort them:
  under 45 points -0.065R, over 65 points -0.026R.
- `r1_ranges.py` (18 stop/target plans on the best and worst 5%, 25,294 picks 2022 on, pairs long+short): no stop 7 days +1.06% a slice (yearly Sharpe 1.56); the present plans are worse:
  3 ATR/2R/30 d 1.06, 2.5 ATR/2R 0.86, 1 ATR/3R (limit-plan style) 0.62, 1.5 ATR/2R 0.84. Measured-range plans: stop where 1 week in 20 reaches 1.41 (worst slice -21% instead of -30%),
  no stop but a target where 1 week in 20 reaches 1.80. The ranges are honest: a level told as "1 week in 10" was touched 8.8% / 6.7% of the time.
  Close targets lift the hit rate to 56-65% and cut the money by half or more: trap.
- Next: `f1_book.py` = the pick book with stops, targets, sizes chosen each January (432 versions), daily returns for same.py.
- `f1_book.py` + `f2_chain.py` (432 books: 6 scores x stop none/1-in-20/1-in-50 weeks x target none/1-in-10/1-in-20 weeks x 7/14 days x 5/10 coins a side x equal/range size; checked against
  sim.py: 80.8 vs 80.9% a year, correlation 0.9999). YEARLY CHOOSER 2022 to 20 Dec 2026, 1x, all costs: best 10 averaged 71.1% a year, Sharpe 2.26, worst fall 23%
  (37, 51, 67, 138, 77%); best 1 63.8%, 2.03, 18%; all 432 averaged 72.6%, 2.33. Knobs: target at the 1-in-20-week level +0.36 Sharpe; stops cost 0.01 to 0.06 but cut the worst day;
  sizing by range halves the fall (28 to 14%) at the same Sharpe. Ban list on longs always on.
- Caution: the Flow score's four groups were chosen in round 19 with these years in view (its reviewer expects 25 to 30% a year from Flow Book v2, not the tested 43.5%). Same haircut here.
- `y1_bybit.py` BYBIT-ONLY COINS: 36 to 44 liquid ones a day in 2024-25, only 7 in 2026. Cheap funding ranks them (+9.2%, t 5.7, 678 days), but there are too few to pick from now: show no grade.
- `f3_stress.py` THE RULE (flow+floww, top 200, 10 a side, 7 days, stop 1-in-50 weeks, target 1-in-20 weeks, size by range, ban list on longs): 65.5% a year, Sharpe 2.38, worst fall 13%, 2022-26:
  59, 53, 63, 108, 48%; 2x costs 48.2%; one day late 62.3%; two 56.2%; causal top 100 57.4%; no memecoins 64.0%; only coins over $20M a day 66.1%; without its 10 best coins 43.3%.
  Green days 56%, weeks 64%, months 80%; worst day -5.0, week -8.5, month -7.3%. 1 to 20 December 2026: -1.0%.
- Next: `b5_blind.py` = the same book with the facts and their signs picked each January from the past out of a menu with distractors (the honest version of the score).
- FAULT in the app: `src/lemma/screener/learn.py _walk` scores a pick from the CLOSE of the signal bar (plan.entry), not from the price when the scan ran. The one crypto scan in the journal ran at 19:46
  on a 4-hour bar that closed at 16:00: ZEC plan 859.67, market 803.57; PROM 6.702 against 4.871. The journal credits +0.81R a pick (19 resolved); from the next hour's price, after costs, about +0.2R.
- `f3_stress.py`: Flow Book v2 on the same days 43.0% a year, Sharpe 2.50, fall 9.8%; picks 2.42 -> the same bet, bigger, not better per unit of risk. Alpha over Flow 22.9% a year (t 3.2), beta 0.83.
  60 random twins (another coin's score for good): mean -6.0% a year, best +7.8%.
- `g2_plan.py`: per grade with the printed plan. Paper trades really given, by our rank the day before: rank against the trade -0.32R (58), middle -0.06R (31), rank with the trade +0.10R (34).
  Best 5 a side as a basket: 59% of weeks green, +1.36% a week average, 1 week in 20 at -7.5%.
- `b5_blind.py` THE HONEST SCORE (facts and signs picked each January from 36 raw facts by what they earned before; 10 choosers): averaged 32.1% a year, Sharpe 1.26, fall 22%, 2022-26: 1, 22, 56, 64, 26%.
  Singles 0 to 54% a year. It picks the same facts by itself (funding, taker flow, buying against open interest). So the 65% of the fixed Flow score is about half hindsight: plan on about 30%.
- `b6_family.py` BLIND BY FAMILY (8 families of facts by meaning, one vote each, facts, signs and families admitted each January from past results only, bars 0.5/1/1.5, with and without 14-day memory):
  six versions 64 to 68% a year, Sharpe 1.8 to 1.95; averaged 66.1%, 2.00, fall 24% (2022-26: 10, 25, 88, 138, 102). All 16 blind versions averaged = MAIN NUMBER: 44.4% a year, Sharpe 1.63, fall 21%
  (5, 23, 67, 90, 51%). Highest weekly correlation with any book 0.61: not the same bet as Flow Book v2.
- Deliverable rank = family score, bar 1, today + 14 days (data/blind_score.npy). Next: stress it, grade chances from it, one more try with Lean and the learned scores as families, then report.
- `f4_final.py` delivered ranking (blind family score): 68.4% a year, Sharpe 1.93, fall 29%; 2x costs 47.3%; a day late 64.0%; causal top 100 41.7% (1.40); no memecoins 62.4%; without its 10 best coins 46.1%;
  without 2025 54.5%; no shorts whose stop is over 100% away 63.3% (2.01, worst day -7 instead of -11); 60 random twins: best +9.0% a year. 1 to 20 December 2026: -3.4% (16 versions averaged -2.0%).
- !! `b8_trap.py` THE HAS-A-FILE TRAP IS NOT SMALL. Blind family ranking: facts every coin has (no open interest, no long/short) 25.5% a year, Sharpe 1.03; only coins WITH files 71.8% (2.00); only coins WITHOUT 8.2%;
  causal top 100 41.7% (1.40). 86-96% of the picks are coins with files (64% of all). A file exists when a coin is or is about to be in the top 100, i.e. about to move a lot. So 44%, 65% and 68% above are flattered.
  To do: coverage of files inside the causal top 100, a full set of open interest without that choice, clean numbers.
- Adding "learned" (Winner Picker, ML Book scores) as a ninth family: Sharpe 1.93 -> 2.30; adding Big Money Lean: 1.94 (`b7_more.py`), both still on trapped data.
- `b10_clean.py` THE TRAP TAKEN OUT (open-interest and crowd facts only for coins in the known monthly top 100; 13.5% of the file days were "about to join"): Flow Book v2 itself is unhurt (40.3 against 40.0% a year).
  flow+floww in the pick book 62.3%, Sharpe 2.31 (`f5_flowclean.py`). BLIND, CLEAN = THE CLAIM: 16 versions averaged 35.4% a year, Sharpe 1.50, fall 22%, 2022-26: 5, 23, 43, 64, 49%; without 2025 29.0%.
  Delivered version (family votes, bar 1, today + 14 days) 32.4% (1.29), 2x costs 16.7%, a day late 32.7%, causal top 100 32.0%, without its 10 best coins 17.2%, 60 twins best +8.7%, December -2.7%.
- Clean grade tables (`g2_plan.py flowmix`, `g2_plan.py blind clean`): A long beats the usual coin 57% (hand-made facts) or 50% (blind facts), makes money 47/44%; A short 56/55% and 57/57%. Best 5 a side as a basket: 59/54% of weeks.
- Clean "learned" ninth family: 36.6%, 1.52 against 32.4%, 1.29; Big Money Lean adds nothing. Sameness: hand-made = Flow Book v2 (0.75 weekly); blind 16 versions highest 0.64 = different.
- `coin_rank.py` (deliverable, uses lemma.forwardtest.flow_v2) + `make_rules.py` -> rules.json. Then trials.csv, report.md, returns_*.csv.
- DONE 24 December: report.md, trials.csv (1,118 rows), returns_coin_pick_book.csv (the claim, 35.4% a year), returns_coin_picks_flow_score.csv (hand-made score, same bet as Flow Book v2), coin_rank.py + rules.json.
  2x costs of the claim 17.5% (0.85). Short stops capped at 60% cost nothing (`f7_wild.py`). To rebuild: b1, b3, c1, b4, b10, then b5 and b6 with `clean`, then claim.py. facts.npz was deleted (b4 makes it again).
- Next if someone goes on: complete open-interest files for ranks 101 to 200, the "learned" family (36.6% against 32.4%), fresh paper weeks.
