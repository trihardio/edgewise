---
type: backtest
strategy: "[[Crypto Crash Rebound v3 (round 6 F1)]]"
symbols: [BINANCE All Binance perps]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-12-04
---
# 2026-12-04 Crypto Crash Rebound v3 (round 6 F1) BINANCE All Binance perps swing

**Pooled result: works on 73 of 113 coins with trades (482 tested); pooled OOS expectancy +0.07R over 135 trades: positive but below the gates (needs 0.15R and profit factor 1.3)**

Spec `scripts/research/crypto_round6/finalists/rebound-1.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 days (coins trade every day)); from 105 days it exits on the first close in profit) · universe All Binance perps, 496 coins · data from 2018-01-01 (the exchange public candles, funding charged) · costs: buy 0.05% / sell 0.05% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 482 / 113 / 73 |
| Positive share of stocks with trades | 64.6% |
| Median OOS expectancy (R) | 0.203 |
| Pooled OOS trades | 135 |
| Pooled OOS expectancy (R) | 0.071 |
| Pooled OOS win rate | 66.7% |
| Pooled OOS profit factor (in R) | 1.34 |
| Average trade, % of the position (net) | 6.15 |
| Average winner, % of the position (net) | 17.65 |
| Trades reaching the 10% minimum | 63.0% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 4 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 135 | ✅ |
| min_profit_factor | 1.30 | 1.34 | ✅ |
| max_drawdown_pct | 25 | 8.50 | ✅ |
| min_expectancy_r | 0.15 | 0.07 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.34 | ❌ |
| must_survive_2x_costs | True | 0.17 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **10,170** (1.70%), max drawdown -5.4%, 74 trades taken, 61 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:LABUSDT.P | 3 | 100.0 |  | 0.236 |
| BINANCE:ZILUSDT.P | 3 | 66.7 | 1.18 | 0.066 |
| BINANCE:KAVAUSDT.P | 4 | 50.0 | 0.91 | -0.023 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT.P | BTC | 2645 | 0 |  |  |  | -1.005 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BTCUSDT.P__1d` |
| BINANCE:ETHUSDT.P | ETH | 2565 | 0 |  |  |  | -0.087 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ETHUSDT.P__1d` |
| BINANCE:ZECUSDT.P | ZEC | 2495 | 1 | 100.0 |  | 0.963 | -0.246 | 0.96 | 0.0 | 3/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZECUSDT.P__1d` |
| BINANCE:SOLUSDT.P | SOL | 2273 | 0 |  |  |  | 0.211 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SOLUSDT.P__1d` |
| BINANCE:PORTALUSDT.P | PORTAL | 1010 | 0 |  |  |  | 0.559 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PORTALUSDT.P__1d` |
| BINANCE:XRPUSDT.P | XRP | 2525 | 1 | 100.0 |  | 0.800 | -0.050 | 0.80 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XRPUSDT.P__1d` |
| BINANCE:HYPEUSDT.P | HYPE | 554 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HYPEUSDT.P__1d` |
| BINANCE:WLFIUSDT.P | WLFI | 469 | 1 | 0.0 | 0.00 | -1.009 | 0.050 | -1.01 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-WLFIUSDT.P__1d` |
| BINANCE:EVAAUSDT.P | EVAA | 428 | 1 | 0.0 | 0.00 | -0.552 |  | -0.55 | -0.8 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-EVAAUSDT.P__1d` |
| BINANCE:NEARUSDT.P | NEAR | 2242 | 0 |  |  |  | -0.381 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NEARUSDT.P__1d` |
| BINANCE:1000PEPEUSDT.P | PEPE | 1310 | 0 |  |  |  | -0.102 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000PEPEUSDT.P__1d` |
| BINANCE:DOGEUSDT.P | DOGE | 2339 | 0 |  |  |  | 0.559 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DOGEUSDT.P__1d` |
| BINANCE:BNBUSDT.P | BNB | 2490 | 0 |  |  |  | -0.517 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BNBUSDT.P__1d` |
| BINANCE:TRUMPUSDT.P | TRUMP | 686 | 0 |  |  |  | 0.159 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TRUMPUSDT.P__1d` |
| BINANCE:BULLAUSDT.P | BULLA | 519 | 0 |  |  |  | 0.922 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BULLAUSDT.P__1d` |
| BINANCE:XMRUSDT.P | XMR | 2497 | 0 |  |  |  | 0.308 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XMRUSDT.P__1d` |
| BINANCE:PIEVERSEUSDT.P | PIEVERSE | 386 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PIEVERSEUSDT.P__1d` |
| BINANCE:MMTUSDT.P | MMT | 396 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MMTUSDT.P__1d` |
| BINANCE:INITUSDT.P | INIT | 598 | 0 |  |  |  | -0.118 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-INITUSDT.P__1d` |
| BINANCE:TAGUSDT.P | TAG | 498 | 1 | 100.0 |  | 0.644 | 0.418 | 0.64 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TAGUSDT.P__1d` |
| BINANCE:ENAUSDT.P | ENA | 977 | 0 |  |  |  | -0.051 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ENAUSDT.P__1d` |
| BINANCE:CFGUSDT.P | CFG | 264 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CFGUSDT.P__1d` |
| BINANCE:UNIUSDT.P | UNI | 2269 | 1 | 0.0 | 0.00 | -0.190 | 0.500 | -0.19 | -1.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-UNIUSDT.P__1d` |
| BINANCE:AKEUSDT.P | AKE | 435 | 0 |  |  |  | 0.171 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AKEUSDT.P__1d` |
| BINANCE:LINKUSDT.P | LINK | 2514 | 0 |  |  |  | 0.164 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LINKUSDT.P__1d` |
| BINANCE:SSVUSDT.P | SSV | 1380 | 0 |  |  |  | -0.110 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SSVUSDT.P__1d` |
| BINANCE:BLURUSDT.P | BLUR | 1317 | 2 | 0.0 | 0.00 | -1.015 | 0.045 | -2.02 | -2.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BLURUSDT.P__1d` |
| BINANCE:SUIUSDT.P | SUI | 1312 | 0 |  |  |  | 0.493 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SUIUSDT.P__1d` |
| BINANCE:ADAUSDT.P | ADA | 2500 | 1 | 100.0 |  | 0.902 | 0.716 | 0.90 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ADAUSDT.P__1d` |
| BINANCE:ACEUSDT.P | ACE | 1083 | 0 |  |  |  | 0.517 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ACEUSDT.P__1d` |
| BINANCE:BLESSUSDT.P | BLESS | 438 | 0 |  |  |  | 0.956 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BLESSUSDT.P__1d` |
| BINANCE:THEUSDT.P | THE | 738 | 0 |  |  |  | 0.017 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-THEUSDT.P__1d` |
| BINANCE:KAVAUSDT.P | KAVA | 2321 | 4 | 50.0 | 0.91 | -0.023 | 0.372 | -0.10 | -0.9 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KAVAUSDT.P__1d` |
| BINANCE:HAEDALUSDT.P | HAEDAL | 583 | 0 |  |  |  | 0.234 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HAEDALUSDT.P__1d` |
| BINANCE:WLDUSDT.P | WLD | 1230 | 0 |  |  |  | 0.273 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-WLDUSDT.P__1d` |
| BINANCE:TAOUSDT.P | TAO | 968 | 0 |  |  |  | -1.010 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TAOUSDT.P__1d` |
| BINANCE:LTCUSDT.P | LTC | 2522 | 0 |  |  |  | 0.254 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LTCUSDT.P__1d` |
| BINANCE:AVAXUSDT.P | AVAX | 2264 | 1 | 100.0 |  | 0.209 | 0.106 | 0.21 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AVAXUSDT.P__1d` |
| BINANCE:AAVEUSDT.P | AAVE | 2241 | 0 |  |  |  | 0.105 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AAVEUSDT.P__1d` |
| BINANCE:VELVETUSDT.P | VELVET | 508 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-VELVETUSDT.P__1d` |
| BINANCE:INJUSDT.P | INJ | 1571 | 1 | 100.0 |  | 0.196 | 0.427 | 0.20 | -0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-INJUSDT.P__1d` |
| BINANCE:FILUSDT.P | FIL | 2241 | 1 | 0.0 | 0.00 | -0.443 | 0.422 | -0.44 | -0.6 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FILUSDT.P__1d` |
| BINANCE:BCHUSDT.P | BCH | 2543 | 0 |  |  |  | -0.370 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BCHUSDT.P__1d` |
| BINANCE:BIGTIMEUSDT.P | BIGTIME | 1150 | 0 |  |  |  | 0.434 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BIGTIMEUSDT.P__1d` |
| BINANCE:IDOLUSDT.P | IDOL | 519 | 0 |  |  |  | 0.198 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-IDOLUSDT.P__1d` |
| BINANCE:PUMPUSDT.P | PUMP | 513 | 0 |  |  |  | -0.275 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PUMPUSDT.P__1d` |
| BINANCE:LISTAUSDT.P | LISTA | 898 | 0 |  |  |  | -0.189 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LISTAUSDT.P__1d` |
| BINANCE:FETUSDT.P | FET | 1418 | 2 | 50.0 | 0.20 | -0.403 | 0.557 | -0.81 | -1.2 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FETUSDT.P__1d` |
| BINANCE:VVVUSDT.P | VVV | 675 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-VVVUSDT.P__1d` |
| BINANCE:ROBOUSDT.P | ROBO | 281 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ROBOUSDT.P__1d` |
| BINANCE:TRXUSDT.P | TRX | 2516 | 0 |  |  |  | 0.533 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TRXUSDT.P__1d` |
| BINANCE:SKYUSDT.P | SKY | 452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SKYUSDT.P__1d` |
| BINANCE:SEIUSDT.P | SEI | 1206 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SEIUSDT.P__1d` |
| BINANCE:TLMUSDT.P | TLM | 1346 | 0 |  |  |  | 0.339 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TLMUSDT.P__1d` |
| BINANCE:LITUSDT.P | LIT | 347 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LITUSDT.P__1d` |
| BINANCE:ARBUSDT.P | ARB | 1353 | 0 |  |  |  | 0.383 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ARBUSDT.P__1d` |
| BINANCE:ICNTUSDT.P | ICNT | 520 | 1 | 100.0 |  | 0.820 |  | 0.82 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ICNTUSDT.P__1d` |
| BINANCE:HEIUSDT.P | HEI | 660 | 0 |  |  |  | 0.262 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HEIUSDT.P__1d` |
| BINANCE:COOKIEUSDT.P | COOKIE | 697 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-COOKIEUSDT.P__1d` |
| BINANCE:DOTUSDT.P | DOT | 2296 | 1 | 100.0 |  | 0.183 | 0.004 | 0.18 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DOTUSDT.P__1d` |
| BINANCE:ZROUSDT.P | ZRO | 898 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZROUSDT.P__1d` |
| BINANCE:QNTUSDT.P | QNT | 1507 | 0 |  |  |  | 0.913 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-QNTUSDT.P__1d` |
| BINANCE:XLMUSDT.P | XLM | 2511 | 0 |  |  |  | 0.745 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XLMUSDT.P__1d` |
| BINANCE:ONDOUSDT.P | ONDO | 1050 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ONDOUSDT.P__1d` |
| BINANCE:ELSAUSDT.P | ELSA | 317 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ELSAUSDT.P__1d` |
| BINANCE:ETHFIUSDT.P | ETHFI | 992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ETHFIUSDT.P__1d` |
| BINANCE:HBARUSDT.P | HBAR | 2089 | 0 |  |  |  | 0.319 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HBARUSDT.P__1d` |
| BINANCE:AIOTUSDT.P | AIOT | 584 | 2 | 100.0 |  | 0.694 | 0.440 | 1.39 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AIOTUSDT.P__1d` |
| BINANCE:MANTRAUSDT.P | MANTRA | 276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MANTRAUSDT.P__1d` |
| BINANCE:ASTERUSDT.P | ASTER | 442 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ASTERUSDT.P__1d` |
| BINANCE:ICPUSDT.P | ICP | 1530 | 1 | 100.0 |  | 0.248 |  | 0.25 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ICPUSDT.P__1d` |
| BINANCE:SOPHUSDT.P | SOPH | 556 | 1 | 0.0 | 0.00 | -1.016 | 0.245 | -1.02 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SOPHUSDT.P__1d` |
| BINANCE:1000SHIBUSDT.P | SHIB | 2035 | 0 |  |  |  | 0.402 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000SHIBUSDT.P__1d` |
| BINANCE:TIAUSDT.P | TIA | 1131 | 0 |  |  |  | 0.204 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TIAUSDT.P__1d` |
| BINANCE:NIGHTUSDT.P | NIGHT | 360 | 0 |  |  |  | 0.718 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NIGHTUSDT.P__1d` |
| BINANCE:APTUSDT.P | APT | 1508 | 0 |  |  |  | -0.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-APTUSDT.P__1d` |
| BINANCE:XPINUSDT.P | XPIN | 449 | 1 | 100.0 |  | 0.846 | 0.668 | 0.85 | -0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XPINUSDT.P__1d` |
| BINANCE:SENTUSDT.P | SENT | 386 | 0 |  |  |  | -0.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SENTUSDT.P__1d` |
| BINANCE:OPUSDT.P | OP | 1648 | 1 | 0.0 | 0.00 | -0.225 |  | -0.23 | -0.2 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-OPUSDT.P__1d` |
| BINANCE:MOVEUSDT.P | MOVE | 726 | 0 |  |  |  | 0.221 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MOVEUSDT.P__1d` |
| BINANCE:ARIAUSDT.P | ARIA | 458 | 0 |  |  |  | -1.016 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ARIAUSDT.P__1d` |
| BINANCE:WIFUSDT.P | WIF | 1052 | 0 |  |  |  | 0.222 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-WIFUSDT.P__1d` |
| BINANCE:RENDERUSDT.P | RENDER | 862 | 0 |  |  |  | 0.179 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RENDERUSDT.P__1d` |
| BINANCE:PENGUUSDT.P | PENGU | 718 | 0 |  |  |  | 0.517 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PENGUUSDT.P__1d` |
| BINANCE:ONEUSDT.P | ONE | 2088 | 2 | 50.0 | 0.74 | -0.038 | -0.137 | -0.08 | -0.3 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ONEUSDT.P__1d` |
| BINANCE:CRVUSDT.P | CRV | 2286 | 1 | 100.0 |  | 0.219 | 0.226 | 0.22 | -0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CRVUSDT.P__1d` |
| BINANCE:XPLUSDT.P | XPL | 470 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XPLUSDT.P__1d` |
| BINANCE:OPGUSDT.P | OPG | 227 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-OPGUSDT.P__1d` |
| BINANCE:ATOMUSDT.P | ATOM | 2493 | 1 | 100.0 |  | 0.201 | 0.521 | 0.20 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ATOMUSDT.P__1d` |
| BINANCE:1000BONKUSDT.P | BONK | 1109 | 0 |  |  |  | 0.365 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000BONKUSDT.P__1d` |
| BINANCE:ETCUSDT.P | ETC | 2515 | 0 |  |  |  | 0.700 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ETCUSDT.P__1d` |
| BINANCE:MONUSDT.P | MON | 421 | 1 | 100.0 |  | 0.905 |  | 0.90 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MONUSDT.P__1d` |
| BINANCE:STRKUSDT.P | STRK | 1019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-STRKUSDT.P__1d` |
| BINANCE:VIRTUALUSDT.P | VIRTUAL | 725 | 0 |  |  |  | 0.229 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-VIRTUALUSDT.P__1d` |
| BINANCE:RIFUSDT.P | RIF | 1141 | 2 | 50.0 | 0.72 | -0.134 |  | -0.28 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RIFUSDT.P__1d` |
| BINANCE:JCTUSDT.P | JCT | 390 | 1 | 0.0 | 0.00 | -0.517 |  | -0.52 | -0.9 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-JCTUSDT.P__1d` |
| BINANCE:1000LUNCUSDT.P | LUNC | 1548 | 1 | 100.0 |  | 0.193 | 0.454 | 0.19 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000LUNCUSDT.P__1d` |
| BINANCE:DASHUSDT.P | DASH | 2496 | 0 |  |  |  | 0.228 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DASHUSDT.P__1d` |
| BINANCE:BANKUSDT.P | BANK | 596 | 0 |  |  |  | -0.140 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BANKUSDT.P__1d` |
| BINANCE:GALAUSDT.P | GALA | 1904 | 1 | 100.0 |  | 0.202 | 0.850 | 0.20 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GALAUSDT.P__1d` |
| BINANCE:SPACEUSDT.P | SPACE | 316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SPACEUSDT.P__1d` |
| BINANCE:LDOUSDT.P | LDO | 1535 | 1 | 100.0 |  | 0.204 | 0.882 | 0.20 | -0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LDOUSDT.P__1d` |
| BINANCE:TAUSDT.P | TA | 502 | 0 |  |  |  | 0.510 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TAUSDT.P__1d` |
| BINANCE:MEUSDT.P | ME | 725 | 0 |  |  |  | 0.215 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MEUSDT.P__1d` |
| BINANCE:FARTCOINUSDT.P | FARTCOIN | 715 | 1 | 100.0 |  | 0.469 | 0.627 | 0.47 | -0.4 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FARTCOINUSDT.P__1d` |
| BINANCE:MELANIAUSDT.P | MELANIA | 684 | 0 |  |  |  | -0.122 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MELANIAUSDT.P__1d` |
| BINANCE:AEROUSDT.P | AERO | 731 | 0 |  |  |  | 0.769 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AEROUSDT.P__1d` |
| BINANCE:HUMAUSDT.P | HUMA | 558 | 1 | 0.0 | 0.00 | -1.008 | 0.980 | -1.01 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HUMAUSDT.P__1d` |
| BINANCE:USELESSUSDT.P | USELESS | 477 | 0 |  |  |  | 0.758 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-USELESSUSDT.P__1d` |
| BINANCE:PENDLEUSDT.P | PENDLE | 1226 | 1 | 0.0 | 0.00 | -0.007 | 0.920 | -0.01 | -0.7 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PENDLEUSDT.P__1d` |
| BINANCE:PYTHUSDT.P | PYTH | 1109 | 1 | 100.0 |  | 0.963 | 0.368 | 0.96 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PYTHUSDT.P__1d` |
| BINANCE:ATUSDT.P | AT | 402 | 2 | 50.0 | 1.71 | 0.195 | 0.972 | 0.38 | -0.6 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ATUSDT.P__1d` |
| BINANCE:MAGICUSDT.P | MAGIC | 1410 | 1 | 100.0 |  | 0.225 | 0.303 | 0.23 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MAGICUSDT.P__1d` |
| BINANCE:PROMUSDT.P | PROM | 689 | 1 | 0.0 | 0.00 | -0.184 | -1.009 | -0.18 | -0.3 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PROMUSDT.P__1d` |
| BINANCE:STXUSDT.P | STX | 1383 | 0 |  |  |  | 0.342 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-STXUSDT.P__1d` |
| BINANCE:YBUSDT.P | YB | 421 | 0 |  |  |  | 0.302 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-YBUSDT.P__1d` |
| BINANCE:NOMUSDT.P | NOM | 430 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NOMUSDT.P__1d` |
| BINANCE:AGTUSDT.P | AGT | 564 | 0 |  |  |  | 0.330 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AGTUSDT.P__1d` |
| BINANCE:RIVERUSDT.P | RIVER | 414 | 0 |  |  |  | -0.416 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RIVERUSDT.P__1d` |
| BINANCE:REZUSDT.P | REZ | 949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-REZUSDT.P__1d` |
| BINANCE:SANDUSDT.P | SAND | 2140 | 1 | 100.0 |  | 0.210 | 0.303 | 0.21 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SANDUSDT.P__1d` |
| BINANCE:JTOUSDT.P | JTO | 1093 | 0 |  |  |  | 0.212 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-JTOUSDT.P__1d` |
| BINANCE:GUNUSDT.P | GUN | 614 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GUNUSDT.P__1d` |
| BINANCE:CYBERUSDT.P | CYBER | 1202 | 1 | 100.0 |  | 0.762 | -0.124 | 0.76 | -0.1 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CYBERUSDT.P__1d` |
| BINANCE:SKYAIUSDT.P | SKYAI | 571 | 0 |  |  |  | -0.160 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SKYAIUSDT.P__1d` |
| BINANCE:ALGOUSDT.P | ALGO | 2363 | 0 |  |  |  | 0.310 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ALGOUSDT.P__1d` |
| BINANCE:FFUSDT.P | FF | 432 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FFUSDT.P__1d` |
| BINANCE:0GUSDT.P | 0G | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-0GUSDT.P__1d` |
| BINANCE:PIPPINUSDT.P | PIPPIN | 680 | 0 |  |  |  | 0.275 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PIPPINUSDT.P__1d` |
| BINANCE:RAYSOLUSDT.P | RAYSOL | 725 | 0 |  |  |  | -0.589 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RAYSOLUSDT.P__1d` |
| BINANCE:ERAUSDT.P | ERA | 506 | 0 |  |  |  | 0.346 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ERAUSDT.P__1d` |
| BINANCE:INXUSDT.P | INX | 309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-INXUSDT.P__1d` |
| BINANCE:RUNEUSDT.P | RUNE | 2283 | 0 |  |  |  | 0.425 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RUNEUSDT.P__1d` |
| BINANCE:LABUSDT.P | LAB | 414 | 3 | 100.0 |  | 0.236 | -0.195 | 0.71 | -0.3 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LABUSDT.P__1d` |
| BINANCE:BERAUSDT.P | BERA | 667 | 0 |  |  |  | 0.267 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BERAUSDT.P__1d` |
| BINANCE:ACTUSDT.P | ACT | 754 | 0 |  |  |  | -0.182 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ACTUSDT.P__1d` |
| BINANCE:SAHARAUSDT.P | SAHARA | 527 | 0 |  |  |  | -0.416 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SAHARAUSDT.P__1d` |
| BINANCE:METUSDT.P | MET | 420 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-METUSDT.P__1d` |
| BINANCE:DODOXUSDT.P | DODOX | 1215 | 0 |  |  |  | 0.410 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DODOXUSDT.P__1d` |
| BINANCE:BREVUSDT.P | BREV | 340 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BREVUSDT.P__1d` |
| BINANCE:MOODENGUSDT.P | MOODENG | 771 | 0 |  |  |  | -0.371 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MOODENGUSDT.P__1d` |
| BINANCE:AIGENSYNUSDT.P | AIGENSYN | 220 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AIGENSYNUSDT.P__1d` |
| BINANCE:CCUSDT.P | CC | 400 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CCUSDT.P__1d` |
| BINANCE:BEATUSDT.P | BEAT | 388 | 1 | 100.0 |  | 0.063 |  | 0.06 | -0.1 | 3/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BEATUSDT.P__1d` |
| BINANCE:ENSOUSDT.P | ENSO | 417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ENSOUSDT.P__1d` |
| BINANCE:AVAUSDT.P | AVA | 722 | 0 |  |  |  | 0.205 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AVAUSDT.P__1d` |
| BINANCE:CAKEUSDT.P | CAKE | 1129 | 0 |  |  |  | 0.348 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CAKEUSDT.P__1d` |
| BINANCE:KITEUSDT.P | KITE | 402 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KITEUSDT.P__1d` |
| BINANCE:ZAMAUSDT.P | ZAMA | 330 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZAMAUSDT.P__1d` |
| BINANCE:EIGENUSDT.P | EIGEN | 795 | 0 |  |  |  | 0.281 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-EIGENUSDT.P__1d` |
| BINANCE:VETUSDT.P | VET | 2486 | 1 | 100.0 |  | 0.251 | 0.333 | 0.25 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-VETUSDT.P__1d` |
| BINANCE:BARDUSDT.P | BARD | 443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BARDUSDT.P__1d` |
| BINANCE:CLOUSDT.P | CLO | 417 | 1 | 0.0 | 0.00 | -0.719 | -1.009 | -0.72 | -0.8 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CLOUSDT.P__1d` |
| BINANCE:BATUSDT.P | BAT | 2487 | 0 |  |  |  | -0.327 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BATUSDT.P__1d` |
| BINANCE:ZILUSDT.P | ZIL | 2361 | 3 | 66.7 | 1.18 | 0.066 | 0.519 | 0.19 | -1.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZILUSDT.P__1d` |
| BINANCE:STABLEUSDT.P | STABLE | 394 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-STABLEUSDT.P__1d` |
| BINANCE:HOTUSDT.P | HOT | 2076 | 1 | 100.0 |  | 0.212 | 0.077 | 0.21 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HOTUSDT.P__1d` |
| BINANCE:IRYSUSDT.P | IRYS | 374 | 0 |  |  |  | -1.012 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-IRYSUSDT.P__1d` |
| BINANCE:BMTUSDT.P | BMT | 628 | 0 |  |  |  | -0.058 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BMTUSDT.P__1d` |
| BINANCE:TRBUSDT.P | TRB | 2284 | 1 | 100.0 |  | 0.203 | 0.275 | 0.20 | -0.1 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TRBUSDT.P__1d` |
| BINANCE:AVAAIUSDT.P | AVAAI | 687 | 0 |  |  |  | -0.011 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AVAAIUSDT.P__1d` |
| BINANCE:POLUSDT.P | POL | 813 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-POLUSDT.P__1d` |
| BINANCE:ORDIUSDT.P | ORDI | 1124 | 0 |  |  |  | 0.245 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ORDIUSDT.P__1d` |
| BINANCE:CFXUSDT.P | CFX | 1384 | 0 |  |  |  | -0.359 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CFXUSDT.P__1d` |
| BINANCE:GRASSUSDT.P | GRASS | 757 | 0 |  |  |  | -0.127 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GRASSUSDT.P__1d` |
| BINANCE:BABYUSDT.P | BABY | 609 | 0 |  |  |  | 0.444 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BABYUSDT.P__1d` |
| BINANCE:GUAUSDT.P | GUA | 349 | 0 |  |  |  | 0.886 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GUAUSDT.P__1d` |
| BINANCE:ONUSDT.P | ON | 407 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ONUSDT.P__1d` |
| BINANCE:SPKUSDT.P | SPK | 536 | 0 |  |  |  | -0.005 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SPKUSDT.P__1d` |
| BINANCE:GTCUSDT.P | GTC | 2003 | 1 | 100.0 |  | 0.227 | 0.238 | 0.23 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GTCUSDT.P__1d` |
| BINANCE:BOMEUSDT.P | BOME | 994 | 1 | 0.0 | 0.00 | -1.015 | 0.424 | -1.02 | -1.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BOMEUSDT.P__1d` |
| BINANCE:ALICEUSDT.P | ALICE | 2090 | 0 |  |  |  | 0.211 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ALICEUSDT.P__1d` |
| BINANCE:JSTUSDT.P | JST | 586 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-JSTUSDT.P__1d` |
| BINANCE:MEGAUSDT.P | MEGA | 309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MEGAUSDT.P__1d` |
| BINANCE:ARUSDT.P | AR | 1894 | 1 | 100.0 |  | 0.207 | -0.391 | 0.21 | 0.0 | 3/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ARUSDT.P__1d` |
| BINANCE:BEAMXUSDT.P | BEAMX | 1114 | 0 |  |  |  | 0.546 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BEAMXUSDT.P__1d` |
| BINANCE:CHIPUSDT.P | CHIP | 233 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CHIPUSDT.P__1d` |
| BINANCE:LAYERUSDT.P | LAYER | 662 | 0 |  |  |  | -0.051 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LAYERUSDT.P__1d` |
| BINANCE:COLLECTUSDT.P | COLLECT | 339 | 0 |  |  |  | -1.005 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-COLLECTUSDT.P__1d` |
| BINANCE:2ZUSDT.P | 2Z | 429 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-2ZUSDT.P__1d` |
| BINANCE:CYSUSDT.P | CYS | 358 | 0 |  |  |  | 0.953 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CYSUSDT.P__1d` |
| BINANCE:LSKUSDT.P | LSK | 1045 | 0 |  |  |  | 0.531 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LSKUSDT.P__1d` |
| BINANCE:SAGAUSDT.P | SAGA | 970 | 1 | 0.0 | 0.00 | -0.267 | 0.416 | -0.27 | -0.4 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SAGAUSDT.P__1d` |
| BINANCE:PIXELUSDT.P | PIXEL | 1020 | 0 |  |  |  | 0.286 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PIXELUSDT.P__1d` |
| BINANCE:PRLUSDT.P | PRL | 248 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PRLUSDT.P__1d` |
| BINANCE:MAGMAUSDT.P | MAGMA | 339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MAGMAUSDT.P__1d` |
| BINANCE:APRUSDT.P | APR | 408 | 1 | 0.0 | 0.00 | -1.006 | -0.570 | -1.01 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-APRUSDT.P__1d` |
| BINANCE:HYPERUSDT.P | HYPER | 592 | 0 |  |  |  | 0.279 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HYPERUSDT.P__1d` |
| BINANCE:GMXUSDT.P | GMX | 1387 | 0 |  |  |  | 0.413 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GMXUSDT.P__1d` |
| BINANCE:ZENUSDT.P | ZEN | 2202 | 0 |  |  |  | 0.293 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZENUSDT.P__1d` |
| BINANCE:AXSUSDT.P | AXS | 2206 | 1 | 100.0 |  | 0.241 | 0.414 | 0.24 | -0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AXSUSDT.P__1d` |
| BINANCE:GIGGLEUSDT.P | GIGGLE | 422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GIGGLEUSDT.P__1d` |
| BINANCE:APEUSDT.P | APE | 1724 | 1 | 100.0 |  | 0.198 | 0.530 | 0.20 | -0.1 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-APEUSDT.P__1d` |
| BINANCE:XTZUSDT.P | XTZ | 2494 | 0 |  |  |  | 0.330 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XTZUSDT.P__1d` |
| BINANCE:AINUSDT.P | AIN | 513 | 0 |  |  |  | -0.121 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AINUSDT.P__1d` |
| BINANCE:FOGOUSDT.P | FOGO | 329 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FOGOUSDT.P__1d` |
| BINANCE:CHZUSDT.P | CHZ | 2144 | 1 | 100.0 |  | 0.199 | 0.363 | 0.20 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CHZUSDT.P__1d` |
| BINANCE:GPSUSDT.P | GPS | 656 | 0 |  |  |  | 0.384 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GPSUSDT.P__1d` |
| BINANCE:RAREUSDT.P | RARE | 842 | 0 |  |  |  | 0.185 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RAREUSDT.P__1d` |
| BINANCE:UAIUSDT.P | UAI | 394 | 1 | 0.0 | 0.00 | -1.005 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-UAIUSDT.P__1d` |
| BINANCE:MUBARAKUSDT.P | MUBARAK | 628 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MUBARAKUSDT.P__1d` |
| BINANCE:XAIUSDT.P | XAI | 1061 | 0 |  |  |  | 0.341 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XAIUSDT.P__1d` |
| BINANCE:BANUSDT.P | BAN | 747 | 0 |  |  |  | -0.081 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BANUSDT.P__1d` |
| BINANCE:HANAUSDT.P | HANA | 435 | 1 | 0.0 | 0.00 | -1.011 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HANAUSDT.P__1d` |
| BINANCE:BICOUSDT.P | BICO | 1164 | 0 |  |  |  | 0.265 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BICOUSDT.P__1d` |
| BINANCE:KAITOUSDT.P | KAITO | 653 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KAITOUSDT.P__1d` |
| BINANCE:RESOLVUSDT.P | RESOLV | 543 | 0 |  |  |  | -0.109 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RESOLVUSDT.P__1d` |
| BINANCE:USUALUSDT.P | USUAL | 717 | 0 |  |  |  | -0.526 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-USUALUSDT.P__1d` |
| BINANCE:MINAUSDT.P | MINA | 1397 | 2 | 100.0 |  | 0.539 | 0.455 | 1.01 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MINAUSDT.P__1d` |
| BINANCE:ZKUSDT.P | ZK | 901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZKUSDT.P__1d` |
| BINANCE:ESPORTSUSDT.P | ESPORTS | 494 | 0 |  |  |  | 0.026 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ESPORTSUSDT.P__1d` |
| BINANCE:SPXUSDT.P | SPX | 725 | 0 |  |  |  | -0.535 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SPXUSDT.P__1d` |
| BINANCE:PNUTUSDT.P | PNUT | 754 | 0 |  |  |  | 0.103 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PNUTUSDT.P__1d` |
| BINANCE:1000FLOKIUSDT.P | FLOKI | 1309 | 0 |  |  |  | 0.331 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000FLOKIUSDT.P__1d` |
| BINANCE:KERNELUSDT.P | KERNEL | 600 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KERNELUSDT.P__1d` |
| BINANCE:PHAROSUSDT.P | PHAROS | 205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PHAROSUSDT.P__1d` |
| BINANCE:THETAUSDT.P | THETA | 2383 | 1 | 100.0 |  | 0.228 | 0.324 | 0.23 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-THETAUSDT.P__1d` |
| BINANCE:ORCAUSDT.P | ORCA | 729 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ORCAUSDT.P__1d` |
| BINANCE:MORPHOUSDT.P | MORPHO | 738 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MORPHOUSDT.P__1d` |
| BINANCE:BIRBUSDT.P | BIRB | 310 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BIRBUSDT.P__1d` |
| BINANCE:IOTAUSDT.P | IOTA | 2488 | 0 |  |  |  | -0.034 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-IOTAUSDT.P__1d` |
| BINANCE:SHELLUSDT.P | SHELL | 656 | 0 |  |  |  | -0.383 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SHELLUSDT.P__1d` |
| BINANCE:DEXEUSDT.P | DEXE | 711 | 1 | 0.0 | 0.00 | -0.393 | 0.303 | -0.39 | -0.6 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DEXEUSDT.P__1d` |
| BINANCE:NEIROUSDT.P | NEIRO | 810 | 0 |  |  |  | -0.383 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NEIROUSDT.P__1d` |
| BINANCE:CVCUSDT.P | CVC | 568 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CVCUSDT.P__1d` |
| BINANCE:SCRUSDT.P | SCR | 774 | 0 |  |  |  | 0.258 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SCRUSDT.P__1d` |
| BINANCE:IOSTUSDT.P | IOST | 2479 | 1 | 100.0 |  | 0.205 | 0.016 | 0.20 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-IOSTUSDT.P__1d` |
| BINANCE:PLUMEUSDT.P | PLUME | 624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PLUMEUSDT.P__1d` |
| BINANCE:TSTUSDT.P | TST | 664 | 0 |  |  |  | 0.234 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TSTUSDT.P__1d` |
| BINANCE:DOLOUSDT.P | DOLO | 583 | 0 |  |  |  | 0.055 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DOLOUSDT.P__1d` |
| BINANCE:DYDXUSDT.P | DYDX | 1912 | 1 | 0.0 | 0.00 | -0.036 | 0.282 | -0.04 | -0.2 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DYDXUSDT.P__1d` |
| BINANCE:BILLUSDT.P | BILL | 212 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BILLUSDT.P__1d` |
| BINANCE:POWRUSDT.P | POWR | 1135 | 0 |  |  |  | 0.438 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-POWRUSDT.P__1d` |
| BINANCE:HMSTRUSDT.P | HMSTR | 800 | 0 |  |  |  | -0.387 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HMSTRUSDT.P__1d` |
| BINANCE:BSBUSDT.P | BSB | 255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BSBUSDT.P__1d` |
| BINANCE:ALLOUSDT.P | ALLO | 389 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ALLOUSDT.P__1d` |
| BINANCE:GENIUSUSDT.P | GENIUS | 233 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GENIUSUSDT.P__1d` |
| BINANCE:GWEIUSDT.P | GWEI | 310 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GWEIUSDT.P__1d` |
| BINANCE:REDUSDT.P | RED | 639 | 0 |  |  |  | 0.962 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-REDUSDT.P__1d` |
| BINANCE:NILUSDT.P | NIL | 621 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NILUSDT.P__1d` |
| BINANCE:LYNUSDT.P | LYN | 425 | 1 | 100.0 |  | 0.842 | -0.035 | 0.84 | -0.1 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LYNUSDT.P__1d` |
| BINANCE:MOVRUSDT.P | MOVR | 1075 | 0 |  |  |  | 0.392 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MOVRUSDT.P__1d` |
| BINANCE:RSRUSDT.P | RSR | 2238 | 1 | 100.0 |  | 0.241 | 0.335 | 0.24 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RSRUSDT.P__1d` |
| BINANCE:ROSEUSDT.P | ROSE | 1800 | 0 |  |  |  | 0.047 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ROSEUSDT.P__1d` |
| BINANCE:EGLDUSDT.P | EGLD | 2273 | 1 | 100.0 |  | 0.218 | 0.504 | 0.22 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-EGLDUSDT.P__1d` |
| BINANCE:IOUSDT.P | IO | 907 | 0 |  |  |  | -0.679 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-IOUSDT.P__1d` |
| BINANCE:ENSUSDT.P | ENS | 1831 | 1 | 100.0 |  | 0.205 | 0.217 | 0.21 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ENSUSDT.P__1d` |
| BINANCE:BTRUSDT.P | BTR | 465 | 0 |  |  |  | 0.110 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BTRUSDT.P__1d` |
| BINANCE:BIOUSDT.P | BIO | 701 | 0 |  |  |  | -0.518 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BIOUSDT.P__1d` |
| BINANCE:KGENUSDT.P | KGEN | 424 | 1 | 0.0 | 0.00 | -1.013 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KGENUSDT.P__1d` |
| BINANCE:CATIUSDT.P | CATI | 806 | 1 | 0.0 | 0.00 | -0.132 | -1.017 | -0.13 | -0.5 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CATIUSDT.P__1d` |
| BINANCE:BLUAIUSDT.P | BLUAI | 410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BLUAIUSDT.P__1d` |
| BINANCE:RVNUSDT.P | RVN | 2111 | 2 | 50.0 | 0.23 | -0.392 | 0.503 | -0.79 | -1.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RVNUSDT.P__1d` |
| BINANCE:USUSDT.P | US | 358 | 0 |  |  |  | -0.095 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-USUSDT.P__1d` |
| BINANCE:XVGUSDT.P | XVG | 1249 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XVGUSDT.P__1d` |
| BINANCE:WALUSDT.P | WAL | 618 | 1 | 0.0 | 0.00 | -1.019 | -0.152 | -1.02 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-WALUSDT.P__1d` |
| BINANCE:SNXUSDT.P | SNX | 2304 | 0 |  |  |  | 0.798 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SNXUSDT.P__1d` |
| BINANCE:SIRENUSDT.P | SIREN | 623 | 0 |  |  |  | -0.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SIRENUSDT.P__1d` |
| BINANCE:WAXPUSDT.P | WAXP | 1144 | 0 |  |  |  | 0.460 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-WAXPUSDT.P__1d` |
| BINANCE:BRUSDT.P | BR | 624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BRUSDT.P__1d` |
| BINANCE:TRADOORUSDT.P | TRADOOR | 442 | 0 |  |  |  | 0.940 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TRADOORUSDT.P__1d` |
| BINANCE:BBUSDT.P | BB | 936 | 0 |  |  |  | 0.274 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BBUSDT.P__1d` |
| BINANCE:STARUSDT.P | STAR | 205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-STARUSDT.P__1d` |
| BINANCE:TAKEUSDT.P | TAKE | 458 | 0 |  |  |  | 0.230 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TAKEUSDT.P__1d` |
| BINANCE:DOODUSDT.P | DOOD | 575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DOODUSDT.P__1d` |
| BINANCE:RLCUSDT.P | RLC | 2318 | 0 |  |  |  | 0.709 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RLCUSDT.P__1d` |
| BINANCE:JASMYUSDT.P | JASMY | 1690 | 1 | 100.0 |  | 0.207 | 0.359 | 0.21 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-JASMYUSDT.P__1d` |
| BINANCE:PARTIUSDT.P | PARTI | 620 | 1 | 0.0 | 0.00 | -0.457 | -0.124 | -0.46 | -0.5 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PARTIUSDT.P__1d` |
| BINANCE:SOONUSDT.P | SOON | 561 | 0 |  |  |  | 0.853 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SOONUSDT.P__1d` |
| BINANCE:OPNUSDT.P | OPN | 287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-OPNUSDT.P__1d` |
| BINANCE:ZBTUSDT.P | ZBT | 414 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZBTUSDT.P__1d` |
| BINANCE:KASUSDT.P | KAS | 1114 | 0 |  |  |  | 0.543 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KASUSDT.P__1d` |
| BINANCE:TUTUSDT.P | TUT | 625 | 0 |  |  |  | -0.257 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TUTUSDT.P__1d` |
| BINANCE:1000XECUSDT.P | XEC | 1905 | 0 |  |  |  | 0.773 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000XECUSDT.P__1d` |
| BINANCE:AKTUSDT.P | AKT | 747 | 0 |  |  |  | 0.700 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AKTUSDT.P__1d` |
| BINANCE:MANTAUSDT.P | MANTA | 1052 | 1 | 0.0 | 0.00 | -0.183 | 0.215 | -0.18 | -0.5 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MANTAUSDT.P__1d` |
| BINANCE:COTIUSDT.P | COTI | 2096 | 0 |  |  |  | 0.199 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-COTIUSDT.P__1d` |
| BINANCE:GRTUSDT.P | GRT | 2177 | 0 |  |  |  | 0.405 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GRTUSDT.P__1d` |
| BINANCE:MANAUSDT.P | MANA | 2091 | 1 | 100.0 |  | 0.230 | 0.412 | 0.23 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MANAUSDT.P__1d` |
| BINANCE:EULUSDT.P | EUL | 418 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-EULUSDT.P__1d` |
| BINANCE:YGGUSDT.P | YGG | 1218 | 1 | 0.0 | 0.00 | -1.013 | 0.426 | -1.01 | -1.2 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-YGGUSDT.P__1d` |
| BINANCE:SUSHIUSDT.P | SUSHI | 2283 | 1 | 100.0 |  | 0.203 | 0.574 | 0.20 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SUSHIUSDT.P__1d` |
| BINANCE:1000RATSUSDT.P | RATS | 1086 | 2 | 100.0 |  | 0.593 | 0.617 | 1.19 | -0.4 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000RATSUSDT.P__1d` |
| BINANCE:PEOPLEUSDT.P | PEOPLE | 1807 | 1 | 100.0 |  | 0.292 | 0.200 | 0.29 | -0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PEOPLEUSDT.P__1d` |
| BINANCE:LAUSDT.P | LA | 548 | 0 |  |  |  | -0.560 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LAUSDT.P__1d` |
| BINANCE:ZKCUSDT.P | ZKC | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZKCUSDT.P__1d` |
| BINANCE:EDGEUSDT.P | EDGE | 261 | 0 |  |  |  | -0.473 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-EDGEUSDT.P__1d` |
| BINANCE:SONICUSDT.P | SONIC | 696 | 0 |  |  |  | 0.024 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SONICUSDT.P__1d` |
| BINANCE:ALTUSDT.P | ALT | 1045 | 0 |  |  |  | 0.254 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ALTUSDT.P__1d` |
| BINANCE:CELOUSDT.P | CELO | 1895 | 0 |  |  |  | 0.405 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CELOUSDT.P__1d` |
| BINANCE:NEOUSDT.P | NEO | 2483 | 2 | 50.0 | 0.45 | -0.138 | -0.174 | -0.28 | -0.8 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NEOUSDT.P__1d` |
| BINANCE:PROVEUSDT.P | PROVE | 487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PROVEUSDT.P__1d` |
| BINANCE:SYNUSDT.P | SYN | 841 | 1 | 100.0 |  | 0.882 | 0.263 | 0.88 | -0.4 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SYNUSDT.P__1d` |
| BINANCE:POPCATUSDT.P | POPCAT | 835 | 0 |  |  |  | -0.057 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-POPCATUSDT.P__1d` |
| BINANCE:TOWNSUSDT.P | TOWNS | 487 | 0 |  |  |  | 0.432 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TOWNSUSDT.P__1d` |
| BINANCE:NMRUSDT.P | NMR | 1262 | 0 |  |  |  | 0.369 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NMRUSDT.P__1d` |
| BINANCE:ZKPUSDT.P | ZKP | 349 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZKPUSDT.P__1d` |
| BINANCE:API3USDT.P | API3 | 1747 | 0 |  |  |  | 0.422 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-API3USDT.P__1d` |
| BINANCE:YFIUSDT.P | YFI | 2287 | 0 |  |  |  | -0.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-YFIUSDT.P__1d` |
| BINANCE:PHAUSDT.P | PHA | 705 | 0 |  |  |  | -0.109 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PHAUSDT.P__1d` |
| BINANCE:IMXUSDT.P | IMX | 1758 | 1 | 100.0 |  | 0.256 | 0.384 | 0.26 | -0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-IMXUSDT.P__1d` |
| BINANCE:LUNA2USDT.P | LUNA2 | 1547 | 1 | 100.0 |  | 0.200 | 0.115 | 0.20 | -0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LUNA2USDT.P__1d` |
| BINANCE:ZETAUSDT.P | ZETA | 1037 | 0 |  |  |  | 0.007 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZETAUSDT.P__1d` |
| BINANCE:HOMEUSDT.P | HOME | 543 | 1 | 0.0 | 0.00 | -1.006 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HOMEUSDT.P__1d` |
| BINANCE:FORMUSDT.P | FORM | 626 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FORMUSDT.P__1d` |
| BINANCE:EDENUSDT.P | EDEN | 431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-EDENUSDT.P__1d` |
| BINANCE:COMPUSDT.P | COMP | 2349 | 1 | 100.0 |  | 0.210 | -0.185 | 0.21 | 0.0 | 3/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-COMPUSDT.P__1d` |
| BINANCE:OPENUSDT.P | OPEN | 453 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-OPENUSDT.P__1d` |
| BINANCE:AUCTIONUSDT.P | AUCTION | 1086 | 0 |  |  |  | 0.202 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AUCTIONUSDT.P__1d` |
| BINANCE:RAVEUSDT.P | RAVE | 356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RAVEUSDT.P__1d` |
| BINANCE:MEMEUSDT.P | MEME | 1128 | 0 |  |  |  | 0.094 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MEMEUSDT.P__1d` |
| BINANCE:SQDUSDT.P | SQD | 542 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SQDUSDT.P__1d` |
| BINANCE:MYXUSDT.P | MYX | 535 | 0 |  |  |  | -1.007 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MYXUSDT.P__1d` |
| BINANCE:ANIMEUSDT.P | ANIME | 681 | 0 |  |  |  | 0.247 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ANIMEUSDT.P__1d` |
| BINANCE:ARKMUSDT.P | ARKM | 1226 | 0 |  |  |  | 0.232 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ARKMUSDT.P__1d` |
| BINANCE:AVNTUSDT.P | AVNT | 452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AVNTUSDT.P__1d` |
| BINANCE:HEMIUSDT.P | HEMI | 463 | 0 |  |  |  | -0.487 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HEMIUSDT.P__1d` |
| BINANCE:STOUSDT.P | STO | 602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-STOUSDT.P__1d` |
| BINANCE:LINEAUSDT.P | LINEA | 460 | 0 |  |  |  | 0.020 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LINEAUSDT.P__1d` |
| BINANCE:AIXBTUSDT.P | AIXBT | 715 | 0 |  |  |  | -0.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AIXBTUSDT.P__1d` |
| BINANCE:BROCCOLI714USDT.P | BROCCOLI714 | 624 | 0 |  |  |  | 0.072 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BROCCOLI714USDT.P__1d` |
| BINANCE:B2USDT.P | B2 | 578 | 1 | 100.0 |  | 0.805 | 0.885 | 0.80 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-B2USDT.P__1d` |
| BINANCE:LPTUSDT.P | LPT | 1850 | 1 | 100.0 |  | 0.222 | 0.078 | 0.22 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LPTUSDT.P__1d` |
| BINANCE:ONGUSDT.P | ONG | 1104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ONGUSDT.P__1d` |
| BINANCE:BASEDUSDT.P | BASED | 250 | 1 | 100.0 |  | 0.838 |  | 0.84 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BASEDUSDT.P__1d` |
| BINANCE:ATHUSDT.P | ATH | 612 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ATHUSDT.P__1d` |
| BINANCE:1000SATSUSDT.P | SATS | 1089 | 0 |  |  |  | -0.145 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000SATSUSDT.P__1d` |
| BINANCE:CVXUSDT.P | CVX | 500 | 0 |  |  |  | 0.218 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CVXUSDT.P__1d` |
| BINANCE:AEVOUSDT.P | AEVO | 997 | 0 |  |  |  | 0.009 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AEVOUSDT.P__1d` |
| BINANCE:SXTUSDT.P | SXT | 582 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SXTUSDT.P__1d` |
| BINANCE:SKLUSDT.P | SKL | 2188 | 1 | 100.0 |  | 0.221 | 0.374 | 0.22 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SKLUSDT.P__1d` |
| BINANCE:LIGHTUSDT.P | LIGHT | 434 | 0 |  |  |  | 0.808 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LIGHTUSDT.P__1d` |
| BINANCE:KMNOUSDT.P | KMNO | 715 | 0 |  |  |  | 0.587 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KMNOUSDT.P__1d` |
| BINANCE:KAIAUSDT.P | KAIA | 731 | 0 |  |  |  | 0.178 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KAIAUSDT.P__1d` |
| BINANCE:1INCHUSDT.P | 1INCH | 2171 | 1 | 0.0 | 0.00 | -0.155 | 0.306 | -0.15 | -0.3 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1INCHUSDT.P__1d` |
| BINANCE:ARKUSDT.P | ARK | 1173 | 1 | 100.0 |  | 0.837 | -1.017 | 0.84 | 0.0 | 3/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ARKUSDT.P__1d` |
| BINANCE:CKBUSDT.P | CKB | 1376 | 0 |  |  |  | 0.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CKBUSDT.P__1d` |
| BINANCE:SAPIENUSDT.P | SAPIEN | 472 | 0 |  |  |  | 0.665 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SAPIENUSDT.P__1d` |
| BINANCE:MOCAUSDT.P | MOCA | 719 | 0 |  |  |  | 0.305 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MOCAUSDT.P__1d` |
| BINANCE:AIAUSDT.P | AIA | 319 | 1 | 0.0 | 0.00 | -0.377 |  | -0.38 | -0.4 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AIAUSDT.P__1d` |
| BINANCE:ACUUSDT.P | ACU | 318 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ACUUSDT.P__1d` |
| BINANCE:CROSSUSDT.P | CROSS | 513 | 0 |  |  |  | 0.064 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CROSSUSDT.P__1d` |
| BINANCE:SUPERUSDT.P | SUPER | 1105 | 0 |  |  |  | -0.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SUPERUSDT.P__1d` |
| BINANCE:CHILLGUYUSDT.P | CHILLGUY | 738 | 0 |  |  |  | 0.016 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CHILLGUYUSDT.P__1d` |
| BINANCE:OGNUSDT.P | OGN | 2074 | 0 |  |  |  | 0.597 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-OGNUSDT.P__1d` |
| BINANCE:TACUSDT.P | TAC | 508 | 1 | 100.0 |  | 0.548 | 0.022 | 0.55 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TACUSDT.P__1d` |
| BINANCE:BANANAS31USDT.P | BANANAS31 | 623 | 2 | 100.0 |  | 0.891 | 0.231 | 1.79 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BANANAS31USDT.P__1d` |
| BINANCE:AIOUSDT.P | AIO | 479 | 2 | 50.0 | 0.61 | -0.194 | 0.676 | -0.39 | -1.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AIOUSDT.P__1d` |
| BINANCE:LQTYUSDT.P | LQTY | 1366 | 0 |  |  |  | 0.255 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LQTYUSDT.P__1d` |
| BINANCE:TURBOUSDT.P | TURBO | 919 | 0 |  |  |  | 0.224 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TURBOUSDT.P__1d` |
| BINANCE:MASKUSDT.P | MASK | 1926 | 1 | 100.0 |  | 0.216 | -0.431 | 0.22 | 0.0 | 3/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MASKUSDT.P__1d` |
| BINANCE:PLAYUSDT.P | PLAY | 492 | 0 |  |  |  | -0.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PLAYUSDT.P__1d` |
| BINANCE:GLMUSDT.P | GLM | 1017 | 0 |  |  |  | 0.400 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GLMUSDT.P__1d` |
| BINANCE:DYMUSDT.P | DYM | 1032 | 0 |  |  |  | 0.566 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DYMUSDT.P__1d` |
| BINANCE:VANAUSDT.P | VANA | 719 | 0 |  |  |  | 0.249 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-VANAUSDT.P__1d` |
| BINANCE:NAORISUSDT.P | NAORIS | 492 | 0 |  |  |  | -0.226 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NAORISUSDT.P__1d` |
| BINANCE:GMTUSDT.P | GMT | 1726 | 1 | 100.0 |  | 0.200 | -0.240 | 0.20 | -0.0 | 3/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GMTUSDT.P__1d` |
| BINANCE:MERLUSDT.P | MERL | 555 | 0 |  |  |  | 0.901 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MERLUSDT.P__1d` |
| BINANCE:ZEREBROUSDT.P | ZEREBRO | 702 | 0 |  |  |  | -0.187 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZEREBROUSDT.P__1d` |
| BINANCE:SUNUSDT.P | SUN | 835 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SUNUSDT.P__1d` |
| BINANCE:KSMUSDT.P | KSM | 2243 | 1 | 100.0 |  | 0.202 | 0.019 | 0.20 | -0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KSMUSDT.P__1d` |
| BINANCE:KATUSDT.P | KAT | 278 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KATUSDT.P__1d` |
| BINANCE:FLUIDUSDT.P | FLUID | 437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FLUIDUSDT.P__1d` |
| BINANCE:FLOCKUSDT.P | FLOCK | 452 | 0 |  |  |  | 0.321 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FLOCKUSDT.P__1d` |
| BINANCE:COWUSDT.P | COW | 759 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-COWUSDT.P__1d` |
| BINANCE:SKRUSDT.P | SKR | 317 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SKRUSDT.P__1d` |
| BINANCE:NXPCUSDT.P | NXPC | 569 | 0 |  |  |  | -0.104 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NXPCUSDT.P__1d` |
| BINANCE:WCTUSDT.P | WCT | 599 | 0 |  |  |  | 0.014 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-WCTUSDT.P__1d` |
| BINANCE:INUSDT.P | IN | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-INUSDT.P__1d` |
| BINANCE:SOMIUSDT.P | SOMI | 467 | 0 |  |  |  | -0.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SOMIUSDT.P__1d` |
| BINANCE:IDUSDT.P | ID | 1353 | 0 |  |  |  | 0.356 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-IDUSDT.P__1d` |
| BINANCE:ONTUSDT.P | ONT | 2489 | 1 | 100.0 |  | 0.240 | 0.208 | 0.24 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ONTUSDT.P__1d` |
| BINANCE:ORDERUSDT.P | ORDER | 435 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ORDERUSDT.P__1d` |
| BINANCE:SAFEUSDT.P | SAFE | 771 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SAFEUSDT.P__1d` |
| BINANCE:XANUSDT.P | XAN | 432 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XANUSDT.P__1d` |
| BINANCE:DRIFTUSDT.P | DRIFT | 757 | 0 |  |  |  | 0.482 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DRIFTUSDT.P__1d` |
| BINANCE:KOMAUSDT.P | KOMA | 725 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KOMAUSDT.P__1d` |
| BINANCE:FLOWUSDT.P | FLOW | 1759 | 2 | 50.0 | 0.39 | -0.158 | -0.382 | -0.32 | -0.7 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FLOWUSDT.P__1d` |
| BINANCE:GASUSDT.P | GAS | 1137 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GASUSDT.P__1d` |
| BINANCE:ESPUSDT.P | ESP | 298 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ESPUSDT.P__1d` |
| BINANCE:HIVEUSDT.P | HIVE | 712 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HIVEUSDT.P__1d` |
| BINANCE:ENJUSDT.P | ENJ | 2258 | 1 | 100.0 |  | 0.247 | 0.394 | 0.25 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ENJUSDT.P__1d` |
| BINANCE:SOLVUSDT.P | SOLV | 687 | 0 |  |  |  | -0.188 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SOLVUSDT.P__1d` |
| BINANCE:ZORAUSDT.P | ZORA | 498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZORAUSDT.P__1d` |
| BINANCE:TNSRUSDT.P | TNSR | 971 | 0 |  |  |  | 0.126 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TNSRUSDT.P__1d` |
| BINANCE:TRUSTUSDT.P | TRUST | 395 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TRUSTUSDT.P__1d` |
| BINANCE:UBUSDT.P | UB | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-UBUSDT.P__1d` |
| BINANCE:ANKRUSDT.P | ANKR | 2139 | 1 | 100.0 |  | 0.225 | 0.652 | 0.23 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ANKRUSDT.P__1d` |
| BINANCE:TRUTHUSDT.P | TRUTH | 430 | 0 |  |  |  | 0.974 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TRUTHUSDT.P__1d` |
| BINANCE:STBLUSDT.P | STBL | 444 | 0 |  |  |  | 0.937 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-STBLUSDT.P__1d` |
| BINANCE:RPLUSDT.P | RPL | 817 | 0 |  |  |  | 0.225 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RPLUSDT.P__1d` |
| BINANCE:TREEUSDT.P | TREE | 494 | 0 |  |  |  | -0.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TREEUSDT.P__1d` |
| BINANCE:JELLYJELLYUSDT.P | JELLYJELLY | 619 | 0 |  |  |  | 0.912 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-JELLYJELLYUSDT.P__1d` |
| BINANCE:SIGNUSDT.P | SIGN | 586 | 0 |  |  |  | -0.252 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SIGNUSDT.P__1d` |
| BINANCE:GOATUSDT.P | GOAT | 772 | 0 |  |  |  | 0.302 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GOATUSDT.P__1d` |
| BINANCE:FHEUSDT.P | FHE | 602 | 0 |  |  |  | 0.336 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FHEUSDT.P__1d` |
| BINANCE:TRIAUSDT.P | TRIA | 302 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TRIAUSDT.P__1d` |
| BINANCE:VTHOUSDT.P | VTHO | 682 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-VTHOUSDT.P__1d` |
| BINANCE:NOTUSDT.P | NOT | 933 | 0 |  |  |  | 0.411 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NOTUSDT.P__1d` |
| BINANCE:HOLOUSDT.P | HOLO | 450 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-HOLOUSDT.P__1d` |
| BINANCE:DUSKUSDT.P | DUSK | 1793 | 0 |  |  |  | 0.827 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DUSKUSDT.P__1d` |
| BINANCE:DOGSUSDT.P | DOGS | 831 | 0 |  |  |  | 0.010 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DOGSUSDT.P__1d` |
| BINANCE:MEWUSDT.P | MEW | 901 | 0 |  |  |  | 0.209 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MEWUSDT.P__1d` |
| BINANCE:QTUMUSDT.P | QTUM | 2480 | 0 |  |  |  | -0.227 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-QTUMUSDT.P__1d` |
| BINANCE:BANDUSDT.P | BAND | 2320 | 1 | 100.0 |  | 0.290 | -0.019 | 0.29 | -0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BANDUSDT.P__1d` |
| BINANCE:AGLDUSDT.P | AGLD | 1225 | 0 |  |  |  | 0.862 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AGLDUSDT.P__1d` |
| BINANCE:TWTUSDT.P | TWT | 1128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TWTUSDT.P__1d` |
| BINANCE:CLANKERUSDT.P | CLANKER | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CLANKERUSDT.P__1d` |
| BINANCE:1MBABYDOGEUSDT.P | BABYDOGE | 810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1MBABYDOGEUSDT.P__1d` |
| BINANCE:METISUSDT.P | METIS | 998 | 0 |  |  |  | 0.086 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-METISUSDT.P__1d` |
| BINANCE:EDUUSDT.P | EDU | 1315 | 1 | 0.0 | 0.00 | -1.016 | 0.409 | -1.02 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-EDUUSDT.P__1d` |
| BINANCE:SWARMSUSDT.P | SWARMS | 697 | 0 |  |  |  | 0.430 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SWARMSUSDT.P__1d` |
| BINANCE:USTCUSDT.P | USTC | 1104 | 0 |  |  |  | 0.501 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-USTCUSDT.P__1d` |
| BINANCE:POLYXUSDT.P | POLYX | 1137 | 0 |  |  |  | 0.221 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-POLYXUSDT.P__1d` |
| BINANCE:ZRXUSDT.P | ZRX | 2355 | 0 |  |  |  | 0.483 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ZRXUSDT.P__1d` |
| BINANCE:C98USDT.P | C98 | 1929 | 0 |  |  |  | 0.324 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-C98USDT.P__1d` |
| BINANCE:FOLKSUSDT.P | FOLKS | 394 | 0 |  |  |  | -0.007 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FOLKSUSDT.P__1d` |
| BINANCE:GRIFFAINUSDT.P | GRIFFAIN | 702 | 0 |  |  |  | 0.300 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-GRIFFAINUSDT.P__1d` |
| BINANCE:ACHUSDT.P | ACH | 1382 | 0 |  |  |  | 0.206 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ACHUSDT.P__1d` |
| BINANCE:LUMIAUSDT.P | LUMIA | 717 | 1 | 100.0 |  | 0.841 | 0.402 | 0.84 | -0.1 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-LUMIAUSDT.P__1d` |
| BINANCE:ARCUSDT.P | ARC | 687 | 1 | 100.0 |  | 0.497 | 0.495 | 0.50 | 0.0 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ARCUSDT.P__1d` |
| BINANCE:MAVIAUSDT.P | MAVIA | 619 | 0 |  |  |  | 0.402 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MAVIAUSDT.P__1d` |
| BINANCE:CARVUSDT.P | CARV | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CARVUSDT.P__1d` |
| BINANCE:MIRAUSDT.P | MIRA | 435 | 0 |  |  |  | 0.737 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MIRAUSDT.P__1d` |
| BINANCE:DEEPUSDT.P | DEEP | 592 | 0 |  |  |  | -1.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DEEPUSDT.P__1d` |
| BINANCE:AXLUSDT.P | AXL | 1009 | 0 |  |  |  | 0.230 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AXLUSDT.P__1d` |
| BINANCE:BELUSDT.P | BEL | 2208 | 2 | 100.0 |  | 0.770 | 0.357 | 1.55 | -0.1 | 5/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BELUSDT.P__1d` |
| BINANCE:WETUSDT.P | WET | 360 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-WETUSDT.P__1d` |
| BINANCE:POWERUSDT.P | POWER | 364 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-POWERUSDT.P__1d` |
| BINANCE:COAIUSDT.P | COAI | 436 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-COAIUSDT.P__1d` |
| BINANCE:JOEUSDT.P | JOE | 1347 | 0 |  |  |  | -0.147 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-JOEUSDT.P__1d` |
| BINANCE:RECALLUSDT.P | RECALL | 416 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RECALLUSDT.P__1d` |
| BINANCE:FIDAUSDT.P | FIDA | 807 | 0 |  |  |  | 0.571 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FIDAUSDT.P__1d` |
| BINANCE:TURTLEUSDT.P | TURTLE | 409 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TURTLEUSDT.P__1d` |
| BINANCE:XNYUSDT.P | XNY | 479 | 0 |  |  |  | 0.351 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XNYUSDT.P__1d` |
| BINANCE:TOSHIUSDT.P | TOSHI | 444 | 0 |  |  |  | -0.297 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TOSHIUSDT.P__1d` |
| BINANCE:CELRUSDT.P | CELR | 2077 | 1 | 0.0 | 0.00 | -0.002 | 0.566 | -0.00 | -0.2 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CELRUSDT.P__1d` |
| BINANCE:ILVUSDT.P | ILV | 1121 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ILVUSDT.P__1d` |
| BINANCE:CGPTUSDT.P | CGPT | 715 | 0 |  |  |  | -0.396 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CGPTUSDT.P__1d` |
| BINANCE:SPORTFUNUSDT.P | SPORTFUN | 323 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SPORTFUNUSDT.P__1d` |
| BINANCE:MTLUSDT.P | MTL | 2075 | 1 | 100.0 |  | 0.219 | 0.723 | 0.22 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MTLUSDT.P__1d` |
| BINANCE:CHRUSDT.P | CHR | 2094 | 1 | 100.0 |  | 0.239 | 0.553 | 0.24 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CHRUSDT.P__1d` |
| BINANCE:RONINUSDT.P | RONIN | 1033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-RONINUSDT.P__1d` |
| BINANCE:BASUSDT.P | BAS | 466 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BASUSDT.P__1d` |
| BINANCE:1000CHEEMSUSDT.P | CHEEMS | 740 | 0 |  |  |  | 0.912 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000CHEEMSUSDT.P__1d` |
| BINANCE:STEEMUSDT.P | STEEM | 1123 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-STEEMUSDT.P__1d` |
| BINANCE:WOOUSDT.P | WOO | 1702 | 1 | 0.0 | 0.00 | -0.076 | 0.634 | -0.08 | -0.2 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-WOOUSDT.P__1d` |
| BINANCE:BRETTUSDT.P | BRETT | 837 | 0 |  |  |  | -0.152 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BRETTUSDT.P__1d` |
| BINANCE:SLPUSDT.P | SLP | 500 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SLPUSDT.P__1d` |
| BINANCE:TAIKOUSDT.P | TAIKO | 542 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-TAIKOUSDT.P__1d` |
| BINANCE:CTSIUSDT.P | CTSI | 1866 | 1 | 100.0 |  | 0.238 | 0.493 | 0.24 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CTSIUSDT.P__1d` |
| BINANCE:UMAUSDT.P | UMA | 1305 | 0 |  |  |  | 0.442 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-UMAUSDT.P__1d` |
| BINANCE:BSVUSDT.P | BSV | 1142 | 0 |  |  |  | 0.347 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BSVUSDT.P__1d` |
| BINANCE:OGUSDT.P | OG | 572 | 0 |  |  |  | -0.071 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-OGUSDT.P__1d` |
| BINANCE:AZTECUSDT.P | AZTEC | 297 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AZTECUSDT.P__1d` |
| BINANCE:FLUXUSDT.P | FLUX | 823 | 0 |  |  |  | -0.169 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FLUXUSDT.P__1d` |
| BINANCE:1000CATUSDT.P | CAT | 775 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000CATUSDT.P__1d` |
| BINANCE:XVSUSDT.P | XVS | 1332 | 2 | 50.0 | 2.06 | 0.141 | 0.323 | 0.28 | -0.8 | 3/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-XVSUSDT.P__1d` |
| BINANCE:PUNDIXUSDT.P | PUNDIX | 584 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-PUNDIXUSDT.P__1d` |
| BINANCE:KNCUSDT.P | KNC | 2357 | 0 |  |  |  | 0.599 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-KNCUSDT.P__1d` |
| BINANCE:ARPAUSDT.P | ARPA | 1873 | 1 | 100.0 |  | 0.202 | 0.552 | 0.20 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ARPAUSDT.P__1d` |
| BINANCE:ASTRUSDT.P | ASTR | 1390 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ASTRUSDT.P__1d` |
| BINANCE:ASRUSDT.P | ASR | 578 | 0 |  |  |  | -0.011 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ASRUSDT.P__1d` |
| BINANCE:AWEUSDT.P | AWE | 563 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-AWEUSDT.P__1d` |
| BINANCE:SPELLUSDT.P | SPELL | 1551 | 0 |  |  |  | 0.489 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SPELLUSDT.P__1d` |
| BINANCE:FIGHTUSDT.P | FIGHT | 316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FIGHTUSDT.P__1d` |
| BINANCE:BANANAUSDT.P | BANANA | 842 | 0 |  |  |  | 0.115 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BANANAUSDT.P__1d` |
| BINANCE:ALPINEUSDT.P | ALPINE | 578 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ALPINEUSDT.P__1d` |
| BINANCE:IOTXUSDT.P | IOTX | 1941 | 1 | 100.0 |  | 0.180 | 0.540 | 0.18 | 0.0 | 4/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-IOTXUSDT.P__1d` |
| BINANCE:NEWTUSDT.P | NEWT | 534 | 0 |  |  |  | 0.595 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-NEWTUSDT.P__1d` |
| BINANCE:SANTOSUSDT.P | SANTOS | 768 | 0 |  |  |  | -0.279 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SANTOSUSDT.P__1d` |
| BINANCE:FRAXUSDT.P | FRAX | 324 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-FRAXUSDT.P__1d` |
| BINANCE:MAVUSDT.P | MAV | 1255 | 0 |  |  |  | 0.456 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-MAVUSDT.P__1d` |
| BINANCE:CETUSUSDT.P | CETUS | 759 | 0 |  |  |  | 0.260 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CETUSUSDT.P__1d` |
| BINANCE:1000000MOGUSDT.P | MOG | 758 | 0 |  |  |  | -0.072 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-1000000MOGUSDT.P__1d` |
| BINANCE:BNTUSDT.P | BNT | 1213 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BNTUSDT.P__1d` |
| BINANCE:DIAUSDT.P | DIA | 794 | 0 |  |  |  | 0.271 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-DIAUSDT.P__1d` |
| BINANCE:BROCCOLIF3BUSDT.P | BROCCOLIF3B | 624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-BROCCOLIF3BUSDT.P__1d` |
| BINANCE:ALCHUSDT.P | ALCH | 697 | 1 | 0.0 | 0.00 | -1.008 | -0.063 | -1.01 | -1.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ALCHUSDT.P__1d` |
| BINANCE:SFPUSDT.P | SFP | 2110 | 0 |  |  |  | -0.175 | 0.00 | 0.0 | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-SFPUSDT.P__1d` |
| BINANCE:ETHWUSDT.P | ETHW | 1103 | 0 |  |  |  | 0.273 | 0.00 | 0.0 | 2/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-ETHWUSDT.P__1d` |
| BINANCE:CTKUSDT.P | CTK | 584 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.e14df0836e65.crypto-crash-rebound-v3-round-6-f1__BINANCE-CTKUSDT.P__1d` |

## Not tested

- BINANCE:BTWUSDT.P: only 184 1d bars since 2018-01-01 (need at least 200)
- BINANCE:PONSUSDT.P: only 90 1d bars since 2018-01-01 (need at least 200)
- BINANCE:SLXUSDT.P: only 187 1d bars since 2018-01-01 (need at least 200)
- BINANCE:GRAMUSDT.P: only 156 1d bars since 2018-01-01 (need at least 200)
- BINANCE:DOSUSDT.P: only 116 1d bars since 2018-01-01 (need at least 200)
- BINANCE:MARSCOINUSDT.P: only 95 1d bars since 2018-01-01 (need at least 200)
- BINANCE:CTUSDT.P: only 65 1d bars since 2018-01-01 (need at least 200)
- BINANCE:CAPUSDT.P: only 161 1d bars since 2018-01-01 (need at least 200)
- BINANCE:GRVTUSDT.P: only 127 1d bars since 2018-01-01 (need at least 200)
- BINANCE:REUSDT.P: only 170 1d bars since 2018-01-01 (need at least 200)
- BINANCE:ARXUSDT.P: only 165 1d bars since 2018-01-01 (need at least 200)
- BINANCE:DATAIPUSDT.P: only 155 1d bars since 2018-01-01 (need at least 200)
- BINANCE:CTRUSDT.P: only 191 1d bars since 2018-01-01 (need at least 200)
- BINANCE:ZESTUSDT.P: only 184 1d bars since 2018-01-01 (need at least 200)

## Caveats

- **Survivorship bias.** All Binance perps is today's list (config/universe/binance_top.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 496 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Spot bars stand in for perpetuals.** Costs: the tested symbol's taker fee each side (spot, or the perp fee for `.P`), slippage 2 bps on BTC and ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze can charge them far more).
- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account.
- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that died or were delisted are missing from the past, which flatters longs and hurts shorts.
- **Bars**: 1d bars, 24/7 in UTC; the rule windows count bars.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.crypto` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
