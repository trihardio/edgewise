---
type: backtest
strategy: "[[Crypto Squeeze Breakout]]"
symbols: [BINANCE Binance top 40]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 Crypto Squeeze Breakout BINANCE Binance top 40 swing

**Pooled result: works on 19 of 31 stocks with trades (38 tested); pooled OOS expectancy +1.20R over 94 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/crypto-squeeze-breakout.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe Binance top 40, 40 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 38 / 31 / 19 |
| Positive share of stocks with trades | 61.3% |
| Median OOS expectancy (R) | 0.114 |
| Pooled OOS trades | 94 |
| Pooled OOS expectancy (R) | 1.200 |
| Pooled OOS win rate | 39.4% |
| Pooled OOS profit factor (in R) | 3.81 |
| Average trade, % of the position (net) | 13.18 |
| Average winner, % of the position (net) | 48.77 |
| Trades reaching the 10% minimum | 24.5% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 94 | ❌ |
| min_profit_factor | 1.30 | 3.81 | ✅ |
| max_drawdown_pct | 25 | 14.30 | ✅ |
| min_expectancy_r | 0.15 | 1.20 | ✅ |
| min_oos_to_is_ratio | 0.50 | 1.22 | ✅ |
| must_survive_2x_costs | True | 0.95 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **17,756** (77.56%), max drawdown -11.7%, 60 trades taken, 32 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:XLMUSDT | 3 | 33.3 | 34.83 | 12.565 |
| BINANCE:ZECUSDT | 5 | 60.0 | 32.38 | 8.288 |
| BINANCE:ADAUSDT | 6 | 33.3 | 4.16 | 1.615 |
| BINANCE:AVAXUSDT | 3 | 66.7 | 3.52 | 0.940 |
| BINANCE:LTCUSDT | 5 | 40.0 | 2.37 | 0.874 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:NEARUSDT | 3 | 0.0 | 0.00 | -0.794 |
| BINANCE:ETHUSDT | 6 | 33.3 | 0.97 | -0.008 |
| BINANCE:XRPUSDT | 5 | 40.0 | 1.05 | 0.019 |
| BINANCE:BNBUSDT | 6 | 33.3 | 1.05 | 0.046 |
| BINANCE:HBARUSDT | 4 | 25.0 | 1.18 | 0.114 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 3252 | 5 | 40.0 | 1.30 | 0.117 | 1.702 | 0.56 | -2.6 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-BTCUSDT__1d` |
| BINANCE:ETHUSDT | ETH | 3252 | 6 | 33.3 | 0.97 | -0.008 | 0.308 | -0.09 | -2.1 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-ETHUSDT__1d` |
| BINANCE:ZECUSDT | ZEC | 2808 | 5 | 60.0 | 32.38 | 8.288 | 0.188 | 44.66 | -8.7 | 5/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-ZECUSDT__1d` |
| BINANCE:SOLUSDT | SOL | 2299 | 1 | 100.0 |  | 1.557 | 0.655 | 1.56 | -1.9 | 5/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-SOLUSDT__1d` |
| BINANCE:XRPUSDT | XRP | 3129 | 5 | 40.0 | 1.05 | 0.019 | 0.419 | 0.08 | -3.7 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-XRPUSDT__1d` |
| BINANCE:BNBUSDT | BNB | 3252 | 6 | 33.3 | 1.05 | 0.046 | 2.736 | 0.15 | -7.0 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-BNBUSDT__1d` |
| BINANCE:NEARUSDT | NEAR | 2235 | 3 | 0.0 | 0.00 | -0.794 | 0.590 | -2.36 | -3.6 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-NEARUSDT__1d` |
| BINANCE:PORTALUSDT | PORTAL | 1002 | 0 |  |  |  | -0.682 | 0.00 | 0.0 | 1/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-PORTALUSDT__1d` |
| BINANCE:UNIUSDT | UNI | 2262 | 2 | 50.0 | 0.59 | -0.203 | 2.997 | -0.41 | -1.1 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-UNIUSDT__1d` |
| BINANCE:PEPEUSDT | PEPE | 1302 | 2 | 0.0 | 0.00 | -0.237 | -0.129 | -0.47 | -2.6 | 1/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-PEPEUSDT__1d` |
| BINANCE:TRXUSDT | TRX | 3091 | 6 | 50.0 | 3.20 | 0.506 | 0.213 | 3.60 | -3.5 | 5/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-TRXUSDT__1d` |
| BINANCE:DOGEUSDT | DOGE | 2702 | 3 | 66.7 | 2.99 | 0.321 | 1.894 | 0.96 | -3.2 | 4/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-DOGEUSDT__1d` |
| BINANCE:SUIUSDT | SUI | 1304 | 1 | 0.0 | 0.00 | -0.541 | 2.427 | -0.54 | -2.1 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-SUIUSDT__1d` |
| BINANCE:HAEDALUSDT | HAEDAL | 555 | 1 | 0.0 | 0.00 | -0.100 | -0.514 | -0.10 | -2.5 | 1/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-HAEDALUSDT__1d` |
| BINANCE:LINKUSDT | LINK | 2872 | 5 | 60.0 | 2.41 | 0.599 | 0.070 | 2.95 | -5.8 | 5/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-LINKUSDT__1d` |
| BINANCE:MMTUSDT | MMT | 388 | 1 | 0.0 | 0.00 | -1.049 |  | -1.05 | -1.6 | 1/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-MMTUSDT__1d` |
| BINANCE:ENAUSDT | ENA | 969 | 0 |  |  |  | 0.426 | 0.00 | 0.0 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-ENAUSDT__1d` |
| BINANCE:LTCUSDT | LTC | 3252 | 5 | 40.0 | 2.37 | 0.874 | -0.240 | 4.28 | -3.4 | 3/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-LTCUSDT__1d` |
| BINANCE:ADAUSDT | ADA | 3146 | 6 | 33.3 | 4.16 | 1.615 | 3.255 | 9.48 | -5.1 | 4/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-ADAUSDT__1d` |
| BINANCE:INITUSDT | INIT | 582 | 2 | 50.0 | 12.56 | 5.975 |  | 11.82 | -3.5 | 4/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-INITUSDT__1d` |
| BINANCE:FETUSDT | FET | 2829 | 2 | 0.0 | 0.00 | -1.023 | 4.201 | -2.04 | -2.0 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-FETUSDT__1d` |
| BINANCE:BLURUSDT | BLUR | 1099 | 1 | 100.0 |  | 0.923 | -0.585 | 0.92 | -1.6 | 3/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-BLURUSDT__1d` |
| BINANCE:TAOUSDT | TAO | 960 | 1 | 100.0 |  | 0.019 | -0.484 | 0.02 | -2.1 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-TAOUSDT__1d` |
| BINANCE:WLDUSDT | WLD | 1222 | 0 |  |  |  | 1.653 | 0.00 | 0.0 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-WLDUSDT__1d` |
| BINANCE:AAVEUSDT | AAVE | 2234 | 2 | 0.0 | 0.00 | -0.530 | 0.763 | -1.06 | -1.6 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-AAVEUSDT__1d` |
| BINANCE:PUMPUSDT | PUMP | 442 | 1 | 0.0 | 0.00 | -0.193 |  | -0.19 | -1.3 | 1/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-PUMPUSDT__1d` |
| BINANCE:INJUSDT | INJ | 2228 | 2 | 50.0 | 0.20 | -0.256 | 2.143 | -0.51 | -1.9 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-INJUSDT__1d` |
| BINANCE:BCHUSDT | BCH | 2556 | 6 | 33.3 | 1.41 | 0.200 | 0.168 | 1.15 | -5.6 | 5/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-BCHUSDT__1d` |
| BINANCE:ZROUSDT | ZRO | 890 | 1 | 100.0 |  | 1.077 | -0.719 | 1.08 | -2.0 | 3/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-ZROUSDT__1d` |
| BINANCE:AVAXUSDT | AVAX | 2257 | 3 | 66.7 | 3.52 | 0.940 | 1.957 | 2.80 | -3.3 | 4/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-AVAXUSDT__1d` |
| BINANCE:CFGUSDT | CFG | 256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-CFGUSDT__1d` |
| BINANCE:SEIUSDT | SEI | 1200 | 2 | 50.0 | 3.23 | 0.572 | 5.000 | 1.14 | -1.9 | 4/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-SEIUSDT__1d` |
| BINANCE:SSVUSDT | SSV | 1372 | 0 |  |  |  | 0.072 | 0.00 | 0.0 | 2/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-SSVUSDT__1d` |
| BINANCE:WLFIUSDT | WLFI | 452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-WLFIUSDT__1d` |
| BINANCE:LISTAUSDT | LISTA | 890 | 0 |  |  |  | -0.768 | 0.00 | 0.0 | 1/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-LISTAUSDT__1d` |
| BINANCE:XLMUSDT | XLM | 3102 | 3 | 33.3 | 34.83 | 12.565 | -0.165 | 37.35 | -12.7 | 4/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-XLMUSDT__1d` |
| BINANCE:HEIUSDT | HEI | 652 | 1 | 0.0 | 0.00 | -0.645 | -1.016 | -0.64 | -0.6 | 1/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-HEIUSDT__1d` |
| BINANCE:HBARUSDT | HBAR | 2616 | 4 | 25.0 | 1.18 | 0.114 | 0.059 | 0.41 | -5.4 | 3/6 | iterate | `batch.e3180554c0c6.crypto-squeeze-breakout__BINANCE-HBARUSDT__1d` |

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
