---
type: backtest
strategy: "[[2026-11-28 Crypto strategies round 2, survivorship-free]]"
symbols: [Binance point-in-time top 40 (delisted included)]
timeframe: 1d, 4h
period: 2017-08-17 → 2026-11-27
engine: native (research harness, scripts/research/crypto_round2.py)
verdict: mixed
tags: [backtest, crypto, survivorship-free, holdout, research]
source: claude
updated: 2026-11-28
---
# Crypto round 2: point-in-time holdout looks (2026-11-28)

One look per version at the clean holdout (coins and years the D-094 batches never saw, point-in-time top 40 member
months only). Engine, costs and grading: the batch's own (`batch.stock_spec`, `engine.run` at 1x and 2x, `batch.detail`,
`grade.grade_result`). Protocol, data, design sets and caveats: [[2026-11-28 Crypto strategies round 2, survivorship-free]].
Failures are listed too.

| # | Version | Kind | Holdout trades | Per year | Win % | Exp R | PF | Demo | Demo DD | Grade | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [[Crypto Trend Donchian]] (v1) | swing 1d | 498 | 53.7 | 32.9 | +0.34 | 1.70 | +76% | -32.2% | C | forward-test candidate |
| 2 | [[Crypto Trend Donchian v2]] | swing 1d | 399 | 43.0 | 29.8 | +0.32 | 1.62 | +117% | -25.8% | D | replaced by v3 |
| 3 | [[Crypto Trend Pullback]] | swing 1d | 400 | 43.1 | 29.0 | -0.00 | 1.00 | +13% | -34.7% | F | reject (recommended) |
| 4 | [[Crypto Squeeze Breakout]] | swing 1d | 401 | 43.2 | 27.7 | +0.30 | 1.50 | +94% | -25.4% | D | keep as D or retire |
| 5 | [[Crypto Crash Rebound]] | swing 1d | 277 | 29.9 | 65.7 | +0.25 | 1.91 | +31% | -16.6% | C | forward-test candidate |
| 6 | [[Crypto Trend Donchian v3]] (new) | swing 1d | 524 | 56.5 | 21.8 | +0.46 | 1.61 | +336% | -47.3% | C | forward-test candidate, replaces v2 |
| 7 | [[Crypto Trend Donchian v4]] (new, funding) | swing 1d | 353 | 38.0 | 26.6 | +0.32 | 1.61 | +96% | -32.4% | D | rejected |
| 8 | [[Crypto Trend Ensemble]] (new) | swing 1d | 177 | 19.1 | 22.6 | +0.56 | 1.73 | +46% | -24.6% | D | rejected |
| 9 | [[Crypto Cross-Sectional Momentum]] (new) | swing 1d | 198 | 21.3 | 36.4 | +0.05 | 1.13 | +7% | -19.2% | F | rejected |
| 10 | [[Crypto Capitulation Reversal]] | intraday 4h | 558 | 60.1 | 42.8 | -0.14 | 0.65 | -38% | -43.6% | F | reject (recommended) |
| 11 | [[Crypto Capitulation Reversal v2]] | intraday 4h | 2034 | 219.2 | 53.2 | -0.02 | 0.90 | -25% | -37.0% | F | reject (recommended) |
| 12 | [[Breakout Retest Discount]] | swing 4h | 6217 | 670.0 | 35.2 | -0.18 | 0.76 | -52% | -79.3% | F | reject (recommended) |
| 13 | [[Crypto Elliott Wave 3]] | swing 4h | 1942 | 209.3 | 52.1 | +0.01 | 1.03 | -44% | -60.8% | F | reject (recommended) |

Costs in every row: Binance spot taker 0.1% a side, slippage 2 bps BTC/ETH and 10 bps alts, funding 0.01% per 8h on
the notional; swing holds capped at 126 days, intraday at 15. Demo: $10k, 1% risk a trade, 20% max position, 5% max
open risk, crypto bucket 45%, no leverage, full-precision prices. Not a claim of an edge: grade C means a candidate for
a forward test (paper only).
