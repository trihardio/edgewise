---
type: backtest
date: 2026-12-07
market: crypto
status: done
verdict: no version passed
tags: [backtest, crypto, round-10]
source: claude
updated: 2026-12-07
---

# Crypto round 10: design results and the one holdout look (2026-12-07)

Full account: [[2026-12-07 Crypto strategies round 10]]. Decisions D-173, D-174. Binance USDT perps, delisted coins
included, point-in-time member lists, fee 0.05% a side, real funding with its sign, every result at 1x and 2x costs.

| Family | Versions | Design window | Passed design | Holdout look |
|---|---|---|---|---|
| Event shorts (Monitoring Tag, delisting notices) | 18 | notices before 2025-01-01 | 0 | 1, by the lead's decision: failed on t |
| Level-limit plans, conditions and early closes | 109 | plans 2020-01 to 2024-06 | 0 | none |
| Weekly long-short baskets (funding tilt, momentum) | 12 | rebalances 2020-02 to 2024-06 | 0 | none |
| Existing strategies, untested entries and exits | 25 | entries before 2024-07-01 | 0 | none |

## The one look: pooled event short, 72 hours, 2 ATR stop
Frozen 2026-12-06 16:58:35 UTC (`data/results/research/crypto_round10/event_shorts/frozen-pooled-72h-stop.json`),
notices 2025-01-01 to 2026-10-31, slippage 30 bps a side.

| Measure | Result |
|---|---|
| Trades / announcement days / coins | 182 / 59 / 121 |
| Win rate / break-even win rate | 30.8% / 21.5% |
| Average R, 1x / 2x costs | +0.53 / +0.29 |
| Profit factor | 1.63 |
| Day-clustered t | 1.83 (rule: 2.5) |
| Median hold | 14.5 hours; 124 stopped, 57 time exits, 1 halted |
| Average win | 20.3% of price |
| Without the best 5 days / best 5% of coins | +0.13R / +0.16R |
| Volume-matched coins, same hour | -0.21R; margin +0.75R, t 2.67 |
| Demo account, 0.5% risk, no position cap | +56.7%, max drawdown -14.2%, worst month -7.1% |
| By year | 2025: 75 trades +0.73R; 2026: 107 trades +0.39R |

**Verdict:** fails its pass rule on the t-statistic. Not adopted on history. The delisting-notice part
([[Crypto Delisting Notice Short]]) runs in the paper forward test at Rassam's ask.

## Windows this round used up
- Event shorts: 2025-01 to 2026-10 is now read once for "pooled, 72 hours, stop". Any other event rule needs data
  from 2026-12 on.
- Limit plans: the 2024-07 to 2026-11 by-year table was read after the verdicts were frozen (a partial re-read of
  D-157's window).
- Baskets and existing strategies: no holdout row was read.
