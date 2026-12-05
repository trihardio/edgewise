---
type: backtest
strategy: "[[Crypto Flush Reclaim]]"
symbols: [BINANCE Binance top 40]
timeframe: 1h
period: 2024-12-08 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 Crypto Flush Reclaim BINANCE Binance top 40 intraday

**Pooled result: works on 11 of 28 stocks with trades (40 tested); pooled OOS expectancy -0.17R over 56 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `strategies/crypto-flush-reclaim.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe Binance top 40, 40 stocks · data from 2024-12-08 (Yahoo, dividend-adjusted) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 40 / 28 / 11 |
| Positive share of stocks with trades | 39.3% |
| Median OOS expectancy (R) | -0.271 |
| Pooled OOS trades | 56 |
| Pooled OOS expectancy (R) | -0.167 |
| Pooled OOS win rate | 50.0% |
| Pooled OOS profit factor (in R) | 0.55 |
| Average trade, % of the position (net) | -0.89 |
| Average winner, % of the position (net) | 4.67 |
| Trades reaching the 3% minimum | 21.4% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 2 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 56 | ❌ |
| min_profit_factor | 1.30 | 0.55 | ❌ |
| max_drawdown_pct | 25 | 11.80 | ✅ |
| min_expectancy_r | 0.15 | -0.17 | ❌ |
| min_oos_to_is_ratio | 0.50 | -0.60 | ❌ |
| must_survive_2x_costs | True | 0.13 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **9,098** (-9.02%), max drawdown -10.8%, 42 trades taken, 13 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:PORTALUSDT | 4 | 75.0 | 2.77 | 0.470 |
| BINANCE:HEIUSDT | 3 | 66.7 | 4.12 | 0.350 |
| BINANCE:ZROUSDT | 5 | 40.0 | 0.50 | -0.237 |
| BINANCE:ADAUSDT | 3 | 33.3 | 0.30 | -0.301 |
| BINANCE:MMTUSDT | 3 | 66.7 | 0.06 | -0.319 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:NEARUSDT | 3 | 33.3 | 0.13 | -0.513 |
| BINANCE:WLDUSDT | 5 | 20.0 | 0.08 | -0.403 |
| BINANCE:PUMPUSDT | 3 | 33.3 | 0.02 | -0.383 |
| BINANCE:FETUSDT | 3 | 33.3 | 0.12 | -0.364 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 17256 | 0 |  |  |  | 0.339 | 0.00 | 0.0 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-BTCUSDT__1h` |
| BINANCE:ETHUSDT | ETH | 17256 | 1 | 0.0 | 0.00 | -1.061 | 0.344 | -0.82 | -0.8 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-ETHUSDT__1h` |
| BINANCE:ZECUSDT | ZEC | 17256 | 2 | 100.0 |  | 0.814 | -0.291 | 1.63 | -0.5 | 4/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-ZECUSDT__1h` |
| BINANCE:SOLUSDT | SOL | 17256 | 1 | 0.0 | 0.00 | -1.100 | 0.516 | -0.71 | -0.8 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-SOLUSDT__1h` |
| BINANCE:XRPUSDT | XRP | 17256 | 0 |  |  |  | 0.578 | 0.00 | 0.0 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-XRPUSDT__1h` |
| BINANCE:BNBUSDT | BNB | 17256 | 0 |  |  |  | 0.432 | 0.00 | 0.0 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-BNBUSDT__1h` |
| BINANCE:NEARUSDT | NEAR | 17256 | 3 | 33.3 | 0.13 | -0.513 | -0.368 | -1.54 | -2.1 | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-NEARUSDT__1h` |
| BINANCE:PORTALUSDT | PORTAL | 17256 | 4 | 75.0 | 2.77 | 0.470 | 0.559 | 1.87 | -1.2 | 5/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-PORTALUSDT__1h` |
| BINANCE:HYPEUSDT | HYPE | 1525 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-HYPEUSDT__1h` |
| BINANCE:UNIUSDT | UNI | 17256 | 1 | 100.0 |  | 0.854 | 0.157 | 0.85 | -0.8 | 5/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-UNIUSDT__1h` |
| BINANCE:PEPEUSDT | PEPE | 17256 | 1 | 0.0 | 0.00 | -0.166 | 0.313 | -0.17 | -0.6 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-PEPEUSDT__1h` |
| BINANCE:TRXUSDT | TRX | 17256 | 0 |  |  |  | 0.344 | 0.00 | 0.0 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-TRXUSDT__1h` |
| BINANCE:DOGEUSDT | DOGE | 17256 | 1 | 100.0 |  | 0.160 | 0.474 | 0.16 | -0.3 | 4/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-DOGEUSDT__1h` |
| BINANCE:SUIUSDT | SUI | 17256 | 1 | 100.0 |  | 0.312 | 0.323 | 0.31 | -0.3 | 5/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-SUIUSDT__1h` |
| BINANCE:HAEDALUSDT | HAEDAL | 13305 | 0 |  |  |  | -0.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-HAEDALUSDT__1h` |
| BINANCE:LINKUSDT | LINK | 17256 | 0 |  |  |  | 0.541 | 0.00 | 0.0 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-LINKUSDT__1h` |
| BINANCE:MMTUSDT | MMT | 9300 | 3 | 66.7 | 0.06 | -0.319 | 0.468 | -0.96 | -1.4 | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-MMTUSDT__1h` |
| BINANCE:ENAUSDT | ENA | 17256 | 2 | 100.0 |  | 0.303 | 0.141 | 0.61 | -0.5 | 5/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-ENAUSDT__1h` |
| BINANCE:LTCUSDT | LTC | 17256 | 1 | 100.0 |  | 0.050 | 0.313 | 0.05 | -0.4 | 3/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-LTCUSDT__1h` |
| BINANCE:ADAUSDT | ADA | 17256 | 3 | 33.3 | 0.30 | -0.301 | 0.420 | -0.90 | -1.3 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-ADAUSDT__1h` |
| BINANCE:INITUSDT | INIT | 13957 | 1 | 0.0 | 0.00 | -1.056 | -0.412 | -1.06 | -1.3 | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-INITUSDT__1h` |
| BINANCE:FETUSDT | FET | 17256 | 3 | 33.3 | 0.12 | -0.364 | 0.619 | -1.09 | -1.6 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-FETUSDT__1h` |
| BINANCE:BLURUSDT | BLUR | 17256 | 1 | 0.0 | 0.00 | -0.372 | 0.088 | -0.37 | -0.8 | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-BLURUSDT__1h` |
| BINANCE:TAOUSDT | TAO | 17256 | 2 | 50.0 | 0.11 | -0.466 | 0.005 | -0.93 | -1.5 | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-TAOUSDT__1h` |
| BINANCE:WLDUSDT | WLD | 17256 | 5 | 20.0 | 0.08 | -0.403 | 0.418 | -2.01 | -2.8 | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-WLDUSDT__1h` |
| BINANCE:AAVEUSDT | AAVE | 17256 | 0 |  |  |  | 0.153 | 0.00 | 0.0 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-AAVEUSDT__1h` |
| BINANCE:PUMPUSDT | PUMP | 10596 | 3 | 33.3 | 0.02 | -0.383 | 0.443 | -1.15 | -2.0 | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-PUMPUSDT__1h` |
| BINANCE:INJUSDT | INJ | 17256 | 1 | 100.0 |  | 0.013 | 0.546 | 0.01 | -0.5 | 3/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-INJUSDT__1h` |
| BINANCE:BCHUSDT | BCH | 17256 | 1 | 0.0 | 0.00 | -1.036 | 0.515 | -1.04 | -1.0 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-BCHUSDT__1h` |
| BINANCE:ZROUSDT | ZRO | 17256 | 5 | 40.0 | 0.50 | -0.237 | 0.468 | -1.19 | -2.3 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-ZROUSDT__1h` |
| BINANCE:AVAXUSDT | AVAX | 17256 | 1 | 100.0 |  | 0.238 | 0.610 | 0.24 | -0.3 | 4/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-AVAXUSDT__1h` |
| BINANCE:CFGUSDT | CFG | 6131 | 2 | 100.0 |  | 0.158 | -1.030 | 0.32 | -0.3 | 3/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-CFGUSDT__1h` |
| BINANCE:SEIUSDT | SEI | 17256 | 1 | 0.0 | 0.00 | -0.376 | 0.119 | -0.38 | -0.8 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-SEIUSDT__1h` |
| BINANCE:SSVUSDT | SSV | 17256 | 2 | 50.0 | 0.53 | -0.242 | 0.359 | -0.49 | -1.5 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-SSVUSDT__1h` |
| BINANCE:WLFIUSDT | WLFI | 10835 | 0 |  |  |  | -0.337 | 0.00 | 0.0 | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-WLFIUSDT__1h` |
| BINANCE:LISTAUSDT | LISTA | 17256 | 1 | 0.0 | 0.00 | -1.055 | 0.348 | -1.05 | -1.1 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-LISTAUSDT__1h` |
| BINANCE:XLMUSDT | XLM | 17256 | 0 |  |  |  | 0.557 | 0.00 | 0.0 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-XLMUSDT__1h` |
| BINANCE:GRAMUSDT | GRAM | 3544 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-GRAMUSDT__1h` |
| BINANCE:HEIUSDT | HEI | 15640 | 3 | 66.7 | 4.12 | 0.350 | 0.380 | 1.05 | -0.9 | 5/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-HEIUSDT__1h` |
| BINANCE:HBARUSDT | HBAR | 17256 | 0 |  |  |  | 0.315 | 0.00 | 0.0 | 2/6 | iterate | `batch.5827de9f848d.crypto-flush-reclaim__BINANCE-HBARUSDT__1h` |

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
