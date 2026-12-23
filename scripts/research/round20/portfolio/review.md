# Review of the round 20 portfolio lab (2026-12-24)

I rebuilt the three accounts from the return files with my own code (`../review_portfolio/`). I read the lab's code first, so this checks the arithmetic; it is not a blind rebuild.
My code takes nothing from the lab except its list of book files, for the menu test.

## Verdict
**The arithmetic is right and the planned growth is fair. The tested growth is mostly hindsight in the choice of books, and the moonshot's chance of losing half is about 8%, not 3.7%.**

| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Lab, tested 2022 to Nov 2026: a year / worst fall | 44.7% / 10.3% | 61.6% / 11.7% | 76.6% / 20.8% |
| Rebuilt, same books | 44.7% / 10.3% | 61.6% / 11.7% | 76.6% / 20.8% |
| **Rebuilt, books picked each January from the past** | **26.8% / 9.7%** | **31.8% / 10.3%** | **33.3% / 10.6%** |
| Rebuilt, no picking: every book in the lab's pool with a year of history | 20.7% / 8.1% | 30.4% / 7.6% | 33.2% / 7.6% |
| Lab plan: a year / bad-case fall / chance of losing half | 14.6% / 27% / under 0.1% | 20.3% / 37% / 0.5% | 23.7% / 48% / 3.7% |
| My simulator with the lab's assumptions | 15.0% / 26% / under 0.1% | 21.1% / 36% / 0.4% | 24.9% / 48% / 3.7% |
| **Corrected plan: a year (5% to 95%)** | **14% (-3 to 34)** | **20% (-5 to 49)** | **23% (-8 to 62)** |
| **Corrected: worst fall in 3 years, middle / bad case (1 in 20)** | **14% / 32%** | **17% / 43%** | **21% / 54%** |
| **Corrected: chance of falling by half in 3 years** | **0.1 to 0.2%** | **1.6%** | **8%** |
| Corrected: chance of being down after 3 years | 8% | 9% | 12% |
| Corrected, crash day every 5 years: a year / half | 12% / 0.7% | 16% / 5% | 18% / 17% |
| Corrected, half the planned edge: a year / half | 8% / 0.5% | 10% / 4% | 11% / 14% |
| Corrected, Flow Book earns nothing: a year / half | 10% / 0.4% | 10% / 3% | 9% / 13% |
| Corrected, each book's plan without its best year since 2022: a year / half | 10% / 0.4% | 12% / 3% | 12% / 12% |

"Falling by half" is measured from the highest point reached. The chance moves by up to 1.4 points between random seeds for the moonshot.

**What the correction changes.** The lab lets a crypto crash day and a stock crash meet only by chance. I let half of the crypto crash days start a repeat of 20 February to 31 March 2020 in the
stock books. The reason: bitcoin crashed with stocks in March 2020 (from memory, not recomputed), while the stock books barely moved on 10 to 13 October 2025. The one-half is my judgement.
I also let books of one place share most of the error in their planned return (Vote Book and Neural Three use the same neural nets), and draw longer stretches of days (42 on average, not 21). The first change does nearly all of the work.

## What I would change
1. **Moonshot: crypto at 1.75x or less, or drop it.** At 1.75x it plans 20% with a 3% chance of losing half. Aggressive plans the same 20% with 1.6%. At 2x the moonshot is 22% and 5%, at 2.25x 23% and 8%.
2. **Split each crypto book over both exchanges.** With one book per exchange and half the money on each, Flow Book holds 3.5 (aggressive) and 3.9 (moonshot) dollars per dollar there at its peak, and loses 67% and 75% of that money at the worst prices of 10 October 2025. Its own reviewer set 2x as the ceiling.
3. **Quote the January-picked line, not 45, 62 and 77%.**

