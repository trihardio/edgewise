# reachable_asia: quiet dividend payers near their high, in Malaysia, Hong Kong and Singapore

**Result.** One rule, refitted each year on earlier years only, earned after costs, at 1x, in local currency with dividends:

| Market | Years | A year | Sharpe (monthly) | Worst fall | Double cost | Without best year | Random books, mean / best | Tier |
|---|---|---|---|---|---|---|---|---|
| Malaysia | 2007-2026 | 14.7% | 1.41 (1.19) | 32% | 12.7% | 13.1% | 2.4% / 4.4% | WIN, dead names missing |
| Hong Kong | 2012-2026 | 9.4% | 0.69 (0.67) | 40% | 7.1% | 7.7% | 1.5% / 6.6% | WIN, weak |
| Singapore | 2003-2026 | 9.4% | 1.24 (1.12) | 24% | 7.6% | 8.3% | 3.0% / 4.8% | MOONSHOT: 2.8% a year in 2013-2024 |

Australia has no such edge: -0.7% a year with dead names in. 663 versions were tried, listed in `trials.csv`.
Random books were run on the fixed versions close to each chain, not on the chain itself.

**Rule.** At the close of a rebalance day take names that traded on more than 85% of the last 60 days and above the minimum money a day (RM300,000, price RM0.10;
HK$1m, only companies that had already filed a buyback report; S$100,000, price S$0.05). Rank about 20 facts across names (volatility over 60 and 250 days, ex-dividend days in the last year,
closeness to the 250-day high, returns over 5, 20, 60, 120 and 250 days, turnover surge, age, days without change, close within the range, and so on; `feat.py`).
Ridge (penalty 300) on those ranks against the return to the next rebalance, earlier years only. Hold 20 names equally, keep a held name while it ranks in the first 50,
buy at the next close. Rebalance every 20 or 40 sessions; every version is the average of ten start days. Eight versions a market (step, rank or return target, with or without the list's own 200-day line);
each year trades the version with the best mean/deviation before that year.
In Singapore the weights lean on low volatility, dividend payments and nearness to the high, then against the last week's winners.

**Costs a side.** SG: the file's own closing ask or bid plus 0.12%. HK: 0.29% plus three quarters of a tick (stamp duty 0.10% in). MY: 0.35% plus half a tick.

**By year (%).**
- MY 2007-2026: 27, -12, 20, 21, 7, 20, 24, 7, 10, 10, 35, -2, 14, 49, 18, 8, 17, 26, 7, 0
- HK 2012-2026: 5, 17, 5, -8, 9, 34, -9, 0, 25, 11, -10, 10, 28, 35, 2
- SG 2003-2026: 22, 4, 18, 25, 27, 0, 33, 15, -2, 20, 5, 4, 0, -7, 24, -5, 4, -8, 17, -2, -6, 13, 37, 5
- Equal mix from 2012: 10.2% a year, Sharpe 1.26, worst fall 27%.

**Against the index.** HK 9.4% against 4.4% for the Tracker Fund with dividends (3.5% at the book's swings). SG since 2008 7.0% against 4.3% for the STI fund, but from 2013 only 5.1% against 6.6%.
MY against the KLCI 1.6%, which leaves out dividends, so that gap is overstated; the equal-weighted list with dividends made 4.0%.

**Fresh proof.** `transfer.py`: weights learned in Singapore alone, nothing fitted elsewhere, 40-day steps, four start days. HK 9.7% a year, Sharpe 0.84 (triple cost 7.9%). MY 13.3%, Sharpe 1.53 (triple cost 10.8%).
The 20 worst-ranked names lost about 20% a year in both.

**Checks passed.** One day later: under 0.3 points lost (HK, MY). Five days later: 1.3 at most. Held one-day gains capped at 50%: no change. A random 3% of names a year halving: MY 14.7% to 12.5%.
Every start day tried: MY 12.4 to 16.3%, HK 14.5 to 18.2%, SG 9.3 to 11.6% (fixed versions, second start days for SG and MY).

**Corrected on the way.** Malaysia was first 19.2%: it rested on two start days, and a name with zero adjusted prices (5166) had shut the market gate, so half the versions never traded.
Hong Kong was first 12.7% for the first reason. Use only `chain_days.py`.

**What could break it.**
1. Malaysia uses today's list: 23 of 1,086 names ended before the data did. In Singapore the same omission added 0.2 to 0.5 points a year to this rule (`alive.py`), because it holds quiet names; that is an estimate for Malaysia, not a test.
   For last year's losers the same omission adds 17 points a year in Australia.
2. Hong Kong: 101 of about 1,050 buyback companies have no Yahoo price. China H-shares lose 10% of the dividend to tax; not charged.
3. No bid and ask for MY and HK; the spread is modelled.
4. Money: at US$100,000 a Malaysian position is about RM20,000, up to 7% of a day's trading in the smallest names. Small accounts pay minimum fees (a blog gives RM12 an order at Interactive Brokers, whose own page refused the script).
5. Currency against the rupiah or dollar is not in the numbers.

**Dead.** Hong Kong buybacks (+0.7% in 20 days, then -0.4% in 60; companies buying over 25% of a day's trading lag 1.2%, t -4.1). Sydney tax-loss dates (+2.5% net, t 1.1; round 20's t 4.2 needed today's names).
Singapore new listings (-4.5% in 20 days). Dividend run-up (+0.3% net, negative in the last third).
**Not tested.** Price-to-book and director dealings: no free history that scripts may read was found.

**Same as.** Nothing: highest weekly correlation with a round 19 or 20 book is 0.45 (HK against the snapback book), 0.40 SG, 0.34 MY.

**Daily feed.** SG: links.sgx.com SESprice.dat. HK and MY: Yahoo daily bars, HKEX buyback reports for the list, Bursa's name list by hand.

**Run.** `panel.py sg|hk|my`, `chain_days.py my 300000`, `chain_days.py hk 1000000`, `chain_days.py sg 100000`, `transfer.py`, `wrap.py`, `picks_now.py <market>` for today's names (one start day).
