# Round 22, ndx_earnings: report (2026-12-24)

**One win, ECHO BOOK, and it stands or falls with the opening auction.** 2,645 versions tried (`trials.csv`). Nearly everything else in the mission is dead: the days before a report, streaks, guidance words, crowded days, the calm after, Taiwan's sales to US chips, rotation by reactions.

## The idea
When a company reports overnight, the companies that move with it are repriced too late. Large ones (over $100m traded a day) have it all in the price at the open. Middle-sized ones ($5m to $100m a day) still move +42 bps the same way between the open and the close. A third of that is gone after one minute, 60% after five.

## Data
- 177,501 results releases (8-K item 2.02, with the second of filing) of 4,684 US companies, 2010 to December 2026, dead ones included. Links and sizes as they stood on each date.
- Real one-minute bars, 07:00 to 20:00 New York, free from Hugging Face (`mito0o852/OHLCV-1m`). **All 107 report months from January 2013 to February 2026 are in: 2,214 sessions.** The bars agree with the daily table: only 23 of 34,922 signals differ by 3% or more.

## Rule
1. **Links.** Each month, for every US company of $700m+: the 25 names with the highest correlation of daily returns over the past 252 sessions, after QQQ, SPY and the average stock are taken out. Only links of 0.20 or more count; pairs over 0.97 are the same company and are left out.
2. **Leaders.** Companies whose 8-K item 2.02 was accepted after 15:50 yesterday or before 09:25 today, with trades in at least 3 pre-market minutes. Move = last price by 09:24 against yesterday's close, less beta x QQQ, divided by the stock's 60-day daily swing (at least 0.8%), cut at 10. Beta = 0.3 + 0.7 x the 250-day beta, between 0 and 3.
3. **Signal** of a linked name that has not reported itself = sum of link x leader's move.
4. **Trade** names of $700m+, $3+, $5m to $100m a day (20-day median), when the signal passes the bar. Buy or short in the 09:30 auction (orders by 09:28), out in the closing auction. Equal money, at most 10% a name, 1x at most, the leftover beta hedged with QQQ. No short in a stock that fell 10% the day before.
5. **Yearly choice** among 16 versions, on the daily table of earlier years only: limit $50m or $100m a day; plain bar 1.5, 2, 2.5 or 3; or boosted trees fitted on earlier years, bar 20, 30, 40 or 50 bps expected.

Costs: 5 bps a side on stocks and on QQQ. The fill is the first trade of 09:30.

## Result, rolling chain, 1x, cash interest not counted
| | a year | Sharpe | Worst fall | t of active days |
|---|---|---|---|---|
| **Chain 2014 to February 2026** | **12.8%** | **1.88** | **8.8%** | **6.7 (932 days)** |
| Only the 75 months nobody had looked at when the rule was fixed | 10.3% | 1.70 | 5.3% | 5.0 (631 days) |
| 2x costs | 5.1% | 0.82 | 16.4% | 2.9 |
| Auction already holds half of the first minute | 10.0% | 1.56 | 10.2% | 5.5 |
| Market order at 09:31, 20 bps a round trip | 2.9% | 0.49 | 23.3% | 1.7 |
| Without the best year / the ten best days | 11.2% / 9.8% | | | |
| No choice at all: mean of the 16 versions | 14.8% | 2.21 | 6.6% | 7.7 (1,567 days) |
| Plain rules only, all sizes allowed in the choice (32 versions) | 12.5% | 1.95 | 8% | |
| 2x gross, 20% a name (leverage, not an edge) | 26.7% | 1.88 | 17.0% | |

| 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (2 months) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.9 | 24.2 | 16.6 | 2.4 | 8.2 | 0.1 | 4.7 | 9.2 | 29.6 | 32.3 | 17.3 | 8.2 | 5.4 |

