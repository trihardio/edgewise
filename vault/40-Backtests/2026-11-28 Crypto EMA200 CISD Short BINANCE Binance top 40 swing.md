---
type: backtest
strategy: "[[Crypto EMA200 CISD Short]]"
symbols: [BINANCE Binance top 40]
timeframe: 4h
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-28
---
# 2026-11-28 Crypto EMA200 CISD Short BINANCE Binance top 40 swing

**Pooled result: works on 3 of 13 coins with trades (40 tested); pooled OOS expectancy -0.44R over 17 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `strategies/crypto-ema200-cisd-short.yaml` · swing mode (4h bars, holding capped at min(strategy's own time stop, 126 days (coins trade every day)); from 105 days it exits on the first close in profit) · universe Binance top 40, 40 coins · data from 2018-01-01 (the exchange public candles, funding charged) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 40 / 13 / 3 |
| Positive share of stocks with trades | 23.1% |
| Median OOS expectancy (R) | -1.071 |
| Pooled OOS trades | 17 |
| Pooled OOS expectancy (R) | -0.437 |
| Pooled OOS win rate | 29.4% |
| Pooled OOS profit factor (in R) | 0.43 |
| Average trade, % of the position (net) | -3.65 |
| Average winner, % of the position (net) | 4.86 |
| Trades reaching the 10% minimum | 5.9% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 17 | ❌ |
| min_profit_factor | 1.30 | 0.43 | ❌ |
| max_drawdown_pct | 25 | 7.30 | ✅ |
| min_expectancy_r | 0.15 | -0.44 | ❌ |
| min_oos_to_is_ratio | 0.50 | -1.03 | ❌ |
| must_survive_2x_costs | True | -0.04 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **9,288** (-7.12%), max drawdown -7.1%, 17 trades taken, 0 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT | BTC | 19507 | 2 | 100.0 |  | 1.599 | 2.935 | 2.44 | -1.1 | 5/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-BTCUSDT__4h` |
| BINANCE:ETHUSDT | ETH | 19507 | 1 | 0.0 | 0.00 | -1.109 | 2.267 | -1.11 | -2.1 | 2/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-ETHUSDT__4h` |
| BINANCE:ZECUSDT | ZEC | 16854 | 1 | 0.0 | 0.00 | -1.030 | -1.068 | -1.03 | -1.3 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-ZECUSDT__4h` |
| BINANCE:SOLUSDT | SOL | 13804 | 1 | 0.0 | 0.00 | -1.105 | -1.049 | -0.82 | -0.8 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-SOLUSDT__4h` |
| BINANCE:XRPUSDT | XRP | 18774 | 1 | 100.0 |  | 1.558 | 0.908 | 1.15 | -0.9 | 5/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-XRPUSDT__4h` |
| BINANCE:BNBUSDT | BNB | 19507 | 1 | 100.0 |  | 0.048 | -1.067 | 0.04 | -0.6 | 2/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-BNBUSDT__4h` |
| BINANCE:NEARUSDT | NEAR | 13420 | 0 |  |  |  | 0.249 | 0.00 | 0.0 | 2/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-NEARUSDT__4h` |
| BINANCE:PORTALUSDT | PORTAL | 6021 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-PORTALUSDT__4h` |
| BINANCE:HYPEUSDT | HYPE | 393 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-HYPEUSDT__4h` |
| BINANCE:UNIUSDT | UNI | 13583 | 2 | 50.0 | 0.66 | -0.170 | -1.052 | -0.35 | -1.9 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-UNIUSDT__4h` |
| BINANCE:PEPEUSDT | PEPE | 7819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-PEPEUSDT__4h` |
| BINANCE:TRXUSDT | TRX | 18546 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-TRXUSDT__4h` |
| BINANCE:DOGEUSDT | DOGE | 16218 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-DOGEUSDT__4h` |
| BINANCE:SUIUSDT | SUI | 7832 | 2 | 0.0 | 0.00 | -1.086 |  | -1.77 | -1.9 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-SUIUSDT__4h` |
| BINANCE:HAEDALUSDT | HAEDAL | 3338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-HAEDALUSDT__4h` |
| BINANCE:LINKUSDT | LINK | 17236 | 0 |  |  |  | -0.298 | 0.00 | 0.0 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-LINKUSDT__4h` |
| BINANCE:MMTUSDT | MMT | 2336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-MMTUSDT__4h` |
| BINANCE:ENAUSDT | ENA | 5823 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-ENAUSDT__4h` |
| BINANCE:LTCUSDT | LTC | 19507 | 1 | 0.0 | 0.00 | -1.073 | -1.090 | -1.07 | -3.2 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-LTCUSDT__4h` |
| BINANCE:ADAUSDT | ADA | 18877 | 2 | 0.0 | 0.00 | -1.108 |  | -1.80 | -2.1 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-ADAUSDT__4h` |
| BINANCE:INITUSDT | INIT | 3501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-INITUSDT__4h` |
| BINANCE:FETUSDT | FET | 16978 | 1 | 0.0 | 0.00 | -1.034 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-FETUSDT__4h` |
| BINANCE:BLURUSDT | BLUR | 6603 | 0 |  |  |  | 2.962 | 0.00 | 0.0 | 2/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-BLURUSDT__4h` |
| BINANCE:TAOUSDT | TAO | 5768 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-TAOUSDT__4h` |
| BINANCE:WLDUSDT | WLD | 7341 | 0 |  |  |  | 2.988 | 0.00 | 0.0 | 2/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-WLDUSDT__4h` |
| BINANCE:AAVEUSDT | AAVE | 13415 | 1 | 0.0 | 0.00 | -1.071 |  | -1.07 | -1.6 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-AAVEUSDT__4h` |
| BINANCE:PUMPUSDT | PUMP | 2660 | 0 |  |  |  | -1.053 | 0.00 | 0.0 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-PUMPUSDT__4h` |
| BINANCE:INJUSDT | INJ | 13378 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-INJUSDT__4h` |
| BINANCE:BCHUSDT | BCH | 15344 | 0 |  |  |  | 1.443 | 0.00 | 0.0 | 2/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-BCHUSDT__4h` |
| BINANCE:ZROUSDT | ZRO | 5348 | 0 |  |  |  | 1.473 | 0.00 | 0.0 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-ZROUSDT__4h` |
| BINANCE:AVAXUSDT | AVAX | 13552 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-AVAXUSDT__4h` |
| BINANCE:CFGUSDT | CFG | 1544 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-CFGUSDT__4h` |
| BINANCE:SEIUSDT | SEI | 7208 | 0 |  |  |  | -1.081 | 0.00 | 0.0 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-SEIUSDT__4h` |
| BINANCE:SSVUSDT | SSV | 8241 | 0 |  |  |  | 2.976 | 0.00 | 0.0 | 2/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-SSVUSDT__4h` |
| BINANCE:WLFIUSDT | WLFI | 2720 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-WLFIUSDT__4h` |
| BINANCE:LISTAUSDT | LISTA | 5349 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-LISTAUSDT__4h` |
| BINANCE:XLMUSDT | XLM | 18612 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-XLMUSDT__4h` |
| BINANCE:GRAMUSDT | GRAM | 897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-GRAMUSDT__4h` |
| BINANCE:HEIUSDT | HEI | 3921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-HEIUSDT__4h` |
| BINANCE:HBARUSDT | HBAR | 15705 | 1 | 0.0 | 0.00 | -1.081 | 0.228 | -0.86 | -0.9 | 1/6 | iterate | `batch.136230e9a330.crypto-ema200-cisd-short__BINANCE-HBARUSDT__4h` |

## Caveats

- **Survivorship bias.** Binance top 40 is today's list (config/universe/binance_top.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 40 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Spot bars stand in for perpetuals.** Costs: the spot taker fee each side, slippage 2 bps on BTC and ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze can charge them far more).
- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account.
- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that died or were delisted are missing from the past, which flatters longs and hurts shorts.
- **Bars**: 4h bars, 24/7 in UTC; the rule windows count bars.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.crypto` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
