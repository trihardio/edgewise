# Review of lab nq_shares (round 23, 25 December 2026)

**Both claims hold.** I rebuilt the rule from its text before opening the lab's code (`rebuild.py`), on LSE's raw bars with Yahoo's official closes and dividends.

| 2020 to 24 Dec 2026, 1x, IBKR costs | Lab | My rebuild | At 2x costs (mine) | 2023-26 (mine) |
|---|---|---|---|---|
| Day half, $13,500 | 12.4%, Sharpe 1.79, -4.2% | **10.8%, 1.63, -4.0%** | 8.5%, 1.30 | 7.5%, 1.27 |
| Whole book, $25,000 | 23.5%, 2.07, -8.3% | **23.5%, 2.10, -7.7%** | 21.1%, 1.91 | 19.0%, 1.86 |

Daily correlation with the lab's files: 0.974 and 0.992.

By year, day half: 2020 +12.6, 2021 +7.9, 2022 +25.7, 2023 +6.9, 2024 +9.6, 2025 +11.0, 2026 +2.6.
By year, whole book: 2020 +49.1, 2021 +16.3, 2022 +26.1, 2023 +14.1, 2024 +27.4, 2025 +19.8, 2026 +14.6.

## The gap in the day half (1.6 points) is reading, not a fault
$13,500 is 19 shares, so small choices show (`gap.py`): the lab rounds shares where I cut (+0.4), splits the fade half and half where I weigh it (+0.5), and measures the 25% step in rounded shares (+0.6).
With its three choices my code gives 12.3%, 1.77, -4.0%. Its exit uses the first print after 16:00, not the auction: worth 0.1 point.
Steps of 15 to 40% give 10.8 to 12.2% in both readings, so 25% was not a lucky pick. **Expect 11 to 12% in the test, not 12.4%.** The wiring must fix the three choices in words.

## The whole account (round 22's simulator, `myport.py`)
| | Six books, plan / bad fall | With my day half | Added at the same fall | Tested gain at equal swings |
|---|---|---|---|---|
| Steady | 13.2 / 24.6 | 15.4 / 23.4 | +2.8 (lab 3.2) | +2.3, t 2.2 |
| Aggressive | 18.0 / 34.4 | 20.0 / 32.6 | +2.9 (lab 3.6) | +2.9, t 2.8 |
| Moonshot | 19.8 / 38.1 | 21.7 / 36.7 | +2.6 (lab 3.2) | +2.5, t 2.6 |

The lab's own file gives its own numbers again. A book that returns zero every day adds 0.0 to 0.1, so the adapter gives nothing away. Its own plan is 4.6% a year with my returns (4.1% in the moonshot), 5.2% with the lab's.
Margin cuts the size on 12.7% of days (24.9% in the moonshot), as claimed, with the lab's margin formula.
The whole book with money of its own adds 0.6 / 1.0 / 1.3, as the lab says: little.

## Old and new form of the whole book in one simulator, $100,000, to 22 December 2026 (`oldnew.py`)
| | A year | Sharpe | Worst fall | 2023-26 |
|---|---|---|---|---|
| Contracts, old rule | 25.3% | 2.19 | -9.4% | 18.1% |
| Shares, old rule, two funds | 31.1% | 2.54 | -8.3% | 24.1% |
| Votes at 15:45 | 29.0% | 2.42 | -6.9% | 22.5% |
| All in QQQ | 28.5% | 2.33 | -7.5% | 22.7% |
| With the 25% step | 25.5% | 2.19 | -7.8% | 21.0% |
| Whole shares and IBKR fees | 25.1% | 2.19 | -7.7% | 20.4% |

New less old: -0.6 points a year, t -0.2. **It is not a better book, it is the same book for a small account.** Contracts also leave all cash earning bills. The shares use 39% of the money at night, which costs about 1.4 points a year of interest (23.5 becomes 22.1%).

## Attacks
- **Late fills:** day half 5 minutes late 10.9%, 15 minutes late 9.9%. One minute late in 2025-26: 6.1% against 6.8%. At 3 cents a share 10.3%.
- **Luck, day half:** 0 of 2,000 position paths from other days did as well, on all years and on 2023-26; 8 of 2,000 on 2024-26. t 4.3, and 2.5 on 2023-26. Beta to QQQ 0.00.
- **Few days:** without its best 10 days 7.0%, without its best 20 days 4.6%. Without 2022 8.4%, Sharpe 1.36.
- **Luck, night half:** 2 of 2,000 random nights as good on all years, 280 of 2,000 on 2023-26. Long every night at the same mean size: Sharpe 1.27 on 2023-26 against 1.33. The lab's warning is right.
- **Opening print:** sold at 09:35 instead of the first print the night half makes 11.5% against 11.3%, so it does not lean on that price.
- **Bars:** 2,513 sessions, no day missing against Yahoo, no zero prices. The first print differs from Yahoo's open by 0.3 to 2.4 bp on average, the last by 0.7 to 3.7.
- **Size of the account:** $10,000 gives 20.9%, 1.93 for the whole book, $5,000 16.3%, 1.62.
- **Chips and gold:** the band on SMH Sharpe 1.31 (lab 1.06), on GLD 0.11 (lab -0.14). Same message.

## What to remember
- **2026 is weak by day:** +2.6%, and 2.8% over the last 250 days. At double costs +0.7%.
- **$13,500 is under the old $25,000 day-trader minimum.** Other sites, not IBKR itself, say some IBKR accounts have moved to the new rule. Ask IBKR before real money. Paper is not affected.
- The parts were built on 2017-22 in round 22. The 0.8 and the step were set with all years in view. SPY at 0.6 gives 9.1%, at 1.0 13.6%.

## Not checked
IBKR's house margin, Binance as a backup source, the delay of LSE and Yahoo in an open session, the 20 foreign funds, and planned growth at double costs.

Returns: `returns_day_half_on_top_rebuilt.csv` ($13,500, before the margin cut), `returns_nasdaq_day_shares_rebuilt.csv` ($25,000). Tables in `data/*.txt`. Order to run: prep, rebuild, gap, series, myport, attack, oldnew, last.