- **A trade:** 8,023 trades in 1,397 names. 55% win after costs, average win 1.75%, average loss 1.39%, +42 bps before costs (t 9.2 by day).
- **Green:** 58% of active days, 62% of weeks, 73% of months. Worst day -3.2%. The book trades on about 75 days a year, so most days are flat. This is not "green every day".
- **Daily-table twin** (leaders' opening price instead of the pre-market one, every session 2014 to December 2026): 19.9% a year, Sharpe 2.11, every year up. In the same months it makes 17.2%, so the leaders' 09:24 price costs about 4 points a year. Do not quote the twin.

## Luck checks
- Random sides on the same names and days: Sharpe -1.27, best of 500 -0.29. Weakly linked names of the same days: -1.02, best of 300 -0.28.
- The same names and sides one, two and five sessions away: -7 to +3 bps, against +33 on the day (daily table).
- QQQ on the same sessions, counted as a full year: Sharpe 1.20. Echo counted the same way: 2.30.
- All 32 plain versions are positive on real minutes, Sharpe 0.79 to 2.23.
- The $100m limit is not hindsight: with all sizes allowed the yearly choice picks it by itself.
- Names that filed later the same day are kept in (0.2% of trades). The first version left them out with hindsight.
- `check.py` rebuilds 2016 and 2021 from the raw bars without the lab's code: +62 and +44 bps a trade, against +58 and +44.

**Sameness:** different from all books of rounds 19 to 21 (highest daily correlation 0.07, weekly 0.28, `team_fund_exit`), and 0.02 with this round's Opening Auction Pairs.

## What could break it
1. **The auction price.** On 302 stock-days with the real auction (Nasdaq names over $50m a day) it was 4.7 bps better for us than the first trade. Smaller names and the NYSE, where the opening can come minutes later, are not checked. Nasdaq-listed names alone give 8.8%, Sharpe 1.66; NYSE names 5.0%, 1.01.
2. **Size.** Fine for $10,000 a name. In a stock of $5m a day a $100,000 order would move the auction.
3. **Weak years:** 2014, 2017 and 2019 made 0 to 3%. The early draw of 32 months had shown 18.3%; the full set brought it down to 12.8%.
4. **The idea was found on the whole daily table.** The 75 months are fresh for the fills and the pre-market price, not for the idea.
5. Shorts carry three quarters of it (9.3% a year alone, longs 3.0%). Loan fees are zero inside a day, but a stock may not be available to borrow.

**Tier: WIN**, for auction orders only. With market orders at 09:31 it pays little more than cash.

## Live source
- Filing times: SEC EDGAR's list of current 8-Ks, free (Filing Drift already reads SEC filings).
- Leaders' pre-market price: LSE Data's live feed, already in the app. Only the leaders are needed: 14 on a middle day, about 100 on a crowded one. Nobody has yet compared that feed at 09:24 with these bars.
- **The paper account must fill at the auction print** (LSE ticks of the first seconds), not at Yahoo's open.
- Simplest version for paper, this year's choice: plain rule, bar 2.5, $5m to $50m a day. The next season starts about 12 January 2027.

## Dead, with the number
See `trials.csv`. The three that looked best and are not:
- **The run-up before a report** (+0.6% in ten sessions) comes from knowing the true date. With the date expected from last year it is 0 to 3 bps a day.
- **Big moves without news fade** (-0.6 to -0.8% in five sessions, t 3): as a real book 7.0% a year, Sharpe 0.57, fall 27%, nothing at 2x costs.
- **Echo in the evening** (+42 bps in large names): 18% of the signals had no evening bars, and those had faded. After the evening spread nothing is left that the auction book does not have.

## Rebuild
`build`, `sym`, `ev1`, `peers`, `ra6`, `ra8`, `min_fetch2` (107 months, about 4 hours), `min_read`, `echo4`, `final2`. Checks: `own`, `uni`, `exit10`, `young`, `check`, `auct`, `eve`, `eve2`. Run each through `scripts/heavy.py`.
