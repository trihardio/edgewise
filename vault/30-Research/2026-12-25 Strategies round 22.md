---
type: research
status: done
tags: [research, crypto, idx, us, nasdaq, commodities, round-22]
source: claude
updated: 2026-12-25
---
# Strategies round 22 (2026-12-24 to 25)

Rassam asked for a free round while he slept: better strategies, better stock, coin and commodity picks, extra work on the Nasdaq, "99% accurate, or at the very least super duper accurate", and
green days all week. Both targets steered the search and bent no number: at a yearly Sharpe of 3 about 57% of days are green. Files: `scripts/research/round22/` (`STATE.md` the log, `HANDOVER.md` the
lead's order of work, `results/all_final.json` every claim and review). Decision: D-247.

20 labs tried 54,390 versions and made 33 claims. A second agent rebuilt each one: 24 HOLDS, 9 WEAKER, none BROKEN. The 239 dropped ideas are in [[2026-12-25 Round 22 dropped ideas]].

## What Rassam should know
- **Nothing here is 99% accurate about direction.** What was right 98 to 99 times in 100 is a floor: a price a stock or coin "will not close below" in the next 1 to 20 sessions. It says how far things
  may fall, not that they rise.
- **Green every day does not exist either.** The best honest mix has about 60% green days in the test, and 50% of days, 58% of weeks and 67% of months after a cut for luck.
- **The picks got better.** The first three IDX picks in the new order were up 53% of the time after 20 sessions, by 4.1% on average. The app's own first three: 43% and 0.8%.
- **The old grades promised too much.** The app's own record of its picks bought at the signal bar's close and charged nothing: it showed +0.33 R on 130 IDX lines where +0.08 R was made. Counted from the moment each scan really ran, some of them hours later,
  the IDX picks made -0.04 R: about nothing. The 22 coin picks fall from +0.60 to +0.27 R.
- **Three paper accounts traded one version picked each January** where their reviewer had already shown that the average of all versions does better.

## Reviewed, with the reviewer's own numbers
| Strategy | Market | Verdict | % a year | Sharpe | Worst fall % | Plan on, and why |
|---|---|---|---|---|---|---|
| TruEV Early Bird | US prediction market | HOLDS, long shot | 231 | 6.3 | 10 | 2.50 to 8 dollars a day on 1,000 dollars; it holds a few hundred dollars at most |
| Both live lean accounts in one | crypto | HOLDS | 59.0 | 2.65 | 13 | 20 to 35; the same bet as Lean All Exchanges |
| Weekend Snapback, new exits | crypto | WEAKER | 52.0 | 2.52 | 7.1 | nine months of data; without its best three weekends 12.3% in total |
| Neural Three on five weekdays | IDX | WEAKER | 42.6 | 1.58 | 32.6 | 21.8 without its best ten names |
| IDX Opening Range Break v4 | IDX | HOLDS, long shot | 42.3 | 2.12 | 15.3 | two separate stretches; five entry days carry the first; needs a change in the app |
| Lean All Exchanges | crypto | HOLDS | 41.8 | 2.27 | 11.4 | 15 to 25; 9.5 without its ten best coins |
| Crowd Fade | crypto | HOLDS | 41.4 | 1.77 | 16.7 | 15 to 25; the same bet as the leans |
| Green Days, richest / balanced / greenest | mix | HOLDS / HOLDS / WEAKER | 39.9 / 28.4 / 21.6 | 3.95 / 3.95 / 4.11 | 8.3 / 6.1 / 4.4 | 10 / 8 / 7 with falls of 10 to 20 |
| Coin Pick Book | crypto | HOLDS | 39.5 | 1.63 | 18.1 | 20 to 35; 25.8 without its ten best coins |
| Strongest Few | Nasdaq | HOLDS | 39.4 | 1.04 | 43.5 | QQQ with bigger swings |
| Overnight / Opening Auction Pairs | Nasdaq | WEAKER | 36.6 / 24.6 | 1.54 / 1.29 | 29 / 21 | about 6 at double costs; needs real auction fills |
| IDX Vote Book, one session sooner | IDX | HOLDS | 35.0 | 2.46 | 16.9 | a safer Vote Book, not a richer one; 24 without 2021 and 2025. On paper with the old 1% band, as the reviewer advised: 37.2 / 2.44 / 16.9, plan on 32 |
| Gate Crowd Book | crypto | HOLDS | 34.7 | 1.80 | 11.8 | 10 to 18; 7.7 without its ten best coins |
| Weekend Snapback, late entry | crypto | HOLDS | 30.5 | 3.45 | 2.8 | nine months of data; money moves one day a week |
| Filing Drift, fresh news only, hedged | US small stocks | HOLDS | 25.7 | 2.45 | 8 | 20 to 24; 29.9 before the dead companies were counted, see below |
| Crash Net, average of 384 | crypto | HOLDS | 28.8 | 2.65 | 4.9 | 5 to 7 until the next market-wide crash; never levered, it was 53% down inside 10 October 2025 |
| IDX Year-High Leaders | IDX | WEAKER | 27.9 | 1.65 | 26 | 19 without 2025; the same bet as 52-week Leaders |
| Nasdaq Day Book | Nasdaq and S&P futures | HOLDS | 25.4 | 2.18 | 10 | 14 to 18; 18.0 in 2023 to 2026 |
| Thrown Out | US stocks | WEAKER | 21.0 | 0.80 | 42.5 | not worth its falls |
| Venue Fade, average of 128 | crypto | HOLDS | 16.9 | 1.54 | 9.4 | 10; in one real account 15.0 / 1.55 / 9.5, because the reviewer's 128 pots were refilled every night; 7.2 without its best 20 events |
| New Three (order of the IDX picks) | IDX | HOLDS | 16.4 | 1.83 | 19.8 | an order for the picks, not an account; 10.7 without 2025 |
| Insider Scorecard, bought in the evening | US small stocks | WEAKER | 11.0 | 0.68 | 22 | stays off paper; 14.7 before the dead companies were counted |
| Echo Book | Nasdaq | HOLDS | 13.1 | 2.08 | 6.2 | 10.5; needs pre-market prices each morning |
| Report Day / Report Week | US stocks | HOLDS | 12.4 / 11.0 | 1.71 / 1.69 | 17 / 13 | plan with the larger falls |
| Overlooked Results, hedged | US small stocks | WEAKER | 10.8 | 1.32 | 10 | 10 |
| Commodity Mix | commodities | HOLDS | 5.35 over cash | 0.74 | 22 | 3 over cash at Sharpe 0.40 in real funds |
| China Commodity Ranks | commodities | HOLDS, long shot | 5.05 | 0.89 | 9.9 | little more than bills |
| Notice Night | Nasdaq | WEAKER | 4.2 | 0.43 | 5.5 | nothing without its best three nights |
| After a Scare | US stocks | HOLDS | 3.4 | 0.85 | 4.8 | 1.9 points over bills from ten scares |

## Built for paper on 25 December 2026
Ten accounts, each with its own card in the Strategy Tester. Changed versions run beside the originals.

| Account | Tested % a year | Plan on |
|---|---|---|
| Lean All Exchanges | 41.8 | 10 to 25; the same bet as Big Money Lean, with smaller falls |
| Coin Pick Book | 35.4 | 20; falls of 22% are normal. Stops on short bets sit at most 60% away, as the reviewer advised |
| IDX Vote Book, One Session Sooner | 37.2 | 32; largely the same bet as the IDX Vote Book (0.87) |
| Weekend Snapback, new exits | 36.1 in nine months | small; the same bet as Weekend Snapback |
| Gate Crowd Book | 34.7 | 10 to 18; lost 9% in 2024 |
| Crash Net, average of 12 | 27.9 | 6 until the next big crash; never with leverage |
| Nasdaq Day Book | 25.4 | 14 to 18; whole contracts move a year by about 4 points either way |
| Weekend Snapback, late entry | 21.7 in nine months | small; the same bet as Weekend Snapback |
| Filing Drift, fresh news only, IWM hedge | 24.0 | 20 to 24; a comparison, not a new bet: the simple form that trades here gained no return from the rule |
| New-venue Fade, average of 128 | 15.0 | 10; the same bet as New-venue Fade |

**The mean of many versions is not an account.** The review of Venue Fade averaged 128 pots that were refilled every night: 16.9% a year. One account with the same trades makes 15.0%.

## The books together, as one account
From `scripts/research/round22/portfolio/report.md` and `review.md`. **The figures are the reviewer's.** A second agent rebuilt the three accounts from the return files exactly and found no error that changes a decision;
Filing Drift counts at the 24.0% a year its own reviewer averages, and evening out between books is paid for.

**The round makes the round 21 mix a little safer, not much richer.** Six books, three sizes:

| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Crypto size / US size | 1x / 1x | 2x / 1x | 2.25x / 1.25x |
| Plan a year, middle (5% to 95%) | 13.0% (-1 to 28) | 17.6% (-2 to 41) | 19.5% (-3 to 46) |
| Worst fall in three years, middle / 1 in 20 | 10% / 25% | 14% / 35% | 15% / 39% |
| Chance of losing half in three years | under 0.1% | 0.3% | 0.7% |
| Tested, 2022 to November 2026, a year | 43.5% | 60.0% | 67.9% |
| Tested without 2025 (before the corrections) | 30.7% | 44.7% | 51.6% |
| Green days / weeks / months to expect | 53 / 59 / 66% | 53 / 58 / 65% | 53 / 58 / 65% |

- **The tested figures are not a forecast.** The menu was chosen with those years in view. Letting the books also be picked each January from the past gave 35 to 41% a year with falls of 7 to 8%,
  but that is the calmest of four ways to pick: the reviewer, choosing from all 67 books, got falls of up to 19, 22 and 26%.
- **Flow Book carries the plan.** Cut for luck as hard as the other books, it leaves 11.7, 14.9 and 16.3% a year. The lean book has data only since January 2025, so 2022 to 2024 test five books, not six.
- **The six books:** Flow Book v2 with the list, both lean accounts in one, IDX Vote Book one session sooner (1% band), Neural Three averaged over five weekdays, Leveraged Engine A, and Filing Drift on
  fresh news with the IWM hedge. Flow Book and Engine A are as in round 21; the other four are changed forms. Together the changes add 0.4 to 0.6 points of planned growth, about the size of the noise.
- **Round 21's plan was about 1 point too high:** 12.7, 17.1 and 19.5% a year when measured again, not 13.8, 18.5 and 21.0%.
- **The best addition is the Nasdaq Day Book.** It cuts the bad-case fall from 35% to 31% at the same plan, but the whole account must be about $310,000 for it to trade whole contracts.
- **Leverage: stop at 2.25x in crypto and 1.25x in the US.** From 2x to 3x crypto the plan rises by about 5 points and the chance of losing half goes from 0.4 to 3%. At 1.5x in the US the margin runs
  out on 17% of days.

## Dead US companies, counted at last
The US price table lacked many small companies that later disappeared. A third agent put them back (`scripts/research/round22/review_us_dead/report.md`). Filing Drift had been flattered by about 4 points a
year (likely, not proven: t -1.3 to -1.9). Insider Scorecard was not flattered over all years, but since January 2024 it made 7.6% a year instead of 10.9%.

| On paper | Card before | Card now | Plan on |
|---|---|---|---|
| Filing Drift | 19.2, worst fall 21 | 19.9, worst fall 24 | it stops at 26, so one bad year can end it |
| Filing Drift, first auction | 26.9, worst fall 32 | 22.6, worst fall 35 | 22 |
| Filing Drift, first auction, IWM hedge | 21.6, worst fall 17 | 24.4, worst fall 12 | 20 |
| Insider Scorecard | 7.7, worst fall 42 | 8.6, worst fall 41 | at most 10; it loses 11 at double costs |

The figures of Filing Drift, of its hedged form and of the fresh-news account are the builder's own runs of the form that trades here, on the reviewer's table and simulator. Nobody has rebuilt them yet.

## Lessons
- **Average the versions instead of picking one each January.** Venue Fade: 17.9% a year against 8.9%. Crash Net: 27.4% against 20.4%, with half the fall. The reviews of rounds 19 and 20 had said so.
- **Being late costs money that no test shows.** Venue Fade sold six minutes after midnight and lost 0.30% a time on average.
- **On the Nasdaq, sit out the day after a big fall.** After a fall of more than twice the usual noise the day-trading rule loses 0.12 to 0.16% a day, on Nasdaq and S&P futures, in both periods.
- **None of the 41 rule files is worth real attention on its own.** The ICT files, retired before this round, lose every year, and the profit of crypto trend following is from 2020 and 2021.
- **One lucky chain hides in every "picked each January" result.** When the IDX table was repaired, Leaders Five gained 13 points a year and Neural Three lost 13, while the average of all versions hardly moved.
- **Yahoo's opening price is the first trade, not the auction.** It flatters a stock bought at the open by 4 to 9 hundredths of a percent.

## Faults found on the way
All 128 are in `scripts/research/round22/results/faults.md`. The ones that touch the app are listed with what was done in D-247.
- **Round 21's note on dead IDX companies was wrong.** The table holds every company that died from 2020 on. The hole was before 2020: 130 of 672 companies had no older price, 115 are filled in now, and the IDX
  books hardly change (Vote Book 36.6% before, 36.1% after, with a stopped stock counted as a total loss).
- **Small coins on Binance changed in 2025.** Many new short accounts appeared, on Binance alone, so its all-accounts ratio means something else there now. The data is right.
- **Gate's daily rows fill in liquidations one to two days late.** The hourly rows are complete within minutes.
- **Gate rewrites old open interest.** Between 23 and 24 December the whole past of 46 of 201 coins fell by one common factor, 14% for most. The live account keeps each day as it was first read.
- **The US accounts took Christmas Day for a trading day.** Their shared clock knew weekends only. It uses New York's holiday calendar now.
