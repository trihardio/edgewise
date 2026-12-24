# green_days notes (running)
Rules written before any combination was run (2026-12-24)
- Books: the reviewed panel of round 21 (`../../round21/portfolio/mix21.py`, 62 books in dollars, calendar days), with the reviewer's corrected Flow and Lean list books.
  Reverse carry and Miner New stay out (BROKEN in review).
- Main figures at 2x costs. A green day has a return above zero; flat days are counted apart. Interest on idle money is never added.
- Weights: each 1 January, from earlier days only. Chain 2022 to 30 November 2026. December 2026 apart.
- Money: every book takes real money. Crypto perp books at most 2 units a dollar of margin (3 dollars gross), carry 1, IDX 1, US 1. The sum is at most 1.
- Three accounts: greenest (highest past Sharpe), balanced, richest. Shares shown as tested, and again after the cut for luck.
- Traps to test: stale prices (returns that follow each other), carry valued by accrual, overlap of the same bet, hindsight in the list of books.

## Findings so far
- 25 to 40 books at equal risk beat every "best few" choice: Sharpe 3.2 at 2x costs against 1.3 to 2.5 for 3 to 12 books (e1_grid, e2_wide). Weighing by past return is worse than equal risk.
- Round 21's accounts as tested (1x, books chosen with hindsight): 58.8% of days, 69.8% of weeks, 83.1% of months green.
- Books that earn on the red days of the others: carry, Kickoff Short, hedged Filing Drift, Winner Picker, Crash Net, Vol Regime. All IDX books lose with each other (red_days.csv).
- Carry: marked at real prices, but it holds Treasury-bill interest, and one pair (EVAA, 3 December 2026) cost 4.0% in a day, after round 21's cut-off of 30 November.

## Attempt 4 (from 19:55)
- **Changed in lib.py, everything rerun:** Treasury bills are taken off the two carry books (their idle money earned them: 80 to 85% green days with the bills, 63 to 66% without); Kickoff Short is capped at $5,000 of a
  $50,000 account (borrow limits, its review); figures end on 30 November 2026. e1, e2 and e4 were rerun once with a unit mistake of mine (bills 365 times too large, so no carry at all): **use e5 to e10, not e1, e2 and e4.** `data/old/` holds attempt 3's tables.
- e5 (each pool in 12 ways, averages): all books Sharpe 2.9, 55.8 / 66.8 / 78.5% green days, weeks, months. Without the hedged books 1.7, 53.7 / 60.4 / 65.4%. Hedged books alone 3.2, 57.5 / 66.6 / 80.5%. The netted Shared Coin Account changes nothing.
  Carry earned nothing above bills at 2x costs since 2022 except in 2024 (+9 to +10%).
- Paying on red days persists (rank correlation 0.42 to 0.63 from year to year), but hiring the best payers makes a worse account: Sharpe 1.6 against 2.8.
- e6: recipe chosen each January from the past. No way of choosing beats the average of all recipes (2023 to November 2026: Sharpe 4.3, 58.0 / 73.3 / 89.4%).
- acc: averages of 12 recipes. Hedged at gross 2: 19.7% a year, Sharpe 3.5, fall 2.6%. e7: locks buy green months with return (all + hedged 17.6% to 10.9% a year for 84.7 to 88.1%); a weekly short of leftover bitcoin helps a little.
- Next: e8 (renewal month), e9 (round 22 books, benchmarks), e10 (what to expect after the cut for luck), then report.md, returns files, trials.csv.
- e8: renewing in any of the twelve months gives the same picture (all + hedged: Sharpe 3.6 to 4.4, 57.7 / 72.1 / 86.5% green on average), so the final accounts renew a twelfth each month (`stag.py`, weights in `data/monthly_*.pkl`).
- e11: hiring books by what is left after a luck cut made with past data only is worse than hiring by past Sharpe (rolling Sharpe 1 to 2 against 3.4). Round 21's `returns_*_rolling_menu.csv` are at 1x costs (at 2x: 22.9, 25.3, 28.6% a year).
- e12, first accounts: two weaknesses. Half of their movement is one book (hedged Filing Drift, correlation 0.73 to 0.82; without it the return halves), and carry's December loss (EVAA) made the greenest account lose 1.3% in 20 days, 9 green.
  So: accounts again without carry and with a lower limit a book (e15).

## Attempt 7 (from 22:30)
- e15 finished (60 accounts without carry and with 8 to 35% of the money as the most one book may hold): green shares hardly move, 55 to 57% of days, 64 to 70% of weeks, 76 to 86% of months at 2x costs, whatever the cap.
  A lower cap costs return (all + hedged, calm: 18.0% at 35%, 14.6% at 8%) and does not help if Filing Drift stops working (Sharpe 2.4 to 2.7 without it at every cap). So the cap stays at 35%, and carry goes out of all three accounts.
- us_books_2 settled the opening price of Filing Drift (`open_fill.py`): the table's open is the price at the end of the first minute, a real fill for an order that is in the market at 9:30; 15 minutes late costs 6 points a year (hedged 26.4 to 20.4).
- e16: round 22's eight books (hindsight) lift the calm account to 58.4 / 71.7 / 88.1% and Sharpe 3.8; fresh-report rule for Filing Drift t 3.1, faster Vote Book t 2.8. 300 random accounts: Sharpe 2.3, 54.5 / 62.4 / 71.2%.
- e17: at most 25% of the money on crypto exchanges keeps the green shares (57.8 / 69.8 / 86.4%) and halves the estimated loss of a crash like 10 October 2025 (11% against 23%). Now the rule of greenest and balanced.
- e18: bills on the idle money of the US books are worth 2 points of green days and 5 of weeks. e19: 12 books do nearly as well as 35 in the calm account, 20 are needed in the richest.
- e20: without the books round 20 would not hold only the greenest stands (Sharpe 2.9); the richest falls to 1.6 with -29% in 2022.
- Final accounts: `accounts.py`; tables: `e12_final.py` (data/e12_final.txt); second way: `check.py`; January 2027 units: `units_2027.csv`; `report.md` and `trials.csv` written. **Done.** The with-carry accounts of attempt 4 are in `data/old/`.
