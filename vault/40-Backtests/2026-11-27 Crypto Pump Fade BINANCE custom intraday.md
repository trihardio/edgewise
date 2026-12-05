---
type: backtest
strategy: "[[Crypto Pump Fade]]"
symbols: [BINANCE custom]
timeframe: 1h
period: 2024-12-08 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 Crypto Pump Fade BINANCE custom intraday

**Pooled result: works on 31 of 50 stocks with trades (60 tested); pooled OOS expectancy +0.19R over 136 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/crypto-pump-fade.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe custom, 60 stocks · data from 2024-12-08 (Yahoo, dividend-adjusted) · costs: buy 0.1% / sell 0.1% / slippage 10.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 60 / 50 / 31 |
| Positive share of stocks with trades | 62.0% |
| Median OOS expectancy (R) | 0.245 |
| Pooled OOS trades | 136 |
| Pooled OOS expectancy (R) | 0.194 |
| Pooled OOS win rate | 58.8% |
| Pooled OOS profit factor (in R) | 1.49 |
| Average trade, % of the position (net) | 3.23 |
| Average winner, % of the position (net) | 14.04 |
| Trades reaching the 3% minimum | 54.4% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: forward-test**, 6 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 136 | ✅ |
| min_profit_factor | 1.30 | 1.49 | ✅ |
| max_drawdown_pct | 25 | 8.50 | ✅ |
| min_expectancy_r | 0.15 | 0.19 | ✅ |
| min_oos_to_is_ratio | 0.50 | 8.43 | ✅ |
| must_survive_2x_costs | True | 0.03 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **13,136** (31.36%), max drawdown -8.2%, 134 trades taken, 0 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:XAIUSDT | 3 | 100.0 |  | 1.559 |
| BINANCE:CYBERUSDT | 4 | 75.0 | 4.96 | 1.010 |
| BINANCE:LAUSDT | 3 | 66.7 | 3.52 | 0.868 |
| BINANCE:CTSIUSDT | 5 | 80.0 | 4.70 | 0.771 |
| BINANCE:COWUSDT | 3 | 66.7 | 2.73 | 0.588 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:HMSTRUSDT | 3 | 0.0 | 0.00 | -1.035 |
| BINANCE:TNSRUSDT | 3 | 0.0 | 0.00 | -1.030 |
| BINANCE:PARTIUSDT | 3 | 0.0 | 0.00 | -0.718 |
| BINANCE:MUBARAKUSDT | 4 | 25.0 | 0.36 | -0.489 |
| BINANCE:SYNUSDT | 4 | 25.0 | 0.12 | -0.477 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BANANAS31USDT |  | 14619 | 2 | 50.0 | 9.53 | 0.450 | -0.458 | 0.90 | -0.9 | 3/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-BANANAS31USDT__1h` |
| BINANCE:BANKUSDT |  | 9082 | 1 | 100.0 |  | 1.146 | 0.002 | 1.15 | -0.3 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-BANKUSDT__1h` |
| BINANCE:LPTUSDT |  | 17256 | 1 | 0.0 | 0.00 | -1.052 | 0.069 | -1.05 | -1.1 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-LPTUSDT__1h` |
| BINANCE:GPSUSDT |  | 15179 | 1 | 0.0 | 0.00 | -1.025 | 0.002 | -1.03 | -1.0 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-GPSUSDT__1h` |
| BINANCE:BROCCOLI714USDT |  | 14619 | 2 | 50.0 | 0.90 | -0.045 | -0.061 | -0.10 | -1.1 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-BROCCOLI714USDT__1h` |
| BINANCE:MAGICUSDT |  | 17256 | 2 | 50.0 | 0.62 | -0.197 | 0.598 | -0.40 | -1.3 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-MAGICUSDT__1h` |
| BINANCE:RESOLVUSDT |  | 12802 | 2 | 50.0 | 1.90 | 0.475 | -0.576 | 0.93 | -2.5 | 3/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-RESOLVUSDT__1h` |
| BINANCE:TSTUSDT |  | 15733 | 4 | 75.0 | 2.98 | 0.521 | -0.537 | 2.08 | -1.6 | 3/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-TSTUSDT__1h` |
| BINANCE:1000CHEEMSUSDT |  | 15733 | 0 |  |  |  | -0.547 | 0.00 | 0.0 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-1000CHEEMSUSDT__1h` |
| BINANCE:DEXEUSDT |  | 17256 | 4 | 50.0 | 1.57 | 0.199 | -0.409 | 0.78 | -1.1 | 3/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-DEXEUSDT__1h` |
| BINANCE:DOLOUSDT |  | 10952 | 1 | 100.0 |  | 1.587 | 0.784 | 1.59 | -0.2 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-DOLOUSDT__1h` |
| BINANCE:HEIUSDT | HEI | 15640 | 8 | 62.5 | 1.30 | 0.120 | 0.092 | 0.93 | -2.9 | 4/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-HEIUSDT__1h` |
| BINANCE:LISTAUSDT | LISTA | 17256 | 0 |  |  |  | -0.226 | 0.00 | 0.0 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-LISTAUSDT__1h` |
| BINANCE:TUTUSDT |  | 14619 | 2 | 50.0 | 0.27 | -0.371 | 0.499 | -0.74 | -1.9 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-TUTUSDT__1h` |
| BINANCE:LAUSDT |  | 12128 | 3 | 66.7 | 3.52 | 0.868 | 0.157 | 2.60 | -1.3 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-LAUSDT__1h` |
| BINANCE:PARTIUSDT |  | 14675 | 3 | 0.0 | 0.00 | -0.718 | -0.371 | -2.14 | -2.6 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-PARTIUSDT__1h` |
| BINANCE:RAREUSDT |  | 17256 | 6 | 33.3 | 0.72 | -0.187 | 0.181 | -1.16 | -3.4 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-RAREUSDT__1h` |
| BINANCE:SKLUSDT |  | 17256 | 4 | 50.0 | 0.84 | -0.076 | 0.420 | -0.32 | -1.4 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-SKLUSDT__1h` |
| BINANCE:ACTUSDT |  | 17256 | 3 | 66.7 | 2.05 | 0.366 | 0.188 | 1.09 | -2.2 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-ACTUSDT__1h` |
| BINANCE:BIOUSDT |  | 16622 | 2 | 100.0 |  | 0.138 | -0.514 | 0.28 | -0.9 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-BIOUSDT__1h` |
| BINANCE:ALPINEUSDT |  | 17256 | 1 | 0.0 | 0.00 | -1.038 | 0.466 | -1.04 | -1.0 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-ALPINEUSDT__1h` |
| BINANCE:API3USDT |  | 17256 | 1 | 100.0 |  | 0.991 | 0.304 | 0.99 | -0.4 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-API3USDT__1h` |
| BINANCE:COWUSDT |  | 17256 | 3 | 66.7 | 2.73 | 0.588 | 0.173 | 1.75 | -1.0 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-COWUSDT__1h` |
| BINANCE:CYBERUSDT |  | 17256 | 4 | 75.0 | 4.96 | 1.010 | 0.468 | 4.07 | -1.0 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-CYBERUSDT__1h` |
| BINANCE:OGNUSDT |  | 17256 | 5 | 80.0 | 3.47 | 0.499 | 0.455 | 2.50 | -1.3 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-OGNUSDT__1h` |
| BINANCE:ORCAUSDT |  | 17256 | 5 | 40.0 | 0.46 | -0.252 | -0.044 | -1.27 | -2.8 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-ORCAUSDT__1h` |
| BINANCE:SOMIUSDT |  | 10810 | 1 | 100.0 |  | 1.587 | -0.048 | 1.59 | -0.3 | 4/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-SOMIUSDT__1h` |
| BINANCE:SYNUSDT |  | 17256 | 4 | 25.0 | 0.12 | -0.477 | 0.062 | -1.90 | -2.5 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-SYNUSDT__1h` |
| BINANCE:ACEUSDT |  | 17256 | 6 | 66.7 | 1.69 | 0.242 | 0.321 | 1.43 | -2.8 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-ACEUSDT__1h` |
| BINANCE:ASRUSDT |  | 17256 | 1 | 100.0 |  | 0.051 | -0.126 | 0.05 | -0.8 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-ASRUSDT__1h` |
| BINANCE:AUCTIONUSDT |  | 17256 | 0 |  |  |  | -0.495 | 0.00 | 0.0 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-AUCTIONUSDT__1h` |
| BINANCE:HMSTRUSDT |  | 17256 | 3 | 0.0 | 0.00 | -1.035 | 0.103 | -3.07 | -3.7 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-HMSTRUSDT__1h` |
| BINANCE:MUBARAKUSDT |  | 14619 | 4 | 25.0 | 0.36 | -0.489 | -0.646 | -1.96 | -2.7 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-MUBARAKUSDT__1h` |
| BINANCE:USUALUSDT |  | 17230 | 0 |  |  |  | 0.281 | 0.00 | 0.0 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-USUALUSDT__1h` |
| BINANCE:1000CATUSDT |  | 17031 | 3 | 66.7 | 1.70 | 0.249 | -1.030 | 0.74 | -1.2 | 3/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-1000CATUSDT__1h` |
| BINANCE:BANANAUSDT |  | 17256 | 2 | 100.0 |  | 1.067 | 0.186 | 2.14 | -0.5 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-BANANAUSDT__1h` |
| BINANCE:BARDUSDT |  | 10429 | 2 | 50.0 | 0.92 | -0.036 | 0.508 | -0.08 | -1.0 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-BARDUSDT__1h` |
| BINANCE:CAKEUSDT |  | 17256 | 0 |  |  |  | 0.163 | 0.00 | 0.0 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-CAKEUSDT__1h` |
| BINANCE:FORMUSDT |  | 14824 | 2 | 100.0 |  | 1.505 | 0.216 | 3.03 | -0.4 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-FORMUSDT__1h` |
| BINANCE:NMRUSDT |  | 17256 | 2 | 100.0 |  | 0.332 | 0.364 | 0.66 | -0.5 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-NMRUSDT__1h` |
| BINANCE:PNUTUSDT |  | 17256 | 0 |  |  |  | -0.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-PNUTUSDT__1h` |
| BINANCE:0GUSDT |  | 10334 | 2 | 100.0 |  | 0.238 | 0.061 | 0.48 | -1.2 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-0GUSDT__1h` |
| BINANCE:1000SATSUSDT |  | 17256 | 1 | 100.0 |  | 0.578 | -0.172 | 0.58 | -1.1 | 3/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-1000SATSUSDT__1h` |
| BINANCE:AIXBTUSDT |  | 16451 | 0 |  |  |  | -0.047 | 0.00 | 0.0 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-AIXBTUSDT__1h` |
| BINANCE:ALICEUSDT |  | 17256 | 6 | 33.3 | 0.63 | -0.253 | -0.277 | -1.54 | -4.9 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-ALICEUSDT__1h` |
| BINANCE:BELUSDT |  | 17256 | 1 | 100.0 |  | 0.798 | 0.745 | 0.80 | -0.3 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-BELUSDT__1h` |
| BINANCE:BERAUSDT |  | 15803 | 1 | 100.0 |  | 1.981 | 0.270 | 1.98 | -0.2 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-BERAUSDT__1h` |
| BINANCE:BMTUSDT |  | 14841 | 5 | 60.0 | 0.68 | -0.131 | -0.042 | -0.67 | -2.2 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-BMTUSDT__1h` |
| BINANCE:CTSIUSDT |  | 17256 | 5 | 80.0 | 4.70 | 0.771 | 0.002 | 3.88 | -1.0 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-CTSIUSDT__1h` |
| BINANCE:DIAUSDT |  | 17256 | 1 | 0.0 | 0.00 | -1.028 | -0.072 | -1.03 | -1.7 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-DIAUSDT__1h` |
| BINANCE:MEMEUSDT |  | 17256 | 0 |  |  |  | -0.233 | 0.00 | 0.0 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-MEMEUSDT__1h` |
| BINANCE:MEUSDT |  | 17193 | 1 | 100.0 |  | 0.781 | 0.177 | 0.78 | -0.2 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-MEUSDT__1h` |
| BINANCE:REDUSDT |  | 15271 | 2 | 100.0 |  | 1.128 | 0.103 | 2.26 | -0.6 | 5/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-REDUSDT__1h` |
| BINANCE:REZUSDT |  | 17256 | 2 | 100.0 |  | 0.779 | -0.348 | 1.56 | -0.6 | 3/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-REZUSDT__1h` |
| BINANCE:SAPIENUSDT |  | 9254 | 0 |  |  |  | 0.786 | 0.00 | 0.0 | 2/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-SAPIENUSDT__1h` |
| BINANCE:SOLVUSDT |  | 16286 | 2 | 50.0 | 0.71 | -0.146 | -0.376 | -0.30 | -1.4 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-SOLVUSDT__1h` |
| BINANCE:TNSRUSDT |  | 17256 | 3 | 0.0 | 0.00 | -1.030 | -0.052 | -3.06 | -3.1 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-TNSRUSDT__1h` |
| BINANCE:WCTUSDT |  | 14173 | 0 |  |  |  | -0.412 | 0.00 | 0.0 | 1/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-WCTUSDT__1h` |
| BINANCE:XAIUSDT |  | 17256 | 3 | 100.0 |  | 1.559 | -0.807 | 4.75 | -1.0 | 4/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-XAIUSDT__1h` |
| BINANCE:ZENUSDT |  | 17256 | 1 | 100.0 |  | 0.863 | -0.706 | 0.86 | -0.7 | 3/6 | iterate | `batch.ac6ae78bbb33.crypto-pump-fade__BINANCE-ZENUSDT__1h` |

## Caveats

- **Survivorship bias.** custom is today's list (your own list). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 60 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Spot bars stand in for perpetuals.** Costs: the spot taker fee each side, slippage 2 bps on BTC and ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze can charge them far more).
- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account.
- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that died or were delisted are missing from the past, which flatters longs and hurts shorts.
- **Bars**: 1h bars, 24/7 in UTC; the rule windows count bars.
- **Filter: none.** Every bar of every stock could trade, junk included.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
