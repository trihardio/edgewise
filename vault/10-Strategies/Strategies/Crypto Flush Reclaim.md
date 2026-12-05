---
type: strategy
status: backtesting
market: crypto
kind: intraday
symbols: [Binance top 40 (batch)]
timeframe: 1h
yaml: strategies/crypto-flush-reclaim.yaml
tags: [strategy, mean-reversion, ict, crypto, liquidation, btc-filter]
source: claude
updated: 2026-11-28
---
# Crypto Flush Reclaim

Built 2026-11-28 in the crypto strategy lab ([[2026-11-28 Crypto strategy lab]]). Uses the ICT pieces of
[[ICT Sweep CISD POI]] (liquidity sweep, CISD) only inside a market-wide flush or pump.

## Hypothesis
Same flush premise as [[Crypto Capitulation Reversal v2]] on a faster clock: wait for a bullish CISD (close above the
first open of the last down-candle run) after a coin fell 12%+ in 24h while BTC fell 3%+ in 6h. Short side: the mirror
after a 12% pump during a BTC pump. In-sample: coin 24h < -12% with BTC 6h < -2% gave +5.2% over the next 24h.

## Rules (signal on bar close, fill at next open)
- Long: `lowest(roc(close,24),3) < -12`, `btc('lowest(roc(close,6),3) < -3')`, a bullish CISD in the last 2 bars.
- Short: `highest(roc(close,24),3) > 12`, `btc('highest(roc(close,6),3) > 2')`, a bearish CISD in the last 2 bars.
- At least 3 of 6 confluences per side: sweep of a swing low/high in 6 bars, RVOL > 3, RSI extreme, close location,
  BTC 5% move in 24h, a 40% wick.
- Exit: close back at the 48-bar SMA, or after 24 bars. Stop 3 ATR(14).

## Result (pooled batch, the official grade)
Job `5827de9f848d`, Binance top 40, intraday mode (1h bars, about 2 years to 2026-11-27).

| Sample | Trades | Win % | Exp R | PF | Max DD (pooled 1% path) |
|---|---|---|---|---|---|
| In-sample | 188 | 66.5 | +0.28 | 2.49 | -2.7% |
| Out-of-sample | 56 | 50.0 | -0.17 | 0.55 | -11.8% |

OOS by side: long 32 trades +0.04R, short 24 trades -0.44R. Demo account **-9.0%**. App grade **F**. Report:
[[2026-11-27 Crypto Flush Reclaim BINANCE Binance top 40 intraday]].

## Lesson
Four in-sample tries took it from 34 trades to a clean-looking +0.28R; out of sample it lost. The short side (49
in-sample trades) was too thin to trust and failed. About 60% of its in-sample longs sat inside a Capitulation v2 trade,
so it added little that was new. Dead as is; do not tune it on these OOS numbers.

## Changelog
- v1 (2026-11-28): in-sample tries: sweep as a rule (34 trades); sweep as a confluence; 4.5 ATR stop (worse); BTC 6h
  flush -3% instead of -2% (chosen). One OOS look; one left, not to be used without a new in-sample reason.

## Status change (2026-11-28)
- 2026-11-28: `strategies/crypto-flush-reclaim.yaml` set to `status: rejected` ([[Decision Log]] D-094): out of sample -0.17R over 56 trades after a clean in-sample: overfit (grade F); vault/30-Research/2026-11-28 Crypto strategy lab.md.
