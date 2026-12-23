# Lab statarb, round 20: crypto relative value (2026-12-23)

**In short:** relative value between coins is real before costs and dead after them. Two other things came out of the search:
1. **Crash Net (WIN, with a warning).** Resting buy orders far under every liquid coin, filled only in a liquidation cascade. Rolling 2021-26:
   **+17.2% a year at 1x, Sharpe 1.60, worst fall 10.0%.** 2025 and 2026 gave only +2% and +3%, less than cash.
2. **Weekend Snapback (MOONSHOT).** Stock perps that wander off at the weekend come back when the stock market opens. +40.7% from July to
   22 December 2026 on monthly rolling choices, but three weekends made all of it.

Data: hourly and 15-minute bars of 660 perps (160 dead), real funding, December 2019 to November 2026, from round 16. Memecoins are never traded.

## 1. Crash Net
**Rule.** Every 15 minutes, for each of the most traded coins (ranks 1-40 or 1-100 by 14-day median volume, at least $2m a day, 30 days old, no memecoins):
place a buy order at `price now x (1 - m x v)`. `v` = the coin's hourly volatility over the last 30 days, fixed at 00:00 UTC. `m` = one or more of 5, 7, 10, 14.
Weight of an order = 1 / (coins x depths), so if every order fills at once the account is 1x long. One position a coin and depth. Sell with a resting order at 80% of
the way back to the price the order was set from, else at market after 4 or 12 hours. Some versions leave after 15 minutes when fewer than 6 coins filled together.
**Fill:** the bar must trade 0.1% through the order. Fee 0.02% resting, 0.15% at market. **Choice:** each January the version with the best Sharpe on all earlier
years, out of 384. Picks: 2021 `7/10/14/20, 12h, top 100`; 2022 `5, 12h, top 100`; 2023 `5/10, 1h, top 100`; 2024 `5/10, 12h, top 40`; 2025 `5/10, 1h, top 40`;
2026 `5/10, 12h, top 40, 6-coin rule`; **2027: `5/10, 12h, top 40`, no 6-coin rule.** (The 15-minute exit applies only with the 6-coin rule.)

| Rolling chain | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (to Nov) | a year | Sharpe | worst fall |
|---|---|---|---|---|---|---|---|---|---|
| As claimed | 47 | 9 | 10 | 37 | 2 | 3 | **17.2** | 1.60 | 10.0 |
| Twice the costs | 47 | 7 | 7 | 36 | 4 | 2 | 16.3 | 1.52 | 10.7 |
| Must trade 1% through | 62 | -1 | 7 | 28 | 6 | -1 | 15.1 | 1.21 | 9.0 |
| Must trade 2% through | 25 | -1 | 1 | 19 | 11 | -2 | 8.7 | 1.07 | 8.1 |

- Without 2021: 11.9% a year. From 2022 and without 2024: 6.2%. Without the best 5 / 10 / 20 days: 10.6 / 7.1 / 3.4%.
- All 384 versions made money over 2021-26 (median 21% a year). Choosing by growth instead gives 28.5% with a 20.7% fall, by return over drawdown 18.6%.
- 8,463 trades, 70% won, +2.6% each. **Count events, not trades:** 127 days with 10 or more coins filled carry 97% of the profit; 83% of them won.
- **Hindsight left in it:** the idea and the 384 versions were drawn up with all years in view. Only the fresh tests below are untouched.
- **Luck:** a plain version (5/7/10/14, 12h) summed to +143% over seven years. The same coins and holding time on random days lost 10%, best of 200 draws +26%. BTC at the same volatility: 4.7% a
  year. An altcoin index: -6.3%. After BTC and altcoin moves: +15.0% a year, t 3.6.
- **Speed is not critical:** orders priced 15 minutes late, or only every hour or every 4 hours, keep 21% to 24% on a plain version (22.7% on time). Daily: 14%.
- **Leverage:** 1.5x 26%, 2x 36% (fall 19%). The worst 15 minutes (10 October 2025) marked the account down 34% at 1x, so 51% at 1.5x and 68% at 2x. Stay at 1x to 1.5x.
- **Sameness:** nothing above 0.19 daily or 0.15 weekly with any round 19 book. Cascade Rebound (0.19) buys after the crash at market; this is filled inside it.

