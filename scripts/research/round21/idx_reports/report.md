# IDX company reports on the day they are filed (round 21, lab idx_reports, 2026-12-24)

**Result:** one MOONSHOT, the Report Vote Book: 19.3% a year for 2023 to 2026, but almost all of it from 2025 and a few stocks. The second book, the Weekly
Report Rank, looked good in the morning (23.3%) and died once the missing files and all five start days were in (13.1%, no better than price facts alone).

## What was built
- 15,800 quarterly and yearly reports from idx.id, 2019 to 2026, each with its upload time and the numbers in that upload (`get_list.py`, `fetch_facts.py`,
  `build.py`). The site answered plain, slow requests and never refused.
- 48 facts for each report: profit against the same quarter a year before, margin turns, cash against profit, lateness, earnings yield, audit, and so on. Each is
  ranked only against reports already filed in the 60 sessions before.
- Fills at the next open, 0.15% and 0.25% fees, one tick a side, whole lots, price-limit locks, at most 5% of a day's value, stocks trading Rp 1.5 bn a day or more.

## What a report is worth (7,340 reports, return above the average liquid stock)
| Fact | Best fifth, 60 sessions | Worst fifth, 60 sessions |
|---|---|---|
| Profit against the same quarter a year before | -3.4% | -7.4% (t -7.2) |
| Quarter earnings yield | +1.5% (t 1.8) | -7.3% (t -7.2) |
| Return on equity | -0.6% | -7.1% (t -7.5) |
| Cash against profit | -4.2% | -7.0% (t -5.3) |
| Late against its own habit | -3.8% | -2.2% |

The average report loses 3.7%, so bad reports keep falling and good ones hardly beat the market. IDX has no shorting, so most of this cannot be sold.

## Report Vote Book (MOONSHOT)
Rule: each January refit two ridge scores (report facts; report plus price facts) on reports whose 40-session result was already known. Buy reports in the top 10%
to 30%, hold until that company's next report is not in the top group. The 30 best of 324 such rules by Sharpe on earlier years vote; one account holds the average.

| | A year | Sharpe | Worst fall | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| **Rolling chain, one account, 1x** | **19.3%** | **1.18** | **21.3%** | +15 | +6 | +74 | -7 |
| 2x costs | 16.8% | 1.05 | 22.9% | +13 | +4 | +70 | -9 |
| One session later | 17.6% | 1.10 | 22.2% | +14 | +6 | +66 | -6 |
| Rp 5 bn account | 19.5% | 1.19 | 21.1% | +16 | +6 | +73 | -6 |
| Average liquid stock, no costs | 10.8% | 0.58 | 39.0% | -3 | +12 | +93 | -29 |
| Average liquid stock at the book's swings | 8.2% | 0.58 | 29.4% | -2 | +9 | +62 | -21 |

- **Luck:** the same account with scores dealt to other companies of the same filing week: 20 draws, mean 3.6%, best 8.3%. With the yearly choice repeated on
  the dealt scores (30 separate accounts, against 24.1% for the real ones): 10 draws, mean 8.6%, best 14.7%.
- **Without 2025: 4.5% a year**, about what cash pays. 261 trades, 47.9% won, mean +6.8%, median -1.6%. The five best trades (WIFI +583%, JARR +381%, PANI) made
  0.58 of the 0.79 total profit; without the best twenty it loses.
- Alpha against the average liquid stock 12.6% a year, t 2.1, beta 0.50. Blocks of a month: one year in seven loses.
- **Not a clean proof.** This family was designed after the first two families had been seen up to 2026. Those two were fixed on 2019 to 2022 only, and their chain gives
  18.9%, Sharpe 1.03, fall 33% (ten best rules; random reports the same way 6.9%). It also depends on 2025.
- Data cut at 2025-06-30 and rebuilt: the same scores to the last digit. Dropping re-uploaded files: 21.4%.
- Sameness: 0.54 a day with the round 19 IDX Event Book, 0.61 a week with the IDX Rescue rebuild. Below 0.7, but the same kind of month helps all three.

## Dead
- **Weekly Report Rank:** 13.1% a year, Sharpe 0.79, fall 29.6% (average of five start days: 10.2% to 20.7%), 7.4% at 2x costs, alpha t 1.1. Price facts in the same shapes:
  15.1%, Sharpe 1.28. The morning's 23.3% came from one start day and from missing files: stocks with a listed but not yet downloaded report did much worse.
- **Report facts as a veto, exit or tilt** in Neural Rank and 52-week Leaders, 50 variants: average change in Sharpe -0.15 and -0.05; 1 of 25 and 12 of 25 improved.
- **Dividend notices** (704 since 2023-07): buying the notice and selling on the last day with the right earns +0.6% to +1.0% when the yield is over 4%, about the round trip.
- **Late filers, margin turns, turn to profit, cash surprise** on their own: the good side does not beat the average stock.

## What could break it
- Prices come from a list without companies that died: 26 filed until 2021 and not since 2025, and no price series ends in between. This flatters the result by an unknown amount.
- A fifth of the scored files since 2023-07 are later uploads (median 24 days late). Each number is dated by the upload it was read from, so it is late, not early.
- One rally year. If IDX has no year like 2025, expect about cash.

**Versions tried:** 1,982 (`trials.csv`). **Years that chose:** 2021 to the year before each test year. **Years tested:** 2023 to 2026.
**Live source:** idx.id's report list and `instance.zip`, free, once each evening; prices from the app's IDX feed.
**Rebuild:** `job11.sh`, then `state.py`, `job12.sh`, `check.py`, `overlay.py`, `div_events.py`. `final2.py` now only lends its account function.
