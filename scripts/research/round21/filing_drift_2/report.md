# Buy the news earlier (lab filing_drift_2)

**Verdict: buy Filing Drift's own picks at the first auction after the SEC accepts the report. 27.5% a year in the rolling proof against 20.6% with today's fill.
Reading the earnings release adds nothing. This is the same bet as Filing Drift with a faster fill, so it should replace that book's fill, not become a second book.**

Tier: WIN, as a change to an existing book. The extra return itself is only moderately sure (t 2.0, and 2020 went badly wrong).

## The rule
1. Every 10-Q and 10-K of US companies worth $50m to $2bn. Score it with Filing Drift's 12 models (round 20), refitted each January, price facts as of the last close before the fill.
2. Read the acceptance second. Allow 30 minutes. Accepted before 15:25 New York on a trading day: buy at that day's open (if still ahead) or close. Later: buy at the next session's open.
   Names without an opening price (dead companies in the data) wait for the close. No print that day: wait up to three sessions, else skip.
3. Buy when the score beats 97, 98 or 99% of the past 250 sessions' scores, price at least $2, half-spread under 1.5%. 10 or 20 equal slots, held 10, 21 or 42 sessions, no stop. Cash earns T-bills.
4. 54 versions (3 size bands, 3 cuts, 3 holding times, 2 slot counts). Each January the best five by Sharpe since 2014 trade the next year, a fifth each.
5. Hedged form: short IWM against the invested part. Eleven versions (never; or 50% or 100%: always, when IWM trails SPY over 21, 63 or 126 sessions, when IWM is under its 200-day average). Best Sharpe so far, chosen each January.

## Rolling proof, 2016 to 21 December 2026, after costs, 1x, three seeds, printed prices only
| Fill | a year | Sharpe | worst fall | 16 17 18 19 20 21 22 23 24 25 26 |
|---|---|---|---|---|
| Round 20's (close of the session after filing day) | 20.6% | 1.37 | 38% | 38 23 -13 6 48 -6 14 26 24 51 31 |
| Same evening's decision, next open | 23.3% | 1.53 | 37% | 45 20 2 10 2 0 25 38 31 62 35 |
| First close after acceptance | 25.0% | 1.61 | 37% | 46 21 -11 2 59 10 20 30 25 43 47 |
| **First auction after acceptance** | **27.5%** | **1.77** | **33%** | 47 27 13 8 -7 9 34 43 39 50 54 |
| **The same with the IWM hedge** | **26.9%** | **2.24** | **8%** | 30 27 12 9 5 11 43 29 40 43 55 |

- Costs: measured spread plus 0.05% a side. At 2x: 20.8% plain, 17.3% hedged. Paying two half-spreads at the open: 24.8%.
- Without the best year: 25% plain, 24% hedged. Resampled months, 90% range: 17 to 39% plain, 20 to 35% hedged.
- Simple form ($50-300m, cut 0.98, 21 sessions, 20 names): 29.6% a year, 788 trades on 495 buying days, 60% winners, average 7.1%, median 4.1%.
- Hedge worst fall: 8% depends on the version the procedure picked. Before the print repair the same procedure gave 19%. Expect 10 to 20%.

## Luck checks
- 150 random pickers, same months, band, fills and costs: 3.4% on average, best 9.1%. SPY 14.2%, T-bills 2.3%, IWM 9.6%.
- The gap between new and old fill, over IWM: +1.4% on 859 picks (512 days, t 5.5). Random names of the same months: -0.15%, best of 2,000 draws +0.54%. Median pick only +0.4%, so a minority carries it.
- As a change to the book: +5.5 points a year, t 2.0. Nine of 11 years better; 2020 was 56 points worse and 2025 one point.
- Untouched season, reports of October to December 2026: 22 picks over 0.97 moved +4.7% over IWM before today's fill (t 2.0). **After today's fill they lost 1.7% to IWM**, so the paper book may be arriving late.

## Is the clock right?
Yes. The SEC dates anything accepted after 17:30 New York on the next business day. In every year 2014 to 2026 no report before 17:25 carries the next day's date and 92 to 100% after 17:35 do (`clock_test.py`).
A clock a few hours off would have given fake early fills.

## The earnings release adds nothing
- With perfect hindsight (every 10-Q figure known at the release) the simple form makes 37.8% a year. That is an upper bound, not a strategy.
- Releases read by our parser (total assets right 98%, revenue 93%, net income 87%; cash flow present in about 30%): buying at the release, else at the report, 29.3% against 29.6% for the report alone (one seed, before the print repair), difference t -0.2.
- Why: on the same 6,654 filings the release score agrees 0.73 with the report's. Picks over 0.98 earn 5.3% from the release; the upper bound 9.3%. The missing part is in figures the release leaves out.
- Coverage: 66% of the releases that came first were read; the rest waited for the report.

## Do-not-buy list
- Small companies whose report voices going-concern doubt: -6 to -7% against IWM in 63 sessions (1,686 reports, t -2.5 to -5.4), behind the rest in 9 of 10 years; 2020 was the exception. Reports that grew by over 25%: -6.2% (t -6.3).
- It does not improve this book: only 39 of 997 picks carry the doubt, and they did well. Vetoing them: Sharpe 2.14 against 2.10, inside the range of random vetoes (best 2.18).
- Useful for other small-company books. List: `data/do_not_buy_going_concern.parquet` (3,784 reports, 1,122 companies), with the evening each was known.
- New risk-factor sentences were not tested: www.sec.gov refuses our reader (403) and we do not go round it. Report length and new item headings stood in for them.

## Sameness
Daily correlation with Filing Drift: 0.77 plain, 0.56 hedged. The hedged one passes the 0.7 line only because of the hedge. It holds the same names: never run it beside the old book as if it were new.

## What could break it
- **Speed.** One session late at the close gives 20.2% (before the repair): the whole gain is gone. The scan must run after 17:35 and before 9:00 New York, and again before 15:30.
- **Size.** Names trading over $1m a day only: 18.2%; over $250,000: 25.6% (both before the repair). This is a small-account strategy.
- **Opening prints** in small companies are thin. Paper fills must record the real opening quote.
- The model choices come from round 20, which saw these years. Only the last three months are untouched, and they are few.

## Faults found
- `lib.py` array `R` holds 0 on days without a print, so testing it for gaps finds nothing. `P` is the one that is empty. 23 of 851 picks here had no price on the buying day. Repairing that cut 30.0% to 27.5%.
- This lab's earlier numbers in NOTES.md (29.6%, 30.0%, hedged 27.4 to 27.8%) are from before that repair.

## Live feed
data.sec.gov submissions (acceptance time) and company facts (figures), free, no key, minutes after acceptance; Yahoo for opens and closes; Filing Drift's code already reads the figures. Missing: a scan at the two times above and an at-the-open paper order.

## Files
`early.py` (tables, models), `prints.py` (final numbers), `checks.py`, `placebo.py`, `clock_test.py`, `fresh2.py`, `prtable.py` and `rows.py` (releases), `hand.py`.
`returns_fast.csv`, `returns_fast_hedged.csv`, `returns_fast_close.csv` (fallback without an opening order). `trials.csv`: 1,924 rows.
