# wildcard, round 21 (swarm run): prediction markets on numbers anyone can look up

One MOONSHOT, **Pump Echo**. It is about ten ideas on one new theme: exchange-traded yes/no contracts (Kalshi) on published numbers. Round 19 had left daily price and weather
ladders out. 704 versions, `trials.csv`. A second agent worked here from 09:20 to 09:24; its part is marked in `NOTES.md`.

## Pump Echo
Kalshi asks every day: will tomorrow's AAA national petrol (or diesel) price be above X? Buyers lean too far with yesterday's move, pay too much for YES, and doubt the ladder too much.
**Rule.** At 17, 20, 22, 00 and 02 UTC before each print take bid, ask of every strike with a bid above 0, ask below 1 and spread under 30c. m = middle quote. u = last daily change / its root mean
square over 40 days (8 at least), cut at 3. Fit on earlier petrol days only (45 at least, refit every 5 days, ridge 1): logit(yes) = a logit(m) + b u 4m(1-m) + c. Buy YES at the ask or NO at 1 - bid
when the chance beats price + fee (0.07 p(1-p)) by 2c or 5c. Hold to the print. Diesel uses the petrol weights. 5 hours x 2 edges = ten settings, a tenth of the account each, **no choice made**.
Stake 5% a line, 20% a day at most, never over 10% of what trades in the next hour. Weights today (02 UTC): a 1.37, b -0.67, c -0.32.

July to 23 December 2026, $5,000, after fees (daily petrol markets exist only since April, so there is no other year):

| | total | worst fall | Sharpe | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|
| **Ten settings, no choice (the claim)** | **+49.1%** | 8.3% | 3.7 | 15.7 | 3.7 | -1.0 | 6.9 | 11.0 | 5.8 |
| Monthly choice from earlier months | +143.2% | 10.1% | 4.6 | 39.6 | 5.4 | 2.2 | 38.8 | 21.1 | -3.7 |
| No choice, fee twice and 1c worse | +26.5% | 10.0% | 2.2 | 12.6 | 0.8 | -3.9 | 2.7 | 7.9 | 4.6 |
| Petrol only / diesel only, no choice | +42.8% / +4.8% | 8.2 / 7.0% | 3.4 / 1.2 | | | | | | |

- Without its best month +28.9%. 176 days with a bet, 75% win, +7.5% on the money staked, day t 2.6; the best 5 days hold 41% of the profit.
- **Luck:** if every quote were fair the same bets lose $1,132 on average, 95th percentile +$835; real +$2,601 (chance 0.03%). For the monthly choice: last moves shuffled between days give +14.5%, 95th percentile +63.7%, real +143.2%.
- **Does the cause show elsewhere?** Weight of the quotes' miss on the last move: petrol negative at all five hours (t -2.2 to -3.6); six states, fresh, negative at all five (t -0.7, -0.3, -1.4, -2.8, -4.0);
  weekly petrol, fresh, t -3.3 at 40 h and -2.1 at 24 h, gone near the close. **Diesel: no** (t +2.0 to -1.6). Diesel's profit is from quotes that are too timid, not from the echo.
- **Size:** +84.6% on $1,000, +49.1% on $5,000, +18.4% on $20,000, +8.0% on $50,000. It is a small-account idea.
- **Sameness:** daily 0.07 at most with any book; weekly 0.55 with round 20's exchange_drain_half over 25 weeks.
- **What could break it:** the echo was found on the same months that are shown, and only the weights and the monthly choice are walk-forward. Half a year, one product, a 3-cent spread that can
  widen; no order-book history (live today 240 to 6,600 contracts at the best ask). The state markets stopped in November; petrol could too. Petrol alone with a monthly choice made +36% but -11.5% since October.
- **Access:** quotes and prints are free without an account. Whether Rassam may trade there from Indonesia is not settled: trackers list it as not restricted, one report speaks of access blocks. Paper only until he checks.
- **Live, free:** `api.elections.kalshi.com/trade-api/v2` (KXAAAGASD, KXDIESELD: quotes, results, settled value).

## Dead
- **Weather** (616 city-days): the official NBM forecast is far worse than the quote (log loss 1.82 against 1.16 at 09 UTC). Every price bucket is fair within the spread. Forecast, yesterday's miss and
  the last change add nothing (best t 0.7). A first run showed +7.0c a bet: it used the 14 UTC quote at 09 UTC. Void.
- **15-minute Bitcoin markets** (9,087 with quotes): results reverse (after 3 downs 54.2% up, after 3 ups 46.6%, 30,765 markets) but the quote knows. Quote + Binance bars, rolling: 345 bets, +0.8c, account
  -8.7%, worst fall 44%. One fixed setting (minutes 5-7, edge 2c), frozen first, made +6.7c on 147 held-back bets in 36 days (day t 1.6). Not enough; listed under next.
- **Own forecast of the petrol print** from its past and petrol futures: explains 0.8 of the change, and loses 3c to 6c a bet to the quotes.
- **Blind YES or NO in petrol:** YES at 35 to 88c loses 8c to 23c a bet at every hour; NO about zero.

## Code
`gaslib.py`, `gas5.py`, `gas_book.py`, `a1_final.py`, `a1_null.py`, `a1_gas.py`; `b18.py`, `a1_b18.py`, `a1_book.py`; `wxlib.py`, `wx1.py`, `wx2.py`; downloads `dl_*.sh`, `pack.sh`. Returns: `returns_pump_echo_average.csv` (the claim),
`returns_pump_echo.csv` (monthly choice).
