# Lab crypto_regime, round 20 (2026-12-23)

## Verdict
1. **When does each crypto book work? Nothing known beforehand says it well enough to act on.** Equal risk wins again. About 115 weight rules were tried; none beat it reliably.
2. **The nine books have no losing regime, only a weak one: when all coins move as one.** The mix makes 0.16% a week there, against 0.48% when coins go their own way.
3. **New book for that regime: As-One Seller (WIN, small and quiet).** It sells bitcoin and ether options with a capped loss, only when options are dear AND coins move as one.
   Rolling 2021 to 21 Dec 2026: **+7.0% a year at 1x, Sharpe 1.47, worst fall 4.1%.** At 3x: 21.5% a year, worst fall 12.2%.

## 1. Weights
Nine reviewed round 19 books, weekly decisions, 2023 to Nov 2026, costs of moving money included.
| Rule | A year | Sharpe | Worst fall |
|---|---|---|---|
| **Equal risk, sized each January** | 23.7% | 3.54 | 4.1% |
| Equal risk on the last 250 days | 21.1% | 3.74 | 3.0% |
| Equal risk at 2x costs | 18.0% | 2.76 | 4.9% |
| 30 learned tilts on 18 facts, refit yearly | 13 to 27% | 2.0 to 3.4 | 3 to 8% |
| Books that did well lately get more (or less) | 11 to 24% | 2.1 to 3.2 | 4 to 7% |
| Tilts with the reason written first (listings feed Listing Short, and so on) | 23.8% | 3.35 | 5.2% |
| Smaller when coins move as one | 25.8% | 3.57 | 3.7% |
| **Equal risk plus As-One Seller as tenth book** | 20.1% | **3.73** | 3.0% |

- The links between facts and books in 2022 to mid 2024 barely repeat afterwards (correlation 0.17).
- Only the tenth book gives a gain that survives resampling: +0.19 Sharpe (5% to 95%: +0.09 to +0.30). The last-250-days rule gains 0.20, but -0.17 to +0.56, and it puts 30% on
  Cascade Rebound because that book has been idle. Keep January sizes.
- **These levels are flattered:** the nine books were picked after seeing 2022-26. The comparison between rules is what counts, not the 23.7%.

## 2. As-One Seller: the rule
Every day at 12:00 UTC, for BTC and for ETH:
- **Key 1, options are dear:** today's 08:00 DVOL ranked against its last 365 days and its last 180 days; the average of the two ranks is 0.6 or more.
- **Key 2, coins move as one:** average of three ranks, each against its own last 730 days (at least 180), known at yesterday's close, is 0.6 or more. Universe: the 80 most traded Binance USDT perps (30-day
  median volume, at least $2m a day, 30 days old). (a) `corr30`: 30-day variance of the average coin's daily return / average 30-day variance of the coins. (b) `corrz`: each return divided by
  its 30-day deviation, averaged over coins, squared, 20-day mean. (c) `corr90`: the same with a 90-day mean.
- **Both keys on:** sell the Friday expiry 4 to 10 days out (Fri 7, Sat 6, Sun 5, Mon 4, Tue 10, Wed 9, Thu 8 days). A third each: iron butterfly (sell 0.50 delta call and put, buy 0.10 delta wings),
  iron condor (0.30/0.10), put spread (0.30/0.10). Each day's sale is 1/7 of the account per 1x, half per coin. Hold to expiry, no hedge.
- **Each January** the best Sharpe since July 2019 out of 32 versions (4 structure sets, 4 thresholds, Friday only or daily). Picks: 2021 put spread at 0.6; 2022 to 2027 the rule above.

| Rolling chain | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | A year | Sharpe | Worst fall |
|---|---|---|---|---|---|---|---|---|---|
| **1x, after costs** | 8 | 11 | 1 | 7 | 15 | 0 | **7.0** | 1.47 | 4.1 |
| 2x costs | 7 | 7 | 1 | 4 | 13 | 0 | 5.3 | 1.14 | 4.5 |
| Same trades, DVOL key only | 10 | 10 | 5 | 3 | 14 | 2 | 7.3 | 0.77 | 16.8 |
| Same trades, always on | 10 | -5 | -4 | -18 | -8 | -9 | -6.0 | -0.28 | 43.6 |

