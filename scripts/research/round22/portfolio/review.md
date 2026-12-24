# Review of the round 22 portfolio lab (2026-12-25)

I rebuilt the three accounts from the return files with my own code (`../review_portfolio/`). I read the lab's code first, so this checks the arithmetic; it is not a blind rebuild.
From the lab I took the re-run Lean, Vote Book and Neural Three series, and its panel and table of places for the other books.

## Verdict
**The accounts rebuild to the last digit and the plan is fair: about 13%, 17.5% and 19.5% a year. I found no error that changes a decision. The tested 44 to 70% a year is not a forecast: about 40% of the growth comes from 2025 alone, and Lean is missing from the first three years.**

| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Lab, tested 2022 to Nov 2026: a year / worst fall | 44.3% / 7.8% | 61.1% / 9.6% | 69.6% / 9.4% |
| Rebuilt from the same files | 44.3% / 7.8% | 61.1% / 9.6% | 69.6% / 9.4% |
| **Corrected** (three small haircuts, below) | **43.5% / 7.9%** | **60.0% / 9.6%** | **67.9% / 9.5%** |
| At 2x costs (before the haircuts) | 35.8% / 9.6% | 49.4% / 12.0% | 56.0% / 11.8% |
| Without 2025 (before the haircuts) | 30.7% | 44.7% | 51.6% |
| Books picked each January by my code, average of four ways | 36% | 44% | 48% |
| the same, worst fall, from the best to the worst way | 7 to 19% | 7 to 22% | 8 to 26% |
| Lab plan: a year / bad-case fall / chance of losing half | 13.1% / 25% / under 0.1% | 17.7% / 35% / 0.4% | 19.6% / 39% / 0.9% |
| **Corrected plan: a year (5% to 95%)** | **13.0% (-1 to 28)** | **17.6% (-2 to 41)** | **19.5% (-3 to 46)** |
| **Corrected: worst fall in 3 years, middle / bad case (1 in 20)** | **10% / 25%** | **14% / 35%** | **15% / 39%** |
| **Corrected: chance of falling by half in 3 years** | **under 0.1%** | **0.3% (0.2 to 0.4)** | **0.7% (0.6 to 0.8)** |
| Corrected: chance of being down after 3 years | 6% | 7% | 8% |

"Falling by half" is measured from the highest point reached. The corrected plan is the average of three random seeds, 8,000 paths each; the ranges in brackets for losing half are the three seeds.

## Corrections
1. **Filing Drift is the lucky fit.** The file holds one fit with nine seeds, 25.7% a year. Its own reviewer says that one fit is luck, and that three ordinary fits average 24.0%. I use 24.0%.
2. **Free evening-out.** `review_refill` takes 0.4 points off both Filing Drift and Engine A when the daily resize is paid. I also pay for a monthly reset between the books, as the lab does in its check.
3. **Together** this costs 0.8, 1.1 and 1.7 points tested, and 0.3 points of plan in each account.

## What the report should say more clearly
- **Lean is not in the account before 2025.** It had too little history, so 2022 to 2024 test five books, not six. Everything "both leans in one" adds to the tested account comes from 23 months, mostly the months on which the change was found.
- **The January-pick row shows the calmest of four ways.** 35, 38 and 41% with falls of 7 to 8% are "two a place by Sharpe". In the lab's own file the pick by return falls 14% (steady) and 16% (aggressive). With all 67 books that run now in the pool, the failures too, I get falls of up to 19, 22 and 26%.
- **The lab left 23 of those books out of its pool by hand,** weak ones among them. It did not flatter the result: my wider pool makes more, not less (36 and 44% against 34 and 36%).
- **Flow Book is cut less than the others** (hindsight factor 0.75, the rest 0.5 to 0.6). With 0.5 the plan is 11.7, 14.9 and 16.3%. Of the judgements I tested, this one moves the plan most.
- **Tested falls are daily closes and hold no March 2020.** With today's weights the stock books alone would have cost 8 to 9% of the account from 20 February to 23 March 2020.
- Small: the moonshot's tested Sharpe is 4.04, so 4.0, not 4.1. The text says correlations are halved; the code multiplies them by 0.35. With 0.5 the return moves by 0.1 to 0.3 points.

## Green days, weeks and months
Calendar days, weekends included. My green shares and red runs of the tested accounts equal the lab's in every cell, at 1x and at 2x costs.

| | Tested: days / weeks / months | Tested without 2025 | Tested at 2x costs | **Expect (corrected plan)** | Expect at 2x costs | Longest red run to expect, days / weeks / months (1 in 20) |
|---|---|---|---|---|---|---|
| Steady | 59 / 71 / 80% | 57 / 67 / 75% | 57 / 68 / 73% | **53 / 59 / 66%** | 51 / 56 / 59% | 9 (13) / 5 (8) / 3 (6) |
| Aggressive | 59 / 69 / 81% | 58 / 67 / 77% | 58 / 66 / 80% | **53 / 58 / 65%** | 52 / 55 / 59% | 8 (12) / 5 (8) / 3 (6) |
| Moonshot | 59 / 67 / 85% | 58 / 64 / 81% | 58 / 64 / 78% | **53 / 58 / 65%** | 52 / 55 / 58% | 8 (12) / 5 (8) / 3 (6) |

Tested, 60 to 61% of weekdays and 56% of weekend days are green.

