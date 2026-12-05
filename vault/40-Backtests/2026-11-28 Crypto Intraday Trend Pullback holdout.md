---
type: backtest
strategy: "[[Crypto Intraday Trend Pullback]]"
symbols: [Binance point-in-time top 40 (delisted included)]
timeframe: 4h
period: 2017-08-17 → 2026-11-27
engine: native (research harness, scripts/research/crypto_round2.py)
verdict: reject
tags: [backtest, crypto, intraday, survivorship-free, holdout, research]
source: claude
updated: 2026-11-28
---
# Crypto Intraday Trend Pullback: design set and one holdout look (2026-11-28)

Protocol, data sanity, sets, pass rule and caveats: [[2026-11-28 Crypto intraday, one more try]]. Engine, costs and
grade are the batch's own (`batch.stock_spec` intraday mode, `engine.run` at 1x and 2x costs, `batch.detail`,
`grade.grade_result`). Costs: 0.1% taker a side, 10 bps slippage alts (2 bps BTC/ETH), funding 0.01%/8h.

| Set | Trades | Per year | Win % | Exp R | PF | 2x cost R | Demo | Demo DD | Avg win | +3% net | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Design (seen) | 527 | 267.7 | 29.8 | -0.28 | 0.55 | -0.39 | -32.0% | -33.5% | +5.5% | 16.3% | F 17.5 |
| PIT top 40 (all) | 3,994 | 430.5 | 37.5 | -0.09 | 0.83 | -0.18 | -64.2% | -74.3% | +7.0% | 24.9% | F 17.5 |
| **Clean holdout** | 3,467 | 373.7 | 38.7 | -0.06 | 0.88 | -0.15 | -59.7% | -67.4% | +7.2% | 26.2% | **F 17.5** |
| Holdout without its best 5% of coins (11) | 2,770 | 298.5 | 36.9 | -0.12 | 0.79 | -0.20 | -70.4% | -74.7% | +7.4% | 25.3% | F 17.5 |

Failed gates on the holdout: profit factor, drawdown (1%-path -92%), expectancy, holdout/design ratio, 2x costs.
Pass rule: fails all four parts (grade F, 2x cost R negative, demo negative, design expectancy negative).

Verdict: **reject**. Files: `strategies/crypto-intraday-trend-pullback.yaml` (`status: rejected`),
`data/results/research/crypto_intraday/final.json`.
