# Lab "bets": small markets with an answer every few minutes (24 December 2026)

**Result: one real find, small in dollars. TruEV Early Bird, tier MOONSHOT.** Round 21's 15-minute Bitcoin rule did not hold up, and the petrol lean is not a general law.
Paper only: the venue is Kalshi (see "Rules").

## The find: TruEV Early Bird
Kalshi asks every weekday: will Truflation's EV index (KXTRUEV) be above X today? The index is a published recipe: copper 84.8%, nickel 11.9%, lithium 1.8%, cobalt 1.5%, fixed at 23:59 UTC.
The people who quote it look at yesterday's number and react slowly to copper. Copper's price is free and live.

**Rule.** Fair index = last index value that Kalshi has settled (yesterday's counts from 15:00 UTC or its settling hour, whichever is later; until then the one before it), moved by copper since 22:00 UTC of that day.
Weights start at copper 0.848, palladium 0, platinum 0 and are refitted daily on settled days only (ridge worth 20 days). Uncertainty = the fit's past misses plus copper's usual hourly swing for the hours left to 22:00 UTC.
Chance of "above X" = normal((ln fair - ln X) / uncertainty). From 01:00 to 23:00 UTC, at each hour's end: buy YES at the ask, or NO at 1 - bid, the first time chance beats price + fee (0.07 p(1-p)) by 5c. One bet a strike, held to the answer.

**Proof.** Written down first, then read (FREEZE.md parts 7, 8, 11):

| Days | Status | Bets | c a bet | day t | an hour later | 3c worse |
|---|---|---|---|---|---|---|
| 17 April to 31 July | unseen, rule frozen first | 371 | +12.4 | 5.8 | +8.7 | +11.9 |
| 5 August to 7 September | unseen, rule frozen first | 108 | +8.6 | 2.1 | +3.0 | +8.7 |
| 8 September to 22 December | already seen while designing | 291 | +11.6 | 3.7 | +3.3 | +10.1 |
| **All, one simulator, 132 days with a bet** | quotes carried forward | **802** | **+11.4** | **6.8** | **+6.9 (t 4.0)** | **+10.4 (t 5.4)** |

- By month, c a bet: Apr +15, May +14, Jun +7, Jul +12, Aug +8, Sep +18, **Oct -5**, Nov +10, Dec +16.
- Hit rate 66% at an average price of 54c. Average win 29c, average loss 22c.
- **Honest history of the design:** the first frozen form (13:00 UTC to the close) failed its own test: +6.8c, but -1.9c an hour later. The early hours were seen beside it and then tested on the unseen days above.
- **Blend** of quote and copper (weights from earlier days only): 710 bets, 81% right, +13.3c, t 7.3, +8.2c an hour later, nine of nine months. Found last, so not the main claim.

**As an account** of $1,000, at most 25 contracts and $50 a bet, no compounding:

| | Result | Worst fall | Months up | Green days (of days with a result) / weeks | Worst day |
|---|---|---|---|---|---|
| **Rolling choice of the setting, June to December (the claim)** | **+$1,104 in 148 days** | 8.2% | 6 of 7 | 62% / 70% | -4.1% |
| Frozen rule, 17 April to 23 December | +$2,286 in 179 days | 11.4% | 8 of 9 | 73% / 70% | -4.4% |
| Frozen rule, fee charged twice | +$2,081 | 12.4% | 8 of 9 | 70% / 70% | -4.6% |
| Frozen rule, filled an hour later | +$1,348 | 16.0% | 8 of 9 | 60% / 59% | -4.6% |
| Frozen rule, 5 contracts at most | +$457 | 2.3% | 8 of 9 | 73% / 70% | -0.9% |

The percentages look huge only because the account is tiny. **Read it as about $7 to $13 a day, not as a rate that grows with money.** There is no other year: the market opened in April 2026.

**Luck checks.** Copper paths of other days: +1.3c on average, best of 60 draws 7.7c (April to July); -7.8c, best of 100 -3.6c (August to December). The last value without any copper: +3.7c, t 1.3 (April to July).
Real buyers who had copper on their side by 5c: 13,801 trades, 130 days, +16.7c a trade, t 10.4. April to July, buyers on the wrong side: -15.3c.
One minute steps since 4 November with Binance copper: +9.0c at once, +8.5c after 5 minutes, +7.8c after 30, +6.1c after 60.

**What can break it**
1. **Size.** Trades with this edge fell from 9,400 contracts a day in June to 600 in December. In the 24 December books (Christmas Eve, 174 snapshots) about $78 stood at prices with this edge, all strikes together, worth about $6; one side held about 100 contracts at the best price, the other often 2. No older book sizes exist, and in 70% of the August to December bets nobody else traded at that price in the next two hours.
2. 25 contracts at every quote is an assumption. With only what others really took afterwards, August to December still earned +$535.
3. October lost. The market is eight months old and one better quoter would end it.
4. Quotes before November are hourly only. Kalshi prints an hour only when something happened, so the last quote is carried forward.

**Same as:** nothing on paper (same.py, 215 books: daily correlation about 0, nearest weekly -0.57 and 0.41).
**Live source, free:** Kalshi's public API (quotes, books, settled values), Binance COPPERUSDT or Yahoo HG=F. `truev_today.py` prints the day's bets.
**Written before the answer, index day 24 December:** YES above 1016.73 at 90c, YES above 1026.73 at 57c. Kalshi settles about 14:00 UTC on the 25th.

## What died
| Idea | Number |
|---|---|
| Round 21's 15-minute Bitcoin rule, unchanged, new days | 57 bets, +1.2c, t 0.3 (round 21: +6.7c) |
| The same rule on eight other coins | 928 bets, +1.2c, t 0.9 |
| Petrol lean in jobless claims, airport passengers, Truflation | wrong sign or t below 1 |
| "YES is too dear" in 150 series of published numbers | 890 events, NO +1.6c (t 0.4), negative at three other hours |
| Coin Lean (quotes lean with Bitcoin's last 15 minutes) | November t 2.5, December 6,413 bets +0.01c |
| Coin race, metals, energy, S&P, stale quotes, resting orders, hourly highs and lows, same number twice, yields | all at or below zero after costs, or gone a minute later |
| **New product: petrol change in 50 states** (since 11 November) | model -1 to -11c; "yesterday's answer is too dear" -8c in November, gone in December (936 events) |
| Texas peak power demand | not tested: EIA and ERCOT refuse scripts |
| Hourly palladium and platinum ladders, priced from futures | 12,048 bets, -5.0c, t -4.6 (silver -2.0c; gold and WTI not fetched) |
| SOFR tomorrow, from its own past changes | 74 bets, -13.1c, t -5.7 |

## Rules
Kalshi's restricted list does not name Indonesia. Kalshi's member agreement makes the member promise to follow the laws that apply to him, and Indonesia's ministry Komdigi blocked Polymarket on 22 May 2026 as online gambling and said it blocks similar services. So: paper only, public data only, no account.

## Files
`truev_final.py` (all days), `truev_old.py` (April to July), `truev3.py` (August), `truev_min.py` (minutes), `truev_attack.py`, `truev_takers.py` (real trades), `truev_today.py` (live), `watch_truev.py`; downloads `dl_apr.py`, `dl_tv.py`, `dl_oldtr.py`, `settle.py`.
Returns: `returns_truev_rolling.csv` (the claim), `returns_truev_early_bird.csv`, `returns_truev_blend.csv`. Every version tried: `trials.csv`.