**Fresh proof**
- 136 Bybit-only coins the lab never used: +1.2% to +9.8% a fill, rising with depth.
- Binance spot, 109 USDT pairs, July 2017 to June 2020, dead ones included: +0.7% to +0.9% a fill after spot fees, but only about 3% a year, since few coins existed.
- **1-21 December 2026: -0.4% (top 40), -1.6% (top 100)** while BTC lost 24%. Hourly bars, plain 5/7/10/14 ladder fixed before the read.

**What could break it:** cascades that do not bounce (10 October 2025, 5 August 2024, 10 June 2023 each cost 8% to 11% a fill); fewer cascades; more traders doing the
same, which 2025-26 may already show; an exchange that stalls in the crash. It is long only, never a hedge: hedging with BTC cut it to about two thirds.
**Live source:** Binance futures public 15-minute bars, funding and volumes. On paper, log each order before its bar starts. It uses the account a few hours a month, so it can sit on top of another book.

## 2. Weekend Snapback
**Rule.** Stock, metal and oil perps on Binance (260, listed since December 2025). Anchor = the price on Saturday 01:00 UTC. From 03:00 Saturday to 19:00 Sunday, when a
perp has moved x or more (its own move, or beyond the median perp), trade against it at the next hour's open. 10 slots of 10%, biggest move first, one trade a name a
weekend, at least $0.5m a day. Close Sunday 23:00, Monday 09:00 or 14:00 UTC. Costs 0.15% a side. Each month uses the best Sharpe of 30 versions on earlier months.
- July to 22 December 2026: +40.7% at 1x, Sharpe 2.35, worst fall 14.6%. 172 trades, 52% won, +2.1% each. By month: 2.8, 3.7, -5.5, 16.9, 12.7, 6.2.
- **24 weekends, 14 won, t 1.3. Without the best three weekends: -3.9%.** Flipping a coin for the direction of each weekend does as well in 12% of draws.
- For it: all 30 versions made money in 2026; twice the costs keeps most; a clock moved to midweek finds nothing steady (+16% with a 58% fall, and -34%).
  Hyperliquid's earlier weekends (November 2025 to May 2026, fresh): +0.6% by Monday 00:00 and +4.4% by Tuesday, but 20 trades on 9 weekends.
- Against it: gold's token over six years of weekends shows no profit after costs. Oil, metals and Asian stocks add nothing. Weekend spreads were not measured.
- Sameness: 0.32 daily, 0.44 weekly at most. **Live source:** Binance futures public hourly bars.

## 3. What died
| Idea | Result |
|---|---|
| Coins follow their closest relatives (15 nearest by residual correlation) | +80% a year before costs at 24 h, all of it paid in fees: 1,074x turnover. Slowed down: 3% to 5% a year, nearly all 2020-21 |
| Ridge on 60 relative-value facts, walk-forward | Best taker version 11% a year; 2022, 2025 and 2026 lose |
| Same score with resting orders 0.5% away | +76% if a touch fills, +5% if 0.1% through, -35% if 0.2% through. The profit was the fill assumption |
| Sector jump, buy the coin left behind (267 versions) | 44 positive; 2024-26 loses 0.8% a trade |
| Followers of one coin's jump of 8% to 40% | +0.2% to +0.5% before costs, fades by 72 h |
| Oversold against overbought after a cascade | Up to +1.4% an event in 2020-21, negative in 2024-25 |
| Twin pairs (14-day correlation above 0.93) | +0.4% to +1.3% a pair after costs, but 2% to 7% a year on the account; at 0.90 it turns negative |
| Low-volatility coins against lottery coins | Gone once funding is charged |
| Selling spikes with resting orders | About 1% a year; rebounds after crashes fill the wrong orders |
| Crash Net on stock perps (weekdays and weekends together) | -1.1% to 0.0% a fill |

**Versions tried:** every one is in `trials.csv`; the maps (`map1` to `map4`, `ic`, `fac`, `wick`) are measurements on top.
**Not done:** real order-book spreads in a cascade or at a weekend; price gaps for one coin between exchanges; pairs quoted in BTC.

**Rebuild:** `build, resid, peers, q15`, then `roll, roll2, final, chain_trades, robust, roll3, fresh_byb, fetch_spot, fresh_spot, dec1h` (Crash Net) and `wkd2, wkd5, wkd6, wkd4,
wkd_gold` (weekend). `fnet.py` is a second simulator written from raw bars; it gives the same 23.9% as `nets.py` on the plain version.
