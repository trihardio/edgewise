# Review of lab "wildcard": Pump Echo (2026-12-24)

**Verdict: HOLDS**, as a moonshot on a small paper account. My own code gives +52.1% from 1 July to 23 December 2026 on the lab's quotes (lab: +49.1%; daily correlation 0.99).
With the petrol quotes the lab never downloaded it gives **+81.4%**, Sharpe 4.9, worst fall 10.1%. Both are totals of 176 days, not yearly rates.

| Run (1 July to 23 December, $5,000) | Total | Sharpe | Worst fall | Day t | Since October |
|---|---|---|---|---|---|
| Lab's file | +49.1% | 3.7 | 8.3% | 2.6 | +25.5% |
| Rebuild, lab's quotes | +52.1% | 3.8 | 8.3% | 2.7 | +26.3% |
| **Rebuild, all petrol quotes** | **+81.4%** | 4.9 | 10.1% | 3.4 | +33.5% |
| Same, filled an hour later | +75.7% | 5.0 | 7.5% | 3.5 | +24.6% |
| Same, fee doubled and 1c worse | +50.7% | 3.3 | 12.0% | 2.3 | +23.4% |
| Same, petrol only | +69.4% | 4.5 | 8.8% | 3.1 | +18.9% |
| Same, diesel only | +8.0% | 1.7 | 5.7% | 1.2 | +14.2% |
| Same, without the echo term | +7.8% | 0.7 | 22.0% | 0.5 | -14.0% |
| Same, $20,000 / $50,000 | +26.4% / +10.9% | 5.4 / 5.3 | 3.1% / 1.3% | | |

Months, all quotes: Jul +19.9, Aug +6.1, Sep +6.9, Oct +10.6, Nov +14.2, Dec +5.7. Without the best month +51.3%. The best five days hold 34% of the profit. 3,351 bets on 858 markets, 76.8% won, average +0.086 R.

## The gaps
1. **Missing quotes (the lab's fault, against itself).** 2,335 of 4,661 petrol markets that traded had no hourly quotes in the lab's files: 59% of September's volume, 43% of July's, 40% of December's.
   I fetched them from the same free source. On those markets alone, never seen by the lab, the rule made 586 bets, +7.3c each, +13.7% (day t 1.4, 65 days). Same days as the rest, so this is support, not a separate proof.
2. **Size.** Read literally, "10% of the next hour's volume" gave my first rebuild +113.5% with a 26% fall. The lab lets each of the ten tenths take 1%. The text should say so. At 10% over all settings: +167.2%, worst fall 23.4%.
3. The last 3 points between +52.1% and +49.1% are probably the refit days and the rounding of the order fee (read from the lab's code, not measured one by one). No day differs by more than 1.3 points.

## Attacks that failed
- Future data: the last move is the print of the day before; that market closed at 03:59 or 04:59 UTC and the new one opens at 13:00 UTC, after AAA's morning print. I did not find a publication time stamp for each print. Weights use earlier days only. Results agree with the settled value in every market.
- Fills: waiting an hour costs little. Live order books on 24 December, half an hour before the close, showed about 1,000 to 5,000 contracts at most best prices, far above the bets here; some lines had only 17 to 30.
- Fees: Kalshi's own series record says the normal formula, multiplier 1, for both.
- Luck: handing the last moves to the wrong days and refitting, 100 times: average +9.5%, 95th percentile +35.6%, best +54.1%, none reached +81.4%. Resampling 8-day blocks: 5% to 95% range +28% to +163%.

## What stays weak
- The echo was found on the same months it is shown on. No test on later days exists; paper trading is that test. The lab logged 704 versions over all its ideas.
- Under six months, one product. Diesel has no echo and lost 5.6% in September.
- Petrol has slowed: +42% to September, +18.9% since.
- Small accounts only.

NOT_CHECKED: whether Rassam may trade on Kalshi from Indonesia; past order-book depth; the state, weekly petrol, weather and 15-minute Bitcoin work (not claimed).

Files: `check.py` (table), `null.py` (luck), `getlist.py` (missing quotes), `rebuild.py` (first rebuild). Corrected daily returns: `returns_all_quotes.csv`.
