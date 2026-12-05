---
type: backtest
strategy: "[[Crypto Capitulation Reversal]]"
symbols: [BINANCE Binance top 40]
timeframe: 4h
period: 2024-12-08 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 Crypto Capitulation Reversal BINANCE Binance top 40 intraday

**Pooled result: works on 13 of 21 stocks with trades (40 tested); pooled OOS expectancy +0.37R over 26 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/crypto-capitulation-reversal.yaml` · intraday mode (4h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe Binance top 40, 40 stocks · data from 2024-12-08 (Yahoo, dividend-adjusted) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 40 / 21 / 13 |
| Positive share of stocks with trades | 61.9% |
| Median OOS expectancy (R) | 0.329 |
| Pooled OOS trades | 26 |
| Pooled OOS expectancy (R) | 0.372 |
| Pooled OOS win rate | 57.7% |
| Pooled OOS profit factor (in R) | 2.00 |
| Average trade, % of the position (net) | 1.90 |
| Average winner, % of the position (net) | 5.90 |
| Trades reaching the 3% minimum | 42.3% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 26 | ❌ |
| min_profit_factor | 1.30 | 2.00 | ✅ |
| max_drawdown_pct | 25 | 5.40 | ✅ |
| min_expectancy_r | 0.15 | 0.37 | ✅ |
| min_oos_to_is_ratio | 0.50 | 8.09 | ✅ |
| must_survive_2x_costs | True | 0.03 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **10,783** (7.83%), max drawdown -2.5%, 22 trades taken, 3 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 4314 | 1 | 0.0 | 0.00 | -1.137 | -0.455 | -1.14 | -2.9 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-BTCUSDT__4h` |
| BINANCE:ETHUSDT | ETH | 4314 | 1 | 100.0 |  | 0.329 | -0.180 | 0.33 | -0.2 | 3/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-ETHUSDT__4h` |
| BINANCE:ZECUSDT | ZEC | 4314 | 0 |  |  |  | -0.223 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-ZECUSDT__4h` |
| BINANCE:SOLUSDT | SOL | 4314 | 0 |  |  |  | -0.369 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-SOLUSDT__4h` |
| BINANCE:XRPUSDT | XRP | 4314 | 0 |  |  |  | -0.117 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-XRPUSDT__4h` |
| BINANCE:BNBUSDT | BNB | 4314 | 1 | 0.0 | 0.00 | -1.165 | -0.252 | -1.17 | -2.4 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-BNBUSDT__4h` |
| BINANCE:NEARUSDT | NEAR | 4314 | 0 |  |  |  | -0.464 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-NEARUSDT__4h` |
| BINANCE:PORTALUSDT | PORTAL | 4314 | 1 | 100.0 |  | 1.440 | 0.189 | 1.44 | -1.4 | 5/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-PORTALUSDT__4h` |
| BINANCE:HYPEUSDT | HYPE | 382 | 2 | 100.0 |  | 1.206 |  | 2.43 | -0.4 | 4/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-HYPEUSDT__4h` |
| BINANCE:UNIUSDT | UNI | 4314 | 1 | 0.0 | 0.00 | -1.105 | 0.428 | -1.11 | -1.4 | 2/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-UNIUSDT__4h` |
| BINANCE:PEPEUSDT | PEPE | 4314 | 1 | 0.0 | 0.00 | -1.093 | -0.174 | -1.09 | -1.6 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-PEPEUSDT__4h` |
| BINANCE:TRXUSDT | TRX | 4314 | 0 |  |  |  | 0.516 | 0.00 | 0.0 | 2/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-TRXUSDT__4h` |
| BINANCE:DOGEUSDT | DOGE | 4314 | 0 |  |  |  | -0.036 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-DOGEUSDT__4h` |
| BINANCE:SUIUSDT | SUI | 4314 | 1 | 100.0 |  | 3.077 | 0.904 | 3.08 | -0.4 | 5/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-SUIUSDT__4h` |
| BINANCE:HAEDALUSDT | HAEDAL | 3327 | 0 |  |  |  | -0.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-HAEDALUSDT__4h` |
| BINANCE:LINKUSDT | LINK | 4314 | 1 | 100.0 |  | 0.583 | 0.086 | 0.58 | -0.5 | 5/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-LINKUSDT__4h` |
| BINANCE:MMTUSDT | MMT | 2325 | 1 | 100.0 |  | 2.421 |  | 2.42 | -0.5 | 4/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-MMTUSDT__4h` |
| BINANCE:ENAUSDT | ENA | 4314 | 1 | 100.0 |  | 1.105 | 0.316 | 1.10 | -0.6 | 5/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-ENAUSDT__4h` |
| BINANCE:LTCUSDT | LTC | 4314 | 0 |  |  |  | 0.070 | 0.00 | 0.0 | 2/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-LTCUSDT__4h` |
| BINANCE:ADAUSDT | ADA | 4314 | 1 | 0.0 | 0.00 | -1.045 | 0.009 | -1.05 | -1.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-ADAUSDT__4h` |
| BINANCE:INITUSDT | INIT | 3490 | 0 |  |  |  | -0.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-INITUSDT__4h` |
| BINANCE:FETUSDT | FET | 4314 | 1 | 100.0 |  | 0.130 | 0.417 | 0.13 | -0.8 | 3/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-FETUSDT__4h` |
| BINANCE:BLURUSDT | BLUR | 4314 | 1 | 0.0 | 0.00 | -1.107 | -0.408 | -1.11 | -1.1 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-BLURUSDT__4h` |
| BINANCE:TAOUSDT | TAO | 4314 | 2 | 50.0 | 6.48 | 0.347 | 0.667 | 0.69 | -0.3 | 5/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-TAOUSDT__4h` |
| BINANCE:WLDUSDT | WLD | 4314 | 0 |  |  |  | -0.016 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-WLDUSDT__4h` |
| BINANCE:AAVEUSDT | AAVE | 4314 | 0 |  |  |  | 0.046 | 0.00 | 0.0 | 2/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-AAVEUSDT__4h` |
| BINANCE:PUMPUSDT | PUMP | 2649 | 1 | 0.0 | 0.00 | -0.422 | -0.478 | -0.42 | -0.6 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-PUMPUSDT__4h` |
| BINANCE:INJUSDT | INJ | 4314 | 0 |  |  |  | 0.149 | 0.00 | 0.0 | 2/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-INJUSDT__4h` |
| BINANCE:BCHUSDT | BCH | 4314 | 0 |  |  |  | 0.504 | 0.00 | 0.0 | 2/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-BCHUSDT__4h` |
| BINANCE:ZROUSDT | ZRO | 4314 | 0 |  |  |  | 0.203 | 0.00 | 0.0 | 2/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-ZROUSDT__4h` |
| BINANCE:AVAXUSDT | AVAX | 4314 | 0 |  |  |  | -0.555 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-AVAXUSDT__4h` |
| BINANCE:CFGUSDT | CFG | 1533 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-CFGUSDT__4h` |
| BINANCE:SEIUSDT | SEI | 4314 | 0 |  |  |  | -0.147 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-SEIUSDT__4h` |
| BINANCE:SSVUSDT | SSV | 4314 | 2 | 0.0 | 0.00 | -1.097 | -0.430 | -2.18 | -2.6 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-SSVUSDT__4h` |
| BINANCE:WLFIUSDT | WLFI | 2709 | 2 | 100.0 |  | 1.275 | -0.344 | 2.56 | -0.1 | 4/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-WLFIUSDT__4h` |
| BINANCE:LISTAUSDT | LISTA | 4314 | 0 |  |  |  | -1.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-LISTAUSDT__4h` |
| BINANCE:XLMUSDT | XLM | 4314 | 1 | 100.0 |  | 0.264 | 0.115 | 0.26 | -0.7 | 5/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-XLMUSDT__4h` |
| BINANCE:GRAMUSDT | GRAM | 886 | 0 |  |  |  | -0.142 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-GRAMUSDT__4h` |
| BINANCE:HEIUSDT | HEI | 3910 | 2 | 50.0 | 6.89 | 0.860 | 0.451 | 1.71 | -0.6 | 5/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-HEIUSDT__4h` |
| BINANCE:HBARUSDT | HBAR | 4314 | 1 | 100.0 |  | 2.211 | 0.382 | 2.21 | -0.3 | 5/6 | iterate | `batch.99b414f19693.crypto-capitulation-reversal__BINANCE-HBARUSDT__4h` |

## Caveats

- **Survivorship bias.** Binance top 40 is today's list (config/universe/binance_top.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 40 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Spot bars stand in for perpetuals.** Costs: the spot taker fee each side, slippage 2 bps on BTC and ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze can charge them far more).
- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account.
- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that died or were delisted are missing from the past, which flatters longs and hurts shorts.
- **Bars**: 4h bars, 24/7 in UTC; the rule windows count bars.
- **Filter: none.** Every bar of every stock could trade, junk included.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
