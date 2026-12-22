# Freeze: spot-flow blend (written 2026-12-22T02:27:48Z, before any 2024+ result of this route was read)

**Rule.** Each day at 00:00 UTC, Binance USDT perps, the Flow Book's engine, universe, tranches, sizing and costs unchanged
(round17/book.py). Score = sum of three percentile ranks, equal weight: 7-day taker-buy share of the coin's SPOT market;
14-day skew of its hourly returns; residual momentum (return less BTC beta and the average alt, days 30 to 8 before today,
mean over deviation). Long the top fifth, short the bottom fifth; mean of top 40 / 80 and 7 / 14 days held.
**Who loses.** Perp speculators against buyers who pay in full on spot; slow reaction to coin news. Skew has no clean payer.

**Design 2020-09 to 2023-12** (out/blend_checks.txt, versions.csv): Sharpe 1.52, 2x 1.20, drawdown 15.8%, t 2.8, daily correlation
with the Flow Book 0.28. 100 random-score books: 95th percentile 0.45, one beat it (1.65). Signs were chosen on the map
of 58 facts, so design flatters. **Warnings before the read:** 2023 is -2%, and without its ten best coins the Sharpe is
-0.04 (Flow Book 0.31). The version with the highest design Sharpe (1.84, five facts) is NOT taken: its two extra facts
are perp flow and premium, close to the family whose 2024-26 window is spent.
**My expectation:** Sharpe about 0.5, more likely to fail than pass.

**Pass on 2024-01-01 to 2026-11-30, primary only, all five:** Sharpe >= 0.8 at 1x; above 0 at 2x; 2 of 3 years up; drawdown <= 25%;
above 0 without the best 10 days. The three parts and two legs are shown for information and cannot pass.

**Not frozen for a sealed look:** the trend sleeve. Table C: the daily trend family has read 2017 to 2026-11.

Code: facts.py 9345b4a9a6089b4e; build_facts.py e56c20dc2ab6fc40; fetch_spot.py 67db54e1bf2eab7f; score.py 9a9e05bb39808460; sealed_blend.py adedab28816eb605; 
