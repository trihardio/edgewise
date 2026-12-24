# Money in leveraged funds (round 21, lab etf_flows, 2026-12-24)

**Verdict: one WIN, the Crowd Clock.** Hold the Nasdaq and the S&P when small investors pull money out of leveraged index funds, step aside when they pour it in.
Rolling yearly proof, 2011 to 2026: **16.6% a year, Sharpe 1.12, worst drawdown 25.3%**. Always being in the market with the same swings made 13.3%, Sharpe 0.92.
It is mostly a better-timed index position (correlation with QQQ 0.72), not a new source of income. At double size in TQQQ and UPRO: 29.7%, drawdown 45.6%.

## The data
ProShares' own file, `accounts.profunds.com/etfdata/historical_nav.csv` (no robots.txt on that host): price, shares and assets of 165 funds, daily since June 2006.
- **When it is out:** stamped 21:50 New York on the same evening. An archive copy taken at 20:19 New York on 3 January 2024 already held that day.
- **Revised?** No. Three archive copies of the whole file (2021 and 2023, up to 409,927 rows) equal today's file, newest day included. Of 10 readable single-fund copies, two
  old UVXY ones differ by 0.1% to 2% on 21 days. Four older copies (2011, 2012) had another layout and were not compared.
- **Closed funds** drop out of the file. In the index families only SPXB is missing (peak $53 million).
- Prices: real 1x ETFs already on disk; for the index funds they move with the funds' own returns (correlation 0.99). Nothing new was downloaded from Yahoo.

## The rule
1. Every evening, for the S&P 500, Nasdaq-100, Dow, Russell 2000 and MidCap 400 funds (bull and bear, 1x to 3x): new money = assets minus yesterday's assets grown by the
   day's return, times the leverage (bear funds count negative).
2. Add it up and divide by yesterday's assets times leverage. Sum over 5, 10, 20 or 40 days. Compare with its own last 500 days (z).
3. z below minus the limit (0.25, 0.5 or 1): the crowd is leaving, hold 1x to 3x. Above the limit: the crowd arrives, hold 0 to 0.5x. Between: 0 to 1.5x. Trade at the next open.
4. 768 versions: QQQ or SPY, four fund groups (all index, all stock, Nasdaq only, S&P only), four spans, three limits, eight size sets, smoothed over 1 or 5 days. Each January
   take the 76 best by past Sharpe and hold their average.

Costs: 5 bp a side, T-bill plus 0.5% on borrowed money, T-bill on idle cash. Average held 0.71x, most 1.73x, turnover 11 times a year.

| Year | Clock | Same swings, always in | 2x clock | Average held |
|---|---|---|---|---|
| 2011 | 4.8 | 2.6 | 6.3 | 0.46 |
| 2012 | 21.1 | 15.0 | 43.1 | 0.66 |
| 2013 | 16.8 | 23.6 | 35.5 | 0.65 |
| 2014 | 20.4 | 13.3 | 43.3 | 0.57 |
| 2015 | 5.5 | 4.0 | 9.5 | 0.73 |
| 2016 | 9.1 | 10.0 | 17.3 | 0.78 |
| 2017 | 7.8 | 22.1 | 15.5 | 0.29 |
| 2018 | 4.3 | -2.9 | 6.9 | 0.60 |
| 2019 | 49.4 | 29.2 | 103.2 | 1.39 |
| 2020 | 48.2 | 25.1 | 114.0 | 0.83 |
| 2021 | 8.6 | 25.1 | 11.8 | 0.52 |
| 2022 | -19.4 | -21.1 | -40.0 | 0.56 |
| 2023 | 56.4 | 30.7 | 125.5 | 1.00 |
| 2024 | 20.0 | 23.4 | 27.3 | 0.81 |
| 2025 | 16.8 | 17.1 | 27.9 | 0.89 |
| 2026 | 17.9 | 8.3 | 25.8 | 0.59 |

"Same swings" is half QQQ, half SPY with dividends, at 0.81x.

## Is it luck?
- **Slid in time, search included:** all 768 paths moved against the market 300 times, January choice repeated. None beat the real one (return beyond the market 6.2% a year,
  t 2.3 to 2.5; slides -3.8 to +1.8).
