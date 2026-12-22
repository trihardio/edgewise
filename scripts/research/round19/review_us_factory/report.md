# Review of us_factory (2026-12-22)

I rebuilt both rules from raw files (filing indexes, Form 4 table, Yahoo bars, fails-to-deliver closes, 10-Q share counts) with my own matching and simulators, then read the lab's code.
I found no use of future data and no missing dead companies in either one. Both results are thinner than the headline.

| | Lab: a year, Sharpe, drawdown | Rebuilt | Verdict |
|---|---|---|---|
| Lock-up Fade | 11.7%, 0.91, 20% | **11.6%, 0.95, 24%** | HOLDS as a moonshot; nothing earned since 2022 |
| Insider Scorecard (measured spread) | 8.5%, 0.55, 44% | **7.7%, 0.51, 42%** with the lab's 28 facts; **3.3%, 0.27, 43%** with facts I chose without seeing theirs | WEAKER; no proven gain over the index |

## Lock-up Fade
Years rebuilt: 2014 7, 2015 -4, 2016 12, 2017 8, 2018 18, 2019 30, 2020 32, 2021 54, 2022 1, 2023 0, 2024 -3, 2025 -1, 2026 8. Correlation with the lab's daily returns 0.93.

- **Gaps explained.** My first version made 9.4%. It skipped dead names with no printed price on the entry day; the lab waits up to three sessions. With that rule I get 11.6%. I match 174 of the lab's 180 trades for the 30%-gain filter (15 sessions before, $10m), and 7 of those differ by more than 1%.
- **Few trades.** 212 stocks in 13 years, +3.9% each after costs and 25% borrow, 61% winners, t = 2.5 counting entry months. Without the best 5 stocks 8.0% a year, without the best 10 5.7%.
- **It stopped.** 2022 to 2026: 28 stocks, -1.2% each, 1.0% a year. Without 2019 to 2021 the chain makes 4.6%.
- **The 30% gain filter came from looking at all years** (the lab says so). Without it I get 4.5% a year, Sharpe 0.35, drawdown 44% (`returns_lockup_no_gain_filter.csv`); the lab says 3.8%.
- **Costs.** 2x costs 10.6%. Borrow at 50% a year 8.3%, at 100% 3.1%. One session late 9.2%. Expiry dates 60 and 45 sessions early give 0.0% and 2.7%, so the date matters.
- Beta to IWM is 0.03: this is not market exposure. No interest is credited on idle cash, which is on the safe side.
- **NOT CHECKED:** real borrow fees and whether shares could be borrowed. No free history exists. Hot new listings are the expensive ones, so this can remove the whole result.

## Insider Scorecard
Corrected years: 2013 13, 2014 18, 2015 -7, 2016 8, 2017 4, 2018 -12, 2019 57, 2020 7, 2021 26, 2022 -6, 2023 32, 2024 3, 2025 5, 2026 -21.

- **The arithmetic is right.** The lab's scores on my prices in my simulator give 8.2% (18.8% on the assumed costs; lab 8.5% and 18.6%). Of 3,344 matched picks, 270 differ by more than 1% in return, nearly all dead names with thin prints, and the average is the same (1.46% against 1.49%).
- **One fault, repaired.** Dead names have no highs and lows, so the lab charged them the median spread of all stocks. Charging the median of their own size group gives 7.7%, Sharpe 0.51 (`returns_insider_scorecard_corrected.csv`).
- **It is mostly the market.** Against SPY and small caps the extra return is 4.1% a year with t = 1.0. SPY at the same volatility made about 13% before dividends. On the assumed costs the extra is 13.9% a year (t = 3.5), so everything rests on the spread really paid.
- **The choice of facts matters.** My own facts, picked before I saw the lab's: -1.7% on all my events, 3.3% on events that also pass the lab's filters, 6.6% after adding seven of the lab's facts. Random sets of 20 of the lab's 28 facts: 1.4% to 10.1%, middle 6.5%.
- **A few winners carry it.** 3,559 events traded. Without the best 5: 5.2%. Without the best 10: 3.5%. Without the best 20: 1.1%. The largest is SAVA in December 2019, a real price move.
- **Cost and fill.** At 2x the corrected costs -9.6%. Bought at the close instead of the open -0.7%. 2024 to 2026 lost 2.9% a year in the lab's own file.
- **Rule text to fix.** The lab sells h sessions after the entry session, so a "5-session" trade is held through six closes. Counting the entry day as day one gives 6.2%. The rule also needs prints on more than 30% of the last 60 sessions, which the description leaves out; without that filter my own version loses about 3 points a year.
- Purchase filings that were amended later are left out. That uses later knowledge but changes nothing (384 events, +0.1% each).
- **NOT CHECKED:** whether the opening auction would fill at the Yahoo open in stocks this small.

## What to do
Paper trade the Lock-up Fade only to record borrow fees and availability. Do not fund the scorecard until paper fills show a round trip near 0.5%, not 1.0%.

## Run
`ipo_raw.py`, `lock_own.py`, `lock_book.py`, `lock_gap.py`, `lock_stress.py`; `ins_events.py`, `ins_book.py`, `ins_cmp.py`, `ins_gap.py`, `ins_gap2.py`, `ins_only.py`, `ins_ablate.py`, `ins_stress.py`, `ins_final.py`; `check.py` (asserts).
