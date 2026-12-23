# Round 20, IDX improve: report (2026-12-23)

## Verdict
**One WIN: the IDX Vote Book.** It replaces the separate Leaders and Neural books with one account that follows the votes of 60 rule versions.
On the forward chain, 2011 to 2026-12-21, after costs, it made **43.2% a year with a worst fall of 17.9%** (Sharpe 2.39), the same at Rp 100m and Rp 1bn.
The best single book returned 1.4 points a year per point of worst fall (Neural Rank, reviewer's figures: 33.1% and 24.3%). This one returned 2.4.
**It is not a new edge.** It correlates 0.84 with the Leaders book. Run it instead of 52-week Leaders and Neural Rank, not beside them.
**Expect less.** Shuffling its own history gives a worst fall of 21% in the middle case and 30% in the bad case (1 in 20). 2021 and 2025 carry much of it:
without them it is 25.2% a year. At double costs it is 31.6% a year with a 25% fall, no better per point of fall than the single books at normal costs.

## The rule
1. **Voters.** 864 Leaders versions and 40 neural-rank versions each keep their own paper account, always running, never reset. Each January the 40 Leaders and 20 neural
   versions with the best Sharpe on all earlier years become the year's voters.
   - *Leaders:* round 19's rule. Strength = 252-session return over 250-session volatility, in the top 15, 10 or 5% of the pool; 50-day average over the 200-day; close over the 50-day and
     within 5% of the year high. Gate: none, breadth over 30, 40 or 50%, IHSG over its 50-day average, or IHSG bull (over its 200-day, 50-day over 200-day).
     5, 7, 10 or 15 names. With or without the "up less than 20% in 5 sessions" filter. Stop 3 or 5 ATR14. Sell 2.5, 3 or 4 ATR22 under the 22-session high, or under the 100-day average.
   - *Neural:* score `netm` (mean rank of the six net groups) or `netsm` (75% netm, 25% strength). 3, 5, 8, 10 or 15 names, checked every fifth session. Sell outside the best 2 or 4 times that number.
     Buys always, or only with breadth over 40%.
2. **Size by breadth.** A voter's new buy is its normal slot x (0.75 + 2 x (breadth - 0.40)), held between 0.75 and 1.25. Breadth = share of all stocks above their 50-day average.
3. **Target of a stock** = half the Leaders voters' average weight in it + half the neural voters'. Drop anything under 1.5%, multiply by 1.25, cap the total at 100%.
4. **The account.** At the next open, trade a stock only if it is more than 1% of equity away from its target, or its target is nil. No stock over 10%. A buy is at most 5% of a stock's
   20-session value a day, so a big order takes several days. 100-share lots; nothing fills on a limit-locked open. About 14 names, 71% invested, 11.5 times turnover a year.
5. **Idle rupiah** in a money-market fund or deposit (tested at 80% of the interbank rate). Worth 1.8 points a year.

## Rolling proof by year, %
| | a year | Sharpe | worst fall | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Vote Book, Rp 100m** | 43.2 | 2.39 | 17.9 | 29 | 95 | 17 | 12 | -5 | 63 | 26 | 9 | 25 | 17 | 207 | 30 | 20 | 35 | 333 | 5 |
| Rp 1 bn | 43.2 | 2.39 | 17.8 | 29 | 95 | 16 | 13 | -5 | 63 | 26 | 9 | 25 | 17 | 206 | 30 | 20 | 35 | 335 | 5 |
| 2x costs | 31.6 | 1.84 | 25.1 | 17 | 79 | 8 | 1 | -13 | 49 | 13 | 1 | 17 | 7 | 180 | 21 | 14 | 27 | 293 | -5 |
| Join also chosen each January (240 ways, best 20) | 40.4 | 2.38 | 16.4 | 26 | 124 | 16 | 10 | -2 | 72 | 22 | 6 | 17 | 12 | 169 | 27 | 14 | 29 | 312 | 4 |
| No choice at all: all 864 + 60 versions vote, 15% cap | 46.8 | 2.42 | 21.1 | 38 | 113 | 21 | 14 | -8 | 77 | 24 | 21 | 29 | 13 | 216 | 41 | 8 | 39 | 355 | 1 |
| Leaders voters alone, with bills | 41.5 | 2.03 | 23.1 | 20 | 156 | 13 | 10 | -7 | 77 | 29 | 11 | 14 | 21 | 199 | 11 | 19 | 29 | 284 | 4 |
| Neural voters alone, with bills | 35.7 | 1.88 | 22.4 | 31 | 58 | 18 | 14 | -10 | 57 | 13 | 1 | 41 | 3 | 187 | 45 | 22 | 23 | 229 | -3 |

Without its best year 32.9%. 2020-26, the years with dead stocks in: 66.8%, fall 17.9%. December 2026 to the 21st: -4.6% (IHSG -3.8%).
The five worst falls are all 17 to 18%: 2011, 2013, 2014-15, 2018 and January to May 2026.

## Is it better than the single books, or lucky?
| Single book | Return and fall | Cut to the same 17.9% fall (rest in bills) | Shuffled histories where the Vote Book has more return per fall |
|---|---|---|---|
| 52-week Leaders (reviewer) | 35.1%, 30.8% | 21.5% | 100% |
| Neural Rank (reviewer) | 33.1%, 24.3% | 25.3% | 91% |
| Neural Three (reviewer) | 48.8%, 39.1% | 24.7% | 87% |
| Trend State (reviewer) | 18.7%, 22.9% | 15.5% | 100% |
| Leaders voters alone (mine) | 41.5%, 23.1% | 32.2% | 96% |
| Neural voters alone (mine) | 35.7%, 22.4% | 28.8% | 93% |

- **Random names, same machine:** from the rules' own lists 28.3% a year, return per fall 1.16, best of 20 draws 1.52. From any tradable stock 2.0% a year. The Vote Book: 2.42.
- **IHSG at the book's volatility:** 2.1% a year. Bills: about 4%.
- **Neighbours:** other numbers of voters, floors, mixes, weekdays and nets give a return per fall of 1.9 to 2.5, mostly near 2.2. The claim sits at the top of its neighbourhood.
- **Independent evidence:** 1,847 trades on 1,253 entry days, but the falls are only about five market episodes.

## What made it safer, and what did not
Return per point of worst fall, each step chosen yearly: Leaders voters 1.80, both families 2.11, plus size by breadth 2.50. A half vote for voters on a losing streak and a cap on the book's own
risk added nothing (2.36, 2.43). On fixed rules (Leaders and Neural half each, base 2.17 without bills, 2.33 with):
- **Helped:** size by breadth 2.51; bills 2.32. **Free safety:** cutting a grown winner back to 20% (2.35); a 10% cap per stock (47.2% to 43.2% a year, fall 19.7% to 17.9%).
- **Sizing by gap risk:** half size after 5 limit-like falls 2.02, after a lower-limit lock 1.92, by low volatility 1.6 to 1.9. The movers carry the profit. Skipping only names with 10 or more such falls: 2.27, too small to use.
- **Selling out of trouble:** trimming in weak breadth 1.5 to 2.2, under index averages 1.4 to 1.9, sector breaks 0.95 to 2.0, tighter trails 1.2 to 2.0.
- **Fewer names that move together:** sector caps 1.65 to 2.13; skipping correlated names 2.2 to 2.3 against 2.33. The strictest cut the fall to 18.6% and the return by 7 points.
- **Spreading entries:** daily slices 2.14 to 2.18, no change; at most one new name a day 1.80.
- **Idle rupiah:** dollars 1.90, gold 1.44, half gold 1.92. All worse than bills: they fall in the wrong months or cost too much to move.
- **Short EIDO (US-listed Indonesia fund) as a hedge:** 2.60 against 2.59 for just holding the same dollars. No gain, Sharpe falls from 2.40 to 2.26.
- **Buying the crash with idle money:** 25 versions, 9 to 14 episodes, mean trade -7% to +5%, none earned over 2% a year.
- **Event book as a third family:** strong over 2023-07 to 2026, but joined by a fixed rule from January 2025 it lowered the result (38.7%, fall 17.3%, against 40.4%, 16.4%).
- **Trend State and round 18's profit book as extra families:** 1.66 to 1.91 against 1.96 to 2.10 (from 2011), and 2.2 to 2.9 against 3.15 (from 2021-05). The profit book bought with idle money gave 3.2 to 3.6, but a lower Sharpe (2.8 to 2.9 against 3.0).

## What could break it
- **Hindsight.** Round 19 built both families after seeing these years, and I designed the join after seeing them too. Only the voters are chosen forward. My plan would be 25% to 30% a year, not 43%.
- **A few names.** An earlier form without its ten best stocks made 32% instead of 47%, without twenty 22%. The median trade loses 2.6%; 35% win.
- **Small stocks.** That earlier form with only names over Rp 3 bn a day: 27% a year, fall 24%. With market impact and sales held to 10% of a day's value: 42.2% at Rp 100m, 40.3% at Rp 1bn, 37.1% at Rp 5bn.
- **Late orders.** One session late: 41.1%, fall 23.0%.
- **Data.** Before 2020 only today's survivors are in the prices and in the nets' training. Many opens before 2015 copy a close.
- **It starts almost in cash.** Breadth is 17%. Targets on 21 December: BSSR 10%, ASGR 4.6%, six more at 2 to 3%.

## Checks
Everything after three dates was scrambled and the book rebuilt: 0 targets and 0 returns moved before those dates. No held stock moved over 36% in a day (bad bars).
2,279 distinct versions in `trials.csv`: 996 single-book rules, 528 ways of joining, the rest one-change tests.

## Live
Prices: the exchange's daily summary the app already saves (`idx_panel`), dividends from Yahoo. Nets: `ml_idx/out/nets_2026.npz`, refit in January. The 60 voters are recomputed from price history
in seconds, so nothing has to be stored. Missing: a fund or deposit rate feed (Bank Indonesia's policy rate will do), and new voters each January.

## Run it
`build.py`, `g1.py`, `claim.py` (the book and most tables); `simple.py`, `check.py`, `live_ok.py` (neighbours, caps, live form); `c2.py`, `final.py`, `luck.py` (yearly choice of the join, layers); `causal.py`; `e1.py` to `e8.py`,
`v1.py`, `v2.py`, `s1.py` to `s3.py`, `h1.py`, `f1.py` (the ideas). `./r.sh name` runs one through the queue. Engine: `sim.c`, `vote.c`, `lib.py`. Series: `returns_idx_vote_book.csv`.
