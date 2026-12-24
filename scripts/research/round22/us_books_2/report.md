# Lab us_books_2: the US books, better (24 December 2026)

Everything is judged by the difference on the same days, on a repaired price table (`repair.py`: 6.4 of 26 million issuer-days since 2010 were silent zeros).
Chains run 2016 to 21 December 2026; each January the version is chosen from earlier years only. Numbers include Treasury bills on idle cash.

## What came out

| Account | a year | Sharpe (over bills) | worst fall | 2x costs | without best year | tier |
|---|---|---|---|---|---|---|
| Filing Drift, first auction, as on paper | 26.4% | 1.70 (1.54) | 33% | 20.1% | 24.2% | base |
| the same, hedged at the measured borrow | 25.5% | 2.10 (1.89) | 9% | | 23.2% | base |
| **Filing Drift, fresh news only** | **33.0%** | **2.09 (1.93)** | **24%** | 25.5% | 30.4% | WIN |
| **the same, hedged** | **30.9%** | **2.51 (2.30)** | **7%** | 23.1% | 28.5% | WIN |
| **Report Day** (new, uses 2.5% of the account) | **10.6%** | **1.88 (1.45)** | **7%** | 5.2% | 8.9% | WIN, thin |
| Report Week (same reports, kept 1 to 21 days, index short) | 10.6% | 1.63 (1.26) | 13% | 6.2% | 9.7% | MOONSHOT |
| Insider Scorecard bought in the evening, 2024-01 to 2026-03 only | 16.3% (11.4% today) | 0.93 (0.68) | 20% | | 15.1% | MOONSHOT |
| Fresh Filing Drift hedged + Report Day on its free cash | 40.0% | 2.82 (2.63) | 11% | | 37.9% | for the portfolio step |

The first four rows and the last pay 10 bps more than our table's open, because labs ndx_earnings and ndx_stocks_in_play measured the real opening auction 4 to 9 bps worse. At 30 bps worse
fresh still makes 31.7% (hedged 29.3%). The 2x-cost column of Filing Drift was run at the table's open.

By year, 2016 to 2026:

| | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Filing Drift hedged, as on paper | 27 | 27 | 12 | 9 | 4 | 13 | 42 | 25 | 39 | 42 | 50 |
| Fresh only, hedged | 29 | 30 | 22 | 17 | 17 | 7 | 42 | 26 | 50 | 52 | 56 |
| Fresh only, plain | 46 | 31 | 27 | 15 | 10 | 1 | 38 | 40 | 53 | 62 | 53 |
| Report Day | 12 | 10 | 12 | 12 | -1 | 3 | 5 | 30 | 13 | 15 | 8 |
| Report Week, hedged | 16 | 9 | 20 | 17 | -9 | 2 | 12 | 17 | 16 | 20 | 1 |

## 1. Filing Drift, fresh news only (a change to a book that is on paper)
**Rule.** Take the picks of the live book unchanged (reports 10-Q and 10-K, score over .97 to .99, companies of $50 million to $2 billion, bought at the first opening auction after acceptance, kept
10 to 42 sessions, 10 or 20 places). Skip a pick when the company's results release (8-K item 2.02) could first be traded 3 or more sessions before the buying session. No release at all counts as fresh.
- **Why it works:** many small companies publish results days before the formal report. The market has read the numbers by then: those picks earn 1.6 to 2.5% over IWM in 21 sessions, fresh ones 5.5%.
- Difference on the same days: +5.1 points a year plain (t 2.9), +4.2 hedged (t 2.3), better in 9 and 10 of 11 years. The limit itself is chosen each January (always 2, 3 or 4 sessions).
- Luck: 60 random lists of the same length never did as well; every limit from 2 to 6 sessions helps; it also helps on the score that round 21's reviewer built blind (Sharpe 2.53 against 2.24, same return).
- Simple form ($50 to 300 million, score over .98, 21 sessions, 20 places): 656 trades on 425 buying days, 61% win, +8.0% on average, +20.7% when right, -11.8% when wrong; 27.9% a year against 2.5% for 200
  random pickers of the same months. Green: 60% of days, 68% of weeks, 77% of months, worst day -7.5% (hedged 59, 65, 78 and -6.1%).
- Sameness: 0.92 with round 21's first-auction book (hedged 0.87). It replaces that book, it does not stand beside it.

## 2. Report Day (new)
**Rule.** US companies of $500 million or more with a half-spread under 0.5%, on the day of a fresh 10-Q or 10-K. Score z = percentile of (21-day score of the live book + a score trained the same way on the first
day alone); in the simple form z over .95. Accepted after 16:00: buy 15 minutes after the acceptance second if it trades (minute bars), otherwise at the next opening auction. At most 5 names, a fifth of the account
each. Sell everything at that day's close. The chain averages the best 20 of 81 versions (three scores, cut .90, .95 or .98, optional "only if already up 0 or 2%", 5, 10 or 20 names).
- Costs charged: evening purchase and sale together four half-spreads plus 10 bps, opening two half-spreads plus 20 bps.
- Simple form: 788 trades on 386 days, 56% win, +1.12% on average, +5.3% when right, -4.3% when wrong: 19.2% a year, fall 23%, 5.9% at 2x costs. 200 shuffled scores: mean -8.8%, best -1.5%.
- Chain: a trade on 16% of days, 60% of the 439 trading days green, 51% of the trading weeks and 59% of the months over bills, worst day -3.2%.
- All 162 versions beat bills. The same names 5, 2 and 1 sessions earlier: -0.1, 0.0 and -0.4% from opening to close; on the report day +1.6% (t 7.7).
- **The money is made early.** Before costs, to the close: +2.4% from 15 minutes after an evening acceptance (+2.4% still after an hour), +1.6% from the opening, +1.4% from 09:31, +1.0% from 09:35, +0.5%
  from 10:00. Costs are about 0.7%, so at 09:35 the book as a whole earns no more than bills. No order in the evening or in the
  opening auction, no Report Day.
