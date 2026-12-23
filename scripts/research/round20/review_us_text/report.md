# Review of us_text: Paper Sellers short (2026-12-23)

**Verdict: WEAKER, no longer a WIN.** Corrected: 1.9% a year, Sharpe 0.34, worst drawdown 23.3% (the lab said 4.7%, 0.72, 9.5%). The filings do fall afterwards. The book built on them is too small and too dependent on its settings to call proven.

## The fault
When a stock's prices end with no sign of a deal, the panel books -50% for anyone holding it. The lab's book does not take that as profit, but its yearly choice of filing types does: `final.py` `pool()` reads `x63` for stocks that ended, and `base.py` builds `x63` from the series for longs.
- 549 cases were scored as a 50% gain for the short. Without the false loss their average return is +0.7%. In my panel they come from 92 companies: 55 filed a closing deal around the last price (Express Scripts, El Paso, Dress Barn), 3 a bankruptcy, 34 nothing. Median last price $20.52 (`ends.py`).
- They sit in the types filed when a deal closes, and those only just cleared the 2% bar:

| Type | Net as scored | Without those cases |
|---|---|---|
| 2.01+5.02 | 2.18% | 1.76% |
| 2.01+5.03 | 2.13% | 1.59% |
| 2.01+3.03 | 2.11% | 1.12% |
| 5.01 | 2.03% | 0.82% |

- In force for 2027 after the repair: 3.02+5.02, 2.01+3.02, 3.02+1.01 without 2.03, form D, 3.02+7.01, 1.01+5.01. The other six drop out.

## Corrected result (the lab's own code, that one repair)
| 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| -0.7 | -0.3 | 0.2 | 0.0 | 7.3 | 2.2 | -16.8 | 0.1 | 8.7 | 3.2 | 6.5 | 15.2 |

- Without 2026: 0.7% a year. Double costs and borrow: 0.5%. One session late: 1.5%. At 2x: 3.4%, drawdown 42%.
- Alpha over IWM and SPY 2.0% a year, t 1.2. SPY's Sharpe over the same days is 0.78 (before bills).
- Fixed setting 2.5 / 2% / 63: 3.5% a year, Sharpe 0.52 (lab 5.5%, 0.78). Mean of all 21 settings: 1.6% (lab 2.2%).

## My own rebuild, written before opening the lab's code
Own events, matching, borrow model, costs and simulator: 3.2% a year, Sharpe 0.85, drawdown 8.9%. Years 2015 to 2026: -0.8, 0.4, 0, 2.1, 0, 1.0, -4.1, 4.1, 8.1, 5.9, 4.6, 18.5. Daily correlation with the lab 0.20: it mostly chose the 2 / 3% bar, holds a third of the exposure, and lives on 2026. The lab's main setting makes 0.5% a year in it.

**Gaps explained**
- The lab's code gives its 4.7% exactly. Its chosen filings in my simulator give 5.1% (lab 5.5%), so the daily book is right.
- The gap is which types get chosen. Four equally fair ways to score a filing gave chains of 1.0%, 1.1%, 2.0% and 2.9% a year.

## How far one setting moves the lab's chain (4.7%)
| Change | Chain a year |
|---|---|
| Bars 0.25 points higher / lower | 2.3% / 5.4% |
| Bars 0.5 points higher / lower | 2.9% / 5.8% |
| Fee ceiling 2% / 5% instead of 3% | -1.3% / 4.7% |
| Fresh after 10 / 42 sessions | 5.6% / 4.1% |
| Risk 0.06% / 0.10% | 4.1% / 5.5% |
| Judged against IWM | 3.9% |
| No hand-set fee for young stocks | 3.7% |
| 30% fee for young stocks in every year | 0.9% |

After the repair, bars of 1.5%, 1.75%, 2% and 2.25% give 4.7%, 5.2%, 1.9% and 1.5%. Picking the better ones now would be hindsight.

**Not in the claim:** `allbooks.py` charges at least 30% a year on stocks younger than 500 sessions, but only in 2021 to 2023. That keeps the SPAC mergers of those years out. It is on the careful side, but those years were picked by hand.

## What holds
- **The signal.** Types chosen each January went on to lose 1.9% against matched stocks in the next 63 sessions, after costs and borrow (2,497 cases, t 4.1 by week, 3.7 by quarter), positive in 9 of 11 years.
- **Times.** Acceptance times are New York time and match the SEC filing index on the 591,233 filings compared (the share rounds to 100%).
- **Fills.** 68 trades in SEC-priced names were booked on a day with no printed price. Their total effect is about zero.
- **Large falls.** 43 trades had a one-day fall over 25% and make 41% of the main setting's profit. I read the list by name and date only; the ones I know are real news. Payouts over 80% are already zeroed.
- **SPAC mergers:** 5 trades of 1,891.
- **Today's borrow fee.** 76 names with an in-force filing in the last 63 sessions: real 1.12% on average, 1.13% charged. Over 252 sessions: real 2.04%, charged 1.15%.

## Not checked
- Borrow fees and shares on offer before 2026-12-23: no free history. The result depends on them.
- The sameness check on the corrected returns (the lab found 0.13 at most for its own).
- The text of the filings, and payouts under 80% missing from the panel.
- The 1,450 earlier versions the lab counts. A Sharpe of 0.34 to 0.72 is not unusual as the best of that many.

## Use
Not a book of its own. A do-not-buy list from the share-sale filings (3.02 pairs and form D) is the better use, and needs its own test.

Files: `returns_paper_sellers_corrected.csv`, `corrected.py`, `fix.py` (the fault), `neigh.py` (one change at a time), `prep.py`, `fee.py`, `events.py`, `measure.py`, `book.py`, `main.py` (own rebuild), `variants.py`, `oos.py`, `faults.py`, `live_fee.py`.
