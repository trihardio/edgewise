# Review of ndx_stocks_in_play (round 22)

**Both ideas come back in a stranger's build. Both are smaller than claimed.** The folder of the earlier attempt did not exist, so this review starts from the raw Yahoo bars, SEC 8-K times and the lab's downloaded ticks. The first panel and models were written before the lab's model code was opened.

| 2015 to 2026, 1x, after costs | a year | Sharpe | fall | costs doubled |
|---|---|---|---|---|
| **Opening Auction Pairs, lab** | +41.0% | 1.75 | -29% | +16.4%, 0.83 |
| Lab's scores, repaired | +39.4% | 1.73 | -26% | +14.9%, 0.78 |
| Own models, repaired, mean of five draws | **+25.6%** | **1.44** | -17 to -31% | +7.8%, about 0.5 |
| Corrected file (draw nearest that mean) | +24.6% | 1.29 | -21% | +6.1%, 0.41 |
| **Overnight Auction Pairs, lab** | +46.0% | 1.67 | -38% | +13.5%, 0.64 |
| Own trees, ranked on the exact close | +45.5% | 1.74 | -45% | +13.1%, 0.65 |
| Lab's trees, ranked at 15:49 | +52.1% | 1.64 | -38% | +18.2%, 0.73 |
| Own trees, ranked at 15:49, mean of five draws | **+35.5%** | **1.44** | -29 to -46% | +5.4%, about 0.3 |
| Corrected file (draw nearest that mean) | +36.6% | 1.54 | -29% | +6.2%, 0.38 |

By year, corrected files, 2015 to 2026 (percent):
- Opening: 18, 10, 6, 55, 8, 51, 93, 27, -3, 28, 35, -2. Without 2021 +19.7%, Sharpe 1.12. Since 2022 Sharpe 0.81.
- Overnight: 5, 10, 26, 76, -13, 258, 201, -2, -8, 15, 76, -6. Without 2020 +25.1%, 1.16. Since 2022 Sharpe 0.58. Worst night -18.8%.

A "draw" is one set of random errors that stands for the price known when the order goes in. One draw is worth 4 to 10 points a year, so no single figure here is exact.

## Opening Auction Pairs: WEAKER
- **Repeats:** the auction loss (3.9 bps a pick, t 6.6; same auction price in 99.5% of 3,000 cases). The largest early print is a believable auction: 0.38% of the day's volume, 0.9 seconds after the bell. One limit price an order can do the book (37.6% against 38.9%).
- **Size depends on the lab's exact models.** My first build made +16.2% (1.11). With the lab's extra facts (gap of the average stock and of the wild ones, raw price, target against the day's average) it made +25.6%. The lab chose its models after about 2,090 versions on the same years; mine were not chosen that way, so mine is the better forecast.
- **2026 does not repeat:** lab +74, own models -2 to -9. With the lab's own scores 2026 needs both models at once (+41): trees alone +4, the additive one alone +28.
- **The 09:27 error** should be the measured 0.19 ATR, not 0.11: about 3 points a year on the lab's scores, 9 on mine.
- **The $5 floor leaks the future.** The split list misses 170 names. A penny stock that reverse-split later shows a huge old price and passes (KUST, SUNE, FFAI). 4,113 stock-days are wrong. Cost: 1 to 2 points a year.
- **The 09:27 test is flattered.** It ranks only names already in the top 20 at the real open. Worth about 5 bps of 52. The cut-off still does not kill the edge.
- **`a.oc.abs() < .8` in book4.py removes days by the move being traded.** It hits 11 Nasdaq stock-days and changes nothing in this book. Take it out anyway.
- **Real auctions are not proof yet:** the claimed 5-a-side version made +14.6 bps a day on the 150 random days, t 1.2. Shorts +12.3, longs +2.3 (t 0.4).

## Overnight Auction Pairs: WEAKER, still a moonshot
- **Repeats on the exact close** with own trees: +45.5%, 1.74.
- **But the close is not known when the order goes in.** With the lab's own measured miss (0.091 ATR between 15:49 and the close) own trees fall to +35.5% on average (24 to 45). The lab's trees keep more (one draw).
- **`x.xg.abs() < .6` in overnight.py drops nights by their result.** It removes 73 nights. Here it works against the lab: without it the lab's trees make +57.4%, thanks to three pumps (BNAI +234%, KODK +132%, APVO +107%). With it, at 15:49, they make +43.0%, 1.59.
- **A few nights carry it.** Without the best 30 of 3,010 nights the lab's version falls from 57% to 22% a year.
- **Longs are the edge.** The lab's shorts are quiet names (SO, GIS, K). SPY in their place gives +52.6%, 1.66 on the exact close, with no borrowing.
- At real auctions since 2022 the lab's longs made +9.5 bps before 10 bps of costs (79 nights, t 0.3).

## Not checked
- The auction loss before 2022: no ticks.
- Borrow history, and whether the shorts could be found on the day.
- Names Yahoo no longer carries.
- Whether a free feed gives 09:27 prices for the names needed. The models also use the gap of the average stock, so they need the whole market, not a few hundred names.
- The single name behind the -18.8% night of 14 May 2024.

## Advice
Paper both small, at the auction print. Expect about 25% and 35% a year before bad luck, and much less if costs are higher than 0.05% a side. For the opening book, average the lab's models with the ones here: half and half made +33.0%, Sharpe 1.69, fall -18% (the lab's half is its own unrepaired file). For the night book, test SPY in place of the shorts.

## Rebuild
`panel`, `gb.c` to `data/gb.dylib`, `fit` (day, day2, night), `grid`, `miss`, `day`, `relab`, `relab_night`, `cmp`, `night`, `tick`, `tick2`, `pool`, `limit`, `draws`, `draws_day`, `last`, `why26`, `sum`.
