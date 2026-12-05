---
type: strategy
status: rejected
market: crypto
kind: intraday
symbols: [Binance top 40 (batch)]
timeframe: 4h
yaml: strategies/crypto-capitulation-reversal-v2.yaml
tags: [strategy, mean-reversion, crypto, liquidation, btc-filter]
source: claude
updated: 2026-11-28
---
# Crypto Capitulation Reversal v2

Built 2026-11-28 in the crypto strategy lab ([[2026-11-28 Crypto strategy lab]]). Version 2 of
[[Crypto Capitulation Reversal]].

## Hypothesis
In a market-wide liquidation (BTC down 4%+ in 24h) a coin down 12%+ in the same 24 hours is being sold by force, not on
information, and snaps back within a day or two. In-sample event study (4h bars, Binance top 40): after a coin's 24h
drop beyond -15%, the next 24h averaged +4%; when BTC was UP that day, the coin kept falling (coin-specific news). The
BTC flush is the rule that tells the two apart.

## Rules (signal on bar close, fill at next open)
- Long: `roc(close, 6) < -12` and `btc('roc(close, 6) < -4')`.
- At least 3 of 5 confluences: RVOL(20) > 2, this bar down 3%+, RSI(14) < 25, BTC down 6%+ in 24h, range above 1.5 ATR.
- Exit: close at or above the 20-bar SMA, or after 12 bars (2 days). Stop 3.5 ATR(14). Long only.

## Result (pooled batch, the official grade)
Job `8f3bccc0110c`, Binance top 40, intraday mode (4h bars, about 2 years to 2026-11-27; OOS from 2026-06-03).

| Sample | Trades | Win % | Exp R | PF | Max DD (pooled 1% path) |
|---|---|---|---|---|---|
| In-sample | 279 | 74.6 | +0.24 | 3.36 | -2.7% |
| Out-of-sample | 32 | 68.8 | +0.14 | 3.85 | -0.8% |

2x costs +0.20R. Demo account **+2.3%**. 4/6 gates (32 trades; expectancy 0.138R under the 0.15R gate). App grade **D**.
Average win +4.1% net (above the +3% intraday minimum). Report:
[[2026-11-27 Crypto Capitulation Reversal v2 BINANCE Binance top 40 intraday]].

## Lesson
The edge is event-driven: it needs market-wide flushes, and the June to November 2026 OOS months had few (32 trades
over 40 coins). v1 on the same pooled test (job `99b414f19693`) did better out of sample (26 trades, +0.37R, demo
+7.8%) although it was flat in-sample (+0.05R): with 26 to 32 trades neither number is reliable. v2 did not beat v1, so
v1 is not archived. Loosening the thresholds for more trades (in-sample check after the OOS look, not adopted): coin
-8% and BTC -2.5% doubled the in-sample trades but cut the in-sample expectancy to +0.06R. The edge lives in deep flushes only.

## Changelog
- v2 (2026-11-28): market-flush rule, 3-of-5 confluences, 3.5 ATR stop. In-sample: 4 tries chosen from, plus 2 after the
  OOS look (frequency check, not adopted). One OOS look; one left.

## Round 2 (2026-11-28, survivorship-free)
- tested on the full 4h history: clean holdout 2,034 trades, -0.02R, PF 0.90, demo -25%, grade F. Rejection recommended to the lead. Details: [[2026-11-28 Crypto strategies round 2, survivorship-free]].