Without 2025: 5.3% a year (3.9% at 2x costs). Interest on the idle collateral is not counted, so this comes on top of Treasury bills. Size 2x: 14.1%, fall 8.1%. 4x: 29.1%, fall 16.2%.

## Why I believe it
- **Fresh years.** I found the link in 2021-26. July 2019 to December 2020 was tested afterwards with nothing changed (Friday sales, soft thresholds): Sharpe 1.50 with both keys, 0.57 with DVOL alone, -0.50 with dear
  options while coins go their own way.
- **Second build.** The round 19 reviewer's own trade table (listed strikes, his spreads) gives the same answer: 16 of 16 versions between 1.05 and 1.88. Filled at real prints at the hour's low, the rolling
  Friday version makes 5.2% instead of 5.9%.
- **Luck.** The state slid in time 400 times: best 5% reach Sharpe 1.04, the real one 1.60 (none as good). For the whole rolling choice: 0.7% of slides as good.
- **It is not just fear.** Eight simpler second keys (realised volatility, bitcoin falling, breadth, liquidity, dispersion) give Sharpe 0.3 to 0.7; this one 1.37 on the same dates.
- **It fades as it should.** State one day late 1.69, five days 1.46, ten 0.84, twenty 0.51, against 1.73. Every entry weekday is lifted by the key. BTC alone 1.49, ETH alone 1.60.
- **Different bet.** Highest correlation with any round 19 book 0.09 daily, 0.20 weekly. With the nine-book mix -0.03.

## What could break it
- **Few events.** 24 episodes in six years, 22% of days with a trade open, almost nothing in 2023 and 2026. Expect idle years. No trade so far in December (state 0.48, DVOL 0.9: one key on).
- **Capped is not small.** If every wing is run over in one week it loses about 9% at 1x and 27% at 3x. The worst seven days seen were -2.4% at 1x. I would not go above 3x.
- **SOL failed** (2024-26: -3.4% a year, Sharpe -0.59). Its spreads are wider and its seller lost in round 19 too. Trade BTC and ETH only.
- Prices come from smiles fitted to real trades. No historical bid and ask exists. Weekday entries use trades printed 05:00 to 11:00.
- Each order is about 2.4% of the account per 1x. Deribit's smallest coin-settled order (0.1 BTC, about $4,500) needs about $60,000 at 3x; USDC-settled about $7,000, with wider spreads.
- It overlaps with the selling half of the round 19 options book. Run both and that part is doubled.

**Live feed, free:** Binance daily perp bars (state), Deribit public API (DVOL, option book, settlement). Needs 730 days of bars for 80 coins, already in the archive to 30 November; December came from round 19's file.

## Dead, with the number
- **Riding market-wide up spikes** (480 versions): rolling 2022-26 Sharpe 0.0 to 0.3; -50% in 2022. Strongest against weakest coin after a spike: right in all seven years, 0.9% in 72 h, eaten by costs.
- **Illiquid against liquid coins, switched by the state:** Sharpe 3.5 in the state to 2023, but no switch in fresh 2018-20 data on 235 pairs.
- **Best complement out of 70 plain books, refit yearly:** Sharpe -0.1 to -0.9.
- **Nasdaq, yen, euro leading crypto:** 1 to 8 bp an hour in 2020-23, nothing since.
- **Short alts, long bitcoin with alt-season brakes:** rolling 4.1% a year, 2026 -24%.
- **Both keys on the whole round 19 options book:** Sharpe 0.98 to 1.21, fall 21% to 15%, December 0.0% against -3.9%. Same bet (0.81), and the gain is not proven (16% chance it is nothing; none when the gate is chosen yearly).

Trials: 1,160 lines in `trials.csv`. Returns: `returns_as_one_seller.csv` (1x), `returns_two_key_options.csv` (upgrade, not a new book).
Run order: `facts.py`, `facts_dec.py`, `sl1.py`, `sl2.py`, `wd1.py`, `final.py`, `rob.py`, `wfin.py`. `final.py` writes the returns file.
