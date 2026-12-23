# asia_stocks: one strategy survives, in Taiwan

**Result.** Every Taiwanese company must publish last month's sales by the 10th. Buying the ones whose sales just surprised upward, a day after everyone could
read them, made 22.2% a year on the main board over 2007-2026 after costs and dividend tax (Sharpe 0.92, worst fall 61% in 2008). The average listed stock made 7.9%.
The same rule on the second board (TPEx), never used to choose anything, made 25.7% a year over 2015-2026 against 9.8% for that board's average stock.
Price-only rules in Japan, Korea and Vietnam gave nothing Rassam can use.

## The rule
1. Signal day: first session on or after the 11th of each month. Listed common stocks (four-digit codes from 1000) that traded at least TWD 10m that day and have a sales history.
2. Rank every stock 0 to 1 on six facts and average the ranks:
   - `sue`: sales growth on a year ago, less its own mean over the previous 12 months, divided by its own standard deviation over those months
   - `rec`: sales divided by the highest month of the previous 24
   - `acc1`: this month's yearly growth less the three-month yearly growth known a month earlier
   - `yoy`: sales growth on a year ago
   - `ep`: earnings / price from the exchange's P/E (loss = 0; the second board's file has no P/E, so it is left out there)
   - `mom6`: price change since the signal six months ago
3. Next session's open: hold the top K in equal parts. A name stays while it ranks inside keep x K. Skip a stock that opens limit-up.
4. Each January pick the version (3 scores x K 10/20/40 x keep 1/2/4 = 27) with the best Sharpe on earlier months only. For 2027: `mix_20_4` (main), `sales_40_2` (TPEx).
5. Optional brake: cash while TAIEX closes under its 200-day average on the signal day.

Costs charged: 0.10% a side commission and execution, 0.30% sales tax, one tick a side, 21% of every dividend (confirmed for foreign institutions, assumed for a private person). A company that leaves the board is booked at -30%.

## Yearly chain, % (1x, after costs)
| | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Main board | 39 | -39 | 156 | 25 | -25 | 13 | 51 | 15 | 19 | 43 | 17 | -5 | 19 | 43 | 73 | -23 | 70 | 54 | 14 | 6 |
| Main, 200-day brake | 39 | -9 | 92 | 20 | -4 | -1 | 51 | 12 | 5 | 6 | 17 | 18 | -1 | 19 | 63 | -12 | 47 | 54 | 10 | 7 |
| TPEx | | | | | | | | | 26 | 11 | 20 | -16 | 48 | 84 | 52 | -11 | 74 | 30 | 26 | 2 |
| TAIEX (price) | 7 | -41 | 55 | 6 | -23 | 6 | 13 | 13 | -16 | 12 | 13 | -4 | 18 | 33 | 21 | -22 | 20 | 30 | 41 | 17 |

| | a year | Sharpe | worst fall | 2x costs | without best year |
|---|---|---|---|---|---|
| Main board | 22.2% | 0.92 | 61% | 14.1% | 17.5% |
| Main, 200-day brake | 19.1% | 0.95 | 31% | not run | not run |
| TPEx | 25.7% | 0.91 | 46% | 19.1% | 21.4% |
| Half in each, 2015 on | 25.6% | 1.00 | 38% | not run | not run |

## Checks
- **Fresh proof 1, main board 2004-2011** (downloaded after the rule was fixed): `mix_20_4` 17.8% a year, average stock 3.4%, best of 100 random books 4.0%.
- **Fresh proof 2, TPEx 2012-2026:** `mix_20_4` 35.1%, average stock 10.8%, best of 100 random books 11.3%.
- **Gap to the average stock:** t = 4.4 over 239 months (main), 4.0 over 143 (TPEx). Ahead in 17 of 20 and 11 of 12 years.
- **TAIEX at the same swings, dividends included:** main 13.4% (book 22.2%). From 2015 the lead is thin: main 24.4% against 21.0%, TPEx 25.7% against 23.5%. TSMC carried the index; in 2025 and 2026 the book trailed it.
- **Dead companies:** today's sales pages leave out companies that have died. Giving those random sales scores moved the main chain to 23-25% and cut the fixed `mix_20_4` by 1 to 3 points.
- **Later corrections:** 21 of 864 sales figures for December 2021 differ from a web archive copy of 12 January 2022. One date only.
- **Data:** the biggest 748 position months agree with Yahoo within 5% but for two. One of them, a TPEx share split we miss, counts against us.
- **Slower or worse fills (10 names, both boards, 29.2%):** at the close instead of the open 27.0%; 0.5% worse on every fill 20.2%. Signal a month late (`mix_20_4`, main): 15.2% instead of 22.8%.
- **1.5x with 5% financing:** 28.5% a year, fall 77%, 55% chance of losing half within five years (1x: 12%, with the brake 2%). The broker offers no margin on Taiwan stocks anyway.
- **Sameness:** closest round 19 book 0.17 daily, 0.33 weekly. A new bet. Main and TPEx are 0.78 alike: one bet, two boards.
- **December 2026** (bought 14 December, eight days): main -1.4%, TPEx -1.1%.