- The variant without the auction (evening first; otherwise only names that open 2% up, bought 09:31): 9.2%, Sharpe 1.81, fall 5%, 5.7% at 2x costs. Safer to run.
- Shorting the worst reports adds return (12.3%) and dies at 2x costs (2.9%): left out.
- Different from all 216 older return files. Correlation with fresh Filing Drift hedged: 0.09. On that book's free cash it adds +6.9 points a year (t 4.9, 11 of 11 years; at equal risk +3.6, t 2.9).
- **Size limit:** between $300 million and $2 billion about $15,000 changes hands in the half hour after the purchase (median). Fine up to roughly $50,000 of account, not for more.

## 3. Report Week
The same purchases kept 1, 3, 5, 10 or 21 sessions with an S&P short of the same size. The first close is not the end: over IWM +0.6 to +1.5% more in five sessions (t 2 to 4), also above $10 billion (+0.6% the next
day, t 3.5). Weaker than Report Day at equal risk and half the same bet (0.54): use it only where the same-close sale is not possible. 2026 made only 1%.

## 4. Insider Scorecard, bought in the evening (a change to a book that is on paper)
**Change.** The live Insider Scorecard buys at the opening after the filing. Buy instead from 30 minutes after the evening acceptance until 20:00 New York, never more than a fifth of what trades, and the rest at the
opening as today. Filled at the HIGH of each minute (free minute bars with volume, all 27 months from January 2024 to March 2026).
- 16.3% a year instead of 11.4%, Sharpe 0.93 instead of 0.70, better in 19 of 26 months: +4.3 points a year (t 3.0). All seven settings (5, 30 or 60 minutes, account of $20,000 to $500,000, a tenth or a fifth
  of the volume) gain 2.8 to 5.0 points (t 2.4 to 3.4).
- **Fresh proof:** the settings were fixed on 18 months. The nine months downloaded afterwards gave +4.9 points a year (t 2.5, 7 of 8 months better).
- Why: these picks open 2.7% higher than they closed, and half of that can still be bought the evening before. At the opening the book lives on the first minute (12.0% a year at the opening, 7.2% five minutes
  later, 2.5% after 15).
- The book itself stays weak: Sharpe under 1, fall 20%, and it loses money at 2x costs over the full history. Tier MOONSHOT, as a second version beside the live one.
- The same change does nothing for Filing Drift (+0.2 points, t 0.2): keep the opening auction there.

## What the leads were worth
- **Late-filing and going-concern vetoes: wrong.** Round 21's -0.4% against +1.4% came from two calendars 230 sessions apart (`round21/vetoes/us_vet.py`). On the right days flagged picks earn more, not less (Filing
  Drift +10.2 against +4.4% in 21 sessions, t 2.8). The veto costs 1 to 4 points a year.
- **Reports a week early:** nothing for the filing, nothing for the release (t -1.2 and -2.1). What the lead had seen is the gap between release and report: section 1.
- **Engine A by the fund-flow clock:** 1,152 versions, honest choice 31.6 against 31.9% at equal swings (t -0.1). Dead. Checking a fifth of the rotation each weekday instead of only on the first session: +1.4
  points (t 1.7, 14 of 16 years): cheap insurance against an unlucky weekday, not an edge.
- **IWM borrow:** 1.1 to 1.8% a year, not 0.3%. It costs the hedged book 0.3 points. A short through index futures is better (+0.8 points, 11 of 11 years).

## What could break it
- The opening auction of the smallest names was not measured; 30 bps worse is survivable, 15 minutes late costs fresh Filing Drift 4.5 points a year.
- Report Day's evening prices are first prints of a minute from one free data set (Hugging Face, source Finnhub) without volume. Bids and asks after hours are unknown; four half-spreads is my guess.
- Report Day has minute bars for 115 months, January 2013 to February 2026. Its 2026 figure is two months of trades and bills after that; the ten months since are untested. Quiet months without bars count as no trade.
- It needs the filing read and scored within 15 minutes of acceptance, and a broker that takes orders after hours.
- 2020 to 2022 were thin for Report Day (-1, 3, 5%). It was chosen after about 6,100 versions in this lab, most of them about other questions.
- Autumn 2026 (after the last minute bars) has 24 Filing Drift picks: fresh +2.4%, stale -1.7%. Too few to prove anything.

## Live sources
SEC EDGAR (current filings feed, 8-K item 2.02, XBRL) for the reports and the release date, free; daily prices as the paper books use now. Missing: a free feed of after-hours prices for the Report Day fills.

## Files
`final_fd.py`, `stack.py` (final accounts), `rd_min.py`, `rd_when.py`, `rd_eve.py`, `rd_all.py`, `rd_all2.py` (Report Day), `report_week.py`, `ah_fetch.py`, `ah_book.py` (evening fills). 334 logged tests, about 6,100 rule versions, in `trials.csv`.