## What I tried to break
| Attack | Result |
|---|---|
| Weights that saw the future | None. Random numbers in place of all later data leave every January's weights the same, 2022 to 2026. My weights, by another method, equal `accounts.json` |
| Returns not shrunk for luck | All six are cut by the written rule; my code gives the same six plans to 0.1 point |
| Books chosen with hindsight | Still the largest weakness. 150 random menus of two books a place make 20, 28 and 30% in the middle; none beat the accounts, and that is what hindsight looks like |
| Leverage costs | None missing in the accounts. Coin funding should be inside the book returns; I took that from their reviews. The moonshot pays 5.5% on its borrowed US part, and at 8% it loses 0.4 points. The IWM short pays 1.5% borrow |
| Correlations in a crash | Every coin crash also starts a March 2020: 12.4% / 28%, 17.1% / 38%, 18.9% / 42%. If IDX and US also lose 10% that same day: bad case 33, 43 and 47%, chance of half 0.3, 2.7 and 3.9% |
| Dates across markets | IDX a day earlier and US a day later, the reverse, and coins a day either way: at most 0.4 points of return and 1.1 of fall |
| Sleeves counted twice | None. One Filing Drift, one Lean, one Vote Book. The two IDX books are the closest pair (0.62 a week since 2022); no other pair is above 0.25 since July 2024. Money by place adds up to 100% |
| Returns glued from two simulators | None that matters. Flow Book is the paper book plus the list's own daily gain (1.4 points a year from 2024), rebuilt from the raw files to the last digit. Lean, Vote Book, Neural Three and Filing Drift each come from one simulator |
| One book or a few days | Without Flow Book 42, 52 and 58%. Without Filing Drift the worst fall is 14, 17 and 18%. Without the 20 best days 35, 47 and 53% |

**2025 decides the tested number.** In dollars the Vote Book made 213% and Neural Three 316% that year. 2022 and 2023 alone made 23, 28 and 32% a year.

## Against round 21's six, measured again
- Tested gain: +1.3 (-0.2 to +2.8), +1.2 (-1.0 to +3.4) and -0.3 (-2.8 to +2.3) points a year, as in the report. At equal swings +2.0, +4.1 and +4.8.
- Planned, on the same five sets of paths: +0.5, +1.1 and +0.7 points, bad-case fall 0.7, 0.7 and 2.0 points smaller. The lab says +0.4, +0.6 and about 0. Both are inside the noise: **the changes make the accounts a little safer, and more growth is not proven.**

## Harder cases (corrected: planned a year / bad-case fall / chance of losing half)
| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Half the planned edge | 6.6% / 30% / 0.1% | 7.9% / 40% / 1.2% | 8.3% / 44% / 2.4% |
| Double costs | 6.9% / 30% / 0.1% | 9.5% / 40% / 1.1% | 10.3% / 44% / 2.2% |
| Coin crash day every 5 years, not 10 | 11.3% / 30% / 0.1% | 14.5% / 42% / 1.4% | 15.8% / 46% / 3.1% |
| Coin crash loses 1.5 times as much | 12.5% / 29% / under 0.1% | 16.5% / 45% / 2.4% | 18.1% / 51% / 5.5% |
| Flow Book earns nothing | 9.4% / 28% / under 0.1% | 10.1% / 38% / 0.8% | 10.8% / 41% / 1.5% |
| Each book without its best year | 9.7% / 28% / under 0.1% | 12.3% / 38% / 0.7% | 13.5% / 41% / 1.4% |

At double costs the steady account plans under 3 points over Treasury bills (4% here).

## What I would change
1. Quote the plan as 13, 17.5 and 19.5%, and the tested figures as 43.5, 60 and 68%, always with "without 2025: 31, 45 and 52%" beside them.
2. Say in the table that Lean enters in January 2025, and give the January-pick row as an average with its range of falls.
3. Aggressive is the most I would run. The moonshot adds 2 points of plan and more than doubles the chance of losing half. If coin crashes take 1.5 times as much as assumed, that chance is 1 in 18 over three years.

## Not checked
- **The books themselves.** I took each return file as given. I did not run the Lean, Vote Book or Neural Three simulators again; Lean and Neural Three equal their reviewers' files. The Vote Book with the 1% band has no reviewer's file, only his printed figures, which it matches to 0.1 point.
- **The judgements:** the hindsight factors, one crash day in ten years, the 25 to 27% coin loss per 1x, 1.5% a year for an exchange that fails.
- **Margin at the US broker.** The lab counts days with the invested share of the older Filing Drift model, without the dead companies. I did not rebuild that count or look up a broker's rates.
- **Forced selling in coins.** After a crash day the moonshot's coin positions stand at 6.8 times what is left (lab's figure). My paths take the loss at the worst price, but not a liquidation below it.
- The accounts with the Nasdaq Day Book, the leverage table, and the "added" points of the other books.
- Real opening auctions, whether IWM can be borrowed, market impact, taxes, moving rupiah abroad, and coin books in a March 2020.

Code: `own.py` (everything), `r1.py` rebuild and colours, `r2.py` attacks, `r3.py` old against new and haircuts, `r3b.py` January picks and random menus, `r4.py` plan and paths, `r5.py` same paths for old and new. Outputs: `out_r*.txt`. Run each from the project root through `scripts/heavy.py`.
