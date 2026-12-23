# Review of lab "attention" (2026-12-23)

I rebuilt the three parts and the joined book from page views and raw price panels with my own code (`rv.py`, `i1.py` + `idx.c`, `c1.py`, `u1.py`, `joint.py`) before I opened the lab's code.
I had read the lab's report and notes first, and I used its downloaded page views and article lists.

**Watched Winners: HOLDS. Expect about 14% a year, not 18%.**

| April 2019 to December 2026, 1x, after costs | A year | Sharpe | Worst fall | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Lab | 17.8% | 1.27 | 15.4% | 4 | 13 | 22 | -12 | 19 | 58 | 35 | 10 |
| **Rebuilt blind** | **16.8%** | **1.17** | **16.7%** | 4 | 24 | 18 | -11 | 24 | 43 | 34 | 3 |
| Rebuilt, 2x costs | 14.1% | 0.99 | 19.5% | 2 | 24 | 16 | -8 | 20 | 32 | 27 | 2 |
| Rebuilt, all views a day late | 17.0% | 1.10 | 17.3% | 0 | 21 | 19 | -9 | 23 | 43 | 41 | 2 |
| Rebuilt + the lab's Korea part | 14.0% | 1.08 | 20.7% | -7 | 20 | 14 | -18 | 27 | 33 | 34 | 16 |
| Buy and hold IHSG, BTC, SPY, same money rule | 6.4% | 0.49 | 34.7% | 5 | 4 | 20 | -14 | 27 | 22 | 14 | -19 |

Correlation with the lab's daily returns 0.87, weekly 0.90. The 2x cost and late rows measure volatility on the chain itself; the same way, the plain book makes 17.1%, Sharpe 1.16.

## Where the gap comes from
- The lab's saved versions through my chain and join give 17.5%, Sharpe 1.21, correlation 0.98 with its file. The arithmetic is right.
- IDX is the gap: my blind part makes 6.9% a year against 10.4% for the lab's versions in my chain. I took raw ratios of page counts. The lab adds a few views first and drops articles read less than 3 times a day.
  Most IDX articles get only a handful of views, so raw ratios are noise. With nine other smoothing settings the joined book makes 19.1 to 21.5%, Sharpe 1.22 to 1.34. The claim text does not mention the smoothing.
- US: 14.9% against 14.8%. Coins: 34.6% against 24.2% (daily correlation 0.89).
- The US menu holds six attention measures, not the four in the claim text. My four give the same result.

## What I tried to break
- **Future data:** none found. Page counts match the official Wikimedia counts by day (correlation 0.97 to 0.999 on four articles, with the 4-hour cut-off; a day off drops to 0.3 to 0.8). A day's delay costs nothing.
- **Luck:** another name's attention through the whole procedure. Blind version: joined Sharpe 1.16 against 0.78 +- 0.14 (real beats 100% of 300 joins). IDX alone beats only 57% of 40 draws with raw ratios, but all 29 with smoothing. Coins and US beat all 40 on Sharpe.
- **Is it attention?** Only partly. The same books without attention make 13 to 18% a year (12 seeds, mean 16%), Sharpe 1.02 on average, fall 22%. Attention added 0.9% a year in the blind version (t 0.4), about 5% with smoothing,
  5.4% on the lab's versions (t 2.0). On IDX, breakouts among all liquid stocks, with no article needed, made 14 to 24% a year. Most of the money is breakouts and winners in three markets that do not move together.
- **Market exposure:** weekly alpha over IHSG, BTC and SPY 11.3% a year (t 2.3), betas 0.18, 0.05, 0.23. US winners alone (14.9%, Sharpe 0.77) do not beat SPY.
- **Missing names:** the article list is today's. US stocks that later died have an article less often (59 to 74%) than those alive (74 to 86%). Stocks without an article made 7.8% a year, with one 14.1%.
  At most this flatters the US winners by 3 points a year, the book by about 1. Coins have the same doubt; the lab added 21 missed coins.
- **Korea:** it was left out after it failed. The gate rule does keep it out every January on the lab's data, but the gate was written afterwards. 14.0% with Korea is the fairer number.
- **Few good months:** November 2024 made 23%. Without it 13.9% a year, without 2024 13.3%, without the best 6 months 5.7%. 2019-22 made 8.5% a year, 2023-26 25.2%.
- **Versions:** best 1, 3, 10 or 40 a year give 14.1, 17.5, 18.7, 20.5%. All versions averaged, no choosing: 15.6%, Sharpe 1.06. The result does not hang on the yearly choice.
- **IDX trades:** 1,891 trades in 173 names on 764 entry days, 37% winners. The ten best names made more than the whole net gain (111 points of 50), the best single name 14. 55 entries had no known open and used the day's average price.
- **Currency:** the lab adds rupiah and dollar returns together. Counted in dollars 15.4% (Sharpe 1.03, fall 22%), in rupiah 19.6% (1.32, fall 12.5%).

## What it adds to the paper accounts
The coin part is round 19's rotation again (weekly correlation 0.73). Without coins the book makes 9.8% a year, Sharpe 0.76. If rotation stays on paper, run only the IDX and US parts beside it.

## Not checked
Korea's prices and simulator (I used the lab's saved returns), the leverage lines, how often the hourly page counts arrive after 23:40 UTC, dividend tax for a foreign holder of US stocks, coins in December 2026.

Files: `returns_watched_winners_rebuilt.csv` (blind rebuild). Tests: `gap1.py`, `luck.py`, `lucksum.py`, `luck2.py`, `none.py`, `smooth.py`, `sens.py`, `u2.py`, `last.py`, `wchk.py`.
