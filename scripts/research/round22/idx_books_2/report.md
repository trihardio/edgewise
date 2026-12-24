# Round 22, lab idx_books_2: better IDX books (24 December 2026)

## Verdict
**One change worth making to a book that already runs: the IDX Vote Book should trade on what its voters will hold after the next open, not on what they held at the last close, and should leave small gaps alone.**
Today the book copies its sixty voters after they have traded, so it always comes one session late. Same facts, same voters, one session sooner, with a wider no-trade band:
Sharpe 2.34 to 2.51 on the most careful table, falls and turnover down, the yearly return about the same. It is the same bet as the Vote Book (run it in its place), not a new one.
Second, smaller: Neural Three on all five weekdays in one account takes the luck of the weekday out.

## The tables
All numbers: 3 January 2011 to 21 December 2026, Rp 100m, 0.15% and 0.25% fees, one tick a side, lots, price-limit locks, at most 5% of a day's value, half written off after 60 sessions without a trade.
**Careful** = repaired prices of lab idx_dead and the nets it refitted. Beside it the mean of both net sets, the lab's own nets, and the old table. Engine checked against round 20's reviewer (gap 5e-9 a day).

## 1. IDX Vote Book, sooner (WIN, in place of the Vote Book)
**Rule.** The voters of round 20 (40 Leaders rules, 20 neural rules, chosen each January on earlier years). The neural voters run on all five start days instead of one. At each close write down what every voter will hold after the
next open: what it keeps, plus what it is about to buy at the size it is about to use. Half the mean of the Leaders voters plus half the mean of the neural ones; drop under 1.5%; times at most 1.25; at most 100%; 10% a name.
Trade at the next open every name further from its target than the band. Band: each January the one of 1, 1.5, ... 5% with the best Sharpe over bills on all earlier years (1% in 2011 and 2012). It chose 2.5 to 4%.

| Careful table | a year | Sharpe | fall | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| As it runs (five start days) | 36.3 | 2.34 | 18.3 | 25 | 43 | 28 | 17 | -3 | 96 | 20 | 6 | 15 | 18 | 112 | 12 | 21 | 37 | 234 | 21 |
| **Sooner, band chosen** | **35.7** | **2.51** | **17.6** | 25 | 47 | 28 | 15 | 6 | 79 | 15 | 2 | 14 | 19 | 111 | 12 | 18 | 33 | 217 | 36 |
| Sooner, mean of nine bands | 36.2 | 2.55 | 16.5 | 24 | 42 | 28 | 16 | 3 | 82 | 18 | 4 | 16 | 18 | 112 | 14 | 19 | 35 | 226 | 32 |
| Double costs, as it runs | 27.5 | 1.85 | 22.0 | 15 | 31 | 20 | 8 | -10 | 83 | 10 | -2 | 8 | 10 | 100 | 7 | 16 | 30 | 212 | 16 |
| Double costs, sooner | 29.8 | 2.15 | 18.9 | 15 | 34 | 21 | 8 | 2 | 73 | 9 | -2 | 16 | 15 | 102 | 8 | 15 | 29 | 199 | 31 |

| Gain in Sharpe, band chosen each January | careful | both net sets | lab nets | old table |
|---|---|---|---|---|
| Normal costs (t of the daily gap at equal risk) | +0.17 (2.3) | +0.19 (2.7) | +0.17 (2.3) | +0.25 (2.9) |
| Double costs | +0.30 (3.8) | +0.23 (3.1) | +0.27 (2.9) | +0.45 (4.9) |
| Return a year, as it runs and sooner | 36.3, 35.7 | 40.0, 41.0 | 41.4, 40.2 | 38.9, 37.9 |

