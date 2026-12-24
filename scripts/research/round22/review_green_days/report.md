# Review of lab green_days, round 22 (24 December 2026)

**The arithmetic holds. The greenest account is less calm than claimed, about a dozen of its books cannot be traded on paper today, and the same procedure made half as much in the years the lab does not show.**
The books themselves were not rebuilt here: I took their reviewed return files as given. Only the way they are chosen, weighted and added up is checked.

| 2022 to 30 November 2026: a year / Sharpe / worst fall / green days, weeks, months | Lab | Rebuilt and repaired | Only books on paper today | Verdict |
|---|---|---|---|---|
| Greenest, normal costs | 21.1 / 4.8 / 2.9 / 61, 74, 93 | **21.6 / 4.1 / 4.4 / 60, 75, 88** | 20.8 / 4.2 / 4.4 / 59, 74, 88 | WEAKER |
| Greenest, double costs | 15.2 / 3.6 / 3.4 / 58, 70, 86 | 15.3 / 3.0 / 5.9 / 58, 70, 86 | 15.5 / 3.2 / 4.9 / 57, 68, 81 | |
| Balanced, normal | 27.8 / 4.2 / 5.1 / 60, 74, 88 | **28.4 / 4.0 / 6.1 / 59, 72, 88** | 27.8 / 3.9 / 6.8 / 58, 72, 86 | HOLDS |
| Balanced, double | 19.6 / 3.1 / 5.9 / 57, 70, 83 | 20.1 / 2.9 / 7.9 / 57, 69, 83 | 20.4 / 3.0 / 7.4 / 56, 69, 80 | |
| Richest, normal | 39.0 / 4.2 / 6.5 / 59, 74, 88 | **39.9 / 4.0 / 8.3 / 59, 73, 88** | 37.5 / 4.2 / 7.4 / 58, 69, 90 | HOLDS, moonshot |
| Richest, double | 26.8 / 3.0 / 10.2 / 56, 69, 83 | 27.6 / 2.9 / 12.8 / 56, 67, 83 | 27.0 / 3.2 / 8.1 / 55, 64, 81 | |

Repaired, by year at normal costs: greenest +11 +16 +20 +34 +25, balanced +10 +23 +29 +50 +32, richest +5 +34 +45 +77 +44. At double costs: +4 +10 +15 +28 +20, +1 +14 +21 +41 +24, -5 +21 +33 +62 +33.

## How it was rebuilt
- `rb.py` was written from the rule text before the lab's code was opened. I had to guess the excluded books and the hedged list: 18.3 / 22.8 / 31.8% a year, Sharpe 4.3 / 3.7 / 3.8, daily correlation with the lab about 0.87 to 0.92.
- With the lab's two lists, my code gives 21.4 / 28.1 / 39.3%, Sharpe 4.9 / 4.4 / 4.3, correlation 0.985 to 0.995. So the whole gap was the lists, which the rule text does not spell out.
- Decisions use only days before the decision day. My code cuts the data there, so nothing later can enter.

## Faults, repaired
1. **Two bare shorts stand in the "hedged" list.** New Listing Short (round 18; no long side in its own file) and Kick-off Short. Taking the first alone out lowers the greenest account's Sharpe at double costs from 3.55 to 3.00 and
   raises its worst fall from 3.6 to 5.4%. This is the main reason for WEAKER.
2. **Ringgit, Hong Kong and Singapore dollars were never turned into US dollars.** The currency file holds only the rupiah and the dollar, and the code skips the rest silently. Round 21's reviewer reported the same fault. With ECB rates the result moves up by 0.4 to 0.7 points.
3. **Newer measurements of the same books.** Filing Drift with the IWM short at its measured cost and 10 bps worse opening fills, and the IDX books on the table with its dead companies (both round 22, not reviewed yet). Hardly any effect.

## Fault in the claim about live sources
"Every book has its feed" and "scale the paper accounts by units_2027.csv" are not true for about a dozen books. No paper account exists for Malaysia, Singapore and Hong Kong Quality, trend-carry, the hourly miner (`six`), Report Vote Book, the slow rupiah
account, the bitcoin cycle, Exchange Drain, ETF Flow, and the round 18 versions of New Listing Short and Flow Book. Malaysia would get about $2,000 of $50,000, far too little for minimum fees of about RM12 an order.
**This does not hurt:** choosing every month from the books on paper only gives the third column. Use `units_2027_on_paper.csv` (32 books) in place of `units_2027.csv`, and run it again on 1 January.

