---
type: backtest
strategy: "[[Crypto Capitulation Reversal v2]]"
symbols: [BINANCE Binance top 40]
timeframe: 4h
period: 2024-12-08 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 Crypto Capitulation Reversal v2 BINANCE Binance top 40 intraday

**Pooled result: works on 17 of 21 stocks with trades (40 tested); pooled OOS expectancy +0.14R over 32 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/crypto-capitulation-reversal-v2.yaml` · intraday mode (4h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe Binance top 40, 40 stocks · data from 2024-12-08 (Yahoo, dividend-adjusted) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 40 / 21 / 17 |
| Positive share of stocks with trades | 81.0% |
| Median OOS expectancy (R) | 0.092 |
| Pooled OOS trades | 32 |
| Pooled OOS expectancy (R) | 0.138 |
| Pooled OOS win rate | 68.8% |
| Pooled OOS profit factor (in R) | 3.85 |
| Average trade, % of the position (net) | 2.02 |
| Average winner, % of the position (net) | 4.10 |
| Trades reaching the 3% minimum | 43.8% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 4 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 32 | ❌ |
| min_profit_factor | 1.30 | 3.85 | ✅ |
| max_drawdown_pct | 25 | 0.80 | ✅ |
| min_expectancy_r | 0.15 | 0.14 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.58 | ✅ |
| must_survive_2x_costs | True | 0.20 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **10,225** (2.25%), max drawdown -1.0%, 23 trades taken, 9 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:NEARUSDT | 3 | 100.0 |  | 0.371 |
| BINANCE:WLDUSDT | 4 | 75.0 | 5.01 | 0.131 |
| BINANCE:ENAUSDT | 3 | 33.3 | 1.35 | 0.028 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 4314 | 0 |  |  |  | 1.015 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-BTCUSDT__4h` |
| BINANCE:ETHUSDT | ETH | 4314 | 0 |  |  |  | 0.136 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-ETHUSDT__4h` |
| BINANCE:ZECUSDT | ZEC | 4314 | 1 | 100.0 |  | 0.122 | 0.102 | 0.12 | -0.7 | 4/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-ZECUSDT__4h` |
| BINANCE:SOLUSDT | SOL | 4314 | 0 |  |  |  | 0.215 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-SOLUSDT__4h` |
| BINANCE:XRPUSDT | XRP | 4314 | 0 |  |  |  | 0.233 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-XRPUSDT__4h` |
| BINANCE:BNBUSDT | BNB | 4314 | 0 |  |  |  | 0.419 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-BNBUSDT__4h` |
| BINANCE:NEARUSDT | NEAR | 4314 | 3 | 100.0 |  | 0.371 | 0.086 | 1.12 | -0.6 | 5/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-NEARUSDT__4h` |
| BINANCE:PORTALUSDT | PORTAL | 4314 | 0 |  |  |  | 0.266 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-PORTALUSDT__4h` |
| BINANCE:HYPEUSDT | HYPE | 382 | 1 | 100.0 |  | 0.673 |  | 0.67 | -0.1 | 4/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-HYPEUSDT__4h` |
| BINANCE:UNIUSDT | UNI | 4314 | 2 | 50.0 | 14.78 | 0.248 | 0.232 | 0.50 | -0.3 | 5/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-UNIUSDT__4h` |
| BINANCE:PEPEUSDT | PEPE | 4314 | 0 |  |  |  | 0.236 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-PEPEUSDT__4h` |
| BINANCE:TRXUSDT | TRX | 4314 | 0 |  |  |  | 0.686 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-TRXUSDT__4h` |
| BINANCE:DOGEUSDT | DOGE | 4314 | 0 |  |  |  | 0.223 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-DOGEUSDT__4h` |
| BINANCE:SUIUSDT | SUI | 4314 | 1 | 100.0 |  | 0.529 | 0.400 | 0.53 | -0.1 | 5/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-SUIUSDT__4h` |
| BINANCE:HAEDALUSDT | HAEDAL | 3327 | 1 | 0.0 | 0.00 | -0.445 | 0.056 | -0.44 | -0.5 | 1/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-HAEDALUSDT__4h` |
| BINANCE:LINKUSDT | LINK | 4314 | 0 |  |  |  | 0.232 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-LINKUSDT__4h` |
| BINANCE:MMTUSDT | MMT | 2325 | 1 | 100.0 |  | 0.611 | 1.069 | 0.61 | -0.3 | 5/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-MMTUSDT__4h` |
| BINANCE:ENAUSDT | ENA | 4314 | 3 | 33.3 | 1.35 | 0.028 | 0.512 | 0.08 | -0.4 | 3/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-ENAUSDT__4h` |
| BINANCE:LTCUSDT | LTC | 4314 | 0 |  |  |  | 0.131 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-LTCUSDT__4h` |
| BINANCE:ADAUSDT | ADA | 4314 | 1 | 100.0 |  | 0.267 | 0.275 | 0.27 | -0.2 | 5/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-ADAUSDT__4h` |
| BINANCE:INITUSDT | INIT | 3490 | 0 |  |  |  | 0.240 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-INITUSDT__4h` |
| BINANCE:FETUSDT | FET | 4314 | 2 | 50.0 | 2.63 | 0.077 | 0.102 | 0.15 | -0.3 | 4/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-FETUSDT__4h` |
| BINANCE:BLURUSDT | BLUR | 4314 | 1 | 100.0 |  | 0.004 | 0.137 | 0.00 | -0.2 | 3/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-BLURUSDT__4h` |
| BINANCE:TAOUSDT | TAO | 4314 | 1 | 100.0 |  | 0.293 | 0.465 | 0.29 | -0.2 | 5/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-TAOUSDT__4h` |
| BINANCE:WLDUSDT | WLD | 4314 | 4 | 75.0 | 5.01 | 0.131 | 0.236 | 0.52 | -0.7 | 4/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-WLDUSDT__4h` |
| BINANCE:AAVEUSDT | AAVE | 4314 | 1 | 100.0 |  | 0.049 | 0.246 | 0.05 | -0.2 | 3/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-AAVEUSDT__4h` |
| BINANCE:PUMPUSDT | PUMP | 2649 | 2 | 50.0 | 3.69 | 0.131 | 0.020 | 0.26 | -0.3 | 4/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-PUMPUSDT__4h` |
| BINANCE:INJUSDT | INJ | 4314 | 1 | 0.0 | 0.00 | -0.239 | 0.199 | -0.24 | -0.4 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-INJUSDT__4h` |
| BINANCE:BCHUSDT | BCH | 4314 | 1 | 0.0 | 0.00 | -0.259 | 0.680 | -0.26 | -0.4 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-BCHUSDT__4h` |
| BINANCE:ZROUSDT | ZRO | 4314 | 2 | 100.0 |  | 0.040 | 0.092 | 0.08 | -0.5 | 3/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-ZROUSDT__4h` |
| BINANCE:AVAXUSDT | AVAX | 4314 | 1 | 0.0 | 0.00 | -0.016 | 0.274 | -0.02 | -0.2 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-AVAXUSDT__4h` |
| BINANCE:CFGUSDT | CFG | 1533 | 1 | 100.0 |  | 0.039 |  | 0.04 | -0.2 | 3/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-CFGUSDT__4h` |
| BINANCE:SEIUSDT | SEI | 4314 | 0 |  |  |  | 0.157 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-SEIUSDT__4h` |
| BINANCE:SSVUSDT | SSV | 4314 | 0 |  |  |  | -0.137 | 0.00 | 0.0 | 1/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-SSVUSDT__4h` |
| BINANCE:WLFIUSDT | WLFI | 2709 | 0 |  |  |  | 0.053 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-WLFIUSDT__4h` |
| BINANCE:LISTAUSDT | LISTA | 4314 | 1 | 100.0 |  | 0.092 | 0.161 | 0.09 | -0.1 | 4/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-LISTAUSDT__4h` |
| BINANCE:XLMUSDT | XLM | 4314 | 0 |  |  |  | 0.311 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-XLMUSDT__4h` |
| BINANCE:GRAMUSDT | GRAM | 886 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-GRAMUSDT__4h` |
| BINANCE:HEIUSDT | HEI | 3910 | 0 |  |  |  | 0.326 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-HEIUSDT__4h` |
| BINANCE:HBARUSDT | HBAR | 4314 | 0 |  |  |  | 0.530 | 0.00 | 0.0 | 2/6 | iterate | `batch.8f3bccc0110c.crypto-capitulation-reversal-v2__BINANCE-HBARUSDT__4h` |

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