- **At equal swings:** 39.5% a year against 36.3%. The book holds less (58% invested against 65%), so the plain return does not rise. Over rupiah bills the Sharpe is 2.17 against 2.03.
- **Which half does it:** one session sooner alone +0.07 to +0.13; the band alone, chosen each January, +0.03 to +0.08 (+0.15 to +0.39 at double costs). The 4% band of round 21 is confirmed only for high costs.
- **Luck:** the same changes dealt to other wanted names -0.47 to -0.55 (32 draws, none above -0.39). Every further session of delay costs about 0.1 Sharpe: 2.60, 2.34, 2.30, 2.21, then 2.10 at five.
- **Luck check of the book itself** (round 20's reviewer, old table, the book as it runs, not repeated here): random names from the rules' own lists 27.2% a year, best of 12 30.2%; any tradable stock 6.4%; IHSG 2.1%.
- **Look-ahead:** every number after 1 July 2024 replaced by that of another day and stock: no target before that day moved.
- **Size:** Rp 1 bn the same, Rp 5 bn 35.7% and 2.54 (band 3%).
- **Accuracy:** 57% of days, 64% of weeks and 68% of months are green; worst day -7.0%. With a 3% band 1,048 round trips in 401 stocks, 43% won, mean +12.9%, median -1.2%, mean loser -8.3%: a few big winners pay.
- **Without the best year** (2025) 26.2% a year; without 2021 and 2025 20.5%.

## 2. Neural Three on five weekdays (MOONSHOT, in place of Neural Three)
**Rule.** Neural Three as it is (best 3 by 0.75 x nets + 0.25 x strength, kept while in the best 12, looked at every fifth session), five versions, one for each start day. One account holds the mean of what the five will hold after the
next open, band 2%: about five names. Idle money earns nothing here.

| | one weekday, mean of the five (range) | fall | five in one account | fall | gain in Sharpe |
|---|---|---|---|---|---|
| Careful table | 46.5% / 1.46 (38 to 57%, 1.25 to 1.69) | 39 | 46.6% / 1.69 | 31 | +0.23 (t 1.8) |
| Both net sets | 54.8% / 1.64 | 40 | 54.0% / 1.89 | 36 | +0.26 (t 1.9) |
| Old table | 60.2% / 1.70 | 39 | 59.0% / 1.98 | 34 | +0.28 (t 2.0) |

Most of it is plain spreading: a one-weekday book of four names gives 48.4% / 1.66 / 33. At double costs 30.5% / 1.21 against 31.3% / 1.07. By year (careful): 23 76 121 12 21 125 4 -15 54 -8 40 83 19 21 342 50. Neural Ten gains +0.12 to +0.19 and loses 2 to 5 points of return.

## 3. The open price, checked (a fault, and what it is worth)
Yahoo's open for IDX is often a copy of the last close: 26% of opens are over one tick from the first real trade (16,192 stock-days with minute bars, November 2021 to January 2023). On days the Vote Book buys the error is -0.01%;
on days it sells the panel is 0.40% too high (163 sales). From 2025 the exchange prints the first trade: there the panel is right (-0.07 to +0.03% on trading days) and the book makes the same 2025 and 2026.
With every order of 2020-26 at the day's average price instead:

| 2020-26, Sharpe | as it runs, open | as it runs, average | sooner (nine bands), open | sooner, average | gain at the average |
|---|---|---|---|---|---|
| Careful table | 2.84 (52.2%) | 2.67 (48.6%) | 3.12 (53.5%) | 2.93 (49.9%) | +0.26 (t 3.2) |
| Both net sets | 3.12 (60.9%) | 2.89 (55.5%) | 3.32 (60.9%) | 3.07 (55.6%) | +0.18 |
| Lab nets | 3.10 (62.3%) | 2.84 (55.5%) | 3.24 (59.7%) | 3.01 (54.7%) | +0.17 (t 2.3) |

So the sooner gain is not made by the bad opens, but every IDX book's 2020-24 return is flattered by up to 3 to 7 points a year.

## 4. The leads of round 21
| Lead | Answer |
|---|---|
| Neural Three, fast and closed up | Dead. Averaged over five weekdays -0.02 (old table) and -0.13 (careful); a yearly choice takes "no filter" |
| Growth veto | In the Vote Book as it runs +0.13, Neural Three +0.12, Neural Ten +0.08, Leaders +0.04. On the sooner book +0.04 to +0.07 (beats 85 to 95% of 20 deals to other companies), +0.02 to +0.03 at double costs, nothing at 10 or 30%. Probably real, too small |
| Bond maturity as a sell flag | Dead. 1,250 contract dates from KSEI, 2011 to 2023, a period the lead never used: flagged stocks do 3 to 21% a year better |
| 4% band on the Vote Book | Chosen each January +0.03 to +0.08, +0.15 to +0.39 at double costs. Useful only together with the sooner orders |
| Up-day clock | +0.02 to +0.05 in every table, random waits -0.05 to 0.00. Real, tiny |
| Management changes as a reason to keep | No sale for 20 sessions +0.06 and +0.09 (other companies' notices -0.05, best +0.06), for 60 sessions -0.9 to -1.1. Three years of data: not a claim |

## 5. New data nobody had read
- **Sharia index lists** (idx.id, 14 half-yearly lists, December 2019 to June 2026). Stocks thrown out (324) trail the average traded stock by 3.8% in 20 sessions (t -3.6, 11 of 12 evaluations) and 5.8% in 60 (t -3.0, 11 of 12).
  Mostly small names; the book holds almost none (+0.03 Sharpe). A line for the do-not-hold list. Stocks let in: nothing. Free-float changes from the same files: nothing (t under 1).
- **Closing order queue** (best bid against best offer, every stock, 1,682 sessions 2020-26, fetched for this lab). A bid-heavy close beats an offer-heavy one by 0.51% from one open to the next (t 26, every year), by 0.14% between day
  averages (t 9). Costs are 1% and more. As a clock for the book's own orders +0.02, as open-or-later -0.06 to -0.16, inside the neural ranking -0.03 to -1.5, alone -20 to -42% a year. A fact without a use.
- **KSEI files:** share issuance, warrants, company debt: 48 cells, nothing. Peers' reports before one's own: 54 cells, nothing.

## Sameness
Sooner Vote Book: 0.84 a day with the round 20 Vote Book. **Same bet, better kept; replace, do not add.** Neural Three on five days: 0.65 with Neural Three, 0.57 with the Vote Book.

## What could break it
- About 1230 versions were tried in this lab. The sooner rule is one idea, not the best of many; the bands were chosen on earlier years; but the voters and nets behind both books were designed in rounds 19 and 20 on the same years.
- Without 2021 and 2025 it makes 20.5% a year. The gain is in Sharpe (+0.13 to +0.27 in 2019-26, mean of bands), not in plain return.
- The live book must compute all voters after the close and before the 08:45 pre-opening, as it does now. Idle rupiah earn 80% of the bank rate here; the app pays nothing (about 2 points a year).
- Neural Three holds about five names and fell 31 to 36%; at double costs it is no better than before.

## Wiring
`src/lemma/forwardtest/idx_vote.py`: after the voters are played to today's close, use what each will hold after its orders (kept names plus planned buys at planned size) as the target; five calendars for the neural voters; BAND 0.03
(the January choice for 2026 was 4%, for 2025 3%). Everything needed is already fetched daily (Yahoo and idx.id). `idx_neural.py`: five calendars for Neural Three, one account, band 2%.

## Files
`eng.c`, `eng.py` (engine), `voters.py` (targets, look-ahead check), `sooner1.py`, `sooner2.py` (section 1), `stagger.py` (2), `opens.py`, `avg.py`, `first.py` (3), `veto.py`, `growth*.py`, `bonds.py`, `band.py`, `clock.py`, `drop.py`,
`extras.py` (4), `issi*.py`, `queue_build.py`, `queue2.py`, `get_queue.sh` (5), `final.py` (returns). `./q.sh name.py args` runs one through the queue. `data/summary_2021_2026.parquet` holds the exchange's daily summaries with the closing queue.
