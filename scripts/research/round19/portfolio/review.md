# Review of the portfolio lab (2026-12-22)

I rebuilt the three accounts from the return files with my own code (`review_portfolio/`), written from `FREEZE.md` and `report.md`.
I read the lab's code before writing mine, so this checks the arithmetic; it is not a blind rebuild. It imports nothing from the lab.

## Verdict
**The arithmetic is right. The risk is understated for the two levered accounts, above all the moonshot.**
My daily returns match the lab's files to eight decimals. No weight saw the future. The planned returns are a fair cut for luck.
The fault: the chance of falling by half leaves out a crypto crash day that the lab's own report describes.

| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Lab, tested 2022 to Nov 2026: a year / worst fall | 29.8% / 10.7% | 48.9% / 13.2% | 76.8% / 15.2% |
| Rebuilt, same period | 29.8% / 10.7% | 48.9% / 13.2% | 76.8% / 15.2% |
| Rebuilt, to 21 December (approximate) | 28.5% | 46.6% | 72.7% |
| Rebuilt, books chosen each January by past Sharpe | 27.3% / 9.5% | 36.9% / 18.4% | 44.6% / 26.0% |
| Rebuilt, crypto at 1x | 29.8% / 10.7% | 31.1% / 8.7% | 46.7% / 12.5% |
| Rebuilt, 2x costs | 21.8% / 12.0% | 37.0% / 13.4% | 59.4% / 15.9% |
| Lab plan: a year / bad-case fall in 3 years / chance of losing half | 14.0% / 24% / under 0.1% | 20.8% / 26% / under 0.1% | 28.2% / 36% / 0.2% |
| **Corrected plan: a year (5% to 95%)** | **12% (-2 to 29)** | **17% (-5 to 43)** | **22% (-12 to 62)** |
| **Corrected: worst fall in 3 years, middle / bad case (1 in 20)** | **15% / 30%** | **18% / 42%** | **24% / 60%** |
| **Corrected: chance of falling by half in 3 years** | **under 0.1%** | **1.2%** | **15%** |
| Corrected: chance of being down after 3 years | 8% | 10% | 14% |
| Corrected, and the edge is half of planned: a year / chance of falling by half | 5.7% / 0.2% | 6.5% / 3.6% | 7.4% / 20% |

"Falling by half" is measured from the highest point reached.

**What the correction assumes.** One crash day in ten years, on average, in which the crypto books are closed at the worst prices of 2025-10-10. The size comes from the
lab and its reviewers (Flow -27%, Listing Short -46% per 1x). The frequency is my guess, and so is the assumption that the loss is locked in. It is harsh for Steady,
which at 1x would probably not be closed out: on that day the rebuilt accounts ended up 1.0%, 4.1% and 5.7% at the close.

| How often such a day comes | Steady: a year / half | Aggressive | Moonshot |
|---|---|---|---|
| Never | 13.7% / 0% | 20.2% / 0% | 27.9% / 0.3% |
| **Once in 10 years** | **12.4% / under 0.1%** | **16.8% / 1.2%** | **22.1% / 15%** |
| Once in 5 years | 11.1% / 0.1% | 13.4% / 3.6% | 16.6% / 26% |

## What I would change
1. **Moonshot: crypto at 1.5x, not 2.5x.** With the crash day in, 1.5x plans 17% a year with a 1.4% chance of falling by half. 2x gives 20% and 5%. 2.5x gives 22% and 15%.
2. **State the notional.** At peak the crypto books hold 1.7, 3.4 and 4.2 dollars of positions per dollar of crypto money. `FREEZE.md` set a limit of 3.
   Aggressive and moonshot break it, and the report does not say so.
3. **Raise the smallest account sizes.** At $21,000 and $14,000 each IDX book gets about Rp 52m and Rp 34m, but the IDX returns come from Rp 100m books.
   At those sizes the IDX part is not what was tested. Steady at $46,000 gets Rp 99m a book, which fits.

## What I tried to break
| Attack | Result |
|---|---|
| Weights that saw the future | None found. Changing all data after a January leaves that January's weights the same |
| Weights fitted on all of the data, on purpose | 30.3%, 47.7%, 79.9%. Knowing the future would have added almost nothing |
| Weights one year out of date | 28.0%, 43.6%, 67.8% |
| **Books picked with hindsight** | **The real weakness.** Three hundred random menus per account from the reviewed books: median 37% (aggressive) and 48% (moonshot). The lab's menus beat 93% and all of them on return, 70% and 89% on Sharpe |
| Books chosen each January by past Sharpe | 27%, 37%, 45%. By past return: 38%, 47%, 56%. The list they choose from still has hindsight in it |
| Luck shrinkage | My own cut (1.75 standard errors off each book, the average luck of the best tenth of pure noise) plans 12%, 18%, 27% with the crash day in. The lab's cut is as strict or stricter, except for Discount Snapback (9% planned, 3% on mine), Trend State (9% against 7%) and Engine A (18% against 17%) |
| Leverage costs | No missing loan cost found: the crypto books pay funding inside their returns, and Engine A's 3x funds carry their own. Letting books drift, with crypto reset monthly for a fee, gives 30.6%, 49.6%, 75.9% |
| Correlations in a crash | Crypto stayed independent: in the worst tenth of weeks for IDX or US books, the crypto books still gained. IDX and US do fall together: correlation 0.18 in 2022-26, 0.31 over 21 days since 2011. In February and March 2020 the IDX books lost 16% to 31% and the US books 23% and 41% |
| Those crashes put into the forward paths | Drawing IDX and US days from 2011 on moves the bad-case fall from 23%, 26%, 35% to 26%, 28%, 36% |
| Dates across markets | Moving IDX a day earlier, US a day later, or both changes the return by 0.1 point and the worst fall by at most 0.4. No signal crosses markets, so a wrong date cannot create profit |
| Books counted twice | None is entered twice, and overlap is inside the simulated returns. But the IDX books are one bet: Leaders against Pyramid 0.67, against Neural Rank 0.65, against Trend State 0.49. Moonshot without Pyramid makes 75.8% with the same fall, so Pyramid can go |
| One book carrying it | Without Flow Book v2 the worst fall is 26% (aggressive) and 37% (moonshot), as the lab says |
| One year | Without 2025: 18.6%, 32.9%, 47.7% |

## Not checked
- **Margin rules.** At what loss an exchange closes these books, and whether it closes winning shorts first. This decides whether the moonshot's 15% is too high or too low.
- **How often a day like 2025-10-10 comes.** There is one in the sample. The 27% and 46% are the reviewer's and the lab's figures; I did not recompute them.
- **Exchange failure.** I kept the lab's guess of 1.5% a year for each exchange.
- **The books themselves.** I took each return file as given. The 2x-cost row uses each reviewer's yearly figure, spread evenly over the days.
- **Holdings.** No position files are saved, so I could not count shared IDX stocks or coins shorted by both crypto books. Correlation stands in for that.
- **Crypto in a 2020-style crash.** The crypto books start in 2022, so their independence in a global panic is untested.
- **December for the crypto books** comes from write-ups, not daily files. The Listing Short figure (-4.9%) uses a BTC-only hedge, the worst of the lab's versions.
- Market impact, taxes, and real spreads.

## Files
`review_portfolio/`: `base.py` (panel, weights, simulator), `r1.py` (rebuild), `r2.py` (attacks), `r3.py` (menus), `r4.py` (forward paths), `r5.py` (2x costs, 1x, self-checks). About 650 account runs on history, 600 of them the random menus.
