---
type: strategy
status: rejected
market: crypto
kind: swing
symbols: [Binance top 40 (batch)]
timeframe: 1d
yaml: strategies/crypto-trend-donchian-v2.yaml
tags: [strategy, trend, crypto, btc-filter]
source: claude
updated: 2026-11-28
---
# Crypto Trend Donchian v2

Built 2026-11-28 in the crypto strategy lab ([[2026-11-28 Crypto strategy lab]]) because Rassam asked to refine every
crypto strategy and make new ones at grade C or better. Version 2 of [[Crypto Trend Donchian]]. Concepts: [[Quant]].

## Hypothesis
Time-series momentum: coins that broke out keep going for 1 to 4 weeks (Moskowitz, Ooi and Pedersen 2012; in crypto
Liu and Tsyvinski 2021, Review of Financial Studies). BTC is the market factor, so an alt breakout is taken only while
BTC itself is in a bull market (above its 200-day average).

## Rules (signal on bar close, fill at next open)
- Long: close above the prior 20-day high, close above the 100-day EMA, and BTC above its 200-day SMA
  (`btc('close > sma(close, 200)')`, the DSL's BTC market factor, added 2026-11-28).
- At least 3 of 5 confluences: ADX(14) > 20, RVOL(20) > 1.5, close in the top 40% of the bar, efficiency(20) > 0.3,
  BTC up over 20 days.
- Exit: close below the prior 10-day low, or a 3 ATR(14) stop. No target. Long only.

## Result (pooled batch, the official grade)
`edgewise batch --universe binance_top --mode swing --end 2026-11-27`, job `4a4fd1998e14`. 38 of 40 coins tested (HYPE and
GRAM have under 200 daily bars). Daily bars from 2018-01-01; out-of-sample is the last 30% of each coin's bars (for the
old coins 2024-03-30 to 2026-11). Spot taker 0.1% a side, slippage 2 bps BTC/ETH and 10 bps others, funding 0.01% per 8h.

| Sample | Trades | Win % | Exp R | PF | Max DD (pooled 1% path) |
|---|---|---|---|---|---|
| In-sample | 401 | 38.2 | +0.94 | 3.04 | -16.5% |
| Out-of-sample | 160 | 36.9 | +0.99 | 3.08 | -16.3% |

2x costs: +0.87R. Demo account ($10,000, 1% risk, 20% max position, crypto bucket): **+47.8%**, max DD -14.5%, 75 trades
taken, 83 skipped (no room). Average winning trade +56.9% net. All 6 gates pass. App grade **A** (score 88.7).
Report: [[2026-11-27 Crypto Trend Donchian v2 BINANCE Binance top 40 swing]].

## Read this before trusting it
- The OOS result leans on a few huge trends: ZEC from 2025-09-08 (+45.5R, +830%), XLM, XRP, HBAR in Nov 2024. Without
  its best 5 trades the OOS expectancy is +0.13R; without ZEC, XLM, XRP and HBAR it is +0.17R, PF 1.35.
- The coin list is today's 40 most traded Binance coins: ZEC is on it because it rallied. That is survivorship and
  selection bias in favour of long trend strategies.
- [[Crypto Trend Pullback]] and [[Crypto Squeeze Breakout]] trade the same trends (90% and 66% of their in-sample trades
  sit inside a v2 trade on the same coin). Count the three as one bet.

## Changelog
- v2 (2026-11-28): BTC 200-day filter, 3-of-5 confluences, long only (a mirrored short side lost -0.08R in-sample).
  In-sample only, 5 tries: both sides; both sides with 3 confluences; long only (chosen); 55/20 channels (higher
  in-sample R but 2.6R in-sample would make the OOS/IS gate near impossible, fewer trades); a relative-strength-vs-BTC
  rule (lower demo return, dropped). One OOS look.
- v1 on the same pooled test (job `c4b5a26c57ea`): 228 OOS trades, +0.66R, PF 2.35, demo +41.3%, also 6/6 gates. v2 has
  the higher expectancy and demo return; v1 is kept (equal gates, so the archive rule does not apply).

## Round 2 (2026-11-28, survivorship-free)
- clean holdout 399 trades, +0.32R, PF 1.62, demo +117% (DD -26%), grade D (drawdown and holdout/design gates); point-in-time 2017-2026 +0.51R, demo +229%. Survivor list to point-in-time: -0.44R. Replaced by [[Crypto Trend Donchian v3]] under the round's pre-declared rule. Details: [[2026-11-28 Crypto strategies round 2, survivorship-free]].
