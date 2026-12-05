---
type: backtest
strategy: "[[Crypto Trend Pullback]]"
symbols: [BINANCE Binance top 40]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 Crypto Trend Pullback BINANCE Binance top 40 swing

**Pooled result: works on 22 of 36 stocks with trades (38 tested); pooled OOS expectancy +0.74R over 152 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/crypto-trend-pullback.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe Binance top 40, 40 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 38 / 36 / 22 |
| Positive share of stocks with trades | 61.1% |
| Median OOS expectancy (R) | 0.051 |
| Pooled OOS trades | 152 |
| Pooled OOS expectancy (R) | 0.741 |
| Pooled OOS win rate | 35.5% |
| Pooled OOS profit factor (in R) | 2.71 |
| Average trade, % of the position (net) | 12.74 |
| Average winner, % of the position (net) | 59.96 |
| Trades reaching the 10% minimum | 23.0% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: forward-test**, 6 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 152 | ✅ |
| min_profit_factor | 1.30 | 2.71 | ✅ |
| max_drawdown_pct | 25 | 20.40 | ✅ |
| min_expectancy_r | 0.15 | 0.74 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.99 | ✅ |
| must_survive_2x_costs | True | 0.66 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **16,743** (67.43%), max drawdown -10.0%, 73 trades taken, 77 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:ZECUSDT | 5 | 80.0 | 166.17 | 11.309 |
| BINANCE:XLMUSDT | 5 | 20.0 | 7.13 | 3.722 |
| BINANCE:DOGEUSDT | 7 | 28.6 | 5.20 | 1.885 |
| BINANCE:HBARUSDT | 6 | 50.0 | 5.55 | 1.874 |
| BINANCE:NEARUSDT | 5 | 20.0 | 1.47 | 0.367 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:XRPUSDT | 8 | 12.5 | 0.00 | -0.640 |
| BINANCE:FETUSDT | 5 | 20.0 | 0.10 | -0.417 |
| BINANCE:AAVEUSDT | 5 | 20.0 | 0.32 | -0.323 |
| BINANCE:BCHUSDT | 7 | 28.6 | 0.42 | -0.301 |
| BINANCE:LINKUSDT | 7 | 28.6 | 0.82 | -0.092 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 3252 | 11 | 36.4 | 0.98 | 0.002 | 1.614 | -0.11 | -4.4 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-BTCUSDT__1d` |
| BINANCE:ETHUSDT | ETH | 3252 | 9 | 55.6 | 1.69 | 0.200 | 0.769 | 1.77 | -2.2 | 4/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-ETHUSDT__1d` |
| BINANCE:ZECUSDT | ZEC | 2808 | 5 | 80.0 | 166.17 | 11.309 | -0.287 | 61.09 | -7.4 | 4/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-ZECUSDT__1d` |
| BINANCE:SOLUSDT | SOL | 2299 | 5 | 60.0 | 2.70 | 0.179 | 2.918 | 0.89 | -2.8 | 4/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-SOLUSDT__1d` |
| BINANCE:XRPUSDT | XRP | 3129 | 8 | 12.5 | 0.00 | -0.640 | -0.327 | -5.01 | -5.4 | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-XRPUSDT__1d` |
| BINANCE:BNBUSDT | BNB | 3252 | 7 | 42.9 | 2.13 | 0.360 | 2.553 | 2.49 | -3.7 | 4/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-BNBUSDT__1d` |
| BINANCE:NEARUSDT | NEAR | 2235 | 5 | 20.0 | 1.47 | 0.367 | 1.863 | 1.69 | -3.1 | 4/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-NEARUSDT__1d` |
| BINANCE:PORTALUSDT | PORTAL | 1002 | 1 | 100.0 |  | 0.663 | -0.675 | 0.66 | -0.7 | 3/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-PORTALUSDT__1d` |
| BINANCE:UNIUSDT | UNI | 2262 | 5 | 20.0 | 1.04 | 0.032 | 1.268 | 0.11 | -3.1 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-UNIUSDT__1d` |
| BINANCE:PEPEUSDT | PEPE | 1302 | 2 | 0.0 | 0.00 | -0.170 | 2.052 | -0.34 | -1.5 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-PEPEUSDT__1d` |
| BINANCE:TRXUSDT | TRX | 3091 | 7 | 42.9 | 1.64 | 0.151 | 0.205 | 1.29 | -6.1 | 5/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-TRXUSDT__1d` |
| BINANCE:DOGEUSDT | DOGE | 2702 | 7 | 28.6 | 5.20 | 1.885 | 0.189 | 12.82 | -4.5 | 5/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-DOGEUSDT__1d` |
| BINANCE:SUIUSDT | SUI | 1304 | 2 | 50.0 | 1.24 | 0.082 | 0.666 | 0.16 | -1.1 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-SUIUSDT__1d` |
| BINANCE:HAEDALUSDT | HAEDAL | 555 | 1 | 0.0 | 0.00 | -0.670 | -1.024 | -0.67 | -0.7 | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-HAEDALUSDT__1d` |
| BINANCE:LINKUSDT | LINK | 2872 | 7 | 28.6 | 0.82 | -0.092 | 1.165 | -0.71 | -5.2 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-LINKUSDT__1d` |
| BINANCE:MMTUSDT | MMT | 388 | 1 | 0.0 | 0.00 | -1.051 |  | -1.05 | -1.3 | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-MMTUSDT__1d` |
| BINANCE:ENAUSDT | ENA | 969 | 2 | 50.0 | 0.98 | -0.003 | 0.521 | -0.01 | -1.5 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-ENAUSDT__1d` |
| BINANCE:LTCUSDT | LTC | 3252 | 9 | 33.3 | 1.17 | 0.121 | 0.118 | 0.98 | -3.8 | 3/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-LTCUSDT__1d` |
| BINANCE:ADAUSDT | ADA | 3146 | 9 | 22.2 | 1.07 | 0.071 | 1.684 | 0.44 | -6.4 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-ADAUSDT__1d` |
| BINANCE:INITUSDT | INIT | 582 | 2 | 50.0 | 12.06 | 5.723 |  | 11.33 | -4.0 | 4/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-INITUSDT__1d` |
| BINANCE:FETUSDT | FET | 2829 | 5 | 20.0 | 0.10 | -0.417 | 2.011 | -2.07 | -5.2 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-FETUSDT__1d` |
| BINANCE:BLURUSDT | BLUR | 1099 | 1 | 100.0 |  | 0.293 | -0.861 | 0.29 | -1.3 | 3/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-BLURUSDT__1d` |
| BINANCE:TAOUSDT | TAO | 960 | 1 | 0.0 | 0.00 | -0.317 | -0.598 | -0.32 | -1.1 | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-TAOUSDT__1d` |
| BINANCE:WLDUSDT | WLD | 1222 | 2 | 0.0 | 0.00 | -0.380 | -0.354 | -0.76 | -2.1 | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-WLDUSDT__1d` |
| BINANCE:AAVEUSDT | AAVE | 2234 | 5 | 20.0 | 0.32 | -0.323 | -0.050 | -1.61 | -3.6 | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-AAVEUSDT__1d` |
| BINANCE:PUMPUSDT | PUMP | 442 | 2 | 50.0 | 1.21 | 0.015 |  | 0.03 | -1.0 | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-PUMPUSDT__1d` |
| BINANCE:INJUSDT | INJ | 2228 | 4 | 50.0 | 0.90 | -0.025 | 0.818 | -0.11 | -1.7 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-INJUSDT__1d` |
| BINANCE:BCHUSDT | BCH | 2556 | 7 | 28.6 | 0.42 | -0.301 | 0.289 | -2.11 | -4.4 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-BCHUSDT__1d` |
| BINANCE:ZROUSDT | ZRO | 890 | 1 | 100.0 |  | 3.600 | -0.582 | 3.60 | -1.3 | 4/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-ZROUSDT__1d` |
| BINANCE:AVAXUSDT | AVAX | 2257 | 4 | 25.0 | 1.00 | 0.010 | 1.811 | 0.01 | -3.0 | 2/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-AVAXUSDT__1d` |
| BINANCE:CFGUSDT | CFG | 256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-CFGUSDT__1d` |
| BINANCE:SEIUSDT | SEI | 1200 | 1 | 100.0 |  | 0.894 | 0.120 | 0.89 | -1.0 | 5/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-SEIUSDT__1d` |
| BINANCE:SSVUSDT | SSV | 1372 | 1 | 100.0 |  | 1.388 | 0.667 | 1.39 | -1.4 | 5/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-SSVUSDT__1d` |
| BINANCE:WLFIUSDT | WLFI | 452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-WLFIUSDT__1d` |
| BINANCE:LISTAUSDT | LISTA | 890 | 1 | 0.0 | 0.00 | -0.143 | -0.591 | -0.14 | -1.3 | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-LISTAUSDT__1d` |
| BINANCE:XLMUSDT | XLM | 3102 | 5 | 20.0 | 7.13 | 3.722 | 0.034 | 18.10 | -9.9 | 5/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-XLMUSDT__1d` |
| BINANCE:HEIUSDT | HEI | 652 | 1 | 0.0 | 0.00 | -0.522 | -0.713 | -0.52 | -0.5 | 1/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-HEIUSDT__1d` |
| BINANCE:HBARUSDT | HBAR | 2616 | 6 | 50.0 | 5.55 | 1.874 | 0.337 | 11.14 | -5.6 | 5/6 | iterate | `batch.c494bdadf7d1.crypto-trend-pullback__BINANCE-HBARUSDT__1d` |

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
