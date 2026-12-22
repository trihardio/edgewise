# Lab "trend": crypto trend as a moonshot engine (2026-12-22)

**Answer.** One idea survives, as a moonshot: rotate into the strongest few liquid coins while the market is rising, and hold cash
otherwise. The rolling chain made +67% a year at 1x after costs (2020 to 21 Dec 2026, Sharpe 1.51, worst fall 39%). Most of that came
in 2020 and 2021. Since 2022 it made only +9.6% a year, and simple BTC trend did better (+20%). Breakouts, pyramiding and shorts are dead.

## Data
Every Binance USDT spot pair since August 2017 (699 series, 211 ended before today) and 858 perps with real funding (310 dead). Volume
ranks use only earlier days. Costs: spot 0.10% and perps 0.05% a side, plus 2 bps slippage on majors and 10 bps on the rest. Entries fill
at the next open. 60,175 versions are logged in `trials.csv`.

## The survivor: strongest-coin rotation
- Each day at 00:00 UTC, among the top U coins by 30-day median volume, take those with a positive momentum score. Buy the K strongest,
  1/K each. Momentum is divided by 30-day volatility in most versions, and a slot shrinks when the coin's yearly volatility is over 60%.
- Hold cash when BTC is below its 100-day average (most versions also need the top-50 alt index above its 50-day average).
- The grid has 6,720 versions. Each January the 20 with the best Sharpe on all earlier days are averaged and traded for that year.
  Every year's 20, and provisional ones for 2027, are in `picks.json`.
- Average exposure is 28% of the account. It never uses leverage.

| 1x, after costs | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | a year | Sharpe | worst fall |
|---|---|---|---|---|---|---|---|---|---|---|
| Rotation | +258 | +537 | -24 | +30 | +42 | -6 | +21 | **+67** | 1.51 | 39 |
| Rotation, costs x2 | +233 | +472 | -26 | +13 | +23 | -13 | +15 | +53 | 1.28 | 46 |
| Rotation + BTC/ETH trend, gross capped at 1x | +457 | +636 | -36 | +42 | +46 | +4 | +20 | **+83** | 1.54 | 48 |
| BTC held, same volatility | +166 | +46 | -46 | +88 | +73 | -2 | -33 | +24 | 0.74 | 59 |
| BTC above its 100-day average | +167 | +77 | -21 | +82 | +64 | +4 | +1 | +42 | 1.06 | 39 |

**Checks that passed**
- Random coins with the same gates and slots: 35% a year on average, best of 100 was 62%. The rule made 67%.
- Same yearly picks on perps with funding: +64% a year, Sharpe 1.46. It beat all 60 random draws (best 48%).
- Days starting at 00, 04, 08, 12, 16 or 20 UTC: +46% to +64% a year. One day late on spot: +57%.
- Never owning its best 3 coins: +56%. Best 10: +31%.
- Without 2021: +34% (+23% at double costs). With BTC/ETH trend added: +45% (+31%).
- Data cut at June 2023 gives identical weights, so nothing looks ahead.
- Fresh coins (194 Coinbase coins never on Binance spot, plus BTC, ETH and LTC): +29% a year, Sharpe 0.84, worst fall 71%. Positive, but
  below BTC trend, and it uses Binance costs; Coinbase's real fees are higher.

**What is weak**
- Since 2022: +9.6% a year, Sharpe 0.44. Random coins averaged 5%, and 13% of random draws did at least as well. This is not proof.
- The median single version lost 6% a year from 2022 to 2026.
- How I choose versions matters: picking 20 or more by Sharpe, return or return/drawdown gave +53% to +83% a year, with falls of 40% to 93%.
  I report the Sharpe choice, which had the smallest fall, after seeing all of them.
- December 2026 is no test: the market gate was shut, so the rule was in cash all month.

**Leverage** (10% a year financing above 1x). The last column resamples 20-day blocks.

| | a year | worst fall | chance of losing half in 3 years: all years / 2022 on |
|---|---|---|---|
| Rotation 1x | +67 | 39 | 2% / 16% |
| Rotation 2x | +138 | 68 | 17% / 52% |
| Rotation 3x | +189 | 86 | 36% / 72% |
| With BTC/ETH trend 1x | +83 | 48 | 3% / 19% |
| With BTC/ETH trend 2x | +161 | 79 | 24% / 59% |

**Tier: MOONSHOT**, both versions. Over the full chain they meet the WIN wording, but the part after 2021 fails the luck check. Worth a small
paper account at 1x beside the trend book already on paper. Stop it if it falls 40%, or trails BTC trend after a full rising market.

## Dead
- **Donchian, squeeze, volume breakouts, wide trails, pyramids (spot longs, 8,192 versions):** rolling +16% to +27% a year for choices by
  return/drawdown or Sharpe with 20+ versions, all from 2020, 2021 and 2023. Only 10% of versions made money in 2025. Adding to winners
  raised the average trade (+0.45R to +1.01R) but not the Sharpe (0.55 to 0.53). On perps the rolling result from 2022 was -23% to +1% a year.
- **Life-high breakouts on young perps:** the lottery ticket. Rolling +23% a year from 2022, with +181% in 2025. Without one coin (MYX) it
  is -6% a year, and on spot and Coinbase coins the same picks lost 14% and 4% a year.
- **Shorts:** breakdown shorts -1% to +4% a year, weakest-coin rotation about 0% (20+ versions chosen). They earn in 2022 and give it back in 2023 and 2024.
- **Trend on the alt/BTC ratio:** all 16 versions lost money. Holding short alts all the time lost about 50% a year.
- **Deciding every 4 hours:** Sharpe 1.09 against 1.42 for the same grid once a day (perps, from 2021).

## Data faults found
- Perp tickers `LITUSDT` (2025-12-23) and `PUMPUSDT` (2025-07-10) change to a different coin inside round 17's panel. I split them here. The
  Flow Book panel still joins them.
- `CVXUSDT`, `AERGOUSDT` and `MAVIAUSDT` sit at one frozen price for at least 3 days, then jump (+100%, +106%, -69%) when trading returns. A
  backtest wrongly assumes it can trade during the freeze. I left these in.
- BTC held through the perp made about 20% a year from July 2020 once funding is paid, so long trend belongs in spot.

## Files
`run_all.sh` rebuilds everything. `lab.py` + `eng.c` breakout simulator, `rot.py` rotation, `rot_check.py`, `rot_luck.py`, `final.py`, `last.py` checks,
`core.py` majors, `combo.py` joint account. Returns: `returns_rotation.csv`, `returns_rotation_plus_core.csv`.
