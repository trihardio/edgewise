---
type: backtest
strategy: "[[Crypto Listing Decay Short (from 2018-01)]]"
symbols: [BINANCE All Binance perps]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-12-04
---
# 2026-12-04 Crypto Listing Decay Short (from 2018-01) BINANCE All Binance perps swing

**Pooled result: works on 1 of 2 coins with trades (482 tested); pooled OOS expectancy -0.05R over 4 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `scripts/research/crypto_round7/listing/finalists/listing-short-1.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 days (coins trade every day)); from 105 days it exits on the first close in profit) · universe All Binance perps, 496 coins · data from 2018-01-01 (the exchange public candles, funding charged) · costs: buy 0.05% / sell 0.05% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 482 / 2 / 1 |
| Positive share of stocks with trades | 50.0% |
| Median OOS expectancy (R) | -0.046 |
| Pooled OOS trades | 4 |
| Pooled OOS expectancy (R) | -0.046 |
| Pooled OOS win rate | 50.0% |
| Pooled OOS profit factor (in R) | 0.91 |
| Average trade, % of the position (net) | -4.01 |
| Average winner, % of the position (net) | 4.90 |
| Trades reaching the 10% minimum | 0.0% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 2 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 4 | ❌ |
| min_profit_factor | 1.30 | 0.91 | ❌ |
| max_drawdown_pct | 25 | 1.10 | ✅ |
| min_expectancy_r | 0.15 | -0.05 | ❌ |
| min_oos_to_is_ratio | 0.50 | -0.21 | ❌ |
| must_survive_2x_costs | True | 0.18 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **9,979** (-0.21%), max drawdown -1.1%, 4 trades taken, 0 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT.P | BTC | 2645 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BTCUSDT.P__1d` |
| BINANCE:ETHUSDT.P | ETH | 2565 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ETHUSDT.P__1d` |
| BINANCE:ZECUSDT.P | ZEC | 2495 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZECUSDT.P__1d` |
| BINANCE:SOLUSDT.P | SOL | 2273 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SOLUSDT.P__1d` |
| BINANCE:PORTALUSDT.P | PORTAL | 1010 | 0 |  |  |  | 0.488 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PORTALUSDT.P__1d` |
| BINANCE:XRPUSDT.P | XRP | 2525 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XRPUSDT.P__1d` |
| BINANCE:HYPEUSDT.P | HYPE | 554 | 2 | 50.0 | 1.35 | 0.199 |  | 0.38 | -1.8 | 4/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HYPEUSDT.P__1d` |
| BINANCE:WLFIUSDT.P | WLFI | 469 | 0 |  |  |  | 0.223 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-WLFIUSDT.P__1d` |
| BINANCE:EVAAUSDT.P | EVAA | 428 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-EVAAUSDT.P__1d` |
| BINANCE:NEARUSDT.P | NEAR | 2242 | 0 |  |  |  | 0.231 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NEARUSDT.P__1d` |
| BINANCE:1000PEPEUSDT.P | PEPE | 1310 | 0 |  |  |  | 1.472 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000PEPEUSDT.P__1d` |
| BINANCE:DOGEUSDT.P | DOGE | 2339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DOGEUSDT.P__1d` |
| BINANCE:BNBUSDT.P | BNB | 2490 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BNBUSDT.P__1d` |
| BINANCE:TRUMPUSDT.P | TRUMP | 686 | 0 |  |  |  | 1.273 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TRUMPUSDT.P__1d` |
| BINANCE:BULLAUSDT.P | BULLA | 519 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BULLAUSDT.P__1d` |
| BINANCE:XMRUSDT.P | XMR | 2497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XMRUSDT.P__1d` |
| BINANCE:PIEVERSEUSDT.P | PIEVERSE | 386 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PIEVERSEUSDT.P__1d` |
| BINANCE:MMTUSDT.P | MMT | 396 | 0 |  |  |  | 0.474 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MMTUSDT.P__1d` |
| BINANCE:INITUSDT.P | INIT | 598 | 0 |  |  |  | -0.261 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-INITUSDT.P__1d` |
| BINANCE:TAGUSDT.P | TAG | 498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TAGUSDT.P__1d` |
| BINANCE:ENAUSDT.P | ENA | 977 | 0 |  |  |  | 1.481 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ENAUSDT.P__1d` |
| BINANCE:CFGUSDT.P | CFG | 264 | 0 |  |  |  | -0.520 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CFGUSDT.P__1d` |
| BINANCE:UNIUSDT.P | UNI | 2269 | 0 |  |  |  | 0.976 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-UNIUSDT.P__1d` |
| BINANCE:AKEUSDT.P | AKE | 435 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AKEUSDT.P__1d` |
| BINANCE:LINKUSDT.P | LINK | 2514 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LINKUSDT.P__1d` |
| BINANCE:SSVUSDT.P | SSV | 1380 | 0 |  |  |  | 0.632 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SSVUSDT.P__1d` |
| BINANCE:BLURUSDT.P | BLUR | 1317 | 0 |  |  |  | 0.486 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BLURUSDT.P__1d` |
| BINANCE:SUIUSDT.P | SUI | 1312 | 0 |  |  |  | 0.635 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SUIUSDT.P__1d` |
| BINANCE:ADAUSDT.P | ADA | 2500 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ADAUSDT.P__1d` |
| BINANCE:ACEUSDT.P | ACE | 1083 | 0 |  |  |  | 0.475 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ACEUSDT.P__1d` |
| BINANCE:BLESSUSDT.P | BLESS | 438 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BLESSUSDT.P__1d` |
| BINANCE:THEUSDT.P | THE | 738 | 0 |  |  |  | 1.407 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-THEUSDT.P__1d` |
| BINANCE:KAVAUSDT.P | KAVA | 2321 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KAVAUSDT.P__1d` |
| BINANCE:HAEDALUSDT.P | HAEDAL | 583 | 0 |  |  |  | 0.474 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HAEDALUSDT.P__1d` |
| BINANCE:WLDUSDT.P | WLD | 1230 | 0 |  |  |  | 1.472 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-WLDUSDT.P__1d` |
| BINANCE:TAOUSDT.P | TAO | 968 | 0 |  |  |  | 0.508 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TAOUSDT.P__1d` |
| BINANCE:LTCUSDT.P | LTC | 2522 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LTCUSDT.P__1d` |
| BINANCE:AVAXUSDT.P | AVAX | 2264 | 0 |  |  |  | 0.211 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AVAXUSDT.P__1d` |
| BINANCE:AAVEUSDT.P | AAVE | 2241 | 0 |  |  |  | 0.235 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AAVEUSDT.P__1d` |
| BINANCE:VELVETUSDT.P | VELVET | 508 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-VELVETUSDT.P__1d` |
| BINANCE:INJUSDT.P | INJ | 1571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-INJUSDT.P__1d` |
| BINANCE:FILUSDT.P | FIL | 2241 | 0 |  |  |  | 0.436 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FILUSDT.P__1d` |
| BINANCE:BCHUSDT.P | BCH | 2543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BCHUSDT.P__1d` |
| BINANCE:BIGTIMEUSDT.P | BIGTIME | 1150 | 0 |  |  |  | 0.214 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BIGTIMEUSDT.P__1d` |
| BINANCE:IDOLUSDT.P | IDOL | 519 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-IDOLUSDT.P__1d` |
| BINANCE:PUMPUSDT.P | PUMP | 513 | 0 |  |  |  | 1.481 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PUMPUSDT.P__1d` |
| BINANCE:LISTAUSDT.P | LISTA | 898 | 0 |  |  |  | 1.473 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LISTAUSDT.P__1d` |
| BINANCE:FETUSDT.P | FET | 1418 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FETUSDT.P__1d` |
| BINANCE:VVVUSDT.P | VVV | 675 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-VVVUSDT.P__1d` |
| BINANCE:ROBOUSDT.P | ROBO | 281 | 0 |  |  |  | 0.767 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ROBOUSDT.P__1d` |
| BINANCE:TRXUSDT.P | TRX | 2516 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TRXUSDT.P__1d` |
| BINANCE:SKYUSDT.P | SKY | 452 | 0 |  |  |  | 0.283 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SKYUSDT.P__1d` |
| BINANCE:SEIUSDT.P | SEI | 1206 | 0 |  |  |  | 0.472 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SEIUSDT.P__1d` |
| BINANCE:TLMUSDT.P | TLM | 1346 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TLMUSDT.P__1d` |
| BINANCE:LITUSDT.P | LIT | 347 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LITUSDT.P__1d` |
| BINANCE:ARBUSDT.P | ARB | 1353 | 0 |  |  |  | -1.037 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ARBUSDT.P__1d` |
| BINANCE:ICNTUSDT.P | ICNT | 520 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ICNTUSDT.P__1d` |
| BINANCE:HEIUSDT.P | HEI | 660 | 0 |  |  |  | 0.316 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HEIUSDT.P__1d` |
| BINANCE:COOKIEUSDT.P | COOKIE | 697 | 0 |  |  |  | 1.097 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-COOKIEUSDT.P__1d` |
| BINANCE:DOTUSDT.P | DOT | 2296 | 0 |  |  |  | 0.200 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DOTUSDT.P__1d` |
| BINANCE:ZROUSDT.P | ZRO | 898 | 0 |  |  |  | -0.606 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZROUSDT.P__1d` |
| BINANCE:QNTUSDT.P | QNT | 1507 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-QNTUSDT.P__1d` |
| BINANCE:XLMUSDT.P | XLM | 2511 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XLMUSDT.P__1d` |
| BINANCE:ONDOUSDT.P | ONDO | 1050 | 0 |  |  |  | 0.472 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ONDOUSDT.P__1d` |
| BINANCE:ELSAUSDT.P | ELSA | 317 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ELSAUSDT.P__1d` |
| BINANCE:ETHFIUSDT.P | ETHFI | 992 | 0 |  |  |  | 1.483 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ETHFIUSDT.P__1d` |
| BINANCE:HBARUSDT.P | HBAR | 2089 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HBARUSDT.P__1d` |
| BINANCE:AIOTUSDT.P | AIOT | 584 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AIOTUSDT.P__1d` |
| BINANCE:MANTRAUSDT.P | MANTRA | 276 | 0 |  |  |  | 1.139 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MANTRAUSDT.P__1d` |
| BINANCE:ASTERUSDT.P | ASTER | 442 | 0 |  |  |  | 0.483 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ASTERUSDT.P__1d` |
| BINANCE:ICPUSDT.P | ICP | 1530 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ICPUSDT.P__1d` |
| BINANCE:SOPHUSDT.P | SOPH | 556 | 0 |  |  |  | 0.974 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SOPHUSDT.P__1d` |
| BINANCE:1000SHIBUSDT.P | SHIB | 2035 | 0 |  |  |  | 0.208 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000SHIBUSDT.P__1d` |
| BINANCE:TIAUSDT.P | TIA | 1131 | 0 |  |  |  | -0.390 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TIAUSDT.P__1d` |
| BINANCE:NIGHTUSDT.P | NIGHT | 360 | 0 |  |  |  | 0.407 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NIGHTUSDT.P__1d` |
| BINANCE:APTUSDT.P | APT | 1508 | 0 |  |  |  | 0.989 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-APTUSDT.P__1d` |
| BINANCE:XPINUSDT.P | XPIN | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XPINUSDT.P__1d` |
| BINANCE:SENTUSDT.P | SENT | 386 | 0 |  |  |  | 1.480 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SENTUSDT.P__1d` |
| BINANCE:OPUSDT.P | OP | 1648 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-OPUSDT.P__1d` |
| BINANCE:MOVEUSDT.P | MOVE | 726 | 0 |  |  |  | 0.489 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MOVEUSDT.P__1d` |
| BINANCE:ARIAUSDT.P | ARIA | 458 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ARIAUSDT.P__1d` |
| BINANCE:WIFUSDT.P | WIF | 1052 | 0 |  |  |  | -0.257 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-WIFUSDT.P__1d` |
| BINANCE:RENDERUSDT.P | RENDER | 862 | 0 |  |  |  | -1.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RENDERUSDT.P__1d` |
| BINANCE:PENGUUSDT.P | PENGU | 718 | 0 |  |  |  | -0.186 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PENGUUSDT.P__1d` |
| BINANCE:ONEUSDT.P | ONE | 2088 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ONEUSDT.P__1d` |
| BINANCE:CRVUSDT.P | CRV | 2286 | 0 |  |  |  | 0.396 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CRVUSDT.P__1d` |
| BINANCE:XPLUSDT.P | XPL | 470 | 0 |  |  |  | 0.979 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XPLUSDT.P__1d` |
| BINANCE:OPGUSDT.P | OPG | 227 | 0 |  |  |  | 0.421 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-OPGUSDT.P__1d` |
| BINANCE:ATOMUSDT.P | ATOM | 2493 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ATOMUSDT.P__1d` |
| BINANCE:1000BONKUSDT.P | BONK | 1109 | 0 |  |  |  | 0.490 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000BONKUSDT.P__1d` |
| BINANCE:ETCUSDT.P | ETC | 2515 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ETCUSDT.P__1d` |
| BINANCE:MONUSDT.P | MON | 421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MONUSDT.P__1d` |
| BINANCE:STRKUSDT.P | STRK | 1019 | 0 |  |  |  | -0.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-STRKUSDT.P__1d` |
| BINANCE:VIRTUALUSDT.P | VIRTUAL | 725 | 0 |  |  |  | -0.399 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-VIRTUALUSDT.P__1d` |
| BINANCE:RIFUSDT.P | RIF | 1141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RIFUSDT.P__1d` |
| BINANCE:JCTUSDT.P | JCT | 390 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-JCTUSDT.P__1d` |
| BINANCE:1000LUNCUSDT.P | LUNC | 1548 | 0 |  |  |  | 0.606 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000LUNCUSDT.P__1d` |
| BINANCE:DASHUSDT.P | DASH | 2496 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DASHUSDT.P__1d` |
| BINANCE:BANKUSDT.P | BANK | 596 | 0 |  |  |  | 0.218 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BANKUSDT.P__1d` |
| BINANCE:GALAUSDT.P | GALA | 1904 | 0 |  |  |  | 0.227 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GALAUSDT.P__1d` |
| BINANCE:SPACEUSDT.P | SPACE | 316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SPACEUSDT.P__1d` |
| BINANCE:LDOUSDT.P | LDO | 1535 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LDOUSDT.P__1d` |
| BINANCE:TAUSDT.P | TA | 502 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TAUSDT.P__1d` |
| BINANCE:MEUSDT.P | ME | 725 | 0 |  |  |  | 0.225 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MEUSDT.P__1d` |
| BINANCE:FARTCOINUSDT.P | FARTCOIN | 715 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FARTCOINUSDT.P__1d` |
| BINANCE:MELANIAUSDT.P | MELANIA | 684 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MELANIAUSDT.P__1d` |
| BINANCE:AEROUSDT.P | AERO | 731 | 2 | 50.0 | 0.45 | -0.291 |  | -0.59 | -1.5 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AEROUSDT.P__1d` |
| BINANCE:HUMAUSDT.P | HUMA | 558 | 0 |  |  |  | 0.927 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HUMAUSDT.P__1d` |
| BINANCE:USELESSUSDT.P | USELESS | 477 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-USELESSUSDT.P__1d` |
| BINANCE:PENDLEUSDT.P | PENDLE | 1226 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PENDLEUSDT.P__1d` |
| BINANCE:PYTHUSDT.P | PYTH | 1109 | 0 |  |  |  | -0.270 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PYTHUSDT.P__1d` |
| BINANCE:ATUSDT.P | AT | 402 | 0 |  |  |  | 0.483 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ATUSDT.P__1d` |
| BINANCE:MAGICUSDT.P | MAGIC | 1410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MAGICUSDT.P__1d` |
| BINANCE:PROMUSDT.P | PROM | 689 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PROMUSDT.P__1d` |
| BINANCE:STXUSDT.P | STX | 1383 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-STXUSDT.P__1d` |
| BINANCE:YBUSDT.P | YB | 421 | 0 |  |  |  | -0.276 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-YBUSDT.P__1d` |
| BINANCE:NOMUSDT.P | NOM | 430 | 0 |  |  |  | 0.532 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NOMUSDT.P__1d` |
| BINANCE:AGTUSDT.P | AGT | 564 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AGTUSDT.P__1d` |
| BINANCE:RIVERUSDT.P | RIVER | 414 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RIVERUSDT.P__1d` |
| BINANCE:REZUSDT.P | REZ | 949 | 0 |  |  |  | -1.031 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-REZUSDT.P__1d` |
| BINANCE:SANDUSDT.P | SAND | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SANDUSDT.P__1d` |
| BINANCE:JTOUSDT.P | JTO | 1093 | 0 |  |  |  | 0.482 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-JTOUSDT.P__1d` |
| BINANCE:GUNUSDT.P | GUN | 614 | 0 |  |  |  | -1.020 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GUNUSDT.P__1d` |
| BINANCE:CYBERUSDT.P | CYBER | 1202 | 0 |  |  |  | -0.471 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CYBERUSDT.P__1d` |
| BINANCE:SKYAIUSDT.P | SKYAI | 571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SKYAIUSDT.P__1d` |
| BINANCE:ALGOUSDT.P | ALGO | 2363 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ALGOUSDT.P__1d` |
| BINANCE:FFUSDT.P | FF | 432 | 0 |  |  |  | -0.008 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FFUSDT.P__1d` |
| BINANCE:0GUSDT.P | 0G | 444 | 0 |  |  |  | 1.126 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-0GUSDT.P__1d` |
| BINANCE:PIPPINUSDT.P | PIPPIN | 680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PIPPINUSDT.P__1d` |
| BINANCE:RAYSOLUSDT.P | RAYSOL | 725 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RAYSOLUSDT.P__1d` |
| BINANCE:ERAUSDT.P | ERA | 506 | 0 |  |  |  | 1.461 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ERAUSDT.P__1d` |
| BINANCE:INXUSDT.P | INX | 309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-INXUSDT.P__1d` |
| BINANCE:RUNEUSDT.P | RUNE | 2283 | 0 |  |  |  | 0.466 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RUNEUSDT.P__1d` |
| BINANCE:LABUSDT.P | LAB | 414 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LABUSDT.P__1d` |
| BINANCE:BERAUSDT.P | BERA | 667 | 0 |  |  |  | -0.274 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BERAUSDT.P__1d` |
| BINANCE:ACTUSDT.P | ACT | 754 | 0 |  |  |  | 0.136 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ACTUSDT.P__1d` |
| BINANCE:SAHARAUSDT.P | SAHARA | 527 | 0 |  |  |  | -0.274 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SAHARAUSDT.P__1d` |
| BINANCE:METUSDT.P | MET | 420 | 0 |  |  |  | 0.069 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-METUSDT.P__1d` |
| BINANCE:DODOXUSDT.P | DODOX | 1215 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DODOXUSDT.P__1d` |
| BINANCE:BREVUSDT.P | BREV | 340 | 0 |  |  |  | 1.482 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BREVUSDT.P__1d` |
| BINANCE:MOODENGUSDT.P | MOODENG | 771 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MOODENGUSDT.P__1d` |
| BINANCE:AIGENSYNUSDT.P | AIGENSYN | 220 | 0 |  |  |  | -0.274 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AIGENSYNUSDT.P__1d` |
| BINANCE:CCUSDT.P | CC | 400 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CCUSDT.P__1d` |
| BINANCE:BEATUSDT.P | BEAT | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BEATUSDT.P__1d` |
| BINANCE:ENSOUSDT.P | ENSO | 417 | 0 |  |  |  | -0.222 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ENSOUSDT.P__1d` |
| BINANCE:AVAUSDT.P | AVA | 722 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AVAUSDT.P__1d` |
| BINANCE:CAKEUSDT.P | CAKE | 1129 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CAKEUSDT.P__1d` |
| BINANCE:KITEUSDT.P | KITE | 402 | 0 |  |  |  | -1.016 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KITEUSDT.P__1d` |
| BINANCE:ZAMAUSDT.P | ZAMA | 330 | 0 |  |  |  | -0.684 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZAMAUSDT.P__1d` |
| BINANCE:EIGENUSDT.P | EIGEN | 795 | 0 |  |  |  | 0.310 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-EIGENUSDT.P__1d` |
| BINANCE:VETUSDT.P | VET | 2486 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-VETUSDT.P__1d` |
| BINANCE:BARDUSDT.P | BARD | 443 | 0 |  |  |  | 0.724 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BARDUSDT.P__1d` |
| BINANCE:CLOUSDT.P | CLO | 417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CLOUSDT.P__1d` |
| BINANCE:BATUSDT.P | BAT | 2487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BATUSDT.P__1d` |
| BINANCE:ZILUSDT.P | ZIL | 2361 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZILUSDT.P__1d` |
| BINANCE:STABLEUSDT.P | STABLE | 394 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-STABLEUSDT.P__1d` |
| BINANCE:HOTUSDT.P | HOT | 2076 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HOTUSDT.P__1d` |
| BINANCE:IRYSUSDT.P | IRYS | 374 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-IRYSUSDT.P__1d` |
| BINANCE:BMTUSDT.P | BMT | 628 | 0 |  |  |  | 0.483 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BMTUSDT.P__1d` |
| BINANCE:TRBUSDT.P | TRB | 2284 | 0 |  |  |  | 0.776 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TRBUSDT.P__1d` |
| BINANCE:AVAAIUSDT.P | AVAAI | 687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AVAAIUSDT.P__1d` |
| BINANCE:POLUSDT.P | POL | 813 | 0 |  |  |  | 0.948 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-POLUSDT.P__1d` |
| BINANCE:ORDIUSDT.P | ORDI | 1124 | 0 |  |  |  | 0.483 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ORDIUSDT.P__1d` |
| BINANCE:CFXUSDT.P | CFX | 1384 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CFXUSDT.P__1d` |
| BINANCE:GRASSUSDT.P | GRASS | 757 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GRASSUSDT.P__1d` |
| BINANCE:BABYUSDT.P | BABY | 609 | 0 |  |  |  | -0.268 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BABYUSDT.P__1d` |
| BINANCE:GUAUSDT.P | GUA | 349 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GUAUSDT.P__1d` |
| BINANCE:ONUSDT.P | ON | 407 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ONUSDT.P__1d` |
| BINANCE:SPKUSDT.P | SPK | 536 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SPKUSDT.P__1d` |
| BINANCE:GTCUSDT.P | GTC | 2003 | 0 |  |  |  | -0.235 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GTCUSDT.P__1d` |
| BINANCE:BOMEUSDT.P | BOME | 994 | 0 |  |  |  | 0.231 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BOMEUSDT.P__1d` |
| BINANCE:ALICEUSDT.P | ALICE | 2090 | 0 |  |  |  | 0.230 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ALICEUSDT.P__1d` |
| BINANCE:JSTUSDT.P | JST | 586 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-JSTUSDT.P__1d` |
| BINANCE:MEGAUSDT.P | MEGA | 309 | 0 |  |  |  | 1.394 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MEGAUSDT.P__1d` |
| BINANCE:ARUSDT.P | AR | 1894 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ARUSDT.P__1d` |
| BINANCE:BEAMXUSDT.P | BEAMX | 1114 | 0 |  |  |  | -1.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BEAMXUSDT.P__1d` |
| BINANCE:CHIPUSDT.P | CHIP | 233 | 0 |  |  |  | 1.324 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CHIPUSDT.P__1d` |
| BINANCE:LAYERUSDT.P | LAYER | 662 | 0 |  |  |  | -0.521 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LAYERUSDT.P__1d` |
| BINANCE:COLLECTUSDT.P | COLLECT | 339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-COLLECTUSDT.P__1d` |
| BINANCE:2ZUSDT.P | 2Z | 429 | 0 |  |  |  | 0.980 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-2ZUSDT.P__1d` |
| BINANCE:CYSUSDT.P | CYS | 358 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CYSUSDT.P__1d` |
| BINANCE:LSKUSDT.P | LSK | 1045 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LSKUSDT.P__1d` |
| BINANCE:SAGAUSDT.P | SAGA | 970 | 0 |  |  |  | 1.466 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SAGAUSDT.P__1d` |
| BINANCE:PIXELUSDT.P | PIXEL | 1020 | 0 |  |  |  | -0.515 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PIXELUSDT.P__1d` |
| BINANCE:PRLUSDT.P | PRL | 248 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PRLUSDT.P__1d` |
| BINANCE:MAGMAUSDT.P | MAGMA | 339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MAGMAUSDT.P__1d` |
| BINANCE:APRUSDT.P | APR | 408 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-APRUSDT.P__1d` |
| BINANCE:HYPERUSDT.P | HYPER | 592 | 0 |  |  |  | -1.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HYPERUSDT.P__1d` |
| BINANCE:GMXUSDT.P | GMX | 1387 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GMXUSDT.P__1d` |
| BINANCE:ZENUSDT.P | ZEN | 2202 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZENUSDT.P__1d` |
| BINANCE:AXSUSDT.P | AXS | 2206 | 0 |  |  |  | 0.238 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AXSUSDT.P__1d` |
| BINANCE:GIGGLEUSDT.P | GIGGLE | 422 | 0 |  |  |  | 0.646 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GIGGLEUSDT.P__1d` |
| BINANCE:APEUSDT.P | APE | 1724 | 0 |  |  |  | 0.225 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-APEUSDT.P__1d` |
| BINANCE:XTZUSDT.P | XTZ | 2494 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XTZUSDT.P__1d` |
| BINANCE:AINUSDT.P | AIN | 513 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AINUSDT.P__1d` |
| BINANCE:FOGOUSDT.P | FOGO | 329 | 0 |  |  |  | 0.076 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FOGOUSDT.P__1d` |
| BINANCE:CHZUSDT.P | CHZ | 2144 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CHZUSDT.P__1d` |
| BINANCE:GPSUSDT.P | GPS | 656 | 0 |  |  |  | 1.476 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GPSUSDT.P__1d` |
| BINANCE:RAREUSDT.P | RARE | 842 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RAREUSDT.P__1d` |
| BINANCE:UAIUSDT.P | UAI | 394 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-UAIUSDT.P__1d` |
| BINANCE:MUBARAKUSDT.P | MUBARAK | 628 | 0 |  |  |  | 0.235 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MUBARAKUSDT.P__1d` |
| BINANCE:XAIUSDT.P | XAI | 1061 | 0 |  |  |  | -1.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XAIUSDT.P__1d` |
| BINANCE:BANUSDT.P | BAN | 747 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BANUSDT.P__1d` |
| BINANCE:HANAUSDT.P | HANA | 435 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HANAUSDT.P__1d` |
| BINANCE:BICOUSDT.P | BICO | 1164 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BICOUSDT.P__1d` |
| BINANCE:KAITOUSDT.P | KAITO | 653 | 0 |  |  |  | 1.474 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KAITOUSDT.P__1d` |
| BINANCE:RESOLVUSDT.P | RESOLV | 543 | 0 |  |  |  | 0.484 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RESOLVUSDT.P__1d` |
| BINANCE:USUALUSDT.P | USUAL | 717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-USUALUSDT.P__1d` |
| BINANCE:MINAUSDT.P | MINA | 1397 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MINAUSDT.P__1d` |
| BINANCE:ZKUSDT.P | ZK | 901 | 0 |  |  |  | -1.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZKUSDT.P__1d` |
| BINANCE:ESPORTSUSDT.P | ESPORTS | 494 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ESPORTSUSDT.P__1d` |
| BINANCE:SPXUSDT.P | SPX | 725 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SPXUSDT.P__1d` |
| BINANCE:PNUTUSDT.P | PNUT | 754 | 0 |  |  |  | 1.287 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PNUTUSDT.P__1d` |
| BINANCE:1000FLOKIUSDT.P | FLOKI | 1309 | 0 |  |  |  | 0.303 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000FLOKIUSDT.P__1d` |
| BINANCE:KERNELUSDT.P | KERNEL | 600 | 0 |  |  |  | -1.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KERNELUSDT.P__1d` |
| BINANCE:PHAROSUSDT.P | PHAROS | 205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PHAROSUSDT.P__1d` |
| BINANCE:THETAUSDT.P | THETA | 2383 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-THETAUSDT.P__1d` |
| BINANCE:ORCAUSDT.P | ORCA | 729 | 0 |  |  |  | 0.483 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ORCAUSDT.P__1d` |
| BINANCE:MORPHOUSDT.P | MORPHO | 738 | 0 |  |  |  | 0.479 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MORPHOUSDT.P__1d` |
| BINANCE:BIRBUSDT.P | BIRB | 310 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BIRBUSDT.P__1d` |
| BINANCE:IOTAUSDT.P | IOTA | 2488 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-IOTAUSDT.P__1d` |
| BINANCE:SHELLUSDT.P | SHELL | 656 | 0 |  |  |  | 0.226 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SHELLUSDT.P__1d` |
| BINANCE:DEXEUSDT.P | DEXE | 711 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DEXEUSDT.P__1d` |
| BINANCE:NEIROUSDT.P | NEIRO | 810 | 0 |  |  |  | -1.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NEIROUSDT.P__1d` |
| BINANCE:CVCUSDT.P | CVC | 568 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CVCUSDT.P__1d` |
| BINANCE:SCRUSDT.P | SCR | 774 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SCRUSDT.P__1d` |
| BINANCE:IOSTUSDT.P | IOST | 2479 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-IOSTUSDT.P__1d` |
| BINANCE:PLUMEUSDT.P | PLUME | 624 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PLUMEUSDT.P__1d` |
| BINANCE:TSTUSDT.P | TST | 664 | 0 |  |  |  | -0.105 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TSTUSDT.P__1d` |
| BINANCE:DOLOUSDT.P | DOLO | 583 | 0 |  |  |  | 0.980 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DOLOUSDT.P__1d` |
| BINANCE:DYDXUSDT.P | DYDX | 1912 | 0 |  |  |  | 0.220 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DYDXUSDT.P__1d` |
| BINANCE:BILLUSDT.P | BILL | 212 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BILLUSDT.P__1d` |
| BINANCE:POWRUSDT.P | POWR | 1135 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-POWRUSDT.P__1d` |
| BINANCE:HMSTRUSDT.P | HMSTR | 800 | 0 |  |  |  | 0.976 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HMSTRUSDT.P__1d` |
| BINANCE:BSBUSDT.P | BSB | 255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BSBUSDT.P__1d` |
| BINANCE:ALLOUSDT.P | ALLO | 389 | 0 |  |  |  | 0.671 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ALLOUSDT.P__1d` |
| BINANCE:GENIUSUSDT.P | GENIUS | 233 | 0 |  |  |  | 0.282 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GENIUSUSDT.P__1d` |
| BINANCE:GWEIUSDT.P | GWEI | 310 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GWEIUSDT.P__1d` |
| BINANCE:REDUSDT.P | RED | 639 | 0 |  |  |  | 0.033 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-REDUSDT.P__1d` |
| BINANCE:NILUSDT.P | NIL | 621 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NILUSDT.P__1d` |
| BINANCE:LYNUSDT.P | LYN | 425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LYNUSDT.P__1d` |
| BINANCE:MOVRUSDT.P | MOVR | 1075 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MOVRUSDT.P__1d` |
| BINANCE:RSRUSDT.P | RSR | 2238 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RSRUSDT.P__1d` |
| BINANCE:ROSEUSDT.P | ROSE | 1800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ROSEUSDT.P__1d` |
| BINANCE:EGLDUSDT.P | EGLD | 2273 | 0 |  |  |  | 0.882 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-EGLDUSDT.P__1d` |
| BINANCE:IOUSDT.P | IO | 907 | 0 |  |  |  | 1.076 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-IOUSDT.P__1d` |
| BINANCE:ENSUSDT.P | ENS | 1831 | 0 |  |  |  | 1.065 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ENSUSDT.P__1d` |
| BINANCE:BTRUSDT.P | BTR | 465 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BTRUSDT.P__1d` |
| BINANCE:BIOUSDT.P | BIO | 701 | 0 |  |  |  | 1.271 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BIOUSDT.P__1d` |
| BINANCE:KGENUSDT.P | KGEN | 424 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KGENUSDT.P__1d` |
| BINANCE:CATIUSDT.P | CATI | 806 | 0 |  |  |  | 0.470 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CATIUSDT.P__1d` |
| BINANCE:BLUAIUSDT.P | BLUAI | 410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BLUAIUSDT.P__1d` |
| BINANCE:RVNUSDT.P | RVN | 2111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RVNUSDT.P__1d` |
| BINANCE:USUSDT.P | US | 358 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-USUSDT.P__1d` |
| BINANCE:XVGUSDT.P | XVG | 1249 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XVGUSDT.P__1d` |
| BINANCE:WALUSDT.P | WAL | 618 | 0 |  |  |  | -0.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-WALUSDT.P__1d` |
| BINANCE:SNXUSDT.P | SNX | 2304 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SNXUSDT.P__1d` |
| BINANCE:SIRENUSDT.P | SIREN | 623 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SIRENUSDT.P__1d` |
| BINANCE:WAXPUSDT.P | WAXP | 1144 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-WAXPUSDT.P__1d` |
| BINANCE:BRUSDT.P | BR | 624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BRUSDT.P__1d` |
| BINANCE:TRADOORUSDT.P | TRADOOR | 442 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TRADOORUSDT.P__1d` |
| BINANCE:BBUSDT.P | BB | 936 | 0 |  |  |  | -0.011 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BBUSDT.P__1d` |
| BINANCE:STARUSDT.P | STAR | 205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-STARUSDT.P__1d` |
| BINANCE:TAKEUSDT.P | TAKE | 458 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TAKEUSDT.P__1d` |
| BINANCE:DOODUSDT.P | DOOD | 575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DOODUSDT.P__1d` |
| BINANCE:RLCUSDT.P | RLC | 2318 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RLCUSDT.P__1d` |
| BINANCE:JASMYUSDT.P | JASMY | 1690 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-JASMYUSDT.P__1d` |
| BINANCE:PARTIUSDT.P | PARTI | 620 | 0 |  |  |  | -1.029 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PARTIUSDT.P__1d` |
| BINANCE:SOONUSDT.P | SOON | 561 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SOONUSDT.P__1d` |
| BINANCE:OPNUSDT.P | OPN | 287 | 0 |  |  |  | 1.150 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-OPNUSDT.P__1d` |
| BINANCE:ZBTUSDT.P | ZBT | 414 | 0 |  |  |  | 0.976 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZBTUSDT.P__1d` |
| BINANCE:KASUSDT.P | KAS | 1114 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KASUSDT.P__1d` |
| BINANCE:TUTUSDT.P | TUT | 625 | 0 |  |  |  | -1.016 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TUTUSDT.P__1d` |
| BINANCE:1000XECUSDT.P | XEC | 1905 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000XECUSDT.P__1d` |
| BINANCE:AKTUSDT.P | AKT | 747 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AKTUSDT.P__1d` |
| BINANCE:MANTAUSDT.P | MANTA | 1052 | 0 |  |  |  | 0.226 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MANTAUSDT.P__1d` |
| BINANCE:COTIUSDT.P | COTI | 2096 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-COTIUSDT.P__1d` |
| BINANCE:GRTUSDT.P | GRT | 2177 | 0 |  |  |  | -1.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GRTUSDT.P__1d` |
| BINANCE:MANAUSDT.P | MANA | 2091 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MANAUSDT.P__1d` |
| BINANCE:EULUSDT.P | EUL | 418 | 0 |  |  |  | 0.562 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-EULUSDT.P__1d` |
| BINANCE:YGGUSDT.P | YGG | 1218 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-YGGUSDT.P__1d` |
| BINANCE:SUSHIUSDT.P | SUSHI | 2283 | 0 |  |  |  | 0.840 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SUSHIUSDT.P__1d` |
| BINANCE:1000RATSUSDT.P | RATS | 1086 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000RATSUSDT.P__1d` |
| BINANCE:PEOPLEUSDT.P | PEOPLE | 1807 | 0 |  |  |  | 0.319 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PEOPLEUSDT.P__1d` |
| BINANCE:LAUSDT.P | LA | 548 | 0 |  |  |  | -0.276 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LAUSDT.P__1d` |
| BINANCE:ZKCUSDT.P | ZKC | 446 | 0 |  |  |  | 1.029 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZKCUSDT.P__1d` |
| BINANCE:EDGEUSDT.P | EDGE | 261 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-EDGEUSDT.P__1d` |
| BINANCE:SONICUSDT.P | SONIC | 696 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SONICUSDT.P__1d` |
| BINANCE:ALTUSDT.P | ALT | 1045 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ALTUSDT.P__1d` |
| BINANCE:CELOUSDT.P | CELO | 1895 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CELOUSDT.P__1d` |
| BINANCE:NEOUSDT.P | NEO | 2483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NEOUSDT.P__1d` |
| BINANCE:PROVEUSDT.P | PROVE | 487 | 0 |  |  |  | 0.842 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PROVEUSDT.P__1d` |
| BINANCE:SYNUSDT.P | SYN | 841 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SYNUSDT.P__1d` |
| BINANCE:POPCATUSDT.P | POPCAT | 835 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-POPCATUSDT.P__1d` |
| BINANCE:TOWNSUSDT.P | TOWNS | 487 | 0 |  |  |  | 0.483 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TOWNSUSDT.P__1d` |
| BINANCE:NMRUSDT.P | NMR | 1262 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NMRUSDT.P__1d` |
| BINANCE:ZKPUSDT.P | ZKP | 349 | 0 |  |  |  | 0.485 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZKPUSDT.P__1d` |
| BINANCE:API3USDT.P | API3 | 1747 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-API3USDT.P__1d` |
| BINANCE:YFIUSDT.P | YFI | 2287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-YFIUSDT.P__1d` |
| BINANCE:PHAUSDT.P | PHA | 705 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PHAUSDT.P__1d` |
| BINANCE:IMXUSDT.P | IMX | 1758 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-IMXUSDT.P__1d` |
| BINANCE:LUNA2USDT.P | LUNA2 | 1547 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LUNA2USDT.P__1d` |
| BINANCE:ZETAUSDT.P | ZETA | 1037 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZETAUSDT.P__1d` |
| BINANCE:HOMEUSDT.P | HOME | 543 | 0 |  |  |  | -1.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HOMEUSDT.P__1d` |
| BINANCE:FORMUSDT.P | FORM | 626 | 0 |  |  |  | 0.470 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FORMUSDT.P__1d` |
| BINANCE:EDENUSDT.P | EDEN | 431 | 0 |  |  |  | 0.306 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-EDENUSDT.P__1d` |
| BINANCE:COMPUSDT.P | COMP | 2349 | 0 |  |  |  | 1.456 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-COMPUSDT.P__1d` |
| BINANCE:OPENUSDT.P | OPEN | 453 | 0 |  |  |  | 1.253 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-OPENUSDT.P__1d` |
| BINANCE:AUCTIONUSDT.P | AUCTION | 1086 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AUCTIONUSDT.P__1d` |
| BINANCE:RAVEUSDT.P | RAVE | 356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RAVEUSDT.P__1d` |
| BINANCE:MEMEUSDT.P | MEME | 1128 | 0 |  |  |  | 0.485 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MEMEUSDT.P__1d` |
| BINANCE:SQDUSDT.P | SQD | 542 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SQDUSDT.P__1d` |
| BINANCE:MYXUSDT.P | MYX | 535 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MYXUSDT.P__1d` |
| BINANCE:ANIMEUSDT.P | ANIME | 681 | 0 |  |  |  | 0.953 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ANIMEUSDT.P__1d` |
| BINANCE:ARKMUSDT.P | ARKM | 1226 | 0 |  |  |  | 1.473 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ARKMUSDT.P__1d` |
| BINANCE:AVNTUSDT.P | AVNT | 452 | 0 |  |  |  | 1.033 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AVNTUSDT.P__1d` |
| BINANCE:HEMIUSDT.P | HEMI | 463 | 0 |  |  |  | 0.228 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HEMIUSDT.P__1d` |
| BINANCE:STOUSDT.P | STO | 602 | 0 |  |  |  | 1.458 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-STOUSDT.P__1d` |
| BINANCE:LINEAUSDT.P | LINEA | 460 | 0 |  |  |  | 0.227 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LINEAUSDT.P__1d` |
| BINANCE:AIXBTUSDT.P | AIXBT | 715 | 0 |  |  |  | 0.482 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AIXBTUSDT.P__1d` |
| BINANCE:BROCCOLI714USDT.P | BROCCOLI714 | 624 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BROCCOLI714USDT.P__1d` |
| BINANCE:B2USDT.P | B2 | 578 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-B2USDT.P__1d` |
| BINANCE:LPTUSDT.P | LPT | 1850 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LPTUSDT.P__1d` |
| BINANCE:ONGUSDT.P | ONG | 1104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ONGUSDT.P__1d` |
| BINANCE:BASEDUSDT.P | BASED | 250 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BASEDUSDT.P__1d` |
| BINANCE:ATHUSDT.P | ATH | 612 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ATHUSDT.P__1d` |
| BINANCE:1000SATSUSDT.P | SATS | 1089 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000SATSUSDT.P__1d` |
| BINANCE:CVXUSDT.P | CVX | 500 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CVXUSDT.P__1d` |
| BINANCE:AEVOUSDT.P | AEVO | 997 | 0 |  |  |  | 0.221 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AEVOUSDT.P__1d` |
| BINANCE:SXTUSDT.P | SXT | 582 | 0 |  |  |  | 0.231 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SXTUSDT.P__1d` |
| BINANCE:SKLUSDT.P | SKL | 2188 | 0 |  |  |  | 0.481 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SKLUSDT.P__1d` |
| BINANCE:LIGHTUSDT.P | LIGHT | 434 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LIGHTUSDT.P__1d` |
| BINANCE:KMNOUSDT.P | KMNO | 715 | 0 |  |  |  | -0.096 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KMNOUSDT.P__1d` |
| BINANCE:KAIAUSDT.P | KAIA | 731 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KAIAUSDT.P__1d` |
| BINANCE:1INCHUSDT.P | 1INCH | 2171 | 0 |  |  |  | -0.007 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1INCHUSDT.P__1d` |
| BINANCE:ARKUSDT.P | ARK | 1173 | 0 |  |  |  | 0.486 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ARKUSDT.P__1d` |
| BINANCE:CKBUSDT.P | CKB | 1376 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CKBUSDT.P__1d` |
| BINANCE:SAPIENUSDT.P | SAPIEN | 472 | 0 |  |  |  | 0.390 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SAPIENUSDT.P__1d` |
| BINANCE:MOCAUSDT.P | MOCA | 719 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MOCAUSDT.P__1d` |
| BINANCE:AIAUSDT.P | AIA | 319 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AIAUSDT.P__1d` |
| BINANCE:ACUUSDT.P | ACU | 318 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ACUUSDT.P__1d` |
| BINANCE:CROSSUSDT.P | CROSS | 513 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CROSSUSDT.P__1d` |
| BINANCE:SUPERUSDT.P | SUPER | 1105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SUPERUSDT.P__1d` |
| BINANCE:CHILLGUYUSDT.P | CHILLGUY | 738 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CHILLGUYUSDT.P__1d` |
| BINANCE:OGNUSDT.P | OGN | 2074 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-OGNUSDT.P__1d` |
| BINANCE:TACUSDT.P | TAC | 508 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TACUSDT.P__1d` |
| BINANCE:BANANAS31USDT.P | BANANAS31 | 623 | 0 |  |  |  | 0.198 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BANANAS31USDT.P__1d` |
| BINANCE:AIOUSDT.P | AIO | 479 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AIOUSDT.P__1d` |
| BINANCE:LQTYUSDT.P | LQTY | 1366 | 0 |  |  |  | 1.152 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LQTYUSDT.P__1d` |
| BINANCE:TURBOUSDT.P | TURBO | 919 | 0 |  |  |  | -0.184 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TURBOUSDT.P__1d` |
| BINANCE:MASKUSDT.P | MASK | 1926 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MASKUSDT.P__1d` |
| BINANCE:PLAYUSDT.P | PLAY | 492 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PLAYUSDT.P__1d` |
| BINANCE:GLMUSDT.P | GLM | 1017 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GLMUSDT.P__1d` |
| BINANCE:DYMUSDT.P | DYM | 1032 | 0 |  |  |  | 0.219 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DYMUSDT.P__1d` |
| BINANCE:VANAUSDT.P | VANA | 719 | 0 |  |  |  | 1.469 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-VANAUSDT.P__1d` |
| BINANCE:NAORISUSDT.P | NAORIS | 492 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NAORISUSDT.P__1d` |
| BINANCE:GMTUSDT.P | GMT | 1726 | 0 |  |  |  | -1.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GMTUSDT.P__1d` |
| BINANCE:MERLUSDT.P | MERL | 555 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MERLUSDT.P__1d` |
| BINANCE:ZEREBROUSDT.P | ZEREBRO | 702 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZEREBROUSDT.P__1d` |
| BINANCE:SUNUSDT.P | SUN | 835 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SUNUSDT.P__1d` |
| BINANCE:KSMUSDT.P | KSM | 2243 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KSMUSDT.P__1d` |
| BINANCE:KATUSDT.P | KAT | 278 | 0 |  |  |  | -1.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KATUSDT.P__1d` |
| BINANCE:FLUIDUSDT.P | FLUID | 437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FLUIDUSDT.P__1d` |
| BINANCE:FLOCKUSDT.P | FLOCK | 452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FLOCKUSDT.P__1d` |
| BINANCE:COWUSDT.P | COW | 759 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-COWUSDT.P__1d` |
| BINANCE:SKRUSDT.P | SKR | 317 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SKRUSDT.P__1d` |
| BINANCE:NXPCUSDT.P | NXPC | 569 | 0 |  |  |  | 1.096 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NXPCUSDT.P__1d` |
| BINANCE:WCTUSDT.P | WCT | 599 | 0 |  |  |  | -1.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-WCTUSDT.P__1d` |
| BINANCE:INUSDT.P | IN | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-INUSDT.P__1d` |
| BINANCE:SOMIUSDT.P | SOMI | 467 | 0 |  |  |  | 0.234 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SOMIUSDT.P__1d` |
| BINANCE:IDUSDT.P | ID | 1353 | 0 |  |  |  | -1.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-IDUSDT.P__1d` |
| BINANCE:ONTUSDT.P | ONT | 2489 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ONTUSDT.P__1d` |
| BINANCE:ORDERUSDT.P | ORDER | 435 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ORDERUSDT.P__1d` |
| BINANCE:SAFEUSDT.P | SAFE | 771 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SAFEUSDT.P__1d` |
| BINANCE:XANUSDT.P | XAN | 432 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XANUSDT.P__1d` |
| BINANCE:DRIFTUSDT.P | DRIFT | 757 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DRIFTUSDT.P__1d` |
| BINANCE:KOMAUSDT.P | KOMA | 725 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KOMAUSDT.P__1d` |
| BINANCE:FLOWUSDT.P | FLOW | 1759 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FLOWUSDT.P__1d` |
| BINANCE:GASUSDT.P | GAS | 1137 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GASUSDT.P__1d` |
| BINANCE:ESPUSDT.P | ESP | 298 | 0 |  |  |  | 0.233 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ESPUSDT.P__1d` |
| BINANCE:HIVEUSDT.P | HIVE | 712 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HIVEUSDT.P__1d` |
| BINANCE:ENJUSDT.P | ENJ | 2258 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ENJUSDT.P__1d` |
| BINANCE:SOLVUSDT.P | SOLV | 687 | 0 |  |  |  | 0.861 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SOLVUSDT.P__1d` |
| BINANCE:ZORAUSDT.P | ZORA | 498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZORAUSDT.P__1d` |
| BINANCE:TNSRUSDT.P | TNSR | 971 | 0 |  |  |  | -0.404 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TNSRUSDT.P__1d` |
| BINANCE:TRUSTUSDT.P | TRUST | 395 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TRUSTUSDT.P__1d` |
| BINANCE:UBUSDT.P | UB | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-UBUSDT.P__1d` |
| BINANCE:ANKRUSDT.P | ANKR | 2139 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ANKRUSDT.P__1d` |
| BINANCE:TRUTHUSDT.P | TRUTH | 430 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TRUTHUSDT.P__1d` |
| BINANCE:STBLUSDT.P | STBL | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-STBLUSDT.P__1d` |
| BINANCE:RPLUSDT.P | RPL | 817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RPLUSDT.P__1d` |
| BINANCE:TREEUSDT.P | TREE | 494 | 0 |  |  |  | 1.474 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TREEUSDT.P__1d` |
| BINANCE:JELLYJELLYUSDT.P | JELLYJELLY | 619 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-JELLYJELLYUSDT.P__1d` |
| BINANCE:SIGNUSDT.P | SIGN | 586 | 0 |  |  |  | 0.191 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SIGNUSDT.P__1d` |
| BINANCE:GOATUSDT.P | GOAT | 772 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GOATUSDT.P__1d` |
| BINANCE:FHEUSDT.P | FHE | 602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FHEUSDT.P__1d` |
| BINANCE:TRIAUSDT.P | TRIA | 302 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TRIAUSDT.P__1d` |
| BINANCE:VTHOUSDT.P | VTHO | 682 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-VTHOUSDT.P__1d` |
| BINANCE:NOTUSDT.P | NOT | 933 | 0 |  |  |  | 0.035 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NOTUSDT.P__1d` |
| BINANCE:HOLOUSDT.P | HOLO | 450 | 0 |  |  |  | 1.484 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-HOLOUSDT.P__1d` |
| BINANCE:DUSKUSDT.P | DUSK | 1793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DUSKUSDT.P__1d` |
| BINANCE:DOGSUSDT.P | DOGS | 831 | 0 |  |  |  | 0.220 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DOGSUSDT.P__1d` |
| BINANCE:MEWUSDT.P | MEW | 901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MEWUSDT.P__1d` |
| BINANCE:QTUMUSDT.P | QTUM | 2480 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-QTUMUSDT.P__1d` |
| BINANCE:BANDUSDT.P | BAND | 2320 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BANDUSDT.P__1d` |
| BINANCE:AGLDUSDT.P | AGLD | 1225 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AGLDUSDT.P__1d` |
| BINANCE:TWTUSDT.P | TWT | 1128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TWTUSDT.P__1d` |
| BINANCE:CLANKERUSDT.P | CLANKER | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CLANKERUSDT.P__1d` |
| BINANCE:1MBABYDOGEUSDT.P | BABYDOGE | 810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1MBABYDOGEUSDT.P__1d` |
| BINANCE:METISUSDT.P | METIS | 998 | 0 |  |  |  | 0.219 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-METISUSDT.P__1d` |
| BINANCE:EDUUSDT.P | EDU | 1315 | 0 |  |  |  | -0.651 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-EDUUSDT.P__1d` |
| BINANCE:SWARMSUSDT.P | SWARMS | 697 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SWARMSUSDT.P__1d` |
| BINANCE:USTCUSDT.P | USTC | 1104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-USTCUSDT.P__1d` |
| BINANCE:POLYXUSDT.P | POLYX | 1137 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-POLYXUSDT.P__1d` |
| BINANCE:ZRXUSDT.P | ZRX | 2355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ZRXUSDT.P__1d` |
| BINANCE:C98USDT.P | C98 | 1929 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-C98USDT.P__1d` |
| BINANCE:FOLKSUSDT.P | FOLKS | 394 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FOLKSUSDT.P__1d` |
| BINANCE:GRIFFAINUSDT.P | GRIFFAIN | 702 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-GRIFFAINUSDT.P__1d` |
| BINANCE:ACHUSDT.P | ACH | 1382 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ACHUSDT.P__1d` |
| BINANCE:LUMIAUSDT.P | LUMIA | 717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-LUMIAUSDT.P__1d` |
| BINANCE:ARCUSDT.P | ARC | 687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ARCUSDT.P__1d` |
| BINANCE:MAVIAUSDT.P | MAVIA | 619 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MAVIAUSDT.P__1d` |
| BINANCE:CARVUSDT.P | CARV | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CARVUSDT.P__1d` |
| BINANCE:MIRAUSDT.P | MIRA | 435 | 0 |  |  |  | 1.022 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MIRAUSDT.P__1d` |
| BINANCE:DEEPUSDT.P | DEEP | 592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DEEPUSDT.P__1d` |
| BINANCE:AXLUSDT.P | AXL | 1009 | 0 |  |  |  | 1.144 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AXLUSDT.P__1d` |
| BINANCE:BELUSDT.P | BEL | 2208 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BELUSDT.P__1d` |
| BINANCE:WETUSDT.P | WET | 360 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-WETUSDT.P__1d` |
| BINANCE:POWERUSDT.P | POWER | 364 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-POWERUSDT.P__1d` |
| BINANCE:COAIUSDT.P | COAI | 436 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-COAIUSDT.P__1d` |
| BINANCE:JOEUSDT.P | JOE | 1347 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-JOEUSDT.P__1d` |
| BINANCE:RECALLUSDT.P | RECALL | 416 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RECALLUSDT.P__1d` |
| BINANCE:FIDAUSDT.P | FIDA | 807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FIDAUSDT.P__1d` |
| BINANCE:TURTLEUSDT.P | TURTLE | 409 | 0 |  |  |  | 0.674 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TURTLEUSDT.P__1d` |
| BINANCE:XNYUSDT.P | XNY | 479 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XNYUSDT.P__1d` |
| BINANCE:TOSHIUSDT.P | TOSHI | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TOSHIUSDT.P__1d` |
| BINANCE:CELRUSDT.P | CELR | 2077 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CELRUSDT.P__1d` |
| BINANCE:ILVUSDT.P | ILV | 1121 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ILVUSDT.P__1d` |
| BINANCE:CGPTUSDT.P | CGPT | 715 | 0 |  |  |  | 0.817 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CGPTUSDT.P__1d` |
| BINANCE:SPORTFUNUSDT.P | SPORTFUN | 323 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SPORTFUNUSDT.P__1d` |
| BINANCE:MTLUSDT.P | MTL | 2075 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MTLUSDT.P__1d` |
| BINANCE:CHRUSDT.P | CHR | 2094 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CHRUSDT.P__1d` |
| BINANCE:RONINUSDT.P | RONIN | 1033 | 0 |  |  |  | 0.305 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-RONINUSDT.P__1d` |
| BINANCE:BASUSDT.P | BAS | 466 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BASUSDT.P__1d` |
| BINANCE:1000CHEEMSUSDT.P | CHEEMS | 740 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000CHEEMSUSDT.P__1d` |
| BINANCE:STEEMUSDT.P | STEEM | 1123 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-STEEMUSDT.P__1d` |
| BINANCE:WOOUSDT.P | WOO | 1702 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-WOOUSDT.P__1d` |
| BINANCE:BRETTUSDT.P | BRETT | 837 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BRETTUSDT.P__1d` |
| BINANCE:SLPUSDT.P | SLP | 500 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SLPUSDT.P__1d` |
| BINANCE:TAIKOUSDT.P | TAIKO | 542 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-TAIKOUSDT.P__1d` |
| BINANCE:CTSIUSDT.P | CTSI | 1866 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CTSIUSDT.P__1d` |
| BINANCE:UMAUSDT.P | UMA | 1305 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-UMAUSDT.P__1d` |
| BINANCE:BSVUSDT.P | BSV | 1142 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BSVUSDT.P__1d` |
| BINANCE:OGUSDT.P | OG | 572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-OGUSDT.P__1d` |
| BINANCE:AZTECUSDT.P | AZTEC | 297 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AZTECUSDT.P__1d` |
| BINANCE:FLUXUSDT.P | FLUX | 823 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FLUXUSDT.P__1d` |
| BINANCE:1000CATUSDT.P | CAT | 775 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000CATUSDT.P__1d` |
| BINANCE:XVSUSDT.P | XVS | 1332 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-XVSUSDT.P__1d` |
| BINANCE:PUNDIXUSDT.P | PUNDIX | 584 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-PUNDIXUSDT.P__1d` |
| BINANCE:KNCUSDT.P | KNC | 2357 | 0 |  |  |  | 0.210 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-KNCUSDT.P__1d` |
| BINANCE:ARPAUSDT.P | ARPA | 1873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ARPAUSDT.P__1d` |
| BINANCE:ASTRUSDT.P | ASTR | 1390 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ASTRUSDT.P__1d` |
| BINANCE:ASRUSDT.P | ASR | 578 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ASRUSDT.P__1d` |
| BINANCE:AWEUSDT.P | AWE | 563 | 0 |  |  |  | -1.029 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-AWEUSDT.P__1d` |
| BINANCE:SPELLUSDT.P | SPELL | 1551 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SPELLUSDT.P__1d` |
| BINANCE:FIGHTUSDT.P | FIGHT | 316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FIGHTUSDT.P__1d` |
| BINANCE:BANANAUSDT.P | BANANA | 842 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BANANAUSDT.P__1d` |
| BINANCE:ALPINEUSDT.P | ALPINE | 578 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ALPINEUSDT.P__1d` |
| BINANCE:IOTXUSDT.P | IOTX | 1941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-IOTXUSDT.P__1d` |
| BINANCE:NEWTUSDT.P | NEWT | 534 | 0 |  |  |  | -1.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-NEWTUSDT.P__1d` |
| BINANCE:SANTOSUSDT.P | SANTOS | 768 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SANTOSUSDT.P__1d` |
| BINANCE:FRAXUSDT.P | FRAX | 324 | 0 |  |  |  | 0.675 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-FRAXUSDT.P__1d` |
| BINANCE:MAVUSDT.P | MAV | 1255 | 0 |  |  |  | 1.462 | 0.00 | 0.0 | 2/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-MAVUSDT.P__1d` |
| BINANCE:CETUSUSDT.P | CETUS | 759 | 0 |  |  |  | -0.275 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CETUSUSDT.P__1d` |
| BINANCE:1000000MOGUSDT.P | MOG | 758 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-1000000MOGUSDT.P__1d` |
| BINANCE:BNTUSDT.P | BNT | 1213 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BNTUSDT.P__1d` |
| BINANCE:DIAUSDT.P | DIA | 794 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-DIAUSDT.P__1d` |
| BINANCE:BROCCOLIF3BUSDT.P | BROCCOLIF3B | 624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-BROCCOLIF3BUSDT.P__1d` |
| BINANCE:ALCHUSDT.P | ALCH | 697 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ALCHUSDT.P__1d` |
| BINANCE:SFPUSDT.P | SFP | 2110 | 0 |  |  |  | -1.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-SFPUSDT.P__1d` |
| BINANCE:ETHWUSDT.P | ETHW | 1103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-ETHWUSDT.P__1d` |
| BINANCE:CTKUSDT.P | CTK | 584 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b61f2a60b939.crypto-listing-decay-short__BINANCE-CTKUSDT.P__1d` |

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