## What I tried to break
| Attack | Result |
|---|---|
| Weights that saw the future | None. Random numbers in place of all later data leave each January's weights the same. Weights fitted on all data on purpose do no better: 41.9%, 57.2%, 69.0% |
| **Books picked with hindsight** | **The real weakness.** 200 random menus per account, same shape, from the lab's pool: median 21%, 29%, 33% a year. The lab's menus beat at least 99% of them on return and 96% or more on Sharpe |
| January picks by past return instead of Sharpe | 40%, 48%, 50%, with falls of 15%, 21%, 24%. The pool still holds only books that survived to 2026 |
| Luck shrinkage | Applied to every book. The lab changed one cut before combining (mean of all years, not the lower of two); undoing that changes none of the six plans. A harder cut on Flow Book (14% instead of 18%) plans 13%, 18%, 20% |
| Leverage costs | None missing in the accounts: crypto books pay funding inside their returns, Engine A's 3x funds carry their own, no US borrowing is used. Letting books drift with a monthly paid reset: 44.2%, 60.8%, 75.7% |
| 2x costs | 36.5%, 49.1%, 60.6%. Better than the lab's 33.7, 46.3 and 57.3%, because the Vote Book's review does give a 2x figure (28.4% a year) and the lab says it does not |
| Correlations in a crash | In the worst tenth of weeks for each of the four stock books, Flow Book gained on average, and Lean gained in three (-0.3% a week in Filing Drift's). The stock books do fall together: in February and March 2020 Vote -16%, Neural Three -26%, Engine A -26%, Filing Drift -7% |
| Dates across markets | IDX a day earlier, US a day later, both, and the reverse of both: at most 0.2 point of return and 0.8 of worst fall. No signal crosses markets |
| Books counted twice | None entered twice. Vote Book and Neural Three: correlation 0.44 daily, 0.51 over 21 days since 2011. Flow Book and Lean: 0.16 daily. Overlap is inside the simulated returns |
| One year | Without 2025: 28.2%, 43.2%, 53.6%. Also at 2x costs: 21%, 32%, 40% |
| One book | Without Flow Book: 41.7%, 50.6%, 60.5%, worst fall 11%, 19%, 27%. It gives 21%, 34% and 42% of the tested profit |
| December 1 to 21 | -1.8%, -1.6%, -2.2%, as the lab says. Neural Three lost 12.6% |

**Big Money Lean is the thinnest leg.** It enters the tested accounts only in January 2025. Its review shows 12.5% a year until September 2025 (t 1.05) and 128% after that. Without 2026 my cut plans 3% a year for it, not 15%.
The lab's own rules had dropped it. It is in to avoid one crypto book carrying everything, which is a fair reason, but it should not get more money until paper trading confirms it.

## Not checked
- **How often a crash day comes, and whether the loss is locked in.** Once in ten years is the lab's guess and I kept it. The 27% and 28% losses are the reviewer's and the lab's figures; I did not recompute them.
- **Exchange margin rules** and forced closing of winning shorts. The 1.5% a year chance of an exchange failing is also a guess.
- **Crypto books in a 2020-style panic.** Flow Book's file starts in 2022 and Lean's in November 2023.
- **The books themselves.** I took each return file as given. The hindsight factors are the lab's judgement. The 34% a year at 2x costs for Lean is the lab's figure; I could not find it in the review.
- **Real spreads for Filing Drift** (companies of $50-300m). At 2x costs it is no better than SPY.
- **Shared holdings.** I did not count stocks held by both IDX books or coins held by both crypto books. Correlation stands in for that.
- The lab's tables for the other books: what each one adds, the step-by-step mix, the leverage table and the Taiwan figures.
- The crypto part of December is from a write-up for Flow Book, not a daily file. Taxes, market impact, and moving rupiah abroad.

## Files
`../review_portfolio/`: `base.py` (panel, weights, simulator), `r1.py` (rebuild, future data, dates), `r2.py` (costs, drift, one book, crashes), `r3.py` (menus), `r4.py` (forward paths), `r5.py` (exchange split, self-check), and their output in `out_r1.txt` to `out_r5.txt`.
