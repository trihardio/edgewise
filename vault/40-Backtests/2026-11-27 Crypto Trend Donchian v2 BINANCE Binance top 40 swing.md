---
type: backtest
strategy: "[[Crypto Trend Donchian v2]]"
symbols: [BINANCE Binance top 40]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 Crypto Trend Donchian v2 BINANCE Binance top 40 swing

**Pooled result: works on 22 of 36 stocks with trades (38 tested); pooled OOS expectancy +0.99R over 160 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/crypto-trend-donchian-v2.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe Binance top 40, 40 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 38 / 36 / 22 |
| Positive share of stocks with trades | 61.1% |
| Median OOS expectancy (R) | 0.130 |
| Pooled OOS trades | 160 |
| Pooled OOS expectancy (R) | 0.992 |
| Pooled OOS win rate | 36.9% |
| Pooled OOS profit factor (in R) | 3.08 |
| Average trade, % of the position (net) | 12.86 |
| Average winner, % of the position (net) | 56.87 |
| Trades reaching the 10% minimum | 21.9% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: forward-test**, 6 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 160 | ✅ |
| min_profit_factor | 1.30 | 3.08 | ✅ |
| max_drawdown_pct | 25 | 16.30 | ✅ |
| min_expectancy_r | 0.15 | 0.99 | ✅ |
| min_oos_to_is_ratio | 0.50 | 1.06 | ✅ |
| must_survive_2x_costs | True | 0.87 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **14,777** (47.77%), max drawdown -14.5%, 75 trades taken, 83 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:ZECUSDT | 5 | 80.0 | 189.04 | 11.211 |
| BINANCE:XLMUSDT | 6 | 50.0 | 12.11 | 5.440 |
| BINANCE:HBARUSDT | 6 | 50.0 | 7.11 | 3.584 |
| BINANCE:XRPUSDT | 8 | 37.5 | 6.38 | 3.136 |
| BINANCE:NEARUSDT | 4 | 25.0 | 3.11 | 1.482 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:FETUSDT | 7 | 0.0 | 0.00 | -0.714 |
| BINANCE:BCHUSDT | 7 | 28.6 | 0.50 | -0.334 |
| BINANCE:AAVEUSDT | 6 | 16.7 | 0.32 | -0.333 |
| BINANCE:ETHUSDT | 11 | 36.4 | 0.75 | -0.123 |
| BINANCE:INJUSDT | 4 | 50.0 | 0.93 | -0.021 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 3252 | 11 | 27.3 | 1.13 | 0.083 | 1.732 | 0.77 | -3.4 | 2/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-BTCUSDT__1d` |
| BINANCE:ETHUSDT | ETH | 3252 | 11 | 36.4 | 0.75 | -0.123 | 1.604 | -1.39 | -2.9 | 2/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-ETHUSDT__1d` |
| BINANCE:ZECUSDT | ZEC | 2808 | 5 | 80.0 | 189.04 | 11.211 | -0.386 | 60.94 | -16.3 | 4/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-ZECUSDT__1d` |
| BINANCE:SOLUSDT | SOL | 2299 | 6 | 50.0 | 0.98 | -0.003 | 2.754 | -0.03 | -2.7 | 2/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-SOLUSDT__1d` |
| BINANCE:XRPUSDT | XRP | 3129 | 8 | 37.5 | 6.38 | 3.136 | 0.366 | 24.35 | -9.4 | 5/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-XRPUSDT__1d` |
| BINANCE:BNBUSDT | BNB | 3252 | 8 | 50.0 | 1.93 | 0.278 | 2.788 | 2.20 | -3.9 | 4/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-BNBUSDT__1d` |
| BINANCE:NEARUSDT | NEAR | 2235 | 4 | 25.0 | 3.11 | 1.482 | 1.843 | 5.72 | -3.2 | 5/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-NEARUSDT__1d` |
| BINANCE:PORTALUSDT | PORTAL | 1002 | 0 |  |  |  | -0.789 | 0.00 | 0.0 | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-PORTALUSDT__1d` |
| BINANCE:UNIUSDT | UNI | 2262 | 5 | 40.0 | 1.51 | 0.312 | 2.351 | 1.47 | -2.7 | 4/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-UNIUSDT__1d` |
| BINANCE:PEPEUSDT | PEPE | 1302 | 2 | 0.0 | 0.00 | -0.197 | 2.463 | -0.39 | -2.2 | 2/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-PEPEUSDT__1d` |
| BINANCE:TRXUSDT | TRX | 3091 | 7 | 42.9 | 2.50 | 0.522 | 0.149 | 4.01 | -11.9 | 5/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-TRXUSDT__1d` |
| BINANCE:DOGEUSDT | DOGE | 2702 | 8 | 25.0 | 2.09 | 0.676 | 1.209 | 5.07 | -7.4 | 5/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-DOGEUSDT__1d` |
| BINANCE:SUIUSDT | SUI | 1304 | 2 | 50.0 | 1.09 | 0.050 | 0.905 | 0.09 | -1.5 | 2/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-SUIUSDT__1d` |
| BINANCE:HAEDALUSDT | HAEDAL | 555 | 1 | 0.0 | 0.00 | -1.013 | -1.021 | -1.01 | -1.0 | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-HAEDALUSDT__1d` |
| BINANCE:LINKUSDT | LINK | 2872 | 7 | 57.1 | 1.31 | 0.112 | 0.638 | 0.74 | -4.7 | 3/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-LINKUSDT__1d` |
| BINANCE:MMTUSDT | MMT | 388 | 1 | 0.0 | 0.00 | -1.037 |  | -1.04 | -1.2 | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-MMTUSDT__1d` |
| BINANCE:ENAUSDT | ENA | 969 | 2 | 100.0 |  | 0.822 | 0.246 | 1.65 | -1.6 | 5/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-ENAUSDT__1d` |
| BINANCE:LTCUSDT | LTC | 3252 | 9 | 33.3 | 1.28 | 0.196 | 0.298 | 1.63 | -5.5 | 4/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-LTCUSDT__1d` |
| BINANCE:ADAUSDT | ADA | 3146 | 8 | 25.0 | 1.94 | 0.637 | 1.802 | 4.75 | -6.6 | 4/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-ADAUSDT__1d` |
| BINANCE:INITUSDT | INIT | 582 | 2 | 50.0 | 4.94 | 2.111 |  | 4.17 | -8.6 | 4/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-INITUSDT__1d` |
| BINANCE:FETUSDT | FET | 2829 | 7 | 0.0 | 0.00 | -0.714 | 4.764 | -4.90 | -4.9 | 2/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-FETUSDT__1d` |
| BINANCE:BLURUSDT | BLUR | 1099 | 1 | 100.0 |  | 0.287 | -0.827 | 0.29 | -1.1 | 3/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-BLURUSDT__1d` |
| BINANCE:TAOUSDT | TAO | 960 | 2 | 0.0 | 0.00 | -0.762 | -0.566 | -1.52 | -2.6 | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-TAOUSDT__1d` |
| BINANCE:WLDUSDT | WLD | 1222 | 2 | 0.0 | 0.00 | -0.399 | 0.002 | -0.80 | -2.1 | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-WLDUSDT__1d` |
| BINANCE:AAVEUSDT | AAVE | 2234 | 6 | 16.7 | 0.32 | -0.333 | -0.032 | -2.00 | -4.4 | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-AAVEUSDT__1d` |
| BINANCE:PUMPUSDT | PUMP | 442 | 2 | 50.0 | 1.62 | 0.050 |  | 0.10 | -1.5 | 3/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-PUMPUSDT__1d` |
| BINANCE:INJUSDT | INJ | 2228 | 4 | 50.0 | 0.93 | -0.021 | 0.446 | -0.10 | -2.0 | 2/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-INJUSDT__1d` |
| BINANCE:BCHUSDT | BCH | 2556 | 7 | 28.6 | 0.50 | -0.334 | -0.075 | -2.34 | -5.5 | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-BCHUSDT__1d` |
| BINANCE:ZROUSDT | ZRO | 890 | 1 | 100.0 |  | 3.703 | -0.346 | 3.70 | -2.9 | 4/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-ZROUSDT__1d` |
| BINANCE:AVAXUSDT | AVAX | 2257 | 4 | 25.0 | 1.26 | 0.148 | 2.419 | 0.55 | -2.9 | 2/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-AVAXUSDT__1d` |
| BINANCE:CFGUSDT | CFG | 256 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-CFGUSDT__1d` |
| BINANCE:SEIUSDT | SEI | 1200 | 1 | 100.0 |  | 1.377 | 0.241 | 1.38 | -1.5 | 5/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-SEIUSDT__1d` |
| BINANCE:SSVUSDT | SSV | 1372 | 1 | 100.0 |  | 1.482 | -0.021 | 1.48 | -1.5 | 4/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-SSVUSDT__1d` |
| BINANCE:WLFIUSDT | WLFI | 452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-WLFIUSDT__1d` |
| BINANCE:LISTAUSDT | LISTA | 890 | 1 | 0.0 | 0.00 | -0.321 | -0.786 | -0.32 | -0.7 | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-LISTAUSDT__1d` |
| BINANCE:XLMUSDT | XLM | 3102 | 6 | 50.0 | 12.11 | 5.440 | -0.248 | 32.74 | -12.3 | 4/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-XLMUSDT__1d` |
| BINANCE:HEIUSDT | HEI | 652 | 1 | 0.0 | 0.00 | -0.537 | -1.017 | -0.54 | -0.5 | 1/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-HEIUSDT__1d` |
| BINANCE:HBARUSDT | HBAR | 2616 | 6 | 50.0 | 7.11 | 3.584 | 0.872 | 21.19 | -8.8 | 5/6 | iterate | `batch.4a4fd1998e14.crypto-trend-donchian-v2__BINANCE-HBARUSDT__1d` |

## Not tested

- BINANCE:HYPEUSDT: only 64 1d bars since 2018-01-01 (need at least 200)
- BINANCE:GRAMUSDT: only 148 1d bars since 2018-01-01 (need at least 200)

## Caveats

- **Survivorship bias.** Binance top 40 is today's list (config/universe/binance_top.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 40 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Spot bars stand in for perpetuals.** Costs: the spot taker fee each side, slippage 2 bps on BTC and ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze can charge them far more).
- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account.
- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that died or were delisted are missing from the past, which flatters longs and hurts shorts.
- **Bars**: 1d bars, 24/7 in UTC; the rule windows count bars.
- **Filter: none.** Every bar of every stock could trade, junk included.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
