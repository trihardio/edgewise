---
type: backtest
strategy: "[[Crypto Trend Donchian]]"
symbols: [BINANCE Binance top 40]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 Crypto Trend Donchian BINANCE Binance top 40 swing

**Pooled result: works on 20 of 37 stocks with trades (38 tested); pooled OOS expectancy +0.66R over 228 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/crypto-trend-donchian.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe Binance top 40, 40 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 38 / 37 / 20 |
| Positive share of stocks with trades | 54.1% |
| Median OOS expectancy (R) | 0.031 |
| Pooled OOS trades | 228 |
| Pooled OOS expectancy (R) | 0.656 |
| Pooled OOS win rate | 32.5% |
| Pooled OOS profit factor (in R) | 2.35 |
| Average trade, % of the position (net) | 8.30 |
| Average winner, % of the position (net) | 52.15 |
| Trades reaching the 10% minimum | 19.3% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: forward-test**, 6 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 228 | ✅ |
| min_profit_factor | 1.30 | 2.35 | ✅ |
| max_drawdown_pct | 25 | 18.90 | ✅ |
| min_expectancy_r | 0.15 | 0.66 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.78 | ✅ |
| must_survive_2x_costs | True | 0.70 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **14,134** (41.34%), max drawdown -13.2%, 117 trades taken, 107 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:ZECUSDT | 10 | 50.0 | 20.19 | 5.634 |
| BINANCE:XLMUSDT | 8 | 37.5 | 8.17 | 3.929 |
| BINANCE:HBARUSDT | 7 | 42.9 | 5.19 | 2.921 |
| BINANCE:XRPUSDT | 9 | 44.4 | 5.28 | 2.744 |
| BINANCE:TRXUSDT | 11 | 54.5 | 4.90 | 0.926 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:HEIUSDT | 4 | 0.0 | 0.00 | -0.696 |
| BINANCE:FETUSDT | 11 | 9.1 | 0.01 | -0.661 |
| BINANCE:BLURUSDT | 3 | 33.3 | 0.17 | -0.467 |
| BINANCE:PEPEUSDT | 4 | 0.0 | 0.00 | -0.396 |
| BINANCE:TAOUSDT | 4 | 25.0 | 0.19 | -0.367 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 3252 | 14 | 35.7 | 1.13 | 0.070 | 1.521 | 0.83 | -5.1 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-BTCUSDT__1d` |
| BINANCE:ETHUSDT | ETH | 3252 | 13 | 38.5 | 0.69 | -0.150 | 0.915 | -1.98 | -3.9 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-ETHUSDT__1d` |
| BINANCE:ZECUSDT | ZEC | 2808 | 10 | 50.0 | 20.19 | 5.634 | -0.022 | 61.14 | -16.8 | 4/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-ZECUSDT__1d` |
| BINANCE:SOLUSDT | SOL | 2299 | 7 | 42.9 | 0.73 | -0.099 | 2.142 | -0.71 | -2.6 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-SOLUSDT__1d` |
| BINANCE:XRPUSDT | XRP | 3129 | 9 | 44.4 | 5.28 | 2.744 | 0.075 | 23.85 | -9.7 | 5/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-XRPUSDT__1d` |
| BINANCE:BNBUSDT | BNB | 3252 | 12 | 33.3 | 1.06 | 0.031 | 1.984 | 0.31 | -4.8 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-BNBUSDT__1d` |
| BINANCE:NEARUSDT | NEAR | 2235 | 9 | 22.2 | 1.89 | 0.636 | 1.295 | 5.43 | -5.3 | 4/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-NEARUSDT__1d` |
| BINANCE:PORTALUSDT | PORTAL | 1002 | 2 | 50.0 | 0.06 | -0.475 | -0.789 | -0.95 | -6.2 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-PORTALUSDT__1d` |
| BINANCE:UNIUSDT | UNI | 2262 | 8 | 37.5 | 1.02 | 0.025 | 1.418 | 0.08 | -4.4 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-UNIUSDT__1d` |
| BINANCE:PEPEUSDT | PEPE | 1302 | 4 | 0.0 | 0.00 | -0.396 | 2.564 | -1.57 | -2.5 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-PEPEUSDT__1d` |
| BINANCE:TRXUSDT | TRX | 3091 | 11 | 54.5 | 4.90 | 0.926 | 0.444 | 10.51 | -12.1 | 5/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-TRXUSDT__1d` |
| BINANCE:DOGEUSDT | DOGE | 2702 | 9 | 22.2 | 2.00 | 0.578 | 1.058 | 4.86 | -7.6 | 5/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-DOGEUSDT__1d` |
| BINANCE:SUIUSDT | SUI | 1304 | 3 | 33.3 | 0.60 | -0.243 | 1.132 | -0.74 | -3.6 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-SUIUSDT__1d` |
| BINANCE:HAEDALUSDT | HAEDAL | 555 | 1 | 0.0 | 0.00 | -0.083 | -1.021 | -0.08 | -2.1 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-HAEDALUSDT__1d` |
| BINANCE:LINKUSDT | LINK | 2872 | 10 | 40.0 | 1.24 | 0.120 | 0.764 | 1.12 | -6.4 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-LINKUSDT__1d` |
| BINANCE:MMTUSDT | MMT | 388 | 2 | 0.0 | 0.00 | -0.585 | -0.724 | -1.17 | -1.7 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-MMTUSDT__1d` |
| BINANCE:ENAUSDT | ENA | 969 | 3 | 66.7 | 1.78 | 0.241 | 0.075 | 0.71 | -1.6 | 5/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-ENAUSDT__1d` |
| BINANCE:LTCUSDT | LTC | 3252 | 12 | 25.0 | 0.87 | -0.082 | 0.310 | -1.13 | -6.8 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-LTCUSDT__1d` |
| BINANCE:ADAUSDT | ADA | 3146 | 9 | 22.2 | 1.71 | 0.492 | 2.411 | 4.05 | -7.2 | 4/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-ADAUSDT__1d` |
| BINANCE:INITUSDT | INIT | 582 | 2 | 50.0 | 4.94 | 2.111 | -1.023 | 4.17 | -8.6 | 4/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-INITUSDT__1d` |
| BINANCE:FETUSDT | FET | 2829 | 11 | 9.1 | 0.01 | -0.661 | 3.527 | -7.04 | -7.1 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-FETUSDT__1d` |
| BINANCE:BLURUSDT | BLUR | 1099 | 3 | 33.3 | 0.17 | -0.467 | -0.592 | -1.40 | -2.3 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-BLURUSDT__1d` |
| BINANCE:TAOUSDT | TAO | 960 | 4 | 25.0 | 0.19 | -0.367 | -0.184 | -1.47 | -3.4 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-TAOUSDT__1d` |
| BINANCE:WLDUSDT | WLD | 1222 | 3 | 33.3 | 2.63 | 0.448 | 0.124 | 1.33 | -3.1 | 5/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-WLDUSDT__1d` |
| BINANCE:AAVEUSDT | AAVE | 2234 | 7 | 14.3 | 0.34 | -0.263 | -0.053 | -1.84 | -4.3 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-AAVEUSDT__1d` |
| BINANCE:PUMPUSDT | PUMP | 442 | 2 | 50.0 | 26.96 | 2.180 | -0.978 | 4.35 | -2.6 | 4/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-PUMPUSDT__1d` |
| BINANCE:INJUSDT | INJ | 2228 | 6 | 50.0 | 1.64 | 0.233 | 0.346 | 1.37 | -4.0 | 5/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-INJUSDT__1d` |
| BINANCE:BCHUSDT | BCH | 2556 | 9 | 22.2 | 0.45 | -0.316 | -0.060 | -2.84 | -6.0 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-BCHUSDT__1d` |
| BINANCE:ZROUSDT | ZRO | 890 | 2 | 50.0 | 6.31 | 1.560 | -0.124 | 3.10 | -2.9 | 4/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-ZROUSDT__1d` |
| BINANCE:AVAXUSDT | AVAX | 2257 | 5 | 20.0 | 0.90 | -0.047 | 2.303 | -0.28 | -3.8 | 2/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-AVAXUSDT__1d` |
| BINANCE:CFGUSDT | CFG | 256 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-CFGUSDT__1d` |
| BINANCE:SEIUSDT | SEI | 1200 | 2 | 50.0 | 1.33 | 0.176 | 0.482 | 0.34 | -1.5 | 4/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-SEIUSDT__1d` |
| BINANCE:SSVUSDT | SSV | 1372 | 2 | 50.0 | 2.97 | 0.493 | 0.028 | 0.98 | -1.5 | 5/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-SSVUSDT__1d` |
| BINANCE:WLFIUSDT | WLFI | 452 | 0 |  |  |  | -1.066 | 0.00 | 0.0 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-WLFIUSDT__1d` |
| BINANCE:LISTAUSDT | LISTA | 890 | 2 | 0.0 | 0.00 | -0.570 | -0.634 | -1.14 | -1.7 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-LISTAUSDT__1d` |
| BINANCE:XLMUSDT | XLM | 3102 | 8 | 37.5 | 8.17 | 3.929 | -0.272 | 31.15 | -12.3 | 4/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-XLMUSDT__1d` |
| BINANCE:HEIUSDT | HEI | 652 | 4 | 0.0 | 0.00 | -0.696 | -1.017 | -2.76 | -3.7 | 1/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-HEIUSDT__1d` |
| BINANCE:HBARUSDT | HBAR | 2616 | 7 | 42.9 | 5.19 | 2.921 | 0.987 | 19.90 | -9.5 | 5/6 | iterate | `batch.c4b5a26c57ea.crypto-trend-donchian__BINANCE-HBARUSDT__1d` |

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
