# Review of lab "shorts" (2026-12-22)

Both rules were rebuilt from their description and the round 16/17 raw bars before the lab's code was opened. The fixed 2026 picks came first, then the lab's
version grids (360 and 80) with the January choice, run on this folder's own engine.

| Rolling 2022 to Nov 2026 | Lab claim | Rebuilt | Verdict |
|---|---|---|---|
| Listing Short 2 | +33.9% a year, Sharpe 1.20, drawdown 29.2% | **+33.1%, 1.34, 35.4%** | HOLDS |
| Unlock Jump Short | +13.4% a year, Sharpe 1.06, drawdown 15.0% | **+8.2%, 0.66, 14.9%** | WEAKER |

## 1. Listing Short 2: holds
Rebuilt years: 2022 +22, 2023 +25, 2024 +40, 2025 +69, 2026 +13. 1,281 trades, +0.17R each, t = 3.2 counting weeks.

**Gaps.** With the lab's own yearly picks this engine gives +35.3%, Sharpe 1.35, 1,603 trades (lab 1,621), daily correlation 0.92. What is left comes from
details: this engine scales entries down at the 100% cap (the lab skips them), allows one position per coin over both exchanges (the lab allows one
per exchange), and charges the hedge basket's own rebalancing. Its own January choice picks another version in four of the five years, with nearly the same result.

**Checked, no fault found.** Features use finished days only. Every Bybit USDT perp in Bybit's own list, 336 closed ones included, is in the universe. Bybit coins that
later reached Binance are included, so that set is not picked with hindsight. Funding is present for all but 2 trades. Volume in the entry hour: median $170k on
Bybit-only coins. Bybit bars and funding matched the public API for the one coin checked.

| Test | Return a year | Sharpe | Drawdown |
|---|---|---|---|
| 2x costs | +25.0% | 1.07 | 37% |
| Stops slip 1% / 3% more | +28.3% / +19.2% | 1.17 / 0.85 | 36% / 37% |
| Enter 1 h / 6 h late | +32.1% / +26.3% | 1.30 / 1.14 | 35% / 33% |
| Only coins above $10m a day | +23.4% | 1.06 | 39% |
| Hedge also chosen each January (none, BTC, altcoins, half and half) | +33.7% | 1.33 | 35% |
| Average of all 360 versions, no choice | +27.4% | 1.22 | 35% |
| Without 2025 | +25.2% | 1.40 | 29% |
| Without the best 10 days | +19.0% | 0.90 | 48% |
| **Binance coins only** | **+7.7%** | **0.48** | **46%** |
| **Bybit coins only** | **+29.2%** | **2.01** | **20%** |

- **Random days do almost as well.** Shorting the same new coins on random days gives +26.1% and Sharpe 1.07 on average (20 runs); 1 of 20 beat the rule.
  The edge is "short new perps, hedged". The weak-day filter adds little and is not proven. The lab's figure for this test was lower (+14.5%).
- **The money is on Bybit.** Bybit-only coins earn +0.38R a trade. That subset is only known afterwards; all Bybit entries together are the fair number.
- Not market exposure: +27.7% a year after removing BTC and altcoin moves (t = 2.7), BTC beta 0.17, altcoin beta -0.12.
- "1x" means up to 100% short plus 100% long. Block bootstrap, 5% to 95%: Sharpe 0.5 to 2.2, return +10% to +63% a year.

## 2. Unlock Jump Short: weaker
**Fault in the claim.** The lab's `stat()` drops the days before the first trade. The strict version did not trade until 2 June 2023, so +13.4% a year is measured
from there, not from January 2022. The lab's own file gives **+9.4% a year, Sharpe 0.89** over the stated period. The daily returns themselves are right.

**Gaps.** With the lab's yearly picks this engine gives +10.1%, Sharpe 1.04, correlation 0.95. Its own January choice picks another version for 2025 and 2026 and gives
+8.2%, 0.66: 2022 0, 2023 +4, 2024 +13, 2025 +4, 2026 +21. Token matching differs a little (221 coins here, 204 in the lab).

| Test | Return a year | Sharpe |
|---|---|---|
| 2x costs / 1 day late | +7.1% / +8.3% | 0.58 / 0.65 |
| Without 2026 | +5.0% | 0.68 |
| Without the best 5 of 38 coins | +0.7% | 0.12 |
| Only coins above $10m a day | +3.4% | 0.49 |
| Average of all 80 versions, no choice | +16.0% | 1.19 |
| Every schedule, including ones possibly written later | +39.4% | 1.55 |

- **Luck.** Schedules shifted 60 to 400 days: the rolling choice is matched or beaten by 9 of 100 runs, so it is not proven. An average of 6 versions, which does not
  depend on the yearly choice, scored 1.23 and none of 60 shifted runs reached it (95th percentile 0.76). The effect looks real; picking one version a year does not work well.
- **Publication dates.** All 317 adapter dates match the first commit in the repository copy the lab used (a mirror; its last commit is 21 March 2026). Of the 37 coins
  traded by the fixed 2026 pick, about half had no edit after their first trade. What the later edits changed was not read.
- The 2x position size (0.8% / volatility, 20% cap) was set after the results were seen. It scales return and drawdown, not Sharpe.

## Not checked
December 2026 replays, the MEXC/Gate/KuCoin sample, the random test on 90 to 390 day old coins, the open ONDO trade, order book depth, and margin calls inside a day.

## Files
`returns_listing_short_review.csv` and `returns_unlock_short_review.csv` are the rebuilt rolling daily returns. Order: compile `sim.c` to `data/sim.so`, then `load.py`, `a1.py` (fixed
pick), `a2.py` (grid), `a3.py` to `a6.py` (stress, venues, luck), `unl.py`, `b1.py` to `b3.py` (unlock), `c1.py` (lab picks on this engine).
