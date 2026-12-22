# FREEZE: "Crowded Flush" (written 2026-12-22, before any bar from 2024-01-01 on was used by this lab)

## Rule
1. Universe each day at 00:00 UTC: the 100 coins with the highest median daily quote volume of the last 30 days, at least $2M, 720+ hours old. No memecoins
   (lib.coin_class), no BTC as a pick. Dead coins included; Bybit-only coins included.
2. Every hour: average 1h return of the 100 coins, divided by its own 720h standard deviation (up to the bar before). Signal when <= -3.0.
3. Gate: the 100 coins' average funding over the last 72h is above its own 720h mean (longs were crowded).
4. At the next hourly open buy the fifth of the coins that fell most in that hour, equal weight. One basket = 1/3 of equity, at most 3 open.
5. Sell everything 24h later. No hedge. PRIMARY: market orders both ways, no stop.
   SECONDARY (how it would be traded): buy limit one tick under the open for 1h, then market; stop 5 x ATR(24h hourly); risk 0.10% of equity a coin.
Costs a side: taker 0.05% + slippage 0.10% (ETH 0.02%), real funding.

## Expected (design 2020-07 to 2023-12)
| | design | odd | even |
|---|---|---|---|
| baskets | 180 (51 a year, 140 days) | | |
| net a basket 1x / 2x | +2.52% / +2.22% | +3.34 / +3.05 | +1.72 / +1.42 |
| win rate | 68% | | |
| without 10 best days | +1.29% | | |
| random, same coins and month: mean / 95th pct (gross) | 0.86 / 1.53 | | |
| by year | +3.14 +5.23 -0.26 +1.91 | | |
| SECONDARY a coin trade net | +2.19%, win 60.9% vs 43.2% break-even, +0.11R | +2.97 | +1.49 |
| demo 0.10% risk a coin | +8.7% a year, drawdown 5.5% | | |
Deflated Sharpe 0.69 for the family (69 versions), 0.38 counting all 790 cells: design alone is not proof. 2021 carries the mean, so I expect about
+0.5 to +1.5% a basket in the sealed years.

## Pass rule for the sealed window 2024-01-01 to 2026-11-30 (PRIMARY, all six)
1. at least 60 baskets; 2. net at 2x cost > 0; 3. gross above the 95th percentile of 500 matched random sets; 4. net > 0 without the 10 best days;
5. at least 2 of the 3 calendar years net positive; 6. demo at 0.10% risk positive with drawdown under 15%.
Anything else = failed, and the window is spent for this family.
Read together, for information only, never to choose: the rule without gate 3; the R-F entry table (market, bid, away) on the sealed signals.

## Code (sha256, first 16)
5359ec3b96dd414b  hx.py
e3134ce159a925c9  flush.py
a9238184a86ab48d  flush3.py
8d72e683bac0c7ac  final.py
0751b18bc759009c  exec15.py
8bb583641bd6071f  build.py
