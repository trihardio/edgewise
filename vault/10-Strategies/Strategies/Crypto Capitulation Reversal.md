---
type: strategy
status: rejected
market: crypto
symbols: [BINANCE:BTCUSDT, BINANCE:ETHUSDT, BINANCE:SOLUSDT]
timeframe: 4h
yaml: strategies/crypto-capitulation-reversal.yaml
tags: [strategy, mean-reversion, crypto]
source: claude
updated: 2026-11-25
---
# Crypto Capitulation Reversal

Built 2026-11-25 because Rassam asked for market-specific strategies (IDX, NASDAQ, crypto) in the Strategy Tester. Concepts: [[Exhaustion]], [[Liquidity Sweep]], [[Mean Reversion Extremes]].
Strategy Tester: grouped under Crypto.

## Hypothesis
Leveraged crypto longs get liquidated in cascades. A bar far below its mean, on several times normal volume, that closes
off its low is the cascade ending. Forced sellers are done and price snaps back toward the mean. There is no academic
source for this. It is a hypothesis.

## Market fit
Crypto only. Liquidation cascades are a crypto-perp feature: high retail leverage, 24/7 trading, no price limits. Stocks
have circuit breakers and limits instead, and IDX locks at the lower limit (ARB) with no buyers. It differs from the
failed [[BTC Range Reversion]]: it needs a volume climax and a wick, and it does not need a quiet range (capitulations
happen in trends). The stop sits under the climax bar's low, so the risk is the wick.

## Rules (signal on bar close, fill at next open)
- Long: `zscore(close,50) < -2.5`, `rvol(20) > 3`, and `close_loc > 0.5` (close in the upper half of the bar's range).
- Score only (does not gate): RSI(14) below 25.
- Exit: close at or above `sma(close,20)`, a 12-bar time stop (2 days), or the stop just under the climax bar's low (low
  minus 0.2 ATR(14)). No target. Long only.
- Tunable: `z_min` (2.5–3.5), `rvol_min` (2.5–4).

## Result
`make backtest`, Binance spot, 4h bars from 2021-01-01, long only, crypto majors costs. Out-of-sample is the last 30% of
bars. Measured 2026-11-25.

| Coin | Sample | Trades | Win % | Exp R | PF |
|---|---|---|---|---|---|
| BTC | All | 7 | 28.6 | -0.32 | 0.34 |
| BTC | Out-of-sample | 3 | n/a | -0.68 | n/a |
| ETH | All | 14 | 57.1 | +0.23 | 1.70 |
| ETH | In-sample | 12 | n/a | +0.24 | n/a |
| ETH | Out-of-sample | 2 | n/a | +0.21 | n/a |
| SOL | All | 8 | 50.0 | -0.32 | 0.38 |
| SOL | Out-of-sample | 2 | n/a | -0.34 | n/a |

Reports: [[2026-11-24 Crypto Capitulation Reversal BINANCE-BTCUSDT 4h]], [[2026-11-24 Crypto Capitulation Reversal BINANCE-ETHUSDT 4h]],
[[2026-11-24 Crypto Capitulation Reversal BINANCE-SOLUSDT 4h]].

## Lesson
The setup is too rare to judge: 7 to 14 trades in almost 6 years per coin. It is negative on 2 of 3 coins. With 2 or 3
out-of-sample trades per coin, no out-of-sample number means anything.

## Next
Loosen one threshold at a time (z at -2.0, or rvol at 2.5), only to get a sample, then re-test. Or drop it.

## Pooled batch (2026-11-28, crypto strategy lab)
Run by the crypto strategy lab ([[2026-11-28 Crypto strategy lab]]) on today's 40 most traded Binance coins, intraday
mode (4h bars, about 2 years to 2026-11-27), job `99b414f19693`: in-sample 119 trades +0.05R; out-of-sample 26 trades
+0.37R, PF 2.0, demo account +7.8%. App grade D (under 30 OOS trades). Report:
[[2026-11-27 Crypto Capitulation Reversal BINANCE Binance top 40 intraday]]. Successor tried:
[[Crypto Capitulation Reversal v2]] (market-flush rule): better in-sample (+0.24R), worse out of sample (32 trades, +0.14R,
D), so this file stays.

## Round 2 (2026-11-28, survivorship-free)
- tested on the full 4h history (2017-2026) for the first time: clean holdout 558 trades, -0.14R, PF 0.65, demo -38%, grade F; positive only in 2024-2026. Rejection recommended to the lead. Details: [[2026-11-28 Crypto strategies round 2, survivorship-free]].