**Tier:** main board WIN. TPEx MOONSHOT: it passes on the numbers, but it is the same bet, trades thinner names, and barely beats TAIEX at equal swings.
On TPEx stocks trading over TWD 200m a day, the book makes no more than the average stock.

## What could break it
- It is long only and falls with the market: -39% in 2008, -23% in 2022.
- Orders: about 140 a year for 10 names. The broker's minimum fee per order is not known. If it were TWD 100, a TWD 200,000 account would lose 5.7 points a year, TWD 1m nothing.
- Round lots are 1,000 shares. Odd lots are supported on the main board; on TPEx this is not confirmed.
- The 200-day brake was looked at once, after the result, so it is not part of the proof.

## Live source, free
MOPS sales pages (`t21sc03`), TWSE `MI_INDEX` and TPEx `otc` daily files, all without a login. Next signal: close of 11 January 2027, orders at the open of 12 January. `tw_live.py` prints the list.

## Dead
| Idea | Number |
|---|---|
| Korea, yearly refitted score on 41 price facts, 2011-2026 | 5.4% a year, fall 57% (list -2.2%). It predicts losers, which cannot be shorted |
| Japan, same, 2018-2026 | 3.7% against 5.8% for the list |
| Vietnam, same, 2014-2026 | 14.8%, but 7.1% without 2021 and 3.6% on larger stocks; no broker access |
| Korean SPAC floor | 0.3-3.5% a year, about cash |
| Korean preferred against common | switching costs 0 to 9% a year |
| Buying Korean jumps, limit-ups, new listings, returns from a halt | mostly -5% to -16% after 60 days, costs in |
| Japanese events (14 kinds) and 5 ages after listing | after a 40% fall in 60 days the average 20-day trade made 2.0-5.9% after costs in all three periods, but nearly all of it came on a few crash days: by day it was no better than the market (t 0.1, -2.3, -4.5) |
| Korea, quiet stock at its first year high in 60 days | average 60-day trade +1.1% to +6.6% in all three periods, yet as a book the yearly choice makes 5.6% a year, fall 56% |
| Calendar habits of 10 Asian indices | yearly choice 2.2% a year |
| Foreign and local-fund buying in Taiwan | t under 2 alone; no gain when added |
| Quarterly earnings surprise and margins in Taiwan | t 2.3 (main) and 0.8 (TPEx); no gain when added |

**How much today's lists flatter:** buying last year's worst tenth looks 20 points a year better in Korea on survivors only, 2 in Vietnam, 1 in Japan. The plain list: 5.7, 1.2 and 0.3.

**Markets he can reach** (Interactive Brokers, from search results and earlier notes; its own pages refuse scripts): Japan, Hong Kong, Singapore, Australia, Korea, Taiwan, Malaysia. Not India or Vietnam.
Thailand and the Philippines were not checked. Hong Kong, Singapore, Australia, Malaysia, Thailand, India and the Philippines had no stock-level test: no free history with dead companies was loaded.

810 versions logged in `trials.csv`, reruns included; about 230 of them on Taiwan.

**Data fault, Korea:** 55 day returns above 200% are share consolidations read as gains (Cheil Bio, 9 February 2026: +29,948%). They can only flatter the Korean books, which are dead anyway.

## Rebuild
`dl_mix.py`, `dl_twx.py`, `dl_ext.py`, then `tw_rev.py`, `tw_rev.py otc`, `tw2.py`, `tw4.py`, `tw_daily.py fetch` and `mark`, `tw_sum.py`.
