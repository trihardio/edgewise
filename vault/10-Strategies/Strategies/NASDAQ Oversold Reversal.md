---
type: strategy
status: backtesting
market: us
symbols: [NASDAQ:AAPL, NASDAQ:MSFT, NASDAQ:NVDA, NASDAQ:AMZN, NASDAQ:GOOGL]
timeframe: 1d
yaml: strategies/nasdaq-oversold-reversal.yaml
tags: [strategy, swing, nasdaq, mean-reversion]
source: claude
updated: 2026-11-30
---
# NASDAQ Oversold Reversal (Fri/Mon)

The first strategy to reach Rassam's target of 2026-11-30 (over 60% wins and grade B or better) on data the search never
used. It came from the brute-force search in [[2026-11-30 Crypto strategies round 4, fewer stop-outs]], part D.

## Hypothesis
After a large, fast fall in a volatile, large US stock, some of the selling is forced or panicked, and the price tends to recover
towards its 20-day average. A wide stop gives the rebound room. Selling at the average takes a small, frequent gain.

## Rules (daily, long only, Nasdaq-100 stocks only)
Buy the next open when all of these hold at the close:
- The close is in the bottom tenth of the day's range.
- The 20-day z-score is under -1.5, CCI(20) is under -150 and RSI(14) is under 40.
- 20-day volatility is in the top 40% of its last year.
- It is a Friday or a Monday.

**Exits:** a 5 ATR(14) stop, a 3 ATR target, the next open after a close above the 20-day average, or 126 sessions (from
session 105, the first close in profit). It needs at least 275 daily bars, and the US scan loads two years.

## Evidence
**The deciding test: the real Nasdaq-100 list on each date, entries from 2023-01-01 to 2026-11-27.** Its pass rule was
written before the run, and this result replaces the first look, which used today's list (B, 76.8% wins, +0.188R).

| | Result |
|---|---|
| **Grade** | **B (83.7)**: all 6 gates pass; capped because the average win is +6.9%, under the +10% swing minimum |
| Trades, trades a year, entry days | 164, 42, 99 |
| **Win rate (break-even)** | **75.0%** (52.9%) |
| Average (2x costs) | **+0.173R** (+0.170R) |
| Average win / loss | +0.368R / -0.414R |
| Profit factor, full stops, worst trade | 2.67, 5.5%, -1.10R |
| t by entry day | 2.98 |
| Each year (2023 to 2026) | +0.092R, +0.095R, +0.210R, +0.208R |
| Demo account, drawdown | +13.3%, 2.7% (133 trades taken, 31 skipped) |

Random entries on the real list with the same exits, 200 draws in each check:

| Check | Random average | Random wins | Draws at or above +0.173R |
|---|---|---|---|
| Same stock, any day in the index | +0.013R | 60.4% | 0 |
| Same day, another member | +0.088R | 68.0% | 0 |

**App batch** (today's list, 2018-01-01 to 2026-11-27, last 30% out of sample): **B (81.3)**, all 6 gates, +0.167R over 139 trades.

## The case against it
- **The B is fragile.** Four more full losses would take the 2023-26 average below the 0.15R gate, and below B.
- **Missing prices.** 7 stocks (WBD, EA, ANSS, WBA, SGEN, ATVI and SPLK, 3.3% of member days) have no usable prices. At the
  average rate, they would have made about 6 trades. If all 6 were full losses, the average would be +0.132R. Walgreens
  matters most, because it fell a long way.
- **It was weaker before.** On the real list in 2017-22 it made +0.148R and got a D, just under the gate. Those years were
  used to choose it, so that run was background only.
- **About half of its average comes from the days,** when many stocks bounce together. Buying another member on those days
  made +0.088R. So its trades are not independent: 164 trades came from 99 days.
- **The Friday/Monday rule may be data-mined.** It added about 0.06R in the search's validation, and no reason was found.
- **It depends partly on its best trades:** +0.079R without its 3 best stocks and 3 best months.
- **The return is small:** +13.3% on the demo account in almost four years.
- **Costs are light:** US backtests use 2 bps of slippage and no fees. Doubling that changes little (+0.170R).
- **The index list** comes from public sources. 5 of its 55 change dates are uncertain (`scripts/research/ndx_history/`).

## What decides
A paper forward test (`config/risk.yaml → forward_test_gates`: 30 days and 30 trades, and an average within 0.3R of the
backtest). At about 42 trades a year, 30 trades take about 9 months. Stop and review it if the forward average falls
below 0R after 30 trades, or if full losses run well above 5.5%.

Related: [[NASDAQ Gap Drift]], [[NASDAQ RSI2 Uptrend Dip]], [[Deflated Sharpe Ratio and Backtest Overfitting]].

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/nasdaq-oversold-reversal.yaml`: [[Time-Series Momentum]] · [[RSI]] · [[Volatility Estimators]] · [[Mean Reversion Extremes]]