- **Plateau:** 98% of versions add something beyond the market, 87% in both halves. Taking anything from the top 2% to all of them gives 15.0% to 17.2%. The single best one alone
  fails: 7.9%, t 1.1.
- **2x costs:** 16.2%. **Without 2023, the best year:** 14.3%. **Filled 1, 2 or 5 days late** (average QQQ version): 6.8%, 6.7%, 5.7% beyond the market, against 7.1%.
- **Not the price trend:** the same rule driven by price adds 1.6% (t 0.8). With that rule taken out, the crowd still adds 5.0% (t 3.6).
- **After the paper that inspired it** (Davies 2022, sample to 2019): 2020 to 2026 made 19.0% a year against 16.6% for the market at full size; 7.1% beyond the market, t 1.6.

## What could break it
- About 4,100 versions of a dozen ideas were tried in this lab. A t of 2.5 is thin after that; the slides cover only the clock's own search.
- 2019, 2020 and 2023 carry it. 13 of 16 years beat the market share, but the other years add little. It lagged badly in 2017 and 2021 and fell 19% in 2022.
- Only about 95 separate "leaving" spells since 2011, and the gain sits there (QQQ at 36% a year). "Arriving" was not bad in itself (17%, wild swings): stepping aside there saves
  risk more than money. The middle was the weakest (4%).
- Only the Nasdaq funds have worked on their own flow since 2017. Sector funds did until 2016 (t about 2) and not since.
- Funds of Direxion, GraniteShares and T-Rex are not in the file, so single-stock funds were not tested.

## Double size (same rule, real TQQQ and UPRO)
| Size | Return a year | Sharpe | Drawdown | Chance of a 50% fall in 5 years |
|---|---|---|---|---|
| 1x | 16.7% | 1.12 | 25% | 0% |
| 1.5x | 24.1% | 1.09 | 36% | 2% |
| 2x | 29.7% (at 2x costs 29.3%) | 1.05 | 46% | 8% |
| 3x | 30.6% | 0.95 | 59% | 24% |

The same average amount of TQQQ and UPRO held without the clock, at 2x: 21.3%, Sharpe 0.85, drawdown 47%, 10%.

## Dead
- **Forced end-of-day trade on ES and NQ, 2017-26:** on the biggest fifth of days NQ moved 3.2 bp further from 15:30 to 16:00 (t 1.4), ES 1.1 bp, before costs. The overnight
  reversal is 2.4 bp the wrong way (t -0.5).
- **Snapback after the forced trade:** only chips (SMH) snap back, 41 bp net a trade since 2017, but choosing the market from the past gives -0.2% a year. Plain big moves do as
  well, so fund size is not the reason.
- **Picking sectors and countries by flow:** 1.3% a year at real opens and costs. **All-market book, sign from the past:** -1.8% to +1.7%.
- **Volatility fund SVXY by the clock:** 9.5% a year, but t 1.2 beyond holding it. **Bitcoin and ether funds:** t 1.7 at best in eight tries.
- **Sentiment index as published:** -0.86% next month per step 2006-19 (t -3.1), -0.52% since (t -0.4).

## Sameness and live use
`same.py`: different. Closest is round 19's Engine A, 0.36 daily and 0.49 weekly (this file runs open to open, which lowers the daily number). Engine A sized by the clock (1.4x
when the crowd leaves, 0.6x when it arrives) made 34.5% against 31.9% at equal swings, t 1.4: not proven.

Live: after 22:00 New York fetch the 51 MB file, or the small `ByFund/<ticker>-historical_nav.csv` files; orders for the next open. `live.py` gives the position and matches the
research exactly for the versions on index funds: 45 of the 76 picks for 2027. The other 31 also need the sector and country funds, as in `clock.py`.
**On 22 December 2026 those 45 say 6% QQQ and the rest in bills:** the crowd has arrived.

Files: `prep.py`, `fam.py`, `real.py`, `clock.py`, `clock2.py` (proof), `shift.py` (luck), `book.py` (sizes), `live.py`, `rev.py` (revisions), `trials.csv`,
`returns_crowd_clock.csv`, `returns_crowd_clock_2x.csv`. Raw files are in `data/`, which stays out of git.
