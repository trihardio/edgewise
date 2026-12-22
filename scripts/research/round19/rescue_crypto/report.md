# Rescue the bad crypto strategies (round 19)

**Verdict: one rescue, tier MOONSHOT.** The D-graded "bear rally fade" makes money once its stop, target and BTC filter are removed and
every short is paired with an equal BTC long. Rolling result: **+16.9% a year at 1x, Sharpe 1.02, worst drawdown 21.7%** (2019 to
22 December 2026). Trading the losers in reverse does not work.

## The rule: failed-bounce short, against BTC
- Universe: top 40 coins by 30-day median volume, at least $2M a day, 30+ days old.
- Entry: on a 4-hour close, the coin is under its 4-hour EMA200 and RSI(14) falls from 60 or more to under 60. Short at the next open,
  and buy BTC for the same amount.
- Exit: after 14 days, or when the coin is 50% above the entry (checked hourly).
- Size: 20 slots, each 2.5% short and 2.5% BTC. All slots full is 1x. Biggest coins first, one position a coin.
- Costs: 0.05% plus 10 bps a side (2 bps for BTC), real funding.

The rolling line picks the ten best of 108 versions each January from earlier years and averages them. Before July 2020 it uses spot.

| | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 to 22 Dec |
|---|---|---|---|---|---|---|---|---|
| Rolling, 1x, after costs | +37% | +36% | -9% | +18% | +13% | +17% | +38% | -6% |

Picking 1, 5, 27 or all 108 versions gives Sharpe 0.96 to 1.09 before December, so the result does not hang on one setting.

## Checks
| Check | Result |
|---|---|
| Costs doubled (to November) | +14.1% a year, Sharpe 0.88 |
| Without the best year (to November) | +15.3% a year |
| BTC held at the same volatility (to November) | +14.3% a year, Sharpe 0.89, against +18.0% and 1.08 |
| Random shorts, any top-40 coin, same stop, perps 2020-26 | Sharpe 0.46 on average, best of 20 is 0.81; the fixed rule has 1.39 |
| Same check on spot 2018-20 | 0.83 on average, best 1.22; the fixed rule has 0.93, so **no better than random there** |
| Entry 4 hours or 24 hours late | Sharpe 1.39 and 1.21 against 1.37 (no stop) |

**Fresh data**, rule frozen before any of it was fetched (`FREEZE_failed_bounce.md`), no stop yet:
- Spot ALT/BTC pairs, January 2018 to August 2020, dead pairs included: +14.9% a year, Sharpe 0.99.
- 141 coins traded on Bybit but not Binance: +14.1% a year, Sharpe 1.29, with only 20% of the slots used. Four may share a Binance coin.
- **December 2026: -9.95% in 22 days**, -6.5% with the stop. BTC fell 23% and most weak coins fell less. One coin (BTW) rose 363%.

| Leverage | A year | Worst drawdown | Chance of falling under half in 3 years |
|---|---|---|---|
| 1x | 17% | 22% | 0.0% |
| 2x | 33% | 40% | 1.6% |
| 3x | 47% | 54% | 7.2% |

## Why not a WIN
1. The idea was picked with hindsight, out of 3,264 accounts. Only its settings are rolling. Letting the computer choose blindly among all
   ideas gave a best Sharpe of 0.43 and mostly losses.
2. December failed. The 50% stop was added after seeing it, though it cost little or nothing in all three data sets.
3. It adds nothing to the Flow Book. Flow Book alone, 2021 to November 2026: Sharpe 1.65. Half and half: 1.50. Correlation 0.41.
4. It loses when weak coins outrun BTC (2021, December 2026).

## What died
- **Mirrors of the losers.** Best of 15 files: Donchian v3 in coins ranked 101 to 250, 83% of trades won, but Sharpe 0.38 with a 62% drawdown.
  The steadiest hourly losers earn about 0.5% a trade in reverse before costs, which fees and slippage eat (Sharpe 0.73 becomes 0.13).
- **All bad rules in one model.** Sharpe 0.78 in the top 40, negative in coins ranked 41 to 150. Taker flow with funding alone gets 1.52.
- **Extras on the survivor.** Flow filter, alt-season filter and top 80 all lower the Sharpe. Maker entries add 0.8 points a year.
- **Crash rebound on top.** For 2021 to November 2026 the return rises from 12% to 26% a year and Sharpe from 0.78 to 0.83, but
  drawdown goes from 22% to 31% and up to one more account of exposure is needed.

## Files
`final.py` prints the verdict numbers, `check.py` is the self-check, `returns_failed_bounce.csv` is the daily series, `trials.csv` counts 7,575
versions and measurements. Order to rebuild: market, events, loser_map, sleeves, meta, yaml_mirror, features, rally, fetch_btcpairs, grid,
chain, december, final.
