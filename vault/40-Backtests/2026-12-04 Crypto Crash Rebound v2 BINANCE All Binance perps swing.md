---
type: backtest
strategy: "[[Crypto Crash Rebound v2]]"
symbols: [BINANCE All Binance perps]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-12-04
---
# 2026-12-04 Crypto Crash Rebound v2 BINANCE All Binance perps swing

**Pooled result: works on 103 of 213 coins with trades (482 tested); pooled OOS expectancy +0.01R over 297 trades: positive but below the gates (needs 0.15R and profit factor 1.3)**

Spec `strategies/crypto-crash-rebound-v2.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 days (coins trade every day)); from 105 days it exits on the first close in profit) · universe All Binance perps, 496 coins · data from 2018-01-01 (the exchange public candles, funding charged) · costs: buy 0.05% / sell 0.05% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 482 / 213 / 103 |
| Positive share of stocks with trades | 48.4% |
| Median OOS expectancy (R) | -0.024 |
| Pooled OOS trades | 297 |
| Pooled OOS expectancy (R) | 0.014 |
| Pooled OOS win rate | 45.5% |
| Pooled OOS profit factor (in R) | 1.03 |
| Average trade, % of the position (net) | 1.24 |
| Average winner, % of the position (net) | 16.70 |
| Trades reaching the 10% minimum | 30.6% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 2 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 297 | ✅ |
| min_profit_factor | 1.30 | 1.03 | ❌ |
| max_drawdown_pct | 25 | 39.80 | ❌ |
| min_expectancy_r | 0.15 | 0.01 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.04 | ❌ |
| must_survive_2x_costs | True | 0.24 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **10,583** (5.83%), max drawdown -6.7%, 71 trades taken, 226 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:AXSUSDT.P | 3 | 66.7 | 24.83 | 1.241 |
| BINANCE:AAVEUSDT.P | 3 | 100.0 |  | 0.872 |
| BINANCE:ONEUSDT.P | 3 | 66.7 | 29.20 | 0.625 |
| BINANCE:RSRUSDT.P | 3 | 66.7 | 6.84 | 0.544 |
| BINANCE:OPUSDT.P | 4 | 50.0 | 1.82 | 0.283 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:COTIUSDT.P | 3 | 0.0 | 0.00 | -0.793 |
| BINANCE:WOOUSDT.P | 3 | 0.0 | 0.00 | -0.779 |
| BINANCE:RVNUSDT.P | 4 | 25.0 | 0.11 | -0.693 |
| BINANCE:APEUSDT.P | 3 | 33.3 | 0.17 | -0.573 |
| BINANCE:NEOUSDT.P | 3 | 33.3 | 0.20 | -0.559 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT.P | BTC | 2645 | 0 |  |  |  | -0.331 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BTCUSDT.P__1d` |
| BINANCE:ETHUSDT.P | ETH | 2565 | 1 | 100.0 |  | 1.804 | 0.219 | 1.80 | -0.6 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ETHUSDT.P__1d` |
| BINANCE:ZECUSDT.P | ZEC | 2495 | 2 | 50.0 | 0.69 | -0.154 | -0.132 | -0.32 | -1.8 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZECUSDT.P__1d` |
| BINANCE:SOLUSDT.P | SOL | 2273 | 2 | 50.0 | 2.22 | 0.647 | 0.254 | 1.27 | -1.8 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SOLUSDT.P__1d` |
| BINANCE:PORTALUSDT.P | PORTAL | 1010 | 0 |  |  |  | -0.672 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PORTALUSDT.P__1d` |
| BINANCE:XRPUSDT.P | XRP | 2525 | 1 | 100.0 |  | 0.161 | 0.424 | 0.16 | -0.2 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XRPUSDT.P__1d` |
| BINANCE:HYPEUSDT.P | HYPE | 554 | 0 |  |  |  | 0.322 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HYPEUSDT.P__1d` |
| BINANCE:WLFIUSDT.P | WLFI | 469 | 0 |  |  |  | 0.536 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-WLFIUSDT.P__1d` |
| BINANCE:EVAAUSDT.P | EVAA | 428 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.6 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-EVAAUSDT.P__1d` |
| BINANCE:NEARUSDT.P | NEAR | 2242 | 1 | 0.0 | 0.00 | -0.305 | 0.433 | -0.31 | -0.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NEARUSDT.P__1d` |
| BINANCE:1000PEPEUSDT.P | PEPE | 1310 | 1 | 100.0 |  | 0.566 | 0.459 | 0.57 | -0.5 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000PEPEUSDT.P__1d` |
| BINANCE:DOGEUSDT.P | DOGE | 2339 | 2 | 50.0 | 0.09 | -0.467 | 0.584 | -0.94 | -1.3 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DOGEUSDT.P__1d` |
| BINANCE:BNBUSDT.P | BNB | 2490 | 0 |  |  |  | 0.404 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BNBUSDT.P__1d` |
| BINANCE:TRUMPUSDT.P | TRUMP | 686 | 1 | 100.0 |  | 2.849 | 0.127 | 2.85 | -0.3 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TRUMPUSDT.P__1d` |
| BINANCE:BULLAUSDT.P | BULLA | 519 | 2 | 50.0 | 1.21 | 0.112 | 0.643 | 0.21 | -1.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BULLAUSDT.P__1d` |
| BINANCE:XMRUSDT.P | XMR | 2497 | 0 |  |  |  | 0.593 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XMRUSDT.P__1d` |
| BINANCE:PIEVERSEUSDT.P | PIEVERSE | 386 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PIEVERSEUSDT.P__1d` |
| BINANCE:MMTUSDT.P | MMT | 396 | 1 | 0.0 | 0.00 | -1.058 |  | -1.06 | -1.9 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MMTUSDT.P__1d` |
| BINANCE:INITUSDT.P | INIT | 598 | 0 |  |  |  | 0.253 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-INITUSDT.P__1d` |
| BINANCE:TAGUSDT.P | TAG | 498 | 0 |  |  |  | 1.052 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TAGUSDT.P__1d` |
| BINANCE:ENAUSDT.P | ENA | 977 | 0 |  |  |  | -0.065 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ENAUSDT.P__1d` |
| BINANCE:CFGUSDT.P | CFG | 264 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CFGUSDT.P__1d` |
| BINANCE:UNIUSDT.P | UNI | 2269 | 1 | 100.0 |  | 0.212 | 0.270 | 0.21 | -0.3 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-UNIUSDT.P__1d` |
| BINANCE:AKEUSDT.P | AKE | 435 | 0 |  |  |  | 1.478 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AKEUSDT.P__1d` |
| BINANCE:LINKUSDT.P | LINK | 2514 | 1 | 100.0 |  | 0.109 | 0.387 | 0.11 | -0.3 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LINKUSDT.P__1d` |
| BINANCE:SSVUSDT.P | SSV | 1380 | 1 | 100.0 |  | 0.599 | 0.182 | 0.60 | -1.0 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SSVUSDT.P__1d` |
| BINANCE:BLURUSDT.P | BLUR | 1317 | 1 | 0.0 | 0.00 | -1.053 | -0.081 | -1.05 | -2.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BLURUSDT.P__1d` |
| BINANCE:SUIUSDT.P | SUI | 1312 | 0 |  |  |  | 0.458 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SUIUSDT.P__1d` |
| BINANCE:ADAUSDT.P | ADA | 2500 | 2 | 50.0 | 5.87 | 0.238 | 0.482 | 0.48 | -1.0 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ADAUSDT.P__1d` |
| BINANCE:ACEUSDT.P | ACE | 1083 | 1 | 0.0 | 0.00 | -1.039 | -0.179 | -1.04 | -1.2 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ACEUSDT.P__1d` |
| BINANCE:BLESSUSDT.P | BLESS | 438 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BLESSUSDT.P__1d` |
| BINANCE:THEUSDT.P | THE | 738 | 1 | 0.0 | 0.00 | -1.060 | -1.019 | -1.06 | -1.5 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-THEUSDT.P__1d` |
| BINANCE:KAVAUSDT.P | KAVA | 2321 | 4 | 50.0 | 1.43 | 0.229 | 0.115 | 0.89 | -1.3 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KAVAUSDT.P__1d` |
| BINANCE:HAEDALUSDT.P | HAEDAL | 583 | 0 |  |  |  | -0.421 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HAEDALUSDT.P__1d` |
| BINANCE:WLDUSDT.P | WLD | 1230 | 0 |  |  |  | -0.400 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-WLDUSDT.P__1d` |
| BINANCE:TAOUSDT.P | TAO | 968 | 1 | 100.0 |  | 2.795 | -0.049 | 2.79 | -0.7 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TAOUSDT.P__1d` |
| BINANCE:LTCUSDT.P | LTC | 2522 | 0 |  |  |  | 0.725 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LTCUSDT.P__1d` |
| BINANCE:AVAXUSDT.P | AVAX | 2264 | 2 | 0.0 | 0.00 | -0.624 | 0.598 | -1.24 | -1.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AVAXUSDT.P__1d` |
| BINANCE:AAVEUSDT.P | AAVE | 2241 | 3 | 100.0 |  | 0.872 | 0.324 | 2.63 | -1.6 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AAVEUSDT.P__1d` |
| BINANCE:VELVETUSDT.P | VELVET | 508 | 0 |  |  |  | 1.332 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-VELVETUSDT.P__1d` |
| BINANCE:INJUSDT.P | INJ | 1571 | 3 | 33.3 | 1.47 | 0.194 | 0.290 | 0.56 | -1.1 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-INJUSDT.P__1d` |
| BINANCE:FILUSDT.P | FIL | 2241 | 2 | 0.0 | 0.00 | -0.526 | 0.161 | -1.05 | -1.3 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FILUSDT.P__1d` |
| BINANCE:BCHUSDT.P | BCH | 2543 | 0 |  |  |  | 0.329 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BCHUSDT.P__1d` |
| BINANCE:BIGTIMEUSDT.P | BIGTIME | 1150 | 1 | 0.0 | 0.00 | -1.058 | 0.521 | -1.06 | -1.6 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BIGTIMEUSDT.P__1d` |
| BINANCE:IDOLUSDT.P | IDOL | 519 | 1 | 100.0 |  | 0.414 |  | 0.41 | -0.6 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-IDOLUSDT.P__1d` |
| BINANCE:PUMPUSDT.P | PUMP | 513 | 0 |  |  |  | 0.239 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PUMPUSDT.P__1d` |
| BINANCE:LISTAUSDT.P | LISTA | 898 | 1 | 100.0 |  | 1.024 | -1.012 | 1.02 | -0.6 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LISTAUSDT.P__1d` |
| BINANCE:FETUSDT.P | FET | 1418 | 1 | 0.0 | 0.00 | -0.417 | 1.214 | -0.42 | -0.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FETUSDT.P__1d` |
| BINANCE:VVVUSDT.P | VVV | 675 | 0 |  |  |  | 1.127 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-VVVUSDT.P__1d` |
| BINANCE:ROBOUSDT.P | ROBO | 281 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ROBOUSDT.P__1d` |
| BINANCE:TRXUSDT.P | TRX | 2516 | 0 |  |  |  | 0.846 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TRXUSDT.P__1d` |
| BINANCE:SKYUSDT.P | SKY | 452 | 1 | 100.0 |  | 0.390 |  | 0.39 | -0.5 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SKYUSDT.P__1d` |
| BINANCE:SEIUSDT.P | SEI | 1206 | 0 |  |  |  | 0.890 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SEIUSDT.P__1d` |
| BINANCE:TLMUSDT.P | TLM | 1346 | 0 |  |  |  | 0.329 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TLMUSDT.P__1d` |
| BINANCE:LITUSDT.P | LIT | 347 | 0 |  |  |  | 2.201 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LITUSDT.P__1d` |
| BINANCE:ARBUSDT.P | ARB | 1353 | 1 | 0.0 | 0.00 | -0.642 | 0.544 | -0.64 | -1.3 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ARBUSDT.P__1d` |
| BINANCE:ICNTUSDT.P | ICNT | 520 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ICNTUSDT.P__1d` |
| BINANCE:HEIUSDT.P | HEI | 660 | 0 |  |  |  | -0.319 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HEIUSDT.P__1d` |
| BINANCE:COOKIEUSDT.P | COOKIE | 697 | 0 |  |  |  | -0.447 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-COOKIEUSDT.P__1d` |
| BINANCE:DOTUSDT.P | DOT | 2296 | 2 | 50.0 | 0.05 | -0.508 | 0.286 | -1.02 | -1.8 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DOTUSDT.P__1d` |
| BINANCE:ZROUSDT.P | ZRO | 898 | 0 |  |  |  | -0.243 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZROUSDT.P__1d` |
| BINANCE:QNTUSDT.P | QNT | 1507 | 0 |  |  |  | 0.650 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-QNTUSDT.P__1d` |
| BINANCE:XLMUSDT.P | XLM | 2511 | 1 | 0.0 | 0.00 | -0.135 | 0.287 | -0.13 | -0.3 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XLMUSDT.P__1d` |
| BINANCE:ONDOUSDT.P | ONDO | 1050 | 0 |  |  |  | 0.051 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ONDOUSDT.P__1d` |
| BINANCE:ELSAUSDT.P | ELSA | 317 | 0 |  |  |  | 0.584 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ELSAUSDT.P__1d` |
| BINANCE:ETHFIUSDT.P | ETHFI | 992 | 1 | 100.0 |  | 1.339 | 0.220 | 1.34 | -0.4 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ETHFIUSDT.P__1d` |
| BINANCE:HBARUSDT.P | HBAR | 2089 | 1 | 100.0 |  | 0.206 | 0.936 | 0.21 | -0.3 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HBARUSDT.P__1d` |
| BINANCE:AIOTUSDT.P | AIOT | 584 | 1 | 100.0 |  | 1.391 | 0.580 | 1.39 | -0.0 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AIOTUSDT.P__1d` |
| BINANCE:MANTRAUSDT.P | MANTRA | 276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MANTRAUSDT.P__1d` |
| BINANCE:ASTERUSDT.P | ASTER | 442 | 0 |  |  |  | -0.674 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ASTERUSDT.P__1d` |
| BINANCE:ICPUSDT.P | ICP | 1530 | 1 | 0.0 | 0.00 | -0.116 | 0.627 | -0.12 | -0.6 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ICPUSDT.P__1d` |
| BINANCE:SOPHUSDT.P | SOPH | 556 | 1 | 0.0 | 0.00 | -1.016 | 0.556 | -1.02 | -1.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SOPHUSDT.P__1d` |
| BINANCE:1000SHIBUSDT.P | SHIB | 2035 | 1 | 100.0 |  | 0.215 | 0.923 | 0.21 | -0.4 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000SHIBUSDT.P__1d` |
| BINANCE:TIAUSDT.P | TIA | 1131 | 0 |  |  |  | 1.068 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TIAUSDT.P__1d` |
| BINANCE:NIGHTUSDT.P | NIGHT | 360 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NIGHTUSDT.P__1d` |
| BINANCE:APTUSDT.P | APT | 1508 | 1 | 0.0 | 0.00 | -1.062 | 0.129 | -1.06 | -1.4 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-APTUSDT.P__1d` |
| BINANCE:XPINUSDT.P | XPIN | 449 | 1 | 100.0 |  | 0.606 |  | 0.61 | -0.1 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XPINUSDT.P__1d` |
| BINANCE:SENTUSDT.P | SENT | 386 | 0 |  |  |  | 1.482 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SENTUSDT.P__1d` |
| BINANCE:OPUSDT.P | OP | 1648 | 4 | 50.0 | 1.82 | 0.283 | 1.156 | 1.12 | -1.3 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-OPUSDT.P__1d` |
| BINANCE:MOVEUSDT.P | MOVE | 726 | 1 | 100.0 |  | 1.470 | -0.399 | 1.47 | -0.6 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MOVEUSDT.P__1d` |
| BINANCE:ARIAUSDT.P | ARIA | 458 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ARIAUSDT.P__1d` |
| BINANCE:WIFUSDT.P | WIF | 1052 | 1 | 0.0 | 0.00 | -1.017 | 0.652 | -1.02 | -1.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-WIFUSDT.P__1d` |
| BINANCE:RENDERUSDT.P | RENDER | 862 | 0 |  |  |  | -0.527 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RENDERUSDT.P__1d` |
| BINANCE:PENGUUSDT.P | PENGU | 718 | 0 |  |  |  | -0.772 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PENGUUSDT.P__1d` |
| BINANCE:ONEUSDT.P | ONE | 2088 | 3 | 66.7 | 29.20 | 0.625 | -0.274 | 1.87 | -0.5 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ONEUSDT.P__1d` |
| BINANCE:CRVUSDT.P | CRV | 2286 | 2 | 100.0 |  | 0.871 | -0.123 | 1.74 | -0.3 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CRVUSDT.P__1d` |
| BINANCE:XPLUSDT.P | XPL | 470 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XPLUSDT.P__1d` |
| BINANCE:OPGUSDT.P | OPG | 227 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-OPGUSDT.P__1d` |
| BINANCE:ATOMUSDT.P | ATOM | 2493 | 1 | 0.0 | 0.00 | -0.003 | 0.863 | -0.00 | -0.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ATOMUSDT.P__1d` |
| BINANCE:1000BONKUSDT.P | BONK | 1109 | 1 | 100.0 |  | 1.279 | 0.426 | 1.28 | -0.5 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000BONKUSDT.P__1d` |
| BINANCE:ETCUSDT.P | ETC | 2515 | 1 | 100.0 |  | 0.293 | 0.986 | 0.29 | -0.3 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ETCUSDT.P__1d` |
| BINANCE:MONUSDT.P | MON | 421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MONUSDT.P__1d` |
| BINANCE:STRKUSDT.P | STRK | 1019 | 0 |  |  |  | -0.514 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-STRKUSDT.P__1d` |
| BINANCE:VIRTUALUSDT.P | VIRTUAL | 725 | 0 |  |  |  | 0.036 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-VIRTUALUSDT.P__1d` |
| BINANCE:RIFUSDT.P | RIF | 1141 | 0 |  |  |  | 0.691 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RIFUSDT.P__1d` |
| BINANCE:JCTUSDT.P | JCT | 390 | 1 | 0.0 | 0.00 | -1.010 | 0.005 | -1.01 | -1.2 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-JCTUSDT.P__1d` |
| BINANCE:1000LUNCUSDT.P | LUNC | 1548 | 1 | 100.0 |  | 0.412 | 0.069 | 0.41 | -0.2 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000LUNCUSDT.P__1d` |
| BINANCE:DASHUSDT.P | DASH | 2496 | 0 |  |  |  | 0.514 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DASHUSDT.P__1d` |
| BINANCE:BANKUSDT.P | BANK | 596 | 0 |  |  |  | -1.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BANKUSDT.P__1d` |
| BINANCE:GALAUSDT.P | GALA | 1904 | 3 | 33.3 | 1.57 | 0.210 | 0.670 | 0.61 | -1.0 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GALAUSDT.P__1d` |
| BINANCE:SPACEUSDT.P | SPACE | 316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SPACEUSDT.P__1d` |
| BINANCE:LDOUSDT.P | LDO | 1535 | 2 | 100.0 |  | 0.594 | -0.073 | 1.19 | -0.6 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LDOUSDT.P__1d` |
| BINANCE:TAUSDT.P | TA | 502 | 1 | 100.0 |  | 1.599 |  | 1.60 | -0.0 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TAUSDT.P__1d` |
| BINANCE:MEUSDT.P | ME | 725 | 0 |  |  |  | 0.322 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MEUSDT.P__1d` |
| BINANCE:FARTCOINUSDT.P | FARTCOIN | 715 | 1 | 100.0 |  | 1.465 | 0.832 | 1.47 | -0.6 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FARTCOINUSDT.P__1d` |
| BINANCE:MELANIAUSDT.P | MELANIA | 684 | 1 | 100.0 |  | 1.542 | 0.166 | 1.54 | -0.2 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MELANIAUSDT.P__1d` |
| BINANCE:AEROUSDT.P | AERO | 731 | 1 | 100.0 |  | 1.769 | -0.648 | 1.77 | -0.3 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AEROUSDT.P__1d` |
| BINANCE:HUMAUSDT.P | HUMA | 558 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HUMAUSDT.P__1d` |
| BINANCE:USELESSUSDT.P | USELESS | 477 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-USELESSUSDT.P__1d` |
| BINANCE:PENDLEUSDT.P | PENDLE | 1226 | 1 | 0.0 | 0.00 | -1.019 | 0.453 | -1.02 | -1.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PENDLEUSDT.P__1d` |
| BINANCE:PYTHUSDT.P | PYTH | 1109 | 1 | 100.0 |  | 1.714 | 0.067 | 1.71 | -0.2 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PYTHUSDT.P__1d` |
| BINANCE:ATUSDT.P | AT | 402 | 1 | 0.0 | 0.00 | -1.030 |  | -1.03 | -1.3 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ATUSDT.P__1d` |
| BINANCE:MAGICUSDT.P | MAGIC | 1410 | 2 | 50.0 | 0.42 | -0.306 | 0.474 | -0.62 | -1.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MAGICUSDT.P__1d` |
| BINANCE:PROMUSDT.P | PROM | 689 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PROMUSDT.P__1d` |
| BINANCE:STXUSDT.P | STX | 1383 | 1 | 0.0 | 0.00 | -1.061 | 0.628 | -1.06 | -1.7 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-STXUSDT.P__1d` |
| BINANCE:YBUSDT.P | YB | 421 | 1 | 0.0 | 0.00 | -1.047 |  | -1.05 | -1.4 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-YBUSDT.P__1d` |
| BINANCE:NOMUSDT.P | NOM | 430 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NOMUSDT.P__1d` |
| BINANCE:AGTUSDT.P | AGT | 564 | 0 |  |  |  | -0.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AGTUSDT.P__1d` |
| BINANCE:RIVERUSDT.P | RIVER | 414 | 1 | 0.0 | 0.00 | -1.013 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RIVERUSDT.P__1d` |
| BINANCE:REZUSDT.P | REZ | 949 | 0 |  |  |  | 1.296 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-REZUSDT.P__1d` |
| BINANCE:SANDUSDT.P | SAND | 2140 | 2 | 100.0 |  | 0.894 | 0.711 | 1.79 | -0.7 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SANDUSDT.P__1d` |
| BINANCE:JTOUSDT.P | JTO | 1093 | 0 |  |  |  | 0.059 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-JTOUSDT.P__1d` |
| BINANCE:GUNUSDT.P | GUN | 614 | 0 |  |  |  | -0.178 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GUNUSDT.P__1d` |
| BINANCE:CYBERUSDT.P | CYBER | 1202 | 1 | 100.0 |  | 0.203 | -0.004 | 0.20 | -0.8 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CYBERUSDT.P__1d` |
| BINANCE:SKYAIUSDT.P | SKYAI | 571 | 0 |  |  |  | 1.541 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SKYAIUSDT.P__1d` |
| BINANCE:ALGOUSDT.P | ALGO | 2363 | 1 | 100.0 |  | 0.419 | 0.702 | 0.42 | -0.0 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ALGOUSDT.P__1d` |
| BINANCE:FFUSDT.P | FF | 432 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FFUSDT.P__1d` |
| BINANCE:0GUSDT.P | 0G | 444 | 0 |  |  |  | -1.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-0GUSDT.P__1d` |
| BINANCE:PIPPINUSDT.P | PIPPIN | 680 | 1 | 100.0 |  | 3.388 | 1.029 | 3.39 | -0.5 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PIPPINUSDT.P__1d` |
| BINANCE:RAYSOLUSDT.P | RAYSOL | 725 | 1 | 100.0 |  | 1.367 | 0.079 | 1.37 | -0.6 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RAYSOLUSDT.P__1d` |
| BINANCE:ERAUSDT.P | ERA | 506 | 0 |  |  |  | -0.792 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ERAUSDT.P__1d` |
| BINANCE:INXUSDT.P | INX | 309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-INXUSDT.P__1d` |
| BINANCE:RUNEUSDT.P | RUNE | 2283 | 2 | 100.0 |  | 0.902 | 0.103 | 1.81 | -0.3 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RUNEUSDT.P__1d` |
| BINANCE:LABUSDT.P | LAB | 414 | 1 | 100.0 |  | 0.574 |  | 0.57 | -0.1 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LABUSDT.P__1d` |
| BINANCE:BERAUSDT.P | BERA | 667 | 1 | 0.0 | 0.00 | -1.058 | -0.697 | -1.06 | -2.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BERAUSDT.P__1d` |
| BINANCE:ACTUSDT.P | ACT | 754 | 1 | 100.0 |  | 0.581 | -0.039 | 0.58 | -1.1 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ACTUSDT.P__1d` |
| BINANCE:SAHARAUSDT.P | SAHARA | 527 | 0 |  |  |  | -1.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SAHARAUSDT.P__1d` |
| BINANCE:METUSDT.P | MET | 420 | 0 |  |  |  | 1.662 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-METUSDT.P__1d` |
| BINANCE:DODOXUSDT.P | DODOX | 1215 | 0 |  |  |  | 0.437 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DODOXUSDT.P__1d` |
| BINANCE:BREVUSDT.P | BREV | 340 | 0 |  |  |  | 0.583 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BREVUSDT.P__1d` |
| BINANCE:MOODENGUSDT.P | MOODENG | 771 | 1 | 100.0 |  | 0.382 | -0.080 | 0.38 | -1.1 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MOODENGUSDT.P__1d` |
| BINANCE:AIGENSYNUSDT.P | AIGENSYN | 220 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AIGENSYNUSDT.P__1d` |
| BINANCE:CCUSDT.P | CC | 400 | 1 | 100.0 |  | 0.591 |  | 0.59 | -0.6 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CCUSDT.P__1d` |
| BINANCE:BEATUSDT.P | BEAT | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BEATUSDT.P__1d` |
| BINANCE:ENSOUSDT.P | ENSO | 417 | 1 | 0.0 | 0.00 | -1.017 | 1.532 | -1.02 | -1.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ENSOUSDT.P__1d` |
| BINANCE:AVAUSDT.P | AVA | 722 | 0 |  |  |  | 0.340 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AVAUSDT.P__1d` |
| BINANCE:CAKEUSDT.P | CAKE | 1129 | 0 |  |  |  | 0.128 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CAKEUSDT.P__1d` |
| BINANCE:KITEUSDT.P | KITE | 402 | 1 | 0.0 | 0.00 | -0.043 | -1.022 | -0.04 | -0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KITEUSDT.P__1d` |
| BINANCE:ZAMAUSDT.P | ZAMA | 330 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZAMAUSDT.P__1d` |
| BINANCE:EIGENUSDT.P | EIGEN | 795 | 0 |  |  |  | -0.667 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-EIGENUSDT.P__1d` |
| BINANCE:VETUSDT.P | VET | 2486 | 2 | 50.0 | 8.33 | 0.253 | 0.318 | 0.51 | -0.8 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-VETUSDT.P__1d` |
| BINANCE:BARDUSDT.P | BARD | 443 | 0 |  |  |  | -1.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BARDUSDT.P__1d` |
| BINANCE:CLOUSDT.P | CLO | 417 | 1 | 100.0 |  | 2.013 |  | 2.01 | -0.0 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CLOUSDT.P__1d` |
| BINANCE:BATUSDT.P | BAT | 2487 | 1 | 0.0 | 0.00 | -1.018 | 0.857 | -1.02 | -1.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BATUSDT.P__1d` |
| BINANCE:ZILUSDT.P | ZIL | 2361 | 3 | 33.3 | 0.52 | -0.180 | 0.723 | -0.55 | -1.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZILUSDT.P__1d` |
| BINANCE:STABLEUSDT.P | STABLE | 394 | 1 | 100.0 |  | 2.148 |  | 2.15 | -0.3 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-STABLEUSDT.P__1d` |
| BINANCE:HOTUSDT.P | HOT | 2076 | 1 | 0.0 | 0.00 | -0.025 | 0.628 | -0.02 | -0.3 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HOTUSDT.P__1d` |
| BINANCE:IRYSUSDT.P | IRYS | 374 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-IRYSUSDT.P__1d` |
| BINANCE:BMTUSDT.P | BMT | 628 | 1 | 100.0 |  | 0.588 | -0.115 | 0.59 | -0.8 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BMTUSDT.P__1d` |
| BINANCE:TRBUSDT.P | TRB | 2284 | 4 | 75.0 | 1.57 | 0.150 | 0.986 | 0.59 | -1.1 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TRBUSDT.P__1d` |
| BINANCE:AVAAIUSDT.P | AVAAI | 687 | 1 | 100.0 |  | 1.314 | 0.613 | 1.31 | -0.3 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AVAAIUSDT.P__1d` |
| BINANCE:POLUSDT.P | POL | 813 | 0 |  |  |  | 0.225 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-POLUSDT.P__1d` |
| BINANCE:ORDIUSDT.P | ORDI | 1124 | 0 |  |  |  | 0.659 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ORDIUSDT.P__1d` |
| BINANCE:CFXUSDT.P | CFX | 1384 | 2 | 50.0 | 1.45 | 0.242 | 0.221 | 0.47 | -1.1 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CFXUSDT.P__1d` |
| BINANCE:GRASSUSDT.P | GRASS | 757 | 0 |  |  |  | -0.438 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GRASSUSDT.P__1d` |
| BINANCE:BABYUSDT.P | BABY | 609 | 0 |  |  |  | 1.148 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BABYUSDT.P__1d` |
| BINANCE:GUAUSDT.P | GUA | 349 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GUAUSDT.P__1d` |
| BINANCE:ONUSDT.P | ON | 407 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ONUSDT.P__1d` |
| BINANCE:SPKUSDT.P | SPK | 536 | 0 |  |  |  | 0.397 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SPKUSDT.P__1d` |
| BINANCE:GTCUSDT.P | GTC | 2003 | 3 | 33.3 | 0.93 | -0.026 | 0.748 | -0.09 | -1.3 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GTCUSDT.P__1d` |
| BINANCE:BOMEUSDT.P | BOME | 994 | 1 | 0.0 | 0.00 | -1.017 | 0.449 | -1.02 | -1.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BOMEUSDT.P__1d` |
| BINANCE:ALICEUSDT.P | ALICE | 2090 | 0 |  |  |  | 0.750 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ALICEUSDT.P__1d` |
| BINANCE:JSTUSDT.P | JST | 586 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-JSTUSDT.P__1d` |
| BINANCE:MEGAUSDT.P | MEGA | 309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MEGAUSDT.P__1d` |
| BINANCE:ARUSDT.P | AR | 1894 | 2 | 0.0 | 0.00 | -0.581 | 0.430 | -1.16 | -1.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ARUSDT.P__1d` |
| BINANCE:BEAMXUSDT.P | BEAMX | 1114 | 0 |  |  |  | 1.054 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BEAMXUSDT.P__1d` |
| BINANCE:CHIPUSDT.P | CHIP | 233 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CHIPUSDT.P__1d` |
| BINANCE:LAYERUSDT.P | LAYER | 662 | 1 | 100.0 |  | 0.601 | 1.196 | 0.60 | -1.2 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LAYERUSDT.P__1d` |
| BINANCE:COLLECTUSDT.P | COLLECT | 339 | 0 |  |  |  | 1.787 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-COLLECTUSDT.P__1d` |
| BINANCE:2ZUSDT.P | 2Z | 429 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-2ZUSDT.P__1d` |
| BINANCE:CYSUSDT.P | CYS | 358 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CYSUSDT.P__1d` |
| BINANCE:LSKUSDT.P | LSK | 1045 | 0 |  |  |  | 0.670 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LSKUSDT.P__1d` |
| BINANCE:SAGAUSDT.P | SAGA | 970 | 1 | 100.0 |  | 0.077 | -0.230 | 0.08 | -0.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SAGAUSDT.P__1d` |
| BINANCE:PIXELUSDT.P | PIXEL | 1020 | 1 | 0.0 | 0.00 | -1.051 | 0.117 | -1.05 | -1.5 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PIXELUSDT.P__1d` |
| BINANCE:PRLUSDT.P | PRL | 248 | 1 | 100.0 |  | 0.572 |  | 0.57 | -0.8 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PRLUSDT.P__1d` |
| BINANCE:MAGMAUSDT.P | MAGMA | 339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MAGMAUSDT.P__1d` |
| BINANCE:APRUSDT.P | APR | 408 | 1 | 0.0 | 0.00 | -1.010 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-APRUSDT.P__1d` |
| BINANCE:HYPERUSDT.P | HYPER | 592 | 0 |  |  |  | -0.002 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HYPERUSDT.P__1d` |
| BINANCE:GMXUSDT.P | GMX | 1387 | 0 |  |  |  | 0.213 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GMXUSDT.P__1d` |
| BINANCE:ZENUSDT.P | ZEN | 2202 | 1 | 100.0 |  | 0.582 | 0.768 | 0.58 | -0.8 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZENUSDT.P__1d` |
| BINANCE:AXSUSDT.P | AXS | 2206 | 3 | 66.7 | 24.83 | 1.241 | 0.389 | 3.75 | -0.5 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AXSUSDT.P__1d` |
| BINANCE:GIGGLEUSDT.P | GIGGLE | 422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GIGGLEUSDT.P__1d` |
| BINANCE:APEUSDT.P | APE | 1724 | 3 | 33.3 | 0.17 | -0.573 | 0.211 | -1.72 | -2.4 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-APEUSDT.P__1d` |
| BINANCE:XTZUSDT.P | XTZ | 2494 | 2 | 50.0 | 0.29 | -0.377 | 0.703 | -0.76 | -1.3 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XTZUSDT.P__1d` |
| BINANCE:AINUSDT.P | AIN | 513 | 0 |  |  |  | 1.376 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AINUSDT.P__1d` |
| BINANCE:FOGOUSDT.P | FOGO | 329 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -2.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FOGOUSDT.P__1d` |
| BINANCE:CHZUSDT.P | CHZ | 2144 | 1 | 0.0 | 0.00 | -0.019 | 0.426 | -0.02 | -0.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CHZUSDT.P__1d` |
| BINANCE:GPSUSDT.P | GPS | 656 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GPSUSDT.P__1d` |
| BINANCE:RAREUSDT.P | RARE | 842 | 0 |  |  |  | 0.010 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RAREUSDT.P__1d` |
| BINANCE:UAIUSDT.P | UAI | 394 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-UAIUSDT.P__1d` |
| BINANCE:MUBARAKUSDT.P | MUBARAK | 628 | 0 |  |  |  | 0.214 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MUBARAKUSDT.P__1d` |
| BINANCE:XAIUSDT.P | XAI | 1061 | 1 | 0.0 | 0.00 | -1.060 | 0.447 | -1.06 | -1.6 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XAIUSDT.P__1d` |
| BINANCE:BANUSDT.P | BAN | 747 | 0 |  |  |  | -0.127 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BANUSDT.P__1d` |
| BINANCE:HANAUSDT.P | HANA | 435 | 1 | 0.0 | 0.00 | -1.012 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HANAUSDT.P__1d` |
| BINANCE:BICOUSDT.P | BICO | 1164 | 0 |  |  |  | 0.516 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BICOUSDT.P__1d` |
| BINANCE:KAITOUSDT.P | KAITO | 653 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KAITOUSDT.P__1d` |
| BINANCE:RESOLVUSDT.P | RESOLV | 543 | 0 |  |  |  | -0.281 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RESOLVUSDT.P__1d` |
| BINANCE:USUALUSDT.P | USUAL | 717 | 1 | 100.0 |  | 0.571 | -0.574 | 0.57 | -0.7 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-USUALUSDT.P__1d` |
| BINANCE:MINAUSDT.P | MINA | 1397 | 2 | 0.0 | 0.00 | -0.616 | 0.690 | -1.31 | -1.6 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MINAUSDT.P__1d` |
| BINANCE:ZKUSDT.P | ZK | 901 | 1 | 100.0 |  | 1.228 | 0.836 | 1.23 | -0.2 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZKUSDT.P__1d` |
| BINANCE:ESPORTSUSDT.P | ESPORTS | 494 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ESPORTSUSDT.P__1d` |
| BINANCE:SPXUSDT.P | SPX | 725 | 0 |  |  |  | -1.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SPXUSDT.P__1d` |
| BINANCE:PNUTUSDT.P | PNUT | 754 | 1 | 100.0 |  | 0.809 | -0.312 | 0.81 | -0.3 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PNUTUSDT.P__1d` |
| BINANCE:1000FLOKIUSDT.P | FLOKI | 1309 | 0 |  |  |  | 0.596 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000FLOKIUSDT.P__1d` |
| BINANCE:KERNELUSDT.P | KERNEL | 600 | 0 |  |  |  | -0.317 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KERNELUSDT.P__1d` |
| BINANCE:PHAROSUSDT.P | PHAROS | 205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PHAROSUSDT.P__1d` |
| BINANCE:THETAUSDT.P | THETA | 2383 | 4 | 50.0 | 0.85 | -0.073 | 0.332 | -0.32 | -2.1 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-THETAUSDT.P__1d` |
| BINANCE:ORCAUSDT.P | ORCA | 729 | 0 |  |  |  | -0.034 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ORCAUSDT.P__1d` |
| BINANCE:MORPHOUSDT.P | MORPHO | 738 | 0 |  |  |  | -0.202 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MORPHOUSDT.P__1d` |
| BINANCE:BIRBUSDT.P | BIRB | 310 | 1 | 100.0 |  | 1.464 |  | 1.46 | -0.2 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BIRBUSDT.P__1d` |
| BINANCE:IOTAUSDT.P | IOTA | 2488 | 2 | 0.0 | 0.00 | -0.584 | 0.413 | -1.17 | -1.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-IOTAUSDT.P__1d` |
| BINANCE:SHELLUSDT.P | SHELL | 656 | 0 |  |  |  | 0.308 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SHELLUSDT.P__1d` |
| BINANCE:DEXEUSDT.P | DEXE | 711 | 0 |  |  |  | 0.408 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DEXEUSDT.P__1d` |
| BINANCE:NEIROUSDT.P | NEIRO | 810 | 0 |  |  |  | 0.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NEIROUSDT.P__1d` |
| BINANCE:CVCUSDT.P | CVC | 568 | 0 |  |  |  | -0.237 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CVCUSDT.P__1d` |
| BINANCE:SCRUSDT.P | SCR | 774 | 1 | 0.0 | 0.00 | -1.060 | -0.661 | -1.06 | -1.4 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SCRUSDT.P__1d` |
| BINANCE:IOSTUSDT.P | IOST | 2479 | 2 | 50.0 | 0.03 | -0.525 | 0.371 | -1.05 | -1.7 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-IOSTUSDT.P__1d` |
| BINANCE:PLUMEUSDT.P | PLUME | 624 | 0 |  |  |  | -0.734 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PLUMEUSDT.P__1d` |
| BINANCE:TSTUSDT.P | TST | 664 | 0 |  |  |  | 0.309 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TSTUSDT.P__1d` |
| BINANCE:DOLOUSDT.P | DOLO | 583 | 0 |  |  |  | 1.134 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DOLOUSDT.P__1d` |
| BINANCE:DYDXUSDT.P | DYDX | 1912 | 1 | 0.0 | 0.00 | -0.119 | 0.544 | -0.12 | -0.3 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DYDXUSDT.P__1d` |
| BINANCE:BILLUSDT.P | BILL | 212 | 1 | 0.0 | 0.00 | -1.017 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BILLUSDT.P__1d` |
| BINANCE:POWRUSDT.P | POWR | 1135 | 1 | 0.0 | 0.00 | -1.062 | 0.635 | -1.06 | -1.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-POWRUSDT.P__1d` |
| BINANCE:HMSTRUSDT.P | HMSTR | 800 | 0 |  |  |  | -0.646 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HMSTRUSDT.P__1d` |
| BINANCE:BSBUSDT.P | BSB | 255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BSBUSDT.P__1d` |
| BINANCE:ALLOUSDT.P | ALLO | 389 | 0 |  |  |  | -1.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ALLOUSDT.P__1d` |
| BINANCE:GENIUSUSDT.P | GENIUS | 233 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GENIUSUSDT.P__1d` |
| BINANCE:GWEIUSDT.P | GWEI | 310 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GWEIUSDT.P__1d` |
| BINANCE:REDUSDT.P | RED | 639 | 1 | 100.0 |  | 1.131 | -0.379 | 1.13 | -0.5 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-REDUSDT.P__1d` |
| BINANCE:NILUSDT.P | NIL | 621 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NILUSDT.P__1d` |
| BINANCE:LYNUSDT.P | LYN | 425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LYNUSDT.P__1d` |
| BINANCE:MOVRUSDT.P | MOVR | 1075 | 0 |  |  |  | 0.649 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MOVRUSDT.P__1d` |
| BINANCE:RSRUSDT.P | RSR | 2238 | 3 | 66.7 | 6.84 | 0.544 | 0.371 | 1.64 | -0.7 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RSRUSDT.P__1d` |
| BINANCE:ROSEUSDT.P | ROSE | 1800 | 2 | 50.0 | 1.18 | 0.046 | 0.411 | 0.09 | -1.2 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ROSEUSDT.P__1d` |
| BINANCE:EGLDUSDT.P | EGLD | 2273 | 1 | 100.0 |  | 0.028 | -0.160 | 0.03 | -0.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-EGLDUSDT.P__1d` |
| BINANCE:IOUSDT.P | IO | 907 | 0 |  |  |  | 0.638 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-IOUSDT.P__1d` |
| BINANCE:ENSUSDT.P | ENS | 1831 | 3 | 33.3 | 1.59 | 0.214 | 0.951 | 0.62 | -1.4 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ENSUSDT.P__1d` |
| BINANCE:BTRUSDT.P | BTR | 465 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BTRUSDT.P__1d` |
| BINANCE:BIOUSDT.P | BIO | 701 | 0 |  |  |  | 0.145 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BIOUSDT.P__1d` |
| BINANCE:KGENUSDT.P | KGEN | 424 | 1 | 0.0 | 0.00 | -1.017 | 0.931 | -1.02 | -1.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KGENUSDT.P__1d` |
| BINANCE:CATIUSDT.P | CATI | 806 | 1 | 0.0 | 0.00 | -0.923 |  | -0.92 | -1.1 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CATIUSDT.P__1d` |
| BINANCE:BLUAIUSDT.P | BLUAI | 410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BLUAIUSDT.P__1d` |
| BINANCE:RVNUSDT.P | RVN | 2111 | 4 | 25.0 | 0.11 | -0.693 | 0.138 | -2.75 | -3.8 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RVNUSDT.P__1d` |
| BINANCE:USUSDT.P | US | 358 | 0 |  |  |  | -1.031 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-USUSDT.P__1d` |
| BINANCE:XVGUSDT.P | XVG | 1249 | 1 | 0.0 | 0.00 | -1.054 | 0.737 | -1.05 | -1.6 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XVGUSDT.P__1d` |
| BINANCE:WALUSDT.P | WAL | 618 | 1 | 0.0 | 0.00 | -1.018 | -0.734 | -1.02 | -1.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-WALUSDT.P__1d` |
| BINANCE:SNXUSDT.P | SNX | 2304 | 1 | 0.0 | 0.00 | -1.062 | 1.216 | -1.06 | -1.9 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SNXUSDT.P__1d` |
| BINANCE:SIRENUSDT.P | SIREN | 623 | 0 |  |  |  | -0.169 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SIRENUSDT.P__1d` |
| BINANCE:WAXPUSDT.P | WAXP | 1144 | 1 | 0.0 | 0.00 | -1.050 | 0.412 | -1.05 | -1.1 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-WAXPUSDT.P__1d` |
| BINANCE:BRUSDT.P | BR | 624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BRUSDT.P__1d` |
| BINANCE:TRADOORUSDT.P | TRADOOR | 442 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TRADOORUSDT.P__1d` |
| BINANCE:BBUSDT.P | BB | 936 | 1 | 100.0 |  | 1.056 | -0.408 | 1.06 | -0.6 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BBUSDT.P__1d` |
| BINANCE:STARUSDT.P | STAR | 205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-STARUSDT.P__1d` |
| BINANCE:TAKEUSDT.P | TAKE | 458 | 0 |  |  |  | -1.016 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TAKEUSDT.P__1d` |
| BINANCE:DOODUSDT.P | DOOD | 575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DOODUSDT.P__1d` |
| BINANCE:RLCUSDT.P | RLC | 2318 | 1 | 0.0 | 0.00 | -1.062 | 0.586 | -1.06 | -1.6 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RLCUSDT.P__1d` |
| BINANCE:JASMYUSDT.P | JASMY | 1690 | 1 | 100.0 |  | 0.279 | -0.168 | 0.28 | -0.3 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-JASMYUSDT.P__1d` |
| BINANCE:PARTIUSDT.P | PARTI | 620 | 1 | 0.0 | 0.00 | -1.026 | 1.554 | -1.03 | -1.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PARTIUSDT.P__1d` |
| BINANCE:SOONUSDT.P | SOON | 561 | 0 |  |  |  | -1.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SOONUSDT.P__1d` |
| BINANCE:OPNUSDT.P | OPN | 287 | 1 | 100.0 |  | 1.778 | 4.362 | 1.78 | -0.1 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-OPNUSDT.P__1d` |
| BINANCE:ZBTUSDT.P | ZBT | 414 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZBTUSDT.P__1d` |
| BINANCE:KASUSDT.P | KAS | 1114 | 1 | 0.0 | 0.00 | -0.259 | 0.384 | -0.26 | -0.7 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KASUSDT.P__1d` |
| BINANCE:TUTUSDT.P | TUT | 625 | 0 |  |  |  | -0.731 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TUTUSDT.P__1d` |
| BINANCE:1000XECUSDT.P | XEC | 1905 | 2 | 50.0 | 0.25 | -0.403 | 0.247 | -0.81 | -1.7 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000XECUSDT.P__1d` |
| BINANCE:AKTUSDT.P | AKT | 747 | 0 |  |  |  | 0.595 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AKTUSDT.P__1d` |
| BINANCE:MANTAUSDT.P | MANTA | 1052 | 0 |  |  |  | 0.180 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MANTAUSDT.P__1d` |
| BINANCE:COTIUSDT.P | COTI | 2096 | 3 | 0.0 | 0.00 | -0.793 | 0.182 | -2.36 | -2.5 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-COTIUSDT.P__1d` |
| BINANCE:GRTUSDT.P | GRT | 2177 | 2 | 0.0 | 0.00 | -0.538 | 0.452 | -1.08 | -1.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GRTUSDT.P__1d` |
| BINANCE:MANAUSDT.P | MANA | 2091 | 2 | 50.0 | 20.27 | 0.931 | 0.663 | 1.86 | -1.0 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MANAUSDT.P__1d` |
| BINANCE:EULUSDT.P | EUL | 418 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-EULUSDT.P__1d` |
| BINANCE:YGGUSDT.P | YGG | 1218 | 1 | 0.0 | 0.00 | -1.052 | 1.319 | -1.05 | -1.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-YGGUSDT.P__1d` |
| BINANCE:SUSHIUSDT.P | SUSHI | 2283 | 1 | 100.0 |  | 0.002 | 0.729 | 0.00 | -0.3 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SUSHIUSDT.P__1d` |
| BINANCE:1000RATSUSDT.P | RATS | 1086 | 1 | 0.0 | 0.00 | -0.562 | 2.155 | -0.56 | -0.8 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000RATSUSDT.P__1d` |
| BINANCE:PEOPLEUSDT.P | PEOPLE | 1807 | 2 | 0.0 | 0.00 | -0.559 | 0.921 | -1.12 | -1.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PEOPLEUSDT.P__1d` |
| BINANCE:LAUSDT.P | LA | 548 | 0 |  |  |  | -1.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LAUSDT.P__1d` |
| BINANCE:ZKCUSDT.P | ZKC | 446 | 0 |  |  |  | 1.443 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZKCUSDT.P__1d` |
| BINANCE:EDGEUSDT.P | EDGE | 261 | 0 |  |  |  | -1.007 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-EDGEUSDT.P__1d` |
| BINANCE:SONICUSDT.P | SONIC | 696 | 1 | 0.0 | 0.00 | -1.070 | 0.189 | -1.07 | -1.9 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SONICUSDT.P__1d` |
| BINANCE:ALTUSDT.P | ALT | 1045 | 0 |  |  |  | -0.107 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ALTUSDT.P__1d` |
| BINANCE:CELOUSDT.P | CELO | 1895 | 1 | 100.0 |  | 1.286 | 0.378 | 1.29 | -0.5 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CELOUSDT.P__1d` |
| BINANCE:NEOUSDT.P | NEO | 2483 | 3 | 33.3 | 0.20 | -0.559 | 0.700 | -1.67 | -1.9 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NEOUSDT.P__1d` |
| BINANCE:PROVEUSDT.P | PROVE | 487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PROVEUSDT.P__1d` |
| BINANCE:SYNUSDT.P | SYN | 841 | 0 |  |  |  | 0.033 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SYNUSDT.P__1d` |
| BINANCE:POPCATUSDT.P | POPCAT | 835 | 0 |  |  |  | 0.328 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-POPCATUSDT.P__1d` |
| BINANCE:TOWNSUSDT.P | TOWNS | 487 | 0 |  |  |  | -0.714 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TOWNSUSDT.P__1d` |
| BINANCE:NMRUSDT.P | NMR | 1262 | 0 |  |  |  | 0.466 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NMRUSDT.P__1d` |
| BINANCE:ZKPUSDT.P | ZKP | 349 | 0 |  |  |  | 0.585 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZKPUSDT.P__1d` |
| BINANCE:API3USDT.P | API3 | 1747 | 1 | 100.0 |  | 0.211 | 0.352 | 0.21 | -0.3 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-API3USDT.P__1d` |
| BINANCE:YFIUSDT.P | YFI | 2287 | 1 | 100.0 |  | 1.560 | -0.265 | 1.56 | -0.6 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-YFIUSDT.P__1d` |
| BINANCE:PHAUSDT.P | PHA | 705 | 0 |  |  |  | -0.249 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PHAUSDT.P__1d` |
| BINANCE:IMXUSDT.P | IMX | 1758 | 3 | 66.7 | 1.59 | 0.205 | 0.241 | 0.60 | -1.2 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-IMXUSDT.P__1d` |
| BINANCE:LUNA2USDT.P | LUNA2 | 1547 | 1 | 100.0 |  | 0.023 | 0.166 | 0.02 | -0.2 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LUNA2USDT.P__1d` |
| BINANCE:ZETAUSDT.P | ZETA | 1037 | 1 | 100.0 |  | 0.479 | 0.548 | 0.48 | -0.8 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZETAUSDT.P__1d` |
| BINANCE:HOMEUSDT.P | HOME | 543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HOMEUSDT.P__1d` |
| BINANCE:FORMUSDT.P | FORM | 626 | 0 |  |  |  | -0.336 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FORMUSDT.P__1d` |
| BINANCE:EDENUSDT.P | EDEN | 431 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-EDENUSDT.P__1d` |
| BINANCE:COMPUSDT.P | COMP | 2349 | 1 | 100.0 |  | 0.477 | -0.004 | 0.48 | -0.2 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-COMPUSDT.P__1d` |
| BINANCE:OPENUSDT.P | OPEN | 453 | 0 |  |  |  | -1.031 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-OPENUSDT.P__1d` |
| BINANCE:AUCTIONUSDT.P | AUCTION | 1086 | 0 |  |  |  | 0.818 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AUCTIONUSDT.P__1d` |
| BINANCE:RAVEUSDT.P | RAVE | 356 | 2 | 50.0 | 2.53 | 0.796 |  | 1.56 | -1.0 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RAVEUSDT.P__1d` |
| BINANCE:MEMEUSDT.P | MEME | 1128 | 0 |  |  |  | 0.472 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MEMEUSDT.P__1d` |
| BINANCE:SQDUSDT.P | SQD | 542 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SQDUSDT.P__1d` |
| BINANCE:MYXUSDT.P | MYX | 535 | 0 |  |  |  | 1.303 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MYXUSDT.P__1d` |
| BINANCE:ANIMEUSDT.P | ANIME | 681 | 1 | 0.0 | 0.00 | -1.068 | -0.183 | -1.07 | -1.3 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ANIMEUSDT.P__1d` |
| BINANCE:ARKMUSDT.P | ARKM | 1226 | 1 | 0.0 | 0.00 | -1.018 | -0.029 | -1.02 | -1.1 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ARKMUSDT.P__1d` |
| BINANCE:AVNTUSDT.P | AVNT | 452 | 0 |  |  |  | 0.575 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AVNTUSDT.P__1d` |
| BINANCE:HEMIUSDT.P | HEMI | 463 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HEMIUSDT.P__1d` |
| BINANCE:STOUSDT.P | STO | 602 | 0 |  |  |  | -0.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-STOUSDT.P__1d` |
| BINANCE:LINEAUSDT.P | LINEA | 460 | 0 |  |  |  | -0.344 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LINEAUSDT.P__1d` |
| BINANCE:AIXBTUSDT.P | AIXBT | 715 | 1 | 100.0 |  | 0.655 | 0.500 | 0.66 | -0.8 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AIXBTUSDT.P__1d` |
| BINANCE:BROCCOLI714USDT.P | BROCCOLI714 | 624 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BROCCOLI714USDT.P__1d` |
| BINANCE:B2USDT.P | B2 | 578 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-B2USDT.P__1d` |
| BINANCE:LPTUSDT.P | LPT | 1850 | 1 | 100.0 |  | 0.043 | 0.850 | 0.04 | -0.4 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LPTUSDT.P__1d` |
| BINANCE:ONGUSDT.P | ONG | 1104 | 0 |  |  |  | 0.445 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ONGUSDT.P__1d` |
| BINANCE:BASEDUSDT.P | BASED | 250 | 1 | 100.0 |  | 0.608 |  | 0.61 | -0.9 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BASEDUSDT.P__1d` |
| BINANCE:ATHUSDT.P | ATH | 612 | 1 | 100.0 |  | 0.961 | -0.933 | 0.96 | -0.5 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ATHUSDT.P__1d` |
| BINANCE:1000SATSUSDT.P | SATS | 1089 | 0 |  |  |  | -0.710 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000SATSUSDT.P__1d` |
| BINANCE:CVXUSDT.P | CVX | 500 | 0 |  |  |  | 0.744 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CVXUSDT.P__1d` |
| BINANCE:AEVOUSDT.P | AEVO | 997 | 1 | 0.0 | 0.00 | -1.061 | -0.233 | -1.06 | -1.5 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AEVOUSDT.P__1d` |
| BINANCE:SXTUSDT.P | SXT | 582 | 0 |  |  |  | 0.611 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SXTUSDT.P__1d` |
| BINANCE:SKLUSDT.P | SKL | 2188 | 2 | 50.0 | 0.25 | -0.398 | 0.181 | -0.80 | -1.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SKLUSDT.P__1d` |
| BINANCE:LIGHTUSDT.P | LIGHT | 434 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LIGHTUSDT.P__1d` |
| BINANCE:KMNOUSDT.P | KMNO | 715 | 0 |  |  |  | 0.150 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KMNOUSDT.P__1d` |
| BINANCE:KAIAUSDT.P | KAIA | 731 | 1 | 0.0 | 0.00 | -1.086 | -0.029 | -1.09 | -1.8 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KAIAUSDT.P__1d` |
| BINANCE:1INCHUSDT.P | 1INCH | 2171 | 2 | 50.0 | 5.21 | 0.624 | 0.370 | 1.24 | -0.5 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1INCHUSDT.P__1d` |
| BINANCE:ARKUSDT.P | ARK | 1173 | 1 | 0.0 | 0.00 | -1.058 | 0.662 | -1.06 | -1.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ARKUSDT.P__1d` |
| BINANCE:CKBUSDT.P | CKB | 1376 | 1 | 0.0 | 0.00 | -1.022 | -0.003 | -1.02 | -1.2 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CKBUSDT.P__1d` |
| BINANCE:SAPIENUSDT.P | SAPIEN | 472 | 0 |  |  |  | 0.878 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SAPIENUSDT.P__1d` |
| BINANCE:MOCAUSDT.P | MOCA | 719 | 1 | 100.0 |  | 0.930 |  | 0.93 | -0.7 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MOCAUSDT.P__1d` |
| BINANCE:AIAUSDT.P | AIA | 319 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AIAUSDT.P__1d` |
| BINANCE:ACUUSDT.P | ACU | 318 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ACUUSDT.P__1d` |
| BINANCE:CROSSUSDT.P | CROSS | 513 | 0 |  |  |  | 0.177 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CROSSUSDT.P__1d` |
| BINANCE:SUPERUSDT.P | SUPER | 1105 | 1 | 0.0 | 0.00 | -1.019 | 0.927 | -1.02 | -1.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SUPERUSDT.P__1d` |
| BINANCE:CHILLGUYUSDT.P | CHILLGUY | 738 | 0 |  |  |  | 0.158 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CHILLGUYUSDT.P__1d` |
| BINANCE:OGNUSDT.P | OGN | 2074 | 2 | 0.0 | 0.00 | -0.538 | 0.410 | -1.08 | -1.8 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-OGNUSDT.P__1d` |
| BINANCE:TACUSDT.P | TAC | 508 | 0 |  |  |  | 0.808 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TACUSDT.P__1d` |
| BINANCE:BANANAS31USDT.P | BANANAS31 | 623 | 0 |  |  |  | -0.115 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BANANAS31USDT.P__1d` |
| BINANCE:AIOUSDT.P | AIO | 479 | 0 |  |  |  | 0.679 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AIOUSDT.P__1d` |
| BINANCE:LQTYUSDT.P | LQTY | 1366 | 1 | 0.0 | 0.00 | -1.059 | 0.162 | -1.06 | -1.4 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LQTYUSDT.P__1d` |
| BINANCE:TURBOUSDT.P | TURBO | 919 | 1 | 0.0 | 0.00 | -0.360 | 0.230 | -0.36 | -1.2 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TURBOUSDT.P__1d` |
| BINANCE:MASKUSDT.P | MASK | 1926 | 1 | 0.0 | 0.00 | -0.124 | 0.687 | -0.12 | -0.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MASKUSDT.P__1d` |
| BINANCE:PLAYUSDT.P | PLAY | 492 | 0 |  |  |  | 0.954 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PLAYUSDT.P__1d` |
| BINANCE:GLMUSDT.P | GLM | 1017 | 0 |  |  |  | 1.134 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GLMUSDT.P__1d` |
| BINANCE:DYMUSDT.P | DYM | 1032 | 0 |  |  |  | 0.408 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DYMUSDT.P__1d` |
| BINANCE:VANAUSDT.P | VANA | 719 | 1 | 0.0 | 0.00 | -0.140 | 0.122 | -0.14 | -1.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-VANAUSDT.P__1d` |
| BINANCE:NAORISUSDT.P | NAORIS | 492 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NAORISUSDT.P__1d` |
| BINANCE:GMTUSDT.P | GMT | 1726 | 1 | 0.0 | 0.00 | -0.142 | 0.701 | -0.14 | -0.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GMTUSDT.P__1d` |
| BINANCE:MERLUSDT.P | MERL | 555 | 0 |  |  |  | -1.008 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MERLUSDT.P__1d` |
| BINANCE:ZEREBROUSDT.P | ZEREBRO | 702 | 0 |  |  |  | 2.866 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZEREBROUSDT.P__1d` |
| BINANCE:SUNUSDT.P | SUN | 835 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SUNUSDT.P__1d` |
| BINANCE:KSMUSDT.P | KSM | 2243 | 2 | 0.0 | 0.00 | -0.617 | 0.351 | -1.23 | -1.6 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KSMUSDT.P__1d` |
| BINANCE:KATUSDT.P | KAT | 278 | 0 |  |  |  | 1.471 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KATUSDT.P__1d` |
| BINANCE:FLUIDUSDT.P | FLUID | 437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FLUIDUSDT.P__1d` |
| BINANCE:FLOCKUSDT.P | FLOCK | 452 | 0 |  |  |  | 0.747 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FLOCKUSDT.P__1d` |
| BINANCE:COWUSDT.P | COW | 759 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-COWUSDT.P__1d` |
| BINANCE:SKRUSDT.P | SKR | 317 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SKRUSDT.P__1d` |
| BINANCE:NXPCUSDT.P | NXPC | 569 | 2 | 50.0 | 2.03 | 0.567 | 0.134 | 1.11 | -1.1 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NXPCUSDT.P__1d` |
| BINANCE:WCTUSDT.P | WCT | 599 | 0 |  |  |  | 0.460 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-WCTUSDT.P__1d` |
| BINANCE:INUSDT.P | IN | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-INUSDT.P__1d` |
| BINANCE:SOMIUSDT.P | SOMI | 467 | 0 |  |  |  | -0.233 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SOMIUSDT.P__1d` |
| BINANCE:IDUSDT.P | ID | 1353 | 0 |  |  |  | 0.190 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-IDUSDT.P__1d` |
| BINANCE:ONTUSDT.P | ONT | 2489 | 1 | 0.0 | 0.00 | -0.143 | 0.995 | -0.14 | -0.6 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ONTUSDT.P__1d` |
| BINANCE:ORDERUSDT.P | ORDER | 435 | 0 |  |  |  | -1.056 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ORDERUSDT.P__1d` |
| BINANCE:SAFEUSDT.P | SAFE | 771 | 1 | 0.0 | 0.00 | -1.053 | -0.517 | -1.05 | -1.1 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SAFEUSDT.P__1d` |
| BINANCE:XANUSDT.P | XAN | 432 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XANUSDT.P__1d` |
| BINANCE:DRIFTUSDT.P | DRIFT | 757 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DRIFTUSDT.P__1d` |
| BINANCE:KOMAUSDT.P | KOMA | 725 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KOMAUSDT.P__1d` |
| BINANCE:FLOWUSDT.P | FLOW | 1759 | 1 | 100.0 |  | 0.011 | -0.061 | 0.01 | -0.3 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FLOWUSDT.P__1d` |
| BINANCE:GASUSDT.P | GAS | 1137 | 1 | 0.0 | 0.00 | -1.067 | 0.285 | -1.07 | -1.6 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GASUSDT.P__1d` |
| BINANCE:ESPUSDT.P | ESP | 298 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ESPUSDT.P__1d` |
| BINANCE:HIVEUSDT.P | HIVE | 712 | 0 |  |  |  | -0.192 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HIVEUSDT.P__1d` |
| BINANCE:ENJUSDT.P | ENJ | 2258 | 1 | 0.0 | 0.00 | -0.024 | 0.972 | -0.02 | -0.6 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ENJUSDT.P__1d` |
| BINANCE:SOLVUSDT.P | SOLV | 687 | 0 |  |  |  | -0.703 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SOLVUSDT.P__1d` |
| BINANCE:ZORAUSDT.P | ZORA | 498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZORAUSDT.P__1d` |
| BINANCE:TNSRUSDT.P | TNSR | 971 | 1 | 100.0 |  | 0.580 | 0.104 | 0.58 | -0.8 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TNSRUSDT.P__1d` |
| BINANCE:TRUSTUSDT.P | TRUST | 395 | 0 |  |  |  | 0.578 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TRUSTUSDT.P__1d` |
| BINANCE:UBUSDT.P | UB | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-UBUSDT.P__1d` |
| BINANCE:ANKRUSDT.P | ANKR | 2139 | 2 | 50.0 | 4.14 | 0.228 | 0.371 | 0.46 | -0.7 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ANKRUSDT.P__1d` |
| BINANCE:TRUTHUSDT.P | TRUTH | 430 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TRUTHUSDT.P__1d` |
| BINANCE:STBLUSDT.P | STBL | 444 | 0 |  |  |  | 1.443 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-STBLUSDT.P__1d` |
| BINANCE:RPLUSDT.P | RPL | 817 | 0 |  |  |  | -0.105 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RPLUSDT.P__1d` |
| BINANCE:TREEUSDT.P | TREE | 494 | 0 |  |  |  | -0.343 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TREEUSDT.P__1d` |
| BINANCE:JELLYJELLYUSDT.P | JELLYJELLY | 619 | 0 |  |  |  | 1.127 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-JELLYJELLYUSDT.P__1d` |
| BINANCE:SIGNUSDT.P | SIGN | 586 | 0 |  |  |  | -0.183 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SIGNUSDT.P__1d` |
| BINANCE:GOATUSDT.P | GOAT | 772 | 0 |  |  |  | -0.182 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GOATUSDT.P__1d` |
| BINANCE:FHEUSDT.P | FHE | 602 | 0 |  |  |  | 0.367 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FHEUSDT.P__1d` |
| BINANCE:TRIAUSDT.P | TRIA | 302 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TRIAUSDT.P__1d` |
| BINANCE:VTHOUSDT.P | VTHO | 682 | 1 | 0.0 | 0.00 | -1.069 | -0.187 | -1.07 | -1.5 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-VTHOUSDT.P__1d` |
| BINANCE:NOTUSDT.P | NOT | 933 | 0 |  |  |  | -0.252 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NOTUSDT.P__1d` |
| BINANCE:HOLOUSDT.P | HOLO | 450 | 0 |  |  |  | -0.392 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-HOLOUSDT.P__1d` |
| BINANCE:DUSKUSDT.P | DUSK | 1793 | 0 |  |  |  | 1.914 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DUSKUSDT.P__1d` |
| BINANCE:DOGSUSDT.P | DOGS | 831 | 0 |  |  |  | -0.692 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DOGSUSDT.P__1d` |
| BINANCE:MEWUSDT.P | MEW | 901 | 1 | 100.0 |  | 0.578 | -0.600 | 0.58 | -0.7 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MEWUSDT.P__1d` |
| BINANCE:QTUMUSDT.P | QTUM | 2480 | 3 | 33.3 | 0.27 | -0.295 | 0.550 | -0.89 | -1.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-QTUMUSDT.P__1d` |
| BINANCE:BANDUSDT.P | BAND | 2320 | 1 | 0.0 | 0.00 | -0.004 | 0.906 | -0.00 | -0.7 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BANDUSDT.P__1d` |
| BINANCE:AGLDUSDT.P | AGLD | 1225 | 1 | 100.0 |  | 1.903 | 0.408 | 1.90 | -0.0 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AGLDUSDT.P__1d` |
| BINANCE:TWTUSDT.P | TWT | 1128 | 1 | 0.0 | 0.00 | -1.020 | 0.813 | -1.02 | -1.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TWTUSDT.P__1d` |
| BINANCE:CLANKERUSDT.P | CLANKER | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CLANKERUSDT.P__1d` |
| BINANCE:1MBABYDOGEUSDT.P | BABYDOGE | 810 | 1 | 0.0 | 0.00 | -1.072 | -0.057 | -1.07 | -1.8 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1MBABYDOGEUSDT.P__1d` |
| BINANCE:METISUSDT.P | METIS | 998 | 1 | 100.0 |  | 1.484 | 0.823 | 1.48 | -0.5 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-METISUSDT.P__1d` |
| BINANCE:EDUUSDT.P | EDU | 1315 | 2 | 0.0 | 0.00 | -0.903 | -0.330 | -1.80 | -1.8 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-EDUUSDT.P__1d` |
| BINANCE:SWARMSUSDT.P | SWARMS | 697 | 0 |  |  |  | 0.857 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SWARMSUSDT.P__1d` |
| BINANCE:USTCUSDT.P | USTC | 1104 | 0 |  |  |  | 0.716 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-USTCUSDT.P__1d` |
| BINANCE:POLYXUSDT.P | POLYX | 1137 | 0 |  |  |  | -0.062 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-POLYXUSDT.P__1d` |
| BINANCE:ZRXUSDT.P | ZRX | 2355 | 2 | 0.0 | 0.00 | -0.576 | 0.777 | -1.15 | -2.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ZRXUSDT.P__1d` |
| BINANCE:C98USDT.P | C98 | 1929 | 2 | 50.0 | 1.50 | 0.277 | 0.428 | 0.54 | -1.3 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-C98USDT.P__1d` |
| BINANCE:FOLKSUSDT.P | FOLKS | 394 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FOLKSUSDT.P__1d` |
| BINANCE:GRIFFAINUSDT.P | GRIFFAIN | 702 | 0 |  |  |  | 0.661 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-GRIFFAINUSDT.P__1d` |
| BINANCE:ACHUSDT.P | ACH | 1382 | 0 |  |  |  | 0.722 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ACHUSDT.P__1d` |
| BINANCE:LUMIAUSDT.P | LUMIA | 717 | 0 |  |  |  | -0.282 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-LUMIAUSDT.P__1d` |
| BINANCE:ARCUSDT.P | ARC | 687 | 1 | 100.0 |  | 1.770 | 0.605 | 1.77 | -0.2 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ARCUSDT.P__1d` |
| BINANCE:MAVIAUSDT.P | MAVIA | 619 | 0 |  |  |  | 4.530 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MAVIAUSDT.P__1d` |
| BINANCE:CARVUSDT.P | CARV | 485 | 0 |  |  |  | 0.670 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CARVUSDT.P__1d` |
| BINANCE:MIRAUSDT.P | MIRA | 435 | 0 |  |  |  | -1.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MIRAUSDT.P__1d` |
| BINANCE:DEEPUSDT.P | DEEP | 592 | 0 |  |  |  | -1.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DEEPUSDT.P__1d` |
| BINANCE:AXLUSDT.P | AXL | 1009 | 1 | 100.0 |  | 1.220 | 0.068 | 1.22 | -0.6 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AXLUSDT.P__1d` |
| BINANCE:BELUSDT.P | BEL | 2208 | 1 | 100.0 |  | 1.491 | -0.054 | 1.49 | -0.0 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BELUSDT.P__1d` |
| BINANCE:WETUSDT.P | WET | 360 | 1 | 0.0 | 0.00 | -1.057 | 1.153 | -1.06 | -1.7 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-WETUSDT.P__1d` |
| BINANCE:POWERUSDT.P | POWER | 364 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-POWERUSDT.P__1d` |
| BINANCE:COAIUSDT.P | COAI | 436 | 0 |  |  |  | 2.099 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-COAIUSDT.P__1d` |
| BINANCE:JOEUSDT.P | JOE | 1347 | 2 | 50.0 | 0.56 | -0.219 | 0.637 | -0.44 | -1.6 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-JOEUSDT.P__1d` |
| BINANCE:RECALLUSDT.P | RECALL | 416 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RECALLUSDT.P__1d` |
| BINANCE:FIDAUSDT.P | FIDA | 807 | 0 |  |  |  | -0.614 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FIDAUSDT.P__1d` |
| BINANCE:TURTLEUSDT.P | TURTLE | 409 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TURTLEUSDT.P__1d` |
| BINANCE:XNYUSDT.P | XNY | 479 | 0 |  |  |  | 0.558 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XNYUSDT.P__1d` |
| BINANCE:TOSHIUSDT.P | TOSHI | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TOSHIUSDT.P__1d` |
| BINANCE:CELRUSDT.P | CELR | 2077 | 1 | 100.0 |  | 0.077 | 0.719 | 0.08 | -0.3 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CELRUSDT.P__1d` |
| BINANCE:ILVUSDT.P | ILV | 1121 | 0 |  |  |  | 0.461 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ILVUSDT.P__1d` |
| BINANCE:CGPTUSDT.P | CGPT | 715 | 0 |  |  |  | -0.377 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CGPTUSDT.P__1d` |
| BINANCE:SPORTFUNUSDT.P | SPORTFUN | 323 | 1 | 0.0 | 0.00 | -1.043 |  | -1.04 | -1.8 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SPORTFUNUSDT.P__1d` |
| BINANCE:MTLUSDT.P | MTL | 2075 | 1 | 0.0 | 0.00 | -0.077 | 0.540 | -0.08 | -0.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MTLUSDT.P__1d` |
| BINANCE:CHRUSDT.P | CHR | 2094 | 2 | 50.0 | 0.55 | -0.226 | 0.471 | -0.46 | -1.1 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CHRUSDT.P__1d` |
| BINANCE:RONINUSDT.P | RONIN | 1033 | 0 |  |  |  | 0.511 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-RONINUSDT.P__1d` |
| BINANCE:BASUSDT.P | BAS | 466 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BASUSDT.P__1d` |
| BINANCE:1000CHEEMSUSDT.P | CHEEMS | 740 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000CHEEMSUSDT.P__1d` |
| BINANCE:STEEMUSDT.P | STEEM | 1123 | 0 |  |  |  | 0.706 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-STEEMUSDT.P__1d` |
| BINANCE:WOOUSDT.P | WOO | 1702 | 3 | 0.0 | 0.00 | -0.779 | 0.343 | -2.32 | -3.2 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-WOOUSDT.P__1d` |
| BINANCE:BRETTUSDT.P | BRETT | 837 | 1 | 0.0 | 0.00 | -1.024 | -0.511 | -1.02 | -1.7 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BRETTUSDT.P__1d` |
| BINANCE:SLPUSDT.P | SLP | 500 | 0 |  |  |  | -0.221 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SLPUSDT.P__1d` |
| BINANCE:TAIKOUSDT.P | TAIKO | 542 | 0 |  |  |  | -0.701 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-TAIKOUSDT.P__1d` |
| BINANCE:CTSIUSDT.P | CTSI | 1866 | 2 | 50.0 | 11.00 | 0.477 | 0.193 | 0.95 | -0.5 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CTSIUSDT.P__1d` |
| BINANCE:UMAUSDT.P | UMA | 1305 | 0 |  |  |  | 0.721 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-UMAUSDT.P__1d` |
| BINANCE:BSVUSDT.P | BSV | 1142 | 0 |  |  |  | 0.892 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BSVUSDT.P__1d` |
| BINANCE:OGUSDT.P | OG | 572 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-OGUSDT.P__1d` |
| BINANCE:AZTECUSDT.P | AZTEC | 297 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AZTECUSDT.P__1d` |
| BINANCE:FLUXUSDT.P | FLUX | 823 | 1 | 0.0 | 0.00 | -1.054 | -0.538 | -1.05 | -1.5 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FLUXUSDT.P__1d` |
| BINANCE:1000CATUSDT.P | CAT | 775 | 0 |  |  |  | -0.619 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000CATUSDT.P__1d` |
| BINANCE:XVSUSDT.P | XVS | 1332 | 1 | 0.0 | 0.00 | -1.021 | 0.949 | -1.02 | -1.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-XVSUSDT.P__1d` |
| BINANCE:PUNDIXUSDT.P | PUNDIX | 584 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-PUNDIXUSDT.P__1d` |
| BINANCE:KNCUSDT.P | KNC | 2357 | 1 | 100.0 |  | 0.588 | -0.007 | 0.59 | -1.3 | 4/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-KNCUSDT.P__1d` |
| BINANCE:ARPAUSDT.P | ARPA | 1873 | 1 | 100.0 |  | 0.818 | 0.586 | 0.82 | -0.0 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ARPAUSDT.P__1d` |
| BINANCE:ASTRUSDT.P | ASTR | 1390 | 1 | 100.0 |  | 0.588 | 0.201 | 0.59 | -0.6 | 5/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ASTRUSDT.P__1d` |
| BINANCE:ASRUSDT.P | ASR | 578 | 0 |  |  |  | -0.474 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ASRUSDT.P__1d` |
| BINANCE:AWEUSDT.P | AWE | 563 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-AWEUSDT.P__1d` |
| BINANCE:SPELLUSDT.P | SPELL | 1551 | 1 | 0.0 | 0.00 | -0.070 | 0.671 | -0.07 | -0.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SPELLUSDT.P__1d` |
| BINANCE:FIGHTUSDT.P | FIGHT | 316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FIGHTUSDT.P__1d` |
| BINANCE:BANANAUSDT.P | BANANA | 842 | 0 |  |  |  | -0.436 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BANANAUSDT.P__1d` |
| BINANCE:ALPINEUSDT.P | ALPINE | 578 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ALPINEUSDT.P__1d` |
| BINANCE:IOTXUSDT.P | IOTX | 1941 | 2 | 0.0 | 0.00 | -0.608 | 0.739 | -1.21 | -1.4 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-IOTXUSDT.P__1d` |
| BINANCE:NEWTUSDT.P | NEWT | 534 | 0 |  |  |  | -0.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-NEWTUSDT.P__1d` |
| BINANCE:SANTOSUSDT.P | SANTOS | 768 | 0 |  |  |  | 0.583 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SANTOSUSDT.P__1d` |
| BINANCE:FRAXUSDT.P | FRAX | 324 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-FRAXUSDT.P__1d` |
| BINANCE:MAVUSDT.P | MAV | 1255 | 1 | 0.0 | 0.00 | -1.062 | 1.162 | -1.06 | -1.5 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-MAVUSDT.P__1d` |
| BINANCE:CETUSUSDT.P | CETUS | 759 | 0 |  |  |  | -0.675 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CETUSUSDT.P__1d` |
| BINANCE:1000000MOGUSDT.P | MOG | 758 | 1 | 100.0 |  | 1.804 | -0.748 | 1.80 | -0.7 | 3/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-1000000MOGUSDT.P__1d` |
| BINANCE:BNTUSDT.P | BNT | 1213 | 0 |  |  |  | 0.855 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BNTUSDT.P__1d` |
| BINANCE:DIAUSDT.P | DIA | 794 | 1 | 0.0 | 0.00 | -1.068 | 1.101 | -1.07 | -1.3 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-DIAUSDT.P__1d` |
| BINANCE:BROCCOLIF3BUSDT.P | BROCCOLIF3B | 624 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-BROCCOLIF3BUSDT.P__1d` |
| BINANCE:ALCHUSDT.P | ALCH | 697 | 0 |  |  |  | -1.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ALCHUSDT.P__1d` |
| BINANCE:SFPUSDT.P | SFP | 2110 | 0 |  |  |  | 0.209 | 0.00 | 0.0 | 2/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-SFPUSDT.P__1d` |
| BINANCE:ETHWUSDT.P | ETHW | 1103 | 0 |  |  |  | -0.069 | 0.00 | 0.0 | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-ETHWUSDT.P__1d` |
| BINANCE:CTKUSDT.P | CTK | 584 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d1739120b660.crypto-crash-rebound-v2__BINANCE-CTKUSDT.P__1d` |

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
