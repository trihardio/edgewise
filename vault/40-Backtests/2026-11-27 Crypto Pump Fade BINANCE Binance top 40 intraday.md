---
type: backtest
strategy: "[[Crypto Pump Fade]]"
symbols: [BINANCE Binance top 40]
timeframe: 1h
period: 2024-12-08 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 Crypto Pump Fade BINANCE Binance top 40 intraday

**Pooled result: works on 10 of 17 stocks with trades (40 tested); pooled OOS expectancy -0.04R over 41 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `strategies/crypto-pump-fade.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe Binance top 40, 40 stocks · data from 2024-12-08 (Yahoo, dividend-adjusted) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 40 / 17 / 10 |
| Positive share of stocks with trades | 58.8% |
| Median OOS expectancy (R) | 0.038 |
| Pooled OOS trades | 41 |
| Pooled OOS expectancy (R) | -0.038 |
| Pooled OOS win rate | 51.2% |
| Pooled OOS profit factor (in R) | 0.92 |
| Average trade, % of the position (net) | -0.86 |
| Average winner, % of the position (net) | 10.63 |
| Trades reaching the 3% minimum | 39.0% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 41 | ❌ |
| min_profit_factor | 1.30 | 0.92 | ❌ |
| max_drawdown_pct | 25 | 5.90 | ✅ |
| min_expectancy_r | 0.15 | -0.04 | ❌ |
| min_oos_to_is_ratio | 0.50 | -0.57 | ❌ |
| must_survive_2x_costs | True | -0.00 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **9,920** (-0.80%), max drawdown -5.9%, 40 trades taken, 0 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:BLURUSDT | 4 | 75.0 | 1.88 | 0.228 |
| BINANCE:INITUSDT | 6 | 50.0 | 1.22 | 0.121 |
| BINANCE:HEIUSDT | 8 | 62.5 | 1.30 | 0.120 |
| BINANCE:PORTALUSDT | 8 | 37.5 | 0.99 | 0.001 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 17256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-BTCUSDT__1h` |
| BINANCE:ETHUSDT | ETH | 17256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-ETHUSDT__1h` |
| BINANCE:ZECUSDT | ZEC | 17256 | 1 | 100.0 |  | 0.077 | -0.543 | 0.08 | -0.7 | 2/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-ZECUSDT__1h` |
| BINANCE:SOLUSDT | SOL | 17256 | 0 |  |  |  | -0.060 | 0.00 | 0.0 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-SOLUSDT__1h` |
| BINANCE:XRPUSDT | XRP | 17256 | 0 |  |  |  | -0.182 | 0.00 | 0.0 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-XRPUSDT__1h` |
| BINANCE:BNBUSDT | BNB | 17256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-BNBUSDT__1h` |
| BINANCE:NEARUSDT | NEAR | 17256 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-NEARUSDT__1h` |
| BINANCE:PORTALUSDT | PORTAL | 17256 | 8 | 37.5 | 0.99 | 0.001 | 0.326 | -0.05 | -3.5 | 2/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-PORTALUSDT__1h` |
| BINANCE:HYPEUSDT | HYPE | 1525 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-HYPEUSDT__1h` |
| BINANCE:UNIUSDT | UNI | 17256 | 1 | 0.0 | 0.00 | -1.040 | -0.220 | -1.04 | -1.9 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-UNIUSDT__1h` |
| BINANCE:PEPEUSDT | PEPE | 17256 | 1 | 0.0 | 0.00 | -1.043 | -0.526 | -1.04 | -1.0 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-PEPEUSDT__1h` |
| BINANCE:TRXUSDT | TRX | 17256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-TRXUSDT__1h` |
| BINANCE:DOGEUSDT | DOGE | 17256 | 0 |  |  |  | 0.279 | 0.00 | 0.0 | 2/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-DOGEUSDT__1h` |
| BINANCE:SUIUSDT | SUI | 17256 | 0 |  |  |  | 0.762 | 0.00 | 0.0 | 2/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-SUIUSDT__1h` |
| BINANCE:HAEDALUSDT | HAEDAL | 13305 | 1 | 100.0 |  | 0.114 | 0.710 | 0.11 | -1.0 | 3/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-HAEDALUSDT__1h` |
| BINANCE:LINKUSDT | LINK | 17256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-LINKUSDT__1h` |
| BINANCE:MMTUSDT | MMT | 9300 | 2 | 0.0 | 0.00 | -1.025 | 0.534 | -2.04 | -2.0 | 2/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-MMTUSDT__1h` |
| BINANCE:ENAUSDT | ENA | 17256 | 1 | 100.0 |  | 1.516 | -0.364 | 1.52 | -0.5 | 4/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-ENAUSDT__1h` |
| BINANCE:LTCUSDT | LTC | 17256 | 0 |  |  |  | 0.415 | 0.00 | 0.0 | 2/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-LTCUSDT__1h` |
| BINANCE:ADAUSDT | ADA | 17256 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-ADAUSDT__1h` |
| BINANCE:INITUSDT | INIT | 13957 | 6 | 50.0 | 1.22 | 0.121 | -0.461 | 0.68 | -2.8 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-INITUSDT__1h` |
| BINANCE:FETUSDT | FET | 17256 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-FETUSDT__1h` |
| BINANCE:BLURUSDT | BLUR | 17256 | 4 | 75.0 | 1.88 | 0.228 | 0.469 | 0.90 | -1.3 | 4/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-BLURUSDT__1h` |
| BINANCE:TAOUSDT | TAO | 17256 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-TAOUSDT__1h` |
| BINANCE:WLDUSDT | WLD | 17256 | 1 | 100.0 |  | 0.819 | -0.779 | 0.82 | -0.4 | 3/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-WLDUSDT__1h` |
| BINANCE:AAVEUSDT | AAVE | 17256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-AAVEUSDT__1h` |
| BINANCE:PUMPUSDT | PUMP | 10596 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-PUMPUSDT__1h` |
| BINANCE:INJUSDT | INJ | 17256 | 0 |  |  |  | 0.809 | 0.00 | 0.0 | 2/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-INJUSDT__1h` |
| BINANCE:BCHUSDT | BCH | 17256 | 1 | 0.0 | 0.00 | -1.042 | 1.958 | -1.04 | -1.0 | 2/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-BCHUSDT__1h` |
| BINANCE:ZROUSDT | ZRO | 17256 | 1 | 100.0 |  | 0.038 | -1.035 | 0.04 | -0.7 | 2/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-ZROUSDT__1h` |
| BINANCE:AVAXUSDT | AVAX | 17256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-AVAXUSDT__1h` |
| BINANCE:CFGUSDT | CFG | 6131 | 1 | 100.0 |  | 0.818 | 0.628 | 0.82 | -0.3 | 5/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-CFGUSDT__1h` |
| BINANCE:SEIUSDT | SEI | 17256 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-SEIUSDT__1h` |
| BINANCE:SSVUSDT | SSV | 17256 | 2 | 50.0 | 0.67 | -0.167 | 0.178 | -0.34 | -1.1 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-SSVUSDT__1h` |
| BINANCE:WLFIUSDT | WLFI | 10835 | 0 |  |  |  | 0.580 | 0.00 | 0.0 | 2/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-WLFIUSDT__1h` |
| BINANCE:LISTAUSDT | LISTA | 17256 | 0 |  |  |  | -0.226 | 0.00 | 0.0 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-LISTAUSDT__1h` |
| BINANCE:XLMUSDT | XLM | 17256 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.1 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-XLMUSDT__1h` |
| BINANCE:GRAMUSDT | GRAM | 3544 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-GRAMUSDT__1h` |
| BINANCE:HEIUSDT | HEI | 15640 | 8 | 62.5 | 1.30 | 0.120 | 0.092 | 0.93 | -2.9 | 4/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-HEIUSDT__1h` |
| BINANCE:HBARUSDT | HBAR | 17256 | 1 | 0.0 | 0.00 | -1.024 | 0.377 | -1.02 | -1.0 | 1/6 | iterate | `batch.3ffb4c9d394f.crypto-pump-fade__BINANCE-HBARUSDT__1h` |

## Caveats

- **Survivorship bias.** Binance top 40 is today's list (config/universe/binance_top.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 40 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Spot bars stand in for perpetuals.** Costs: the spot taker fee each side, slippage 2 bps on BTC and ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze can charge them far more).
- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account.
- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that died or were delisted are missing from the past, which flatters longs and hurts shorts.
- **Bars**: 1h bars, 24/7 in UTC; the rule windows count bars.
- **Filter: none.** Every bar of every stock could trade, junk included.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
