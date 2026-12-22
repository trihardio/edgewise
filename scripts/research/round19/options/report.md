# Options and volatility (round 19, 2026-12-22)

**Verdict: one WIN, with a thin margin.** A bitcoin and ether options book made 18.6% a year in the rolling proof (2021-26), with no losing year and
no link to the coin price. It is down 3.9% so far in December. The V36 condor already on paper has almost no edge on real prices.

## What it does
Deribit's volatility index (DVOL) says how expensive options are. When it is low against its own past, the book **buys straddles** (a call plus a
put, which gain on a big move either way). When it is high, the book **sells options with bought wings**, so a crash has a fixed cost.
1. Every Friday, per coin: p = average of today's DVOL percentile over the last 365 and the last 180 days, read at 08:00 UTC.
2. Buying weight = 2 x (0.75 - p), selling weight = 2 x (p - 0.25), each kept between 0 and 1. Fill at 12:00 UTC.
3. Buying leg, equal parts: at-the-money straddles of 7, 14, 21, 28 and 42 days, and 25-delta strangles of 14 and 28 days.
4. Selling leg, equal parts: 0.30/0.10-delta put spreads of 7, 14 and 28 days, 0.30/0.10 condors of 7 and 14 days, a 0.50/0.10 iron butterfly of 7 days.
5. 7 and 14 days must be listed exactly; longer ones take the nearest listed Friday within 7 days. Half the account per coin. A T-day trade gets 7/T of
   its share each Friday. Hold to expiry, no hedge. Each January drop any structure with a negative Sharpe since July 2019.

## Which prices are real
- **Real:** the hourly traded prices of every Friday-expiry BTC and ETH option from 2019 to 2026 (820 expiries). Earlier rounds believed trades
  before 21 Nov 2024 were not available; Deribit's chart endpoint still serves them. Settlement, DVOL and perpetual prices are Deribit's.
- **Derived:** each fill is read from a smile fitted to trades printed 08:00 to 12:00, before the 12:00 fill. Where the exact strike also
  traded, its price was 0.99 to 1.00 of the one used (median). There are no historical bid and ask quotes: half-spreads were measured on 2024-26 prints and
  raised 10% to 100% for 2019-23.
- **Modelled:** only first sweeps (`explore_model_*.py`, `cells.py`), the ETH side of which was too kind, and the Cboe cross-check.

## Rolling proof (rules chosen from earlier years only, 1x notional, after costs)
| | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 to 21 Dec | Per year | Sharpe | Max drawdown |
|---|---|---|---|---|---|---|---|---|---|
| **Average of structures (`avg`)** | 9 | 9 | 20 | 18 | 21 | 36 | **18.6%** | 0.96 | 21.3% |
| One structure per leg (`pick`) | 23 | 9 | 18 | 20 | 13 | 25 | 17.9% | 0.83 | 22.5% |
| `avg` at 2x costs | 10 | 0 | 17 | 12 | 11 | 30 | 12.9% | 0.71 | 21.9% |
| Buying leg alone | 3 | -3 | 16 | 14 | 11 | 33 | 12.1% | 0.69 | 22.1% |
| Selling leg alone | 5 | 12 | 4 | 2 | 8 | 2 | 5.4% | 0.60 | 17.8% |

Without its best year 15.3%; without its best three months 10.8%. Interest on idle cash is not counted.

## Luck checks (`avg`)
- Same book with the signal shifted in time, 400 runs: median 0.6% a year, 95th percentile 7.7%. None matched it.
- Same trades always on: 2.0% a year. Signal reversed: -13.8%. Holding BTC and ETH at the same volatility: 8.4%.
- Beta to the coins 0.02. Return beyond them 18.3% a year, t 2.2.
- **Fresh market, SOL options 2024-26, nothing tuned:** each buying structure did better in its own regime than in the opposite one (7 of 7), and 6 of 7 made money.
  The selling leg lost. Whole book +3.8% a year, -3.7% at 2x costs. The signal carries over; the profit mostly does not.
- **Cboe volatility indexes** (modelled straddles, 17 markets): low-volatility straddles beat high-volatility ones in 12, but rarely made money outright.

## Leverage is not an edge
| Size | Per year | Max drawdown | Chance of a 50% fall within 5 years (resampled) |
|---|---|---|---|
| 1x | 18.6% | 21.3% | 0.1% |
| 2x | 35.4% | 38.9% | 17% |
| 3x | 49.1% | 53.3% | 63% |

## What could break it
- **Hindsight.** The idea "sell when DVOL is above its median" came from round 14, which had read 2021-26. The rolling proof covers structures, not that idea.
- **t 2.2 is modest.** The buying leg waits for a few big moves; only 57% of months are up.
- **Selling leg:** worst day of the whole book -7.2%. The 14-day put spread lost 7% in 2026.
- **Execution:** 13 structures a coin need limit orders near the mid. At 2x costs 2022 is flat.
- Today DVOL is near its yearly high (BTC 95th percentile, ETH 85th), so the book would only sell now.

## V36, the condor on paper
Re-priced on real trades: 330 trades, **+0.022R** on average (t 1.1), against +0.060R in the modelled validation and +0.15R needed for promotion. In 2019-07 to 2021-03, never
tested before, it lost 0.097R a trade. The filter does help (filter off: -0.127R). The paper ledger has no trades: its first Friday (18 December) was
logged `late` for both coins, because entry is allowed only from 08:05 to 09:00 UTC (15:05 to 16:00 in Jakarta).

## Dead
- **Calls as leverage on the trend** (modelled): -5% to +1% a year, against 21% for the perpetual with the same signal.
- **Short VIX futures with term-structure gates** (270 versions, real settlements): rolling 3.8% a year, -1.8% since 2019. S&P 500 same period: 14.5%.
- **Cboe option-selling indexes** (real): PUT 7.1%, BXM 5.9%, condor 0.9% a year since 2007, against 10.6% for SPY.
- **Selling volatility all the time**, delta-hedged buying (-2.9% a year), 10-delta crash puts (-0.24% of spot per 28-day trade).
- **Naked 7-day straddle selling:** 23% a year but a 66% drawdown on real prices. The model had shown 47% and 20%, from mid-2021 only.
- **Term-structure slope:** looked strong until I found it used trades printed after the entry. With Thursday's data: 3.9% a year rolling. Skew, smile
  curvature and implied minus realised volatility did not sort trades in both halves.
- **Month-end expiry:** BTC and ETH fall 0.4% to 0.5% in the 8 hours before it (t -2.9 and -2.7). After costs about 4% a year, one of 44 windows read.

## Counting and running
732 rows in `trials.csv`. Not run: options expiring on other weekdays, XRP options (too few trades), margin rules, tax.
The dead ideas and V36 were filled at 09:00, not 12:00.
Order: `fetch_inputs.py inst`, `series.py`, `fetch_tape.py BTC 2019 2027`, `fetch_tape.py ETH 2019 2027`, `tape.py`, `book.py T`, `final.py`, `luck2.py` (writes the returns files), then `sol.py`, `v36.py`, `check.py`.
A return dated D runs from 08:00 UTC the day before to 08:00 on D.
