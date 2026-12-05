---
type: backtest
strategy: "[[Crypto Trend Donchian v3]]"
symbols: [BINANCE Binance top 40]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-28
---
# 2026-11-28 Crypto Trend Donchian v3 BINANCE Binance top 40 swing

**Pooled result: works on 19 of 36 coins with trades (38 tested); pooled OOS expectancy +1.24R over 187 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/crypto-trend-donchian-v3.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 days (coins trade every day)); from 105 days it exits on the first close in profit) · universe Binance top 40, 40 coins · data from 2018-01-01 (the exchange public candles, funding charged) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 38 / 36 / 19 |
| Positive share of stocks with trades | 52.8% |
| Median OOS expectancy (R) | 0.053 |
| Pooled OOS trades | 187 |
| Pooled OOS expectancy (R) | 1.240 |
| Pooled OOS win rate | 27.8% |
| Pooled OOS profit factor (in R) | 2.83 |
| Average trade, % of the position (net) | 7.83 |
| Average winner, % of the position (net) | 48.66 |
| Trades reaching the 10% minimum | 17.1% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 187 | ✅ |
| min_profit_factor | 1.30 | 2.83 | ✅ |
| max_drawdown_pct | 25 | 28.00 | ❌ |
| min_expectancy_r | 0.15 | 1.24 | ✅ |
| min_oos_to_is_ratio | 0.50 | 1.18 | ✅ |
| must_survive_2x_costs | True | 1.00 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **17,948** (79.48%), max drawdown -14.3%, 70 trades taken, 115 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:XLMUSDT | 6 | 50.0 | 15.88 | 11.169 |
| BINANCE:ZECUSDT | 8 | 62.5 | 29.52 | 7.160 |
| BINANCE:XRPUSDT | 8 | 37.5 | 10.50 | 6.757 |
| BINANCE:HBARUSDT | 8 | 37.5 | 3.70 | 1.966 |
| BINANCE:DOGEUSDT | 8 | 25.0 | 3.54 | 1.850 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:TAOUSDT | 4 | 0.0 | 0.00 | -1.037 |
| BINANCE:FETUSDT | 8 | 0.0 | 0.00 | -0.866 |
| BINANCE:INJUSDT | 6 | 16.7 | 0.04 | -0.842 |
| BINANCE:AAVEUSDT | 7 | 14.3 | 0.36 | -0.467 |
| BINANCE:SOLUSDT | 7 | 28.6 | 0.62 | -0.204 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 3252 | 11 | 27.3 | 2.06 | 0.608 | 3.166 | 6.61 | -3.7 | 4/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-BTCUSDT__1d` |
| BINANCE:ETHUSDT | ETH | 3252 | 12 | 33.3 | 1.12 | 0.088 | 2.716 | 0.89 | -5.1 | 2/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-ETHUSDT__1d` |
| BINANCE:ZECUSDT | ZEC | 2808 | 8 | 62.5 | 29.52 | 7.160 | -0.597 | 64.37 | -12.6 | 4/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-ZECUSDT__1d` |
| BINANCE:SOLUSDT | SOL | 2299 | 7 | 28.6 | 0.62 | -0.204 | 3.583 | -1.62 | -4.9 | 2/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-SOLUSDT__1d` |
| BINANCE:XRPUSDT | XRP | 3129 | 8 | 37.5 | 10.50 | 6.757 | 0.069 | 53.14 | -13.6 | 5/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-XRPUSDT__1d` |
| BINANCE:BNBUSDT | BNB | 3252 | 11 | 18.2 | 0.49 | -0.166 | 2.704 | -4.27 | -8.5 | 2/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-BNBUSDT__1d` |
| BINANCE:NEARUSDT | NEAR | 2235 | 5 | 20.0 | 2.45 | 1.272 | 1.572 | 5.99 | -4.3 | 5/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-NEARUSDT__1d` |
| BINANCE:PORTALUSDT | PORTAL | 1002 | 0 |  |  |  | -1.029 | 0.00 | 0.0 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-PORTALUSDT__1d` |
| BINANCE:UNIUSDT | UNI | 2262 | 5 | 40.0 | 2.86 | 1.178 | 1.509 | 5.70 | -5.0 | 5/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-UNIUSDT__1d` |
| BINANCE:PEPEUSDT | PEPE | 1302 | 2 | 0.0 | 0.00 | -0.546 | 2.401 | -1.09 | -4.6 | 2/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-PEPEUSDT__1d` |
| BINANCE:TRXUSDT | TRX | 3091 | 9 | 11.1 | 0.65 | -0.193 | -0.361 | -1.67 | -4.1 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-TRXUSDT__1d` |
| BINANCE:DOGEUSDT | DOGE | 2702 | 8 | 25.0 | 3.54 | 1.850 | 1.327 | 14.01 | -11.3 | 5/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-DOGEUSDT__1d` |
| BINANCE:SUIUSDT | SUI | 1304 | 2 | 50.0 | 2.14 | 0.609 | 1.415 | 1.19 | -2.8 | 4/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-SUIUSDT__1d` |
| BINANCE:HAEDALUSDT | HAEDAL | 555 | 1 | 0.0 | 0.00 | -1.025 | -1.035 | -1.02 | -1.0 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-HAEDALUSDT__1d` |
| BINANCE:LINKUSDT | LINK | 2872 | 7 | 57.1 | 1.92 | 0.451 | 0.383 | 3.05 | -8.5 | 5/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-LINKUSDT__1d` |
| BINANCE:MMTUSDT | MMT | 388 | 1 | 0.0 | 0.00 | -1.052 |  | -1.05 | -1.5 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-MMTUSDT__1d` |
| BINANCE:ENAUSDT | ENA | 969 | 2 | 100.0 |  | 1.643 | 0.671 | 3.31 | -3.2 | 5/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-ENAUSDT__1d` |
| BINANCE:LTCUSDT | LTC | 3252 | 12 | 16.7 | 0.82 | 0.019 | 0.195 | -1.81 | -9.4 | 2/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-LTCUSDT__1d` |
| BINANCE:ADAUSDT | ADA | 3146 | 9 | 22.2 | 2.60 | 1.448 | 2.349 | 12.03 | -10.3 | 5/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-ADAUSDT__1d` |
| BINANCE:INITUSDT | INIT | 582 | 2 | 50.0 | 9.35 | 4.720 |  | 9.33 | -14.6 | 4/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-INITUSDT__1d` |
| BINANCE:FETUSDT | FET | 2829 | 8 | 0.0 | 0.00 | -0.866 | 5.775 | -6.73 | -7.5 | 2/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-FETUSDT__1d` |
| BINANCE:BLURUSDT | BLUR | 1099 | 1 | 0.0 | 0.00 | -1.046 | -0.829 | -1.05 | -1.0 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-BLURUSDT__1d` |
| BINANCE:TAOUSDT | TAO | 960 | 4 | 0.0 | 0.00 | -1.037 | -0.432 | -4.09 | -4.1 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-TAOUSDT__1d` |
| BINANCE:WLDUSDT | WLD | 1222 | 2 | 0.0 | 0.00 | -0.733 | -0.045 | -1.46 | -4.0 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-WLDUSDT__1d` |
| BINANCE:AAVEUSDT | AAVE | 2234 | 7 | 14.3 | 0.36 | -0.467 | -0.280 | -3.25 | -7.9 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-AAVEUSDT__1d` |
| BINANCE:PUMPUSDT | PUMP | 442 | 2 | 50.0 | 1.62 | 0.101 |  | 0.20 | -3.0 | 3/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-PUMPUSDT__1d` |
| BINANCE:INJUSDT | INJ | 2228 | 6 | 16.7 | 0.04 | -0.842 | 1.068 | -4.95 | -6.2 | 2/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-INJUSDT__1d` |
| BINANCE:BCHUSDT | BCH | 2556 | 8 | 25.0 | 0.76 | -0.172 | -0.118 | -1.45 | -8.5 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-BCHUSDT__1d` |
| BINANCE:ZROUSDT | ZRO | 890 | 3 | 33.3 | 0.85 | -0.093 | -0.579 | -0.31 | -3.2 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-ZROUSDT__1d` |
| BINANCE:AVAXUSDT | AVAX | 2257 | 5 | 20.0 | 1.37 | 0.313 | 3.901 | 1.41 | -5.4 | 4/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-AVAXUSDT__1d` |
| BINANCE:CFGUSDT | CFG | 256 | 1 | 0.0 | 0.00 | -1.026 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-CFGUSDT__1d` |
| BINANCE:SEIUSDT | SEI | 1200 | 1 | 100.0 |  | 2.755 | 0.384 | 2.75 | -2.8 | 5/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-SEIUSDT__1d` |
| BINANCE:SSVUSDT | SSV | 1372 | 1 | 100.0 |  | 2.963 | -0.692 | 2.96 | -2.8 | 3/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-SSVUSDT__1d` |
| BINANCE:WLFIUSDT | WLFI | 452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-WLFIUSDT__1d` |
| BINANCE:LISTAUSDT | LISTA | 890 | 1 | 0.0 | 0.00 | -1.029 | -1.036 | -1.03 | -1.0 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-LISTAUSDT__1d` |
| BINANCE:XLMUSDT | XLM | 3102 | 6 | 50.0 | 15.88 | 11.169 | -0.532 | 64.02 | -17.4 | 4/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-XLMUSDT__1d` |
| BINANCE:HEIUSDT | HEI | 652 | 1 | 0.0 | 0.00 | -1.018 | -1.019 | -1.02 | -1.0 | 1/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-HEIUSDT__1d` |
| BINANCE:HBARUSDT | HBAR | 2616 | 8 | 37.5 | 3.70 | 1.966 | 0.879 | 15.31 | -8.7 | 5/6 | iterate | `batch.6839e639be75.crypto-trend-donchian-v3__BINANCE-HBARUSDT__1d` |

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
