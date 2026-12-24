# Round 22, ndx_stocks_in_play: report (2026-12-24)

**One win, one moonshot, and one fault that touches every lab that buys US stocks at the open.** About 2,090 versions tried (`trials.csv`).

## The question and the data
- LSE Data has US stock minutes from December 2016 and ticks from 2022. It holds only companies alive in October 2026. About 5% of names carry another price scale. Its volume is about 40% of the consolidated figure.
- So days were picked on daily bars (Yahoo, 6.4 million stock-days; 6 to 9% of the $50m+ names of each year have died since), and minutes and ticks were fetched only for random days fixed beforehand.
- **Average move against the round trip:** in-play names have a 63 bps spread in the first minute, 21 to 28 bps until 10:00, 9 to 12 later. A market order in the first half hour pays most of what is there. Only the auctions are cheap enough.

## Fault: the daily bar's open is not the opening auction
Yahoo's US open is the first trade of the day. The auction prints about a second later and can be far away (FLNC, 8 July 2026: bar 14.66, auction 215,000 shares at 15.04). A pick made from that open chases its errors.
Measured on 3,000 candidates of 150 random days since 2022: 3.9 bps a pick too good (t 6.7), and 6.7 bps for stocks held overnight and sold at the open. The two books below have this taken off.

## 1. Opening Auction Pairs: WIN
**Rule.** Nasdaq-listed operating companies, $5+ and $50m+ a day over the last 20 sessions. Two models (additive on quantile bins, and 300 boosted trees), fitted each January on all earlier years, predict open to close against SPY in units of the stock's ATR, from 26 facts known before the bell: the gap against SPY, that gap in ATR, 5-day to 250-day habits of the day and the night, yesterday's volume, range and close, filings, market state.
At 09:27 rank all names on the pre-market price, take the 5 to 7 lowest and highest. Send limit-on-open orders at the price where the model still expects 10 bps. Short the low ones, buy the high ones, SPY for the difference, out in the closing auction. No short after a day with a 10% fall or on an open 8% down.

Rolling chain, each year's version chosen from earlier years, net of 0.05% a side and of the auction loss, 1x (half long, half short):

| | a year | Sharpe | fall |
|---|---|---|---|
| Chain 2015-26 | **+41.0%** | **1.75** | -29% |
| Without the best year (2026) | +38.2% | 1.73 | -29% |
| Costs doubled | +16.4% | 0.83 | -39% |
| Average of all 18 versions | +31.9% | 1.70 | -23% |
| QQQ at the same swing (price only) | +17.0% | 0.86 | -34% |

By year 2015 to 2026: 25, 40, 10, 76, 19, 59, 70, 29, 6, 47, 59, 74%. Green 56% of days, 62% of weeks, 69% of months; worst day -9.5%.
A single name (10 a side version) wins 53.7% of the time, +2.3% when right, -2.3% when wrong, +15 bps on average after costs.

- **Real prices.** Paid at the true auction on the 150 random days (10 a side): +14.4 bps a day net (t 1.5), against +18.4 on the bar's open. Right sign, not proof by itself.
- **Picks that never saw the open.** Ranked on the 09:27 price on 170 random days ($100m+, all US, 5 a side): +70.6 bps a day before costs on $1 long and $1 short (t 3.2), against +73.9 with the real open. Shorts +58 (t 3.2), longs +13 (t 1.0). In the chain the 09:27 error is simulated (0.11 ATR; measured 0.19, which costs about 1 bps a day more).
- **Luck.** 20 random books with the same number of orders in the same ATR tenths: -2.6 bps a day, the best -1.1; the book +13.1 on the same basis (bar's open).
- **Fresh years.** Fitted on 2014-26 and used on 2010-12: right sign, but only 2.5 bps a day for the Nasdaq version (Sharpe 0.57) before the auction loss, so about nothing after it. The edge belongs to the wilder years.
- **Dead names.** The exchange list is today's. Adding every name that vanished lifts the fixed version from Sharpe 1.73 to 2.04, so the gap does not flatter it.
- **Leverage.** Chance of losing half in three years: 0.1% at 1x, 7% at 2x, 36% at 3x.
- **Same as before?** No: highest weekly correlation with 216 files of rounds 19 to 21 is 0.26 in size.

**What could break it.** The auction loss is measured since 2022 only and applied to earlier years as a share of ATR. The 5-a-side version may lose about 0.8 bps a day more than charged. Real borrow history is unknown (on 24 December every top short at $100m+ could be borrowed below 3% a year, 90% at $10m+). The last three months are -1.4%. Sharpe was 2.5 until 2019 and 1.6 since.

## 2. Overnight Auction Pairs: MOONSHOT
**Rule.** All US names at $50m+ a day. The same tree model predicts close to next open from the finished day. Buy the 3 best, short the 3 worst in the closing auction, out in the next opening auction.
Chain 2015-26, net, real auction: +46.0% a year, Sharpe 1.67, fall -38%. By year: 14, 8, 27, 25, -14, 621, 194, 1, -11, 105, 25, 13%.
**2020 makes most of it:** without it +26.2%, Sharpe 1.13. Costs doubled +13.5%, 0.64. A signal one day old earns nothing. The last three months lost 21%. The short side earns 1 bps a name: it is only a hedge.
The 15:50 order cut-off does not seem to hurt: on 105 random nights picks on the 15:49 price earn about the same as picks on the close, but those nights are too few to prove the edge (t 0.4 to 1.2).
Correlation with the day book is 0.05. Both on the same money: +106% a year, Sharpe 2.35, without 2020 +76%, 1.98, fall -28% (`returns_day_and_night.csv`). That sum leans on 2020 too.

## Dead, with the number
- **Break of the first 5, 15, 30 or 60 minutes:** +2 to +19 bps net either side on 768 stock-days (t up to 1.4). On 689 fresh ones all twelve cells of the 5, 15 and 30-minute break lose; the two best of the first sample earn -18 and -17 bps.
- **Earnings gap confirmed by its first five minutes:** +100 bps net (t 2.5) in the first sample, -51 (t -1.4) in the fresh one. It was the best of 305 cells, so luck.
- **Pullback to VWAP after the break:** -7 to -31 bps net.
- **Gap follow, entered 09:31, 10:00, 10:30, 11:00 or 12:00:** -6 to -21 bps net.
- **Gap fade by hand** (5 largest gaps without a filing, open to close): Sharpe 1.48 on the bar's open, before the auction loss. The models do better.
- **Entry one minute late:** 56 bps before costs become 39. After 10:00 the longs earn nothing.

## To run it every day
Prices at 09:20 to 09:27 for several hundred Nasdaq names (Yahoo's pre-market quotes are free but nobody has tested them for this; LSE's 60 calls a minute are too few), Yahoo daily bars, SEC 8-K times, Nasdaq's symbol list, IBKR's public borrow list. **The paper account must fill at the opening auction, not at Yahoo's open:** LSE ticks of the first 6 seconds, largest print, about 15 calls a day.

## Rebuild
In this order: `events`, `model2`, `model3`, `model4` (needs `gbdt.c` compiled to `data/gbdt.dylib`), `loo`, `auction3` (argument 150), `auction4`, `final`. For the night: `overnight`, `night2`, `auction5` (argument 100), `auction6`, `final_night`. Checks: `rerank`, `rerank2`, `night_rr`, `back`, `orb3`, `h12`, `final_min`, `win`, `cap`.
