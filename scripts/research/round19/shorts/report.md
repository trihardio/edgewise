# Round 19, lab "shorts" (2026-12-22)

## Verdict
| Sleeve | Tier | Rolling 2022 to Nov 2026, 1x, after costs | Sharpe | Max drawdown |
|---|---|---|---|---|
| **Listing short 2** (every new perp on Binance and Bybit, hedged) | **WIN** | **+33.9% a year** | 1.20 | 29.2% |
| **Unlock jump short** (coins whose supply is about to jump) | **MOONSHOT** | **+13.4% a year** at 7% average exposure | 1.06 | 15.0% |
| Both together | | +46.2% a year | 1.42 | 32.5% |

The two are uncorrelated (0.05). At 2x size the pair makes +95% a year with a 59% drawdown; at 1x the chance of a losing year is about 12% and
of being down half at some point in a year is 0.0% (block bootstrap); at 2x they are 15% and 5.4%.
Return by year:

| | 2022 | 2023 | 2024 | 2025 | 2026 to Nov |
|---|---|---|---|---|---|
| Listing short 2 | +18 | +18 | +58 | +68 | +13 |
| Unlock jump short | 0 | +3 | +13 | +6 | +26 |
| Both | +18 | +21 | +79 | +77 | +42 |

## 1. Listing short 2
**What changed.** The old rule counts age from the first Binance *spot* bar, so it sees only 389 trades since 2020. Counting from the coin's first
*perp* bar, on Binance or Bybit, gives 1,621 trades in 2022-26. New perps fall in their first 45 days and the effect is gone by day 90.
**Rule (the 2026 pick).** Day 3 to 45 after the first perp bar. Yesterday closed down and the 5-day average close position in the daily range is under 0.5.
14-day median volume above $0.3m. Short at 00:00 UTC. Stop = 2 x the 14-day daily range volatility (5% to 60%), by touch. Half off at 1R, stop to
break-even, rest at 2R, out after 60 days. One position a coin. Risk 1% a trade, 10% of equity a coin, gross short at most 100%.
Hedge: long the same dollars, half BTC, half an equal basket of the 60 most traded coins older than 180 days, reset daily.
**Rolling choice.** 360 versions (window, filter, stop, exit, skip coins already listed elsewhere); each year uses the best Sharpe of earlier years.
All 360 made money in 2021-26 (Sharpe 0.26 to 1.68). Averaging the best 20 gives +42%, Sharpe 1.50.

| Check | Result |
|---|---|
| Same rule on random days of coins 90-390 days old (15 runs) | -2.4% a year, best run +4.6% |
| Random days of the new coins | +14.5%, best run +21.2%, so timing adds about half |
| BTC held at the same volatility | +2.4% |
| 2x costs / without 2025 | +24.5% / +26.3% |
| No hedge / BTC only / old coins only | +41% (drawdown 45%) / +49% / +16% (drawdown 44%) |
| Stops slip 1% more / 3% more | +26.8% / +12.3% |
| Enter 1 h / 6 h late | +39.6% / +21.1% |
| Round 18's 4-hour-close stop | no better: median Sharpe 1.03 against 1.12 for the touch stop, drawdown 38% against 30% |

**What could break it.** (a) Few listings now: about 6 a month in 2026 against 20 in 2025. (b) Part of the hedge gain is BTC beating altcoins.
(c) December 2026: 5 entries, 4 on one coin, -0.53R each; -1.3% short only, -4.9% with a BTC-only hedge while BTC fell 24.6%.
(d) Coins that were first on MEXC, Gate or KuCoin and later came to Binance or Bybit: 378 trades, -0.07R. That sample only holds coins that later succeeded,
so it is tilted against a short, but it is not support. (e) The hedge mix, the "weak day" filter and perp age were found by looking at all years; only the choice among versions is rolling.

## 2. Unlock jump short (new)
**Rule (the 2026 pick).** From the DefiLlama emissions file: supply unlocked 30 days from now / supply unlocked today - 1 above 20%. Coin older than 30 days, 14-day
median volume above $2m. Short at 00:00 UTC, held while true (it ends when the unlock lands). Weight = 0.8% / daily volatility (volatility at least 4%), at most 20% a coin,
entered over 3 days, gross at most 100%. Long the same dollars of the old-coin basket.
**Rolling choice.** 80 versions (horizon, threshold, age, hedge); all 80 profitable. The number above uses only coins whose schedule was in DefiLlama's code before the trade day.
All schedules: +27.5%, Sharpe 1.54, drawdown 18.5%, but part of that schedule data may have been written later.

| Check | Schedule public before | All schedules |
|---|---|---|
| Coins won / lost | 33 / 9 | 49 / 13 |
| Same coins, schedule shifted 60-400 days (40 runs), Sharpe | mean 0.22, 95th pct 1.18 | mean -0.04, 95th pct 0.92, max 1.33 |
| 2x costs / 3 days late / without 2026 | +11.6 / +12.5 / +8.5 | +25.0 / +26.8 / +16.0 |
| Only coins above $10m a day | +3.7 | +10.1 |

**Why only a moonshot.** The strict version's Sharpe (1.06) is under the 95th percentile of shifted schedules, there are 42 coins, and it lives in small coins.
**Truly forward.** The schedule file was saved on 5 December. The one new signal since, ONDO from 19 December (18 January unlock), fell 32% in 3 days: +2.6% of equity at half the size above. Still open.

## Dead
- Plain short baskets of young coins, rebalanced daily: 243 versions, best Sharpe 0.68, drawdown 57%.
- Several entries a coin: Sharpe falls from 1.7 to 1.3, drawdown rises to 60%.
- Hype fades on coins 60 to 400 days old: 18 versions, -0.20R to +0.015R.
- Ordinary unlocks under 15% of supply, and low float by itself: no edge.
- Delisting notices, longer hold: +24.8% a year rolling 2024-26 if in within the first hour, +7.4% one hour later, -9.2% six hours later; -0.02R without the best 5 days.

## Not tested
Post-airdrop decay as its own event (no free dated list), Hyperliquid-first listings (only 12 coins not on Binance or Bybit), order book depth, margin calls inside a day,
schedule edits after a coin was first added. One Bybit series (LAYER) had no bars. Trials: 2,364 in `trials.csv`.

## Run it
`r.sh` runs a script directly, `run.sh` through the shared queue. Order: `map1.py`, `build_h.py`, `fetch_byb.py`, `venue_npz.py byb`, `wf.py`, `final_a.py`, `luck_a.py`,
`unl_ev.py`, `infl2.py`, `unl_wf.py`, `final_b.py`, `final_c.py`, `combo.py`, `check.py` (self-check). `sim.c` compiles to `data/sim.so`: `cc -O2 -shared -fPIC -o data/sim.so sim.c`.
