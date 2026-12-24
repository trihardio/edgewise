# calendar_money: money that must move on a date (round 21, 2026-12-24)

**One survivor: the Auction Clock.** Dealers make room for every long US Treasury auction, so long Treasuries fall into the auction and recover after it. At the month end index funds
must buy longer bonds, so prices rise. Both dates are public weeks ahead. The mission's own favourite, country funds at quarter starts, did not survive.

## The rule
- Fund TLT, 1x, idle money in Treasury bills. Positions are held close to close.
- **Short** from the close 4 sessions before a 10, 20 or 30-year auction (never before the first close after the announcement) to the close of the auction day.
- **Long** for the 5 sessions after the auction, and for the last sessions of each month. A short window wins when windows clash.
- 216 versions: sessions before 2-5; after 0/3/5; month end 0/3/5/7/10, every month or only Feb/May/Aug/Nov; inflation-linked auctions in or out. Each January the 20 best by
  Sharpe over bills on all earlier years (from August 2002) are held in equal parts for the year. `live.py` prints the 2027 picks and the next auctions.

## Result: rolling 2008 to 21 December 2026, $10,000, whole shares, 0.05% a side, 0.5% a year borrow
| | a year | Sharpe | over bills | worst fall | 2x costs | without best year |
|---|---|---|---|---|---|---|
| **20 best versions (claimed)** | 10.0% | 0.87 | 0.75 | 17.6% | 6.3% | 8.6% |
| best 1 | 9.1% | 0.73 | 0.62 | 23.3% | 5.5% | 7.3% |
| all 216, no choosing | 9.0% | 0.93 | 0.78 | 11.6% | 5.8% | 8.0% |
| same clock in TMF (3x fund) at a third of the size, 3% borrow, 2010-26 | 12.2% | 1.07 | 0.94 | 16.5% | 10.9% | 10.5% |
| TLT held | 2.3% | 0.23 | 0.13 | 48.4% | | |

By year: 08 +28, 09 +6, 10 +38, 11 -6, 12 +7, 13 0, 14 +6, 15 +7, 16 +7, 17 -2, 18 +9, 19 +23, 20 +25, 21 +13, 22 +3, 23 +5, 24 +15, 25 +17, 26 -2.
640 trades, 54% up, average +0.28% over cash (t 3.9); long +0.37%, short +0.17%. 2x leverage: about 21-23% a year in TMF with a 31% to 38% fall for the chosen books.

## Why I believe it
- **Fresh market, window fixed first:** Japanese 20-year bonds in the 4 sessions to any 10 to 40-year auction, 1987-2026: -0.27%, t -8.1, 920 events; 30-year -0.43%, t -8.4. Around their own auctions only: -0.19% (t -3.9) and -0.29% (t -3.2). Absent before 2002, strongest 2002-12, smaller since. Prices built from MOF yields.
- **Luck:** the whole yearly procedure on 300 calendars shifted at random: mean Sharpe over cash -0.25, 95th percentile 0.30, best 0.62. Real 0.84 (daily-weight version, bills left out of both).
- **No sharp peak:** every setting averages 0.44 to 0.71. A machine that knew none of my windows also found bonds, and little else.
- **Different from all 142 books of rounds 19 and 20:** highest correlation 0.16 a day, -0.23 a week. With TLT 0.11, SPY -0.06.

## What could break it
- I chose the 216 versions after seeing 2002-26 TLT data; only the pick inside them is rolling. Before 2002 the US effect was weak (1990-2001: +0.03% into auctions).
- **Timing.** Entering at the open half a day late gives 5.1% instead of 10.0%. Dates are known, so orders must go in for the close, or the open of the day before (9.3%).
- The account is traded 68 times over each year. At 0.05% a side costs take 3.4% a year; the real TLT spread is about 0.01%.
- 2011 to 2018 made only about 3.5% a year. 2008, 2010, 2019 and 2020 carry a lot. Shorting TMF needs borrow, which I assumed at 3%.

## Live source
`https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.xml`: free, open to scripts, six months ahead. Next: 12 and 13 January 2027 (10 and 30 years), 20 January (20 years).
Do not use fiscaldata's auction table live: on 24 December it ended on 22 October. Prices: the app's own TLT feed. Yahoo's API closes robots.txt to scripts, so this lab used only files already on disk.

## Dead
| Idea | Number |
|---|---|
| Quarter-start country funds (29 funds, rolling best 10) | 6.1% a year, but 5.6% of random windows do better; beside the clock no more than 25% SPY held all year |
| Clock plus quarter funds in one account | 13.2% a year 2010-26, 16.3% fall; the extra is stock exposure, not the date |
| Gold and silver around auctions | gold 4.3% a year rolling, 11-16% of random calendars better; 1.7% at 2x costs |
| Option expiry, VIX settlement | S&P dip after expiry gone since 2013; VIX funds flip sign |
| MSCI days, Russell day, Japan record dates | no steady sign, t under 3 |
| Ramadan and Lebaran, 6 country funds | signs flip between periods |
| Tax days: US, UK, Australia, India, Japan, US corporate | t under 2.5, none in every period |
| Month-end dollar hedging | t 2 to 4 until 2019, gone since 2020 |
| Commodity-index new-year rebalance | -0.3% in the window, t -1.1 |
| Dividend reinvestment, coupon settlement days | nothing |

About 2,060 versions and cells tried: `trials.csv`. Rebuild: `panel.py`, `auctions.py`, `clock.py`, `book.py` (quarter funds), `final.py`.