## The lab is too hard on the richest account in one place
It says the account falls to Sharpe 1.6 and -29% in 2022 without the books round 20 would not hold. That test took them out after the choice and pushed their money into the few books left in the same place.
When the choice is made again without them, the richest makes 27.0% at double costs, Sharpe 3.2, worst fall 8.1%, 2022 -1%.

## What I tried to break
| Attack | Result |
|---|---|
| **Same procedure in 2013 to 2021** (IDX, US and Asia books; almost no crypto) | Greenest 11.1% a year, Sharpe 1.6, worst fall 13%, green weeks 59%, months 69%. At double costs **6.4%, 1.0, 16%**, with three losing years. Balanced 8.2% and richest 10.3% at double costs, worst falls 18 and 28% |
| **Hindsight in the list of books** | Not repairable. Hedged Filing Drift made 13.6% a year in 2016-21 and 33.3% since. At its older pace the greenest makes 16.5% (10.5% at double costs), balanced 20.8 (12.9), richest 31.9 (20.3) |
| Every book keeps half of what it beat cash by | 10.9 / 13.7 / 18.4% a year; 7.9 / 9.8 / 12.9% at double costs, green months 70 to 71% |
| Without any Filing Drift, weights chosen again | 14.0 / 16.9 / 28.1%; 9.3 / 11.0 / 18.2% at double costs, Sharpe 2.1 to 2.3 |
| 150 accounts of 24 random books, weighed the same way, double costs | Greenest: Sharpe 2.5 (5 to 95%: 2.1 to 3.0), so 3.0 is only at the edge. Richest: 2.2 (1.9 to 2.7) against 2.9. Most of the result is the pool, not the choosing |
| Free daily resets | None hidden: books that run on inside the month and pay for every correction give the same (21.8 / 28.7 / 40.3%) |
| Too many small books for $50,000 | Best 12 by money each month: greenest 15.4% at double costs, Sharpe 2.9. Best 6: 13.3%, 2.3 |
| Books scored at normal costs, or books its review threw out put back | 0 to 5 points a year either way, same picture |
| Resampled in 42-day blocks, 5 to 95%, normal costs | Greenest 17 to 26% a year, balanced 21 to 36%, richest 30 to 51%. This leaves out hindsight |
| December 2026, 1 to 20 | -0.2 / -0.3 / -1.2% (lab -0.3 / -0.3 / -1.1) |
| The planned figures | Rebuilt before crash and exchange losses: 7.9 / 9.5 / 13.1% a year. That fits the lab's 7 / 8 / 10 after them |
| Crash of 10 October 2025 | My rough figures 13 / 13 / 28% of the account (lab 11 / 12 / 25). For the richest that is about 79% of the money on the exchanges, close to a forced close. Do not assume it comes back |

## Sameness
After the repair the closest book is still hedged Filing Drift: daily correlation 0.62 with greenest, 0.68 with balanced. The richest is closest to the Shared Coin Account (0.56). All are under 0.7 now.

## What to plan on
- Keep the lab's plan of 7, 8 and 10% a year. The 2013-21 figures at double costs (6, 8, 10%) say the same.
- Plan on worst falls of 10 to 20%, not 3 to 8%, and on 55 to 60% green weeks.
- None of the three is a new edge. Each is a way to hold books that already run.

## Not checked
The books' own rules and fills, margin of the US part at 1.5x, whether IWM can be borrowed, taxes, moving rupiah, minimum orders book by book, the lab's red-run table and its bootstrap of green shares, the 557 trials, the round 22 add-ons.

## Files
`pan.py` (panel), `rb.py` (blind build), `var.py` (the lab's lists, one change at a time), `beta.py` (who is hedged), `attack.py <part>`, outputs in `data/*.txt`.
`returns_<account>_corrected.csv` (repaired), `returns_<account>_on_paper.csv` and `units_2027_on_paper.csv` (books on paper only), all at normal costs; double costs in `data/`.
