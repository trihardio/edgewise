# When can the app be nearly sure? (round 22, sure_calls)

**Answer:** on how far a price can move, yes, close to 99%. On which way it goes, no: 62% was the best over a week. The calls that were right over 90% of
the time and also paid are few, and the proof behind them is thinner than the percentage looks. One small book came out, a moonshot. 1,537 logged versions.

How it was tested: models refit each January on answers already known, refusal levels set only on earlier unseen scores, hit rates proved by separate blocks of
time and not by rows. A 99% claim needs 230 separate tries without one miss: 4 years of weekly calls, 19 of monthly ones.

## What holds up (in `sure.py`, which answers None where the promise did not hold)

| Statement | Right | When wrong | Pays |
|---|---|---|---|
| Will not close below the 99% floor in 20 sessions: S&P / IHSG / IDX stock / large US stock | 99.2 / 98.9 / 98.9 / 98.8% | S&P -14%, IDX stock -41% | nothing alone; for size and stops |
| Same, 7 days: Bitcoin / 100 largest coins | 98.9 / 98.4% | coin -40% | same |
| This stop is touched with chance q (coins, IDX) | said 5%: 3.9 to 7.3; said 20%: 15 to 25 | - | same |
| Small-Coin Carry ends the quarter up | 24 of 24 (months 66 of 72) | worst month -1.6% | round 20's own book |
| 30 days of a carry pair positive after costs, surest 5% | 95.0% (40 blocks, bound 87) | -2.5% | +1.7% a call |
| Announced US takeover closes within a year, asked 90% | 95.0% (66 blocks, bound 90) | up to -38% | 4 to 6% a year, falls 20 to 45% |
| 110 US small companies on the do-not-hold list trail IWM over 126 sessions | 91.7% (24 blocks, bound 79) | -27% | saves 25% if you held them; shorting loses |
| UVXY lower 126 sessions after VIX over 25 and under 0.95 x VIX3M | 249 of 249 days, but 15 stretches, bound 86 | not seen yet | the book below |

Floors are wide: S&P 20 sessions usually -11%, IDX stock -31%, coin 7 days -31%. They weaken with time: at 60 sessions oil held 95.7%, and Bitcoin at 30 days 94.7%, so
`sure.py` refuses those that missed. 80% floors are right on average and fail in bad years (IHSG over 60 sessions: 27% in 2026). Of 348 range promises 254 passed, judged on the same
years that give the percentage, so expect the shown numbers to slip a little.

## Asking for more certainty

| Call | All | Surest 5% | Surest 1% | Note |
|---|---|---|---|---|
| Market up, 1 day / 5 sessions | 52.5 / 54.7% | 55.9 / 61.9 | - | 80% levels over longer spans were right 54 to 57% |
| IDX stock worse than IHSG, 20 sessions | 63% | 71.9 | 73.2 | saves 4.3 / 6.8% a call; 80% never reached |
| US small company worse than IWM, 126 sessions | - | 76.7 | 83 | |
| Coin worse than Bitcoin, 90 days | 76% | about 78 to 84 | same | being surer adds little |
| Carry pair positive, 30 days | 38% | 95.0 | 97.4 | as a gate the carry book drops from 13.8 to 9.6% a year |

**Traps, true and worthless:** "buy this coin 1% cheaper within 7 days" is right 98% of the time and averages -0.4%, with -78% when wrong. Selling Bitcoin and Ether options at the 95%
floor holds 94 to 96% of weeks and loses 2 to 3% a year.

## Survivor: After a Scare (capped), MOONSHOT

After a close with the signal, short UVXY at the next close for 50% of equity / H, fixed shares, bought back H sessions later. When the short exceeds the cap it is bought back to the cap
that evening. 0.10% a side, 8% a year borrow, idle money in bills. 75 versions (5 VIX signals x 63/126/252 sessions x cap 5 to 30%); each January the best past Sharpe since July 2006 is
taken. For 2027 that is VIX over 25 and under 0.95 x VIX3M, 252 sessions, cap 5%. Code `s2f_cap.py`, returns `returns_after_a_scare.csv`.

| 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5.8 | 6.0 | 3.9 | 5.9 | 0.1 | 0.0 | 0.1 | 0.3 | 0.9 | 1.9 | 2.1 | 7.8 | 3.5 | 4.9 | 7.0 | 5.1 | 4.1 | 3.8 |

- **3.5% a year, Sharpe over bills 0.90 (S&P 0.76), deepest fall 4.8%.** At twice the costs 3.4%. Since 2012 only 3.2% and 0.64, against 0.79 for the S&P.
- Green days 86%, weeks 88%, months 92%, years 18 of 18. Against bills, which pay most of it: 46, 51, 56 and 72%. Worst day -4.1%.
- **Luck:** the 15 versions at a 10% cap average Sharpe 1.02; the same signals on random dates 0.51, best 0.77, none of 60 as good.
- **Sameness:** different. Closest is round 21's `calm_not_asleep`, 0.41 daily.
- **What could break it:** about 20 separate scares are all the evidence. The signals were written after seeing 2012 to 2026, so the rolling chain is not fully blind. Before October 2011 the
  fund is rebuilt from VIX futures. Without the cap it fell 62% in 2008. It needs UVXY to borrow, and a daily free borrow fee was not confirmed.
- **Feed:** Cboe's free daily VIX and VIX3M files, and UVXY closes from the app's own feed.

## Dead
Weak coins short against Bitcoin: 32% a year, Sharpe 0.81, but it is round 19's Failed Bounce again (0.71 weekly) and Bitcoin at the same swings did as well. Takeover book. US do-not-hold names
sold short (-1 to -15% a year, or bust). A certainty gate on the carry book. Options at the floor. UVXY short all the time (bust in March 2020).

## Known problems
- `s5_us.py <horizon>` needs 1.2 to 1.8 GB. Do not queue it before it is split.
- Stored model scores were made with LightGBM's scikit-learn wrapper; `core.walk` now calls it natively. `s0_same_model.py`: on made-up data both give identical scores. The real tables were not refit.
- One coin row over 90 days shows -52,833% and is unexplained. It is in the coin tables, not in any survivor.
- `s2b_vix.py` compares with the S&P wrongly and is replaced by `s2c_scare.py`. Its 22 rows stay in `trials.csv` as trials.
- `sure.py build` needs the lab's `data/` folder, which git ignores. The app needs only `sure.py` and `sure_calls.json`.
