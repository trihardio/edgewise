---
type: backtest
strategy: "[[Crypto Trend Donchian v7]]"
symbols: [BINANCE All Binance perps]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-12-04
---
# 2026-12-04 Crypto Trend Donchian v7 BINANCE All Binance perps swing

**Pooled result: works on 70 of 361 coins with trades (475 tested); pooled OOS expectancy -0.06R over 972 trades: no edge**

Spec `strategies/crypto-trend-donchian-v7.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 days (coins trade every day)); from 105 days it exits on the first close in profit) · universe All Binance perps, 496 coins · data from 2018-01-01 (the exchange public candles, funding charged) · costs: buy 0.05% / sell 0.05% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 475 / 361 / 70 |
| Positive share of stocks with trades | 19.4% |
| Median OOS expectancy (R) | -1.032 |
| Pooled OOS trades | 972 |
| Pooled OOS expectancy (R) | -0.063 |
| Pooled OOS win rate | 13.3% |
| Pooled OOS profit factor (in R) | 0.93 |
| Average trade, % of the position (net) | -1.22 |
| Average winner, % of the position (net) | 32.93 |
| Trades reaching the 10% minimum | 8.8% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 2 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 972 | ✅ |
| min_profit_factor | 1.30 | 0.93 | ❌ |
| max_drawdown_pct | 25 | 58.60 | ❌ |
| min_expectancy_r | 0.15 | -0.06 | ❌ |
| min_oos_to_is_ratio | 0.50 | -0.38 | ❌ |
| must_survive_2x_costs | True | 0.01 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **12,005** (20.05%), max drawdown -23.3%, 112 trades taken, 860 skipped for no room. Hit the 15.0% drawdown halt on 2026-10-26; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:BEAMXUSDT.P | 3 | 33.3 | 15.93 | 10.453 |
| BINANCE:XRPUSDT.P | 6 | 33.3 | 15.69 | 10.009 |
| BINANCE:XLMUSDT.P | 7 | 28.6 | 9.86 | 7.445 |
| BINANCE:ZECUSDT.P | 11 | 36.4 | 9.74 | 5.853 |
| BINANCE:OGNUSDT.P | 4 | 25.0 | 7.26 | 4.994 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:C98USDT.P | 3 | 0.0 | 0.00 | -1.135 |
| BINANCE:SFPUSDT.P | 4 | 0.0 | 0.00 | -1.134 |
| BINANCE:CELOUSDT.P | 4 | 0.0 | 0.00 | -1.131 |
| BINANCE:JSTUSDT.P | 5 | 0.0 | 0.00 | -1.129 |
| BINANCE:CKBUSDT.P | 3 | 0.0 | 0.00 | -1.112 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT.P | BTC | 2645 | 8 | 25.0 | 2.10 | 0.918 | 10.095 | 1.09 | -1.2 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BTCUSDT.P__1d` |
| BINANCE:ETHUSDT.P | ETH | 2565 | 9 | 44.4 | 1.44 | 0.270 | 0.178 | 0.36 | -0.8 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ETHUSDT.P__1d` |
| BINANCE:ZECUSDT.P | ZEC | 2495 | 11 | 36.4 | 9.74 | 5.853 | -0.760 | 9.74 | -2.2 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZECUSDT.P__1d` |
| BINANCE:SOLUSDT.P | SOL | 2273 | 6 | 33.3 | 0.58 | -0.323 | 9.583 | -0.29 | -1.3 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SOLUSDT.P__1d` |
| BINANCE:PORTALUSDT.P | PORTAL | 1010 | 0 |  |  |  | -1.034 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PORTALUSDT.P__1d` |
| BINANCE:XRPUSDT.P | XRP | 2525 | 6 | 33.3 | 15.69 | 10.009 | 0.030 | 8.97 | -3.4 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XRPUSDT.P__1d` |
| BINANCE:HYPEUSDT.P | HYPE | 554 | 3 | 33.3 | 0.50 | -0.365 | -1.088 | -0.16 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HYPEUSDT.P__1d` |
| BINANCE:WLFIUSDT.P | WLFI | 469 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-WLFIUSDT.P__1d` |
| BINANCE:EVAAUSDT.P | EVAA | 428 | 1 | 0.0 | 0.00 | -1.009 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-EVAAUSDT.P__1d` |
| BINANCE:NEARUSDT.P | NEAR | 2242 | 5 | 20.0 | 1.85 | 0.736 | 1.370 | 0.55 | -1.0 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NEARUSDT.P__1d` |
| BINANCE:1000PEPEUSDT.P | PEPE | 1310 | 2 | 0.0 | 0.00 | -0.699 | 1.841 | -0.21 | -1.1 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000PEPEUSDT.P__1d` |
| BINANCE:DOGEUSDT.P | DOGE | 2339 | 6 | 16.7 | 0.03 | -0.889 | 3.221 | -0.80 | -1.5 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DOGEUSDT.P__1d` |
| BINANCE:BNBUSDT.P | BNB | 2490 | 8 | 25.0 | 1.02 | 0.017 | 4.433 | 0.02 | -2.7 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BNBUSDT.P__1d` |
| BINANCE:TRUMPUSDT.P | TRUMP | 686 | 1 | 0.0 | 0.00 | -0.058 | -1.038 | -0.01 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TRUMPUSDT.P__1d` |
| BINANCE:BULLAUSDT.P | BULLA | 519 | 1 | 100.0 |  | 7.599 |  | 1.14 | -1.2 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BULLAUSDT.P__1d` |
| BINANCE:XMRUSDT.P | XMR | 2497 | 9 | 11.1 | 0.89 | -0.101 | -0.169 | -0.14 | -3.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XMRUSDT.P__1d` |
| BINANCE:PIEVERSEUSDT.P | PIEVERSE | 386 | 5 | 0.0 | 0.00 | -1.034 |  | -0.77 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PIEVERSEUSDT.P__1d` |
| BINANCE:MMTUSDT.P | MMT | 396 | 1 | 0.0 | 0.00 | -1.043 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MMTUSDT.P__1d` |
| BINANCE:INITUSDT.P | INIT | 598 | 1 | 100.0 |  | 17.955 |  | 2.69 | -4.3 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-INITUSDT.P__1d` |
| BINANCE:TAGUSDT.P | TAG | 498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TAGUSDT.P__1d` |
| BINANCE:ENAUSDT.P | ENA | 977 | 3 | 66.7 | 0.53 | -0.160 | 1.488 | -0.07 | -0.5 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ENAUSDT.P__1d` |
| BINANCE:CFGUSDT.P | CFG | 264 | 1 | 0.0 | 0.00 | -1.058 |  | -0.16 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CFGUSDT.P__1d` |
| BINANCE:UNIUSDT.P | UNI | 2269 | 4 | 50.0 | 6.12 | 2.744 | 1.533 | 1.65 | -1.3 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-UNIUSDT.P__1d` |
| BINANCE:AKEUSDT.P | AKE | 435 | 3 | 0.0 | 0.00 | -1.026 |  | -0.46 | -1.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AKEUSDT.P__1d` |
| BINANCE:LINKUSDT.P | LINK | 2514 | 9 | 33.3 | 0.36 | -0.455 | -0.448 | -0.61 | -1.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LINKUSDT.P__1d` |
| BINANCE:SSVUSDT.P | SSV | 1380 | 1 | 100.0 |  | 3.564 | -0.800 | 0.53 | -0.6 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SSVUSDT.P__1d` |
| BINANCE:BLURUSDT.P | BLUR | 1317 | 1 | 0.0 | 0.00 | -1.099 | 0.007 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BLURUSDT.P__1d` |
| BINANCE:SUIUSDT.P | SUI | 1312 | 3 | 33.3 | 0.36 | -0.440 | 0.151 | -0.20 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SUIUSDT.P__1d` |
| BINANCE:ADAUSDT.P | ADA | 2500 | 6 | 16.7 | 0.07 | -0.821 | 3.146 | -0.74 | -1.1 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ADAUSDT.P__1d` |
| BINANCE:ACEUSDT.P | ACE | 1083 | 0 |  |  |  | -1.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ACEUSDT.P__1d` |
| BINANCE:BLESSUSDT.P | BLESS | 438 | 1 | 0.0 | 0.00 | -1.037 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BLESSUSDT.P__1d` |
| BINANCE:THEUSDT.P | THE | 738 | 2 | 0.0 | 0.00 | -1.079 | -1.039 | -0.32 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-THEUSDT.P__1d` |
| BINANCE:KAVAUSDT.P | KAVA | 2321 | 7 | 14.3 | 2.14 | 1.073 | -0.994 | 1.11 | -1.5 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KAVAUSDT.P__1d` |
| BINANCE:HAEDALUSDT.P | HAEDAL | 583 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HAEDALUSDT.P__1d` |
| BINANCE:WLDUSDT.P | WLD | 1230 | 4 | 0.0 | 0.00 | -1.065 | 2.913 | -0.64 | -0.8 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-WLDUSDT.P__1d` |
| BINANCE:TAOUSDT.P | TAO | 968 | 4 | 0.0 | 0.00 | -1.039 | -0.867 | -0.62 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TAOUSDT.P__1d` |
| BINANCE:LTCUSDT.P | LTC | 2522 | 8 | 25.0 | 2.49 | 1.196 | -0.545 | 1.43 | -1.3 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LTCUSDT.P__1d` |
| BINANCE:AVAXUSDT.P | AVAX | 2264 | 6 | 16.7 | 1.15 | 0.146 | 0.614 | 0.13 | -1.5 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AVAXUSDT.P__1d` |
| BINANCE:AAVEUSDT.P | AAVE | 2241 | 7 | 14.3 | 0.34 | -0.602 | -0.690 | -0.63 | -1.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AAVEUSDT.P__1d` |
| BINANCE:VELVETUSDT.P | VELVET | 508 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-VELVETUSDT.P__1d` |
| BINANCE:INJUSDT.P | INJ | 1571 | 4 | 0.0 | 0.00 | -1.048 | 0.814 | -0.63 | -0.9 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-INJUSDT.P__1d` |
| BINANCE:FILUSDT.P | FIL | 2241 | 4 | 0.0 | 0.00 | -1.032 | 0.223 | -0.62 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FILUSDT.P__1d` |
| BINANCE:BCHUSDT.P | BCH | 2543 | 8 | 25.0 | 2.03 | 0.822 | -0.759 | 0.97 | -1.5 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BCHUSDT.P__1d` |
| BINANCE:BIGTIMEUSDT.P | BIGTIME | 1150 | 1 | 100.0 |  | 0.484 | -1.033 | 0.07 | -0.4 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BIGTIMEUSDT.P__1d` |
| BINANCE:IDOLUSDT.P | IDOL | 519 | 2 | 0.0 | 0.00 | -1.013 |  | -0.30 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-IDOLUSDT.P__1d` |
| BINANCE:PUMPUSDT.P | PUMP | 513 | 5 | 0.0 | 0.00 | -1.036 |  | -0.77 | -0.9 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PUMPUSDT.P__1d` |
| BINANCE:LISTAUSDT.P | LISTA | 898 | 1 | 0.0 | 0.00 | -1.046 | -1.035 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LISTAUSDT.P__1d` |
| BINANCE:FETUSDT.P | FET | 1418 | 2 | 0.0 | 0.00 | -1.048 | 1.642 | -0.31 | -0.4 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FETUSDT.P__1d` |
| BINANCE:VVVUSDT.P | VVV | 675 | 4 | 0.0 | 0.00 | -1.036 | -1.062 | -0.62 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-VVVUSDT.P__1d` |
| BINANCE:ROBOUSDT.P | ROBO | 281 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ROBOUSDT.P__1d` |
| BINANCE:TRXUSDT.P | TRX | 2516 | 6 | 16.7 | 2.55 | 1.578 | -0.588 | 1.40 | -1.8 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TRXUSDT.P__1d` |
| BINANCE:SKYUSDT.P | SKY | 452 | 2 | 50.0 | 0.14 | -0.450 |  | -0.14 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SKYUSDT.P__1d` |
| BINANCE:SEIUSDT.P | SEI | 1206 | 1 | 100.0 |  | 1.816 | -0.828 | 0.27 | -0.3 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SEIUSDT.P__1d` |
| BINANCE:TLMUSDT.P | TLM | 1346 | 1 | 0.0 | 0.00 | -1.050 | -0.320 | -0.16 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TLMUSDT.P__1d` |
| BINANCE:LITUSDT.P | LIT | 347 | 0 |  |  |  | 3.364 | 0.00 | 0.0 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LITUSDT.P__1d` |
| BINANCE:ARBUSDT.P | ARB | 1353 | 2 | 50.0 | 10.17 | 5.004 | -1.047 | 1.50 | -1.3 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ARBUSDT.P__1d` |
| BINANCE:ICNTUSDT.P | ICNT | 520 | 2 | 0.0 | 0.00 | -1.018 | -1.045 | -0.31 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ICNTUSDT.P__1d` |
| BINANCE:HEIUSDT.P | HEI | 660 | 1 | 0.0 | 0.00 | -1.032 | -1.022 | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HEIUSDT.P__1d` |
| BINANCE:COOKIEUSDT.P | COOKIE | 697 | 1 | 0.0 | 0.00 | -1.044 | -1.046 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-COOKIEUSDT.P__1d` |
| BINANCE:DOTUSDT.P | DOT | 2296 | 2 | 0.0 | 0.00 | -1.060 | 0.456 | -0.32 | -0.7 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DOTUSDT.P__1d` |
| BINANCE:ZROUSDT.P | ZRO | 898 | 3 | 33.3 | 0.84 | -0.111 | -0.573 | -0.05 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZROUSDT.P__1d` |
| BINANCE:QNTUSDT.P | QNT | 1507 | 3 | 33.3 | 4.98 | 2.755 | -0.590 | 1.24 | -1.0 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-QNTUSDT.P__1d` |
| BINANCE:XLMUSDT.P | XLM | 2511 | 7 | 28.6 | 9.86 | 7.445 | -1.008 | 7.73 | -3.8 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XLMUSDT.P__1d` |
| BINANCE:ONDOUSDT.P | ONDO | 1050 | 2 | 50.0 | 5.19 | 2.148 | -0.158 | 0.64 | -1.5 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ONDOUSDT.P__1d` |
| BINANCE:ELSAUSDT.P | ELSA | 317 | 4 | 0.0 | 0.00 | -1.028 |  | -0.62 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ELSAUSDT.P__1d` |
| BINANCE:ETHFIUSDT.P | ETHFI | 992 | 1 | 0.0 | 0.00 | -0.249 | -1.041 | -0.04 | -1.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ETHFIUSDT.P__1d` |
| BINANCE:HBARUSDT.P | HBAR | 2089 | 4 | 50.0 | 1.06 | 0.032 | 1.691 | 0.02 | -1.7 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HBARUSDT.P__1d` |
| BINANCE:AIOTUSDT.P | AIOT | 584 | 2 | 50.0 | 22.62 | 13.682 | 4.329 | 4.10 | -1.6 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AIOTUSDT.P__1d` |
| BINANCE:MANTRAUSDT.P | MANTRA | 276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MANTRAUSDT.P__1d` |
| BINANCE:ASTERUSDT.P | ASTER | 442 | 1 | 0.0 | 0.00 | -1.050 |  | -0.16 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ASTERUSDT.P__1d` |
| BINANCE:ICPUSDT.P | ICP | 1530 | 4 | 0.0 | 0.00 | -1.063 | 1.118 | -0.64 | -0.6 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ICPUSDT.P__1d` |
| BINANCE:SOPHUSDT.P | SOPH | 556 | 1 | 0.0 | 0.00 | -1.003 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SOPHUSDT.P__1d` |
| BINANCE:1000SHIBUSDT.P | SHIB | 2035 | 4 | 0.0 | 0.00 | -1.071 | 3.360 | -0.64 | -0.9 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000SHIBUSDT.P__1d` |
| BINANCE:TIAUSDT.P | TIA | 1131 | 5 | 0.0 | 0.00 | -1.027 | -1.039 | -0.77 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TIAUSDT.P__1d` |
| BINANCE:NIGHTUSDT.P | NIGHT | 360 | 2 | 50.0 | 6.67 | 3.021 |  | 0.90 | -1.1 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NIGHTUSDT.P__1d` |
| BINANCE:APTUSDT.P | APT | 1508 | 2 | 0.0 | 0.00 | -1.094 | -1.048 | -0.33 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-APTUSDT.P__1d` |
| BINANCE:XPINUSDT.P | XPIN | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XPINUSDT.P__1d` |
| BINANCE:SENTUSDT.P | SENT | 386 | 3 | 33.3 | 2.51 | 1.099 |  | 0.49 | -3.3 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SENTUSDT.P__1d` |
| BINANCE:OPUSDT.P | OP | 1648 | 2 | 0.0 | 0.00 | -0.578 | -0.612 | -0.17 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-OPUSDT.P__1d` |
| BINANCE:MOVEUSDT.P | MOVE | 726 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MOVEUSDT.P__1d` |
| BINANCE:ARIAUSDT.P | ARIA | 458 | 6 | 0.0 | 0.00 | -1.021 |  | -0.92 | -0.9 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ARIAUSDT.P__1d` |
| BINANCE:WIFUSDT.P | WIF | 1052 | 2 | 50.0 | 1.64 | 0.332 | -0.375 | 0.10 | -0.5 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-WIFUSDT.P__1d` |
| BINANCE:RENDERUSDT.P | RENDER | 862 | 1 | 100.0 |  | 0.467 | 0.184 | 0.07 | -0.4 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RENDERUSDT.P__1d` |
| BINANCE:PENGUUSDT.P | PENGU | 718 | 2 | 50.0 | 1.75 | 0.389 | 12.162 | 0.12 | -0.9 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PENGUUSDT.P__1d` |
| BINANCE:ONEUSDT.P | ONE | 2088 | 3 | 0.0 | 0.00 | -1.051 | -0.107 | -0.47 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ONEUSDT.P__1d` |
| BINANCE:CRVUSDT.P | CRV | 2286 | 7 | 14.3 | 0.86 | -0.120 | -0.154 | -0.13 | -1.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CRVUSDT.P__1d` |
| BINANCE:XPLUSDT.P | XPL | 470 | 2 | 0.0 | 0.00 | -1.023 |  | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XPLUSDT.P__1d` |
| BINANCE:OPGUSDT.P | OPG | 227 | 0 |  |  |  | -1.057 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-OPGUSDT.P__1d` |
| BINANCE:ATOMUSDT.P | ATOM | 2493 | 7 | 0.0 | 0.00 | -1.080 | -0.829 | -1.13 | -1.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ATOMUSDT.P__1d` |
| BINANCE:1000BONKUSDT.P | BONK | 1109 | 0 |  |  |  | -0.168 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000BONKUSDT.P__1d` |
| BINANCE:ETCUSDT.P | ETC | 2515 | 6 | 16.7 | 0.40 | -0.563 | -0.117 | -0.57 | -2.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ETCUSDT.P__1d` |
| BINANCE:MONUSDT.P | MON | 421 | 4 | 0.0 | 0.00 | -1.032 |  | -0.62 | -0.7 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MONUSDT.P__1d` |
| BINANCE:STRKUSDT.P | STRK | 1019 | 5 | 0.0 | 0.00 | -1.046 | -1.049 | -0.78 | -1.1 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-STRKUSDT.P__1d` |
| BINANCE:VIRTUALUSDT.P | VIRTUAL | 725 | 3 | 0.0 | 0.00 | -1.086 | -0.784 | -0.49 | -0.9 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-VIRTUALUSDT.P__1d` |
| BINANCE:RIFUSDT.P | RIF | 1141 | 2 | 0.0 | 0.00 | -1.103 | 0.972 | -0.33 | -0.3 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RIFUSDT.P__1d` |
| BINANCE:JCTUSDT.P | JCT | 390 | 3 | 0.0 | 0.00 | -1.011 |  | -0.45 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-JCTUSDT.P__1d` |
| BINANCE:1000LUNCUSDT.P | LUNC | 1548 | 1 | 0.0 | 0.00 | -1.028 | -0.942 | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000LUNCUSDT.P__1d` |
| BINANCE:DASHUSDT.P | DASH | 2496 | 6 | 33.3 | 2.14 | 0.801 | -0.177 | 0.72 | -0.5 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DASHUSDT.P__1d` |
| BINANCE:BANKUSDT.P | BANK | 596 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BANKUSDT.P__1d` |
| BINANCE:GALAUSDT.P | GALA | 1904 | 4 | 0.0 | 0.00 | -1.048 | 5.247 | -0.63 | -0.6 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GALAUSDT.P__1d` |
| BINANCE:SPACEUSDT.P | SPACE | 316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SPACEUSDT.P__1d` |
| BINANCE:LDOUSDT.P | LDO | 1535 | 3 | 0.0 | 0.00 | -1.044 | -0.964 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LDOUSDT.P__1d` |
| BINANCE:TAUSDT.P | TA | 502 | 2 | 50.0 | 21.26 | 11.235 |  | 3.36 | -0.2 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TAUSDT.P__1d` |
| BINANCE:MEUSDT.P | ME | 725 | 1 | 0.0 | 0.00 | -1.175 |  | -0.18 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MEUSDT.P__1d` |
| BINANCE:FARTCOINUSDT.P | FARTCOIN | 715 | 2 | 50.0 | 0.12 | -0.453 | -1.034 | -0.14 | -1.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FARTCOINUSDT.P__1d` |
| BINANCE:MELANIAUSDT.P | MELANIA | 684 | 1 | 0.0 | 0.00 | -0.008 |  | -0.00 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MELANIAUSDT.P__1d` |
| BINANCE:AEROUSDT.P | AERO | 731 | 6 | 0.0 | 0.00 | -1.032 | -0.742 | -0.93 | -0.9 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AEROUSDT.P__1d` |
| BINANCE:HUMAUSDT.P | HUMA | 558 | 3 | 33.3 | 0.10 | -0.633 | -1.245 | -0.28 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HUMAUSDT.P__1d` |
| BINANCE:USELESSUSDT.P | USELESS | 477 | 2 | 50.0 | 5.99 | 2.532 |  | 0.76 | -1.1 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-USELESSUSDT.P__1d` |
| BINANCE:PENDLEUSDT.P | PENDLE | 1226 | 1 | 100.0 |  | 6.936 | -0.255 | 1.04 | -0.7 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PENDLEUSDT.P__1d` |
| BINANCE:PYTHUSDT.P | PYTH | 1109 | 1 | 100.0 |  | 15.416 | -1.051 | 2.31 | -2.1 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PYTHUSDT.P__1d` |
| BINANCE:ATUSDT.P | AT | 402 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ATUSDT.P__1d` |
| BINANCE:MAGICUSDT.P | MAGIC | 1410 | 4 | 0.0 | 0.00 | -1.049 | -1.044 | -0.63 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MAGICUSDT.P__1d` |
| BINANCE:PROMUSDT.P | PROM | 689 | 1 | 100.0 |  | 4.545 | -0.094 | 0.68 | -1.2 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PROMUSDT.P__1d` |
| BINANCE:STXUSDT.P | STX | 1383 | 3 | 33.3 | 0.43 | -0.397 | 1.372 | -0.18 | -0.5 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-STXUSDT.P__1d` |
| BINANCE:YBUSDT.P | YB | 421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-YBUSDT.P__1d` |
| BINANCE:NOMUSDT.P | NOM | 430 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NOMUSDT.P__1d` |
| BINANCE:AGTUSDT.P | AGT | 564 | 2 | 0.0 | 0.00 | -0.934 |  | -0.28 | -1.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AGTUSDT.P__1d` |
| BINANCE:RIVERUSDT.P | RIVER | 414 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RIVERUSDT.P__1d` |
| BINANCE:REZUSDT.P | REZ | 949 | 2 | 0.0 | 0.00 | -1.028 | -1.038 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-REZUSDT.P__1d` |
| BINANCE:SANDUSDT.P | SAND | 2140 | 3 | 0.0 | 0.00 | -1.055 | 0.278 | -0.47 | -0.8 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SANDUSDT.P__1d` |
| BINANCE:JTOUSDT.P | JTO | 1093 | 2 | 0.0 | 0.00 | -1.030 | -0.698 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-JTOUSDT.P__1d` |
| BINANCE:GUNUSDT.P | GUN | 614 | 0 |  |  |  | -1.108 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GUNUSDT.P__1d` |
| BINANCE:CYBERUSDT.P | CYBER | 1202 | 1 | 0.0 | 0.00 | -1.021 | -1.084 | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CYBERUSDT.P__1d` |
| BINANCE:SKYAIUSDT.P | SKYAI | 571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SKYAIUSDT.P__1d` |
| BINANCE:ALGOUSDT.P | ALGO | 2363 | 5 | 40.0 | 1.71 | 0.444 | 1.290 | 0.33 | -1.4 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ALGOUSDT.P__1d` |
| BINANCE:FFUSDT.P | FF | 432 | 2 | 50.0 | 3.28 | 1.186 |  | 0.36 | -1.2 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FFUSDT.P__1d` |
| BINANCE:0GUSDT.P | 0G | 444 | 1 | 100.0 |  | 0.408 |  | 0.06 | -0.8 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-0GUSDT.P__1d` |
| BINANCE:PIPPINUSDT.P | PIPPIN | 680 | 0 |  |  |  | -1.012 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PIPPINUSDT.P__1d` |
| BINANCE:RAYSOLUSDT.P | RAYSOL | 725 | 1 | 100.0 |  | 49.686 | -0.685 | 7.45 | -3.5 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RAYSOLUSDT.P__1d` |
| BINANCE:ERAUSDT.P | ERA | 506 | 1 | 0.0 | 0.00 | -1.040 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ERAUSDT.P__1d` |
| BINANCE:INXUSDT.P | INX | 309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-INXUSDT.P__1d` |
| BINANCE:RUNEUSDT.P | RUNE | 2283 | 5 | 20.0 | 3.82 | 2.410 | 1.286 | 1.79 | -2.4 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RUNEUSDT.P__1d` |
| BINANCE:LABUSDT.P | LAB | 414 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LABUSDT.P__1d` |
| BINANCE:BERAUSDT.P | BERA | 667 | 3 | 0.0 | 0.00 | -1.044 | -1.085 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BERAUSDT.P__1d` |
| BINANCE:ACTUSDT.P | ACT | 754 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ACTUSDT.P__1d` |
| BINANCE:SAHARAUSDT.P | SAHARA | 527 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SAHARAUSDT.P__1d` |
| BINANCE:METUSDT.P | MET | 420 | 4 | 0.0 | 0.00 | -1.036 |  | -0.62 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-METUSDT.P__1d` |
| BINANCE:DODOXUSDT.P | DODOX | 1215 | 2 | 0.0 | 0.00 | -1.025 | 0.427 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DODOXUSDT.P__1d` |
| BINANCE:BREVUSDT.P | BREV | 340 | 1 | 0.0 | 0.00 | -1.250 |  | -0.19 | -0.9 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BREVUSDT.P__1d` |
| BINANCE:MOODENGUSDT.P | MOODENG | 771 | 1 | 0.0 | 0.00 | -1.047 | 3.405 | -0.16 | -0.5 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MOODENGUSDT.P__1d` |
| BINANCE:AIGENSYNUSDT.P | AIGENSYN | 220 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AIGENSYNUSDT.P__1d` |
| BINANCE:CCUSDT.P | CC | 400 | 1 | 0.0 | 0.00 | -1.042 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CCUSDT.P__1d` |
| BINANCE:BEATUSDT.P | BEAT | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BEATUSDT.P__1d` |
| BINANCE:ENSOUSDT.P | ENSO | 417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ENSOUSDT.P__1d` |
| BINANCE:AVAUSDT.P | AVA | 722 | 2 | 0.0 | 0.00 | -1.019 | -1.071 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AVAUSDT.P__1d` |
| BINANCE:CAKEUSDT.P | CAKE | 1129 | 1 | 100.0 |  | 27.202 | -1.018 | 4.08 | -2.4 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CAKEUSDT.P__1d` |
| BINANCE:KITEUSDT.P | KITE | 402 | 3 | 0.0 | 0.00 | -1.043 |  | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KITEUSDT.P__1d` |
| BINANCE:ZAMAUSDT.P | ZAMA | 330 | 1 | 0.0 | 0.00 | -1.043 |  | -0.16 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZAMAUSDT.P__1d` |
| BINANCE:EIGENUSDT.P | EIGEN | 795 | 5 | 0.0 | 0.00 | -1.044 | -1.052 | -0.78 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-EIGENUSDT.P__1d` |
| BINANCE:VETUSDT.P | VET | 2486 | 6 | 33.3 | 0.84 | -0.111 | 1.247 | -0.10 | -1.3 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-VETUSDT.P__1d` |
| BINANCE:BARDUSDT.P | BARD | 443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BARDUSDT.P__1d` |
| BINANCE:CLOUSDT.P | CLO | 417 | 1 | 0.0 | 0.00 | -1.025 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CLOUSDT.P__1d` |
| BINANCE:BATUSDT.P | BAT | 2487 | 9 | 22.2 | 0.35 | -0.498 | -0.070 | -0.67 | -1.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BATUSDT.P__1d` |
| BINANCE:ZILUSDT.P | ZIL | 2361 | 3 | 0.0 | 0.00 | -1.067 | 3.381 | -0.48 | -0.7 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZILUSDT.P__1d` |
| BINANCE:STABLEUSDT.P | STABLE | 394 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-STABLEUSDT.P__1d` |
| BINANCE:AVAAIUSDT.P | AVAAI | 687 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AVAAIUSDT.P__1d` |
| BINANCE:POLUSDT.P | POL | 813 | 3 | 0.0 | 0.00 | -1.069 | -0.874 | -0.48 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-POLUSDT.P__1d` |
| BINANCE:ORDIUSDT.P | ORDI | 1124 | 2 | 0.0 | 0.00 | -1.055 | -1.004 | -0.32 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ORDIUSDT.P__1d` |
| BINANCE:CFXUSDT.P | CFX | 1384 | 5 | 0.0 | 0.00 | -1.056 | -0.039 | -0.79 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CFXUSDT.P__1d` |
| BINANCE:GRASSUSDT.P | GRASS | 757 | 2 | 50.0 | 0.83 | -0.086 | -1.106 | -0.03 | -0.9 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GRASSUSDT.P__1d` |
| BINANCE:BABYUSDT.P | BABY | 609 | 2 | 0.0 | 0.00 | -1.064 | -1.058 | -0.32 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BABYUSDT.P__1d` |
| BINANCE:GUAUSDT.P | GUA | 349 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GUAUSDT.P__1d` |
| BINANCE:ONUSDT.P | ON | 407 | 1 | 0.0 | 0.00 | -1.022 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ONUSDT.P__1d` |
| BINANCE:SPKUSDT.P | SPK | 536 | 1 | 0.0 | 0.00 | -1.036 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SPKUSDT.P__1d` |
| BINANCE:GTCUSDT.P | GTC | 2003 | 9 | 0.0 | 0.00 | -1.054 | -0.335 | -1.41 | -1.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GTCUSDT.P__1d` |
| BINANCE:BOMEUSDT.P | BOME | 994 | 2 | 0.0 | 0.00 | -1.028 | -1.030 | -0.31 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BOMEUSDT.P__1d` |
| BINANCE:ALICEUSDT.P | ALICE | 2090 | 2 | 0.0 | 0.00 | -1.033 | -1.046 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ALICEUSDT.P__1d` |
| BINANCE:JSTUSDT.P | JST | 586 | 5 | 0.0 | 0.00 | -1.129 |  | -0.83 | -0.9 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-JSTUSDT.P__1d` |
| BINANCE:MEGAUSDT.P | MEGA | 309 | 1 | 0.0 | 0.00 | -1.012 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MEGAUSDT.P__1d` |
| BINANCE:ARUSDT.P | AR | 1894 | 6 | 16.7 | 0.51 | -0.351 | 6.852 | -0.32 | -0.7 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ARUSDT.P__1d` |
| BINANCE:BEAMXUSDT.P | BEAMX | 1114 | 3 | 33.3 | 15.93 | 10.453 | -1.043 | 4.69 | -3.0 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BEAMXUSDT.P__1d` |
| BINANCE:CHIPUSDT.P | CHIP | 233 | 2 | 0.0 | 0.00 | -1.018 | 1.064 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CHIPUSDT.P__1d` |
| BINANCE:LAYERUSDT.P | LAYER | 662 | 2 | 0.0 | 0.00 | -1.073 |  | -0.32 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LAYERUSDT.P__1d` |
| BINANCE:COLLECTUSDT.P | COLLECT | 339 | 2 | 0.0 | 0.00 | -1.037 |  | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-COLLECTUSDT.P__1d` |
| BINANCE:2ZUSDT.P | 2Z | 429 | 1 | 0.0 | 0.00 | -1.103 |  | -0.17 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-2ZUSDT.P__1d` |
| BINANCE:CYSUSDT.P | CYS | 358 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CYSUSDT.P__1d` |
| BINANCE:LSKUSDT.P | LSK | 1045 | 2 | 50.0 | 0.96 | -0.021 | 0.938 | -0.01 | -1.0 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LSKUSDT.P__1d` |
| BINANCE:SAGAUSDT.P | SAGA | 970 | 1 | 0.0 | 0.00 | -1.018 | -1.051 | -0.15 | -1.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SAGAUSDT.P__1d` |
| BINANCE:PIXELUSDT.P | PIXEL | 1020 | 2 | 0.0 | 0.00 | -1.041 | -1.037 | -0.31 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PIXELUSDT.P__1d` |
| BINANCE:PRLUSDT.P | PRL | 248 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PRLUSDT.P__1d` |
| BINANCE:MAGMAUSDT.P | MAGMA | 339 | 3 | 0.0 | 0.00 | -1.021 | -1.009 | -0.46 | -1.1 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MAGMAUSDT.P__1d` |
| BINANCE:APRUSDT.P | APR | 408 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-APRUSDT.P__1d` |
| BINANCE:HYPERUSDT.P | HYPER | 592 | 1 | 0.0 | 0.00 | -1.084 |  | -0.16 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HYPERUSDT.P__1d` |
| BINANCE:GMXUSDT.P | GMX | 1387 | 2 | 0.0 | 0.00 | -1.060 | -0.983 | -0.32 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GMXUSDT.P__1d` |
| BINANCE:ZENUSDT.P | ZEN | 2202 | 6 | 0.0 | 0.00 | -1.035 | -0.728 | -0.93 | -1.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZENUSDT.P__1d` |
| BINANCE:AXSUSDT.P | AXS | 2206 | 5 | 0.0 | 0.00 | -1.050 | -0.578 | -0.78 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AXSUSDT.P__1d` |
| BINANCE:GIGGLEUSDT.P | GIGGLE | 422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GIGGLEUSDT.P__1d` |
| BINANCE:APEUSDT.P | APE | 1724 | 2 | 0.0 | 0.00 | -1.034 | -0.501 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-APEUSDT.P__1d` |
| BINANCE:XTZUSDT.P | XTZ | 2494 | 6 | 16.7 | 1.02 | 0.021 | -0.965 | 0.01 | -1.9 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XTZUSDT.P__1d` |
| BINANCE:AINUSDT.P | AIN | 513 | 1 | 100.0 |  | 1.368 |  | 0.21 | -1.4 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AINUSDT.P__1d` |
| BINANCE:FOGOUSDT.P | FOGO | 329 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FOGOUSDT.P__1d` |
| BINANCE:CHZUSDT.P | CHZ | 2144 | 3 | 0.0 | 0.00 | -1.055 | -0.816 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CHZUSDT.P__1d` |
| BINANCE:GPSUSDT.P | GPS | 656 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GPSUSDT.P__1d` |
| BINANCE:RAREUSDT.P | RARE | 842 | 1 | 0.0 | 0.00 | -1.087 | -1.119 | -0.16 | -1.1 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RAREUSDT.P__1d` |
| BINANCE:UAIUSDT.P | UAI | 394 | 3 | 0.0 | 0.00 | -1.020 |  | -0.46 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-UAIUSDT.P__1d` |
| BINANCE:MUBARAKUSDT.P | MUBARAK | 628 | 2 | 50.0 | 4.07 | 1.601 |  | 0.48 | -1.3 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MUBARAKUSDT.P__1d` |
| BINANCE:XAIUSDT.P | XAI | 1061 | 1 | 0.0 | 0.00 | -1.035 | -1.039 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XAIUSDT.P__1d` |
| BINANCE:BANUSDT.P | BAN | 747 | 0 |  |  |  | -1.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BANUSDT.P__1d` |
| BINANCE:HANAUSDT.P | HANA | 435 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HANAUSDT.P__1d` |
| BINANCE:BICOUSDT.P | BICO | 1164 | 0 |  |  |  | -1.031 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BICOUSDT.P__1d` |
| BINANCE:KAITOUSDT.P | KAITO | 653 | 0 |  |  |  | -1.052 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KAITOUSDT.P__1d` |
| BINANCE:RESOLVUSDT.P | RESOLV | 543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RESOLVUSDT.P__1d` |
| BINANCE:USUALUSDT.P | USUAL | 717 | 4 | 0.0 | 0.00 | -1.044 |  | -0.63 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-USUALUSDT.P__1d` |
| BINANCE:MINAUSDT.P | MINA | 1397 | 1 | 100.0 |  | 19.592 | 0.551 | 2.94 | -2.1 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MINAUSDT.P__1d` |
| BINANCE:ZKUSDT.P | ZK | 901 | 4 | 0.0 | 0.00 | -1.072 | -0.979 | -0.64 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZKUSDT.P__1d` |
| BINANCE:ESPORTSUSDT.P | ESPORTS | 494 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ESPORTSUSDT.P__1d` |
| BINANCE:SPXUSDT.P | SPX | 725 | 1 | 100.0 |  | 2.898 | -1.065 | 0.43 | -0.6 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SPXUSDT.P__1d` |
| BINANCE:PNUTUSDT.P | PNUT | 754 | 2 | 0.0 | 0.00 | -1.055 | -1.020 | -0.32 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PNUTUSDT.P__1d` |
| BINANCE:1000FLOKIUSDT.P | FLOKI | 1309 | 2 | 0.0 | 0.00 | -1.032 | 1.544 | -0.31 | -0.3 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000FLOKIUSDT.P__1d` |
| BINANCE:KERNELUSDT.P | KERNEL | 600 | 2 | 50.0 | 0.09 | -0.481 | -1.046 | -0.14 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KERNELUSDT.P__1d` |
| BINANCE:PHAROSUSDT.P | PHAROS | 205 | 0 |  |  |  | -0.636 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PHAROSUSDT.P__1d` |
| BINANCE:THETAUSDT.P | THETA | 2383 | 2 | 50.0 | 9.60 | 4.551 | 3.398 | 1.36 | -1.1 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-THETAUSDT.P__1d` |
| BINANCE:ORCAUSDT.P | ORCA | 729 | 3 | 0.0 | 0.00 | -1.059 | -1.039 | -0.48 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ORCAUSDT.P__1d` |
| BINANCE:MORPHOUSDT.P | MORPHO | 738 | 3 | 0.0 | 0.00 | -1.084 | -0.761 | -0.49 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MORPHOUSDT.P__1d` |
| BINANCE:BIRBUSDT.P | BIRB | 310 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BIRBUSDT.P__1d` |
| BINANCE:IOTAUSDT.P | IOTA | 2488 | 8 | 0.0 | 0.00 | -1.062 | 0.471 | -1.27 | -1.4 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-IOTAUSDT.P__1d` |
| BINANCE:SHELLUSDT.P | SHELL | 656 | 1 | 0.0 | 0.00 | -1.074 | -1.035 | -0.16 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SHELLUSDT.P__1d` |
| BINANCE:DEXEUSDT.P | DEXE | 711 | 0 |  |  |  | -1.068 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DEXEUSDT.P__1d` |
| BINANCE:NEIROUSDT.P | NEIRO | 810 | 1 | 0.0 | 0.00 | -1.020 | 0.570 | -0.15 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NEIROUSDT.P__1d` |
| BINANCE:CVCUSDT.P | CVC | 568 | 1 | 0.0 | 0.00 | -1.010 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CVCUSDT.P__1d` |
| BINANCE:SCRUSDT.P | SCR | 774 | 0 |  |  |  | -1.056 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SCRUSDT.P__1d` |
| BINANCE:IOSTUSDT.P | IOST | 2479 | 5 | 20.0 | 0.35 | -0.550 | 0.824 | -0.41 | -3.1 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-IOSTUSDT.P__1d` |
| BINANCE:PLUMEUSDT.P | PLUME | 624 | 2 | 50.0 | 4.00 | 1.563 | -1.159 | 0.47 | -3.4 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PLUMEUSDT.P__1d` |
| BINANCE:TSTUSDT.P | TST | 664 | 0 |  |  |  | -1.046 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TSTUSDT.P__1d` |
| BINANCE:DOLOUSDT.P | DOLO | 583 | 1 | 0.0 | 0.00 | -1.082 | -1.031 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DOLOUSDT.P__1d` |
| BINANCE:DYDXUSDT.P | DYDX | 1912 | 5 | 0.0 | 0.00 | -1.066 | -0.598 | -0.80 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DYDXUSDT.P__1d` |
| BINANCE:BILLUSDT.P | BILL | 212 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BILLUSDT.P__1d` |
| BINANCE:POWRUSDT.P | POWR | 1135 | 1 | 100.0 |  | 11.032 | -1.076 | 1.65 | -1.2 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-POWRUSDT.P__1d` |
| BINANCE:HMSTRUSDT.P | HMSTR | 800 | 0 |  |  |  | -1.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HMSTRUSDT.P__1d` |
| BINANCE:BSBUSDT.P | BSB | 255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BSBUSDT.P__1d` |
| BINANCE:ALLOUSDT.P | ALLO | 389 | 1 | 0.0 | 0.00 | -1.032 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ALLOUSDT.P__1d` |
| BINANCE:GENIUSUSDT.P | GENIUS | 233 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GENIUSUSDT.P__1d` |
| BINANCE:GWEIUSDT.P | GWEI | 310 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GWEIUSDT.P__1d` |
| BINANCE:REDUSDT.P | RED | 639 | 3 | 0.0 | 0.00 | -1.056 | -1.049 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-REDUSDT.P__1d` |
| BINANCE:NILUSDT.P | NIL | 621 | 2 | 50.0 | 0.77 | -0.119 | -1.061 | -0.04 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NILUSDT.P__1d` |
| BINANCE:LYNUSDT.P | LYN | 425 | 1 | 0.0 | 0.00 | -1.019 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LYNUSDT.P__1d` |
| BINANCE:MOVRUSDT.P | MOVR | 1075 | 1 | 100.0 |  | 1.308 | -1.028 | 0.20 | -1.0 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MOVRUSDT.P__1d` |
| BINANCE:RSRUSDT.P | RSR | 2238 | 6 | 0.0 | 0.00 | -1.045 | 0.351 | -0.94 | -1.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RSRUSDT.P__1d` |
| BINANCE:ROSEUSDT.P | ROSE | 1800 | 7 | 0.0 | 0.00 | -1.047 | 0.268 | -1.09 | -1.1 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ROSEUSDT.P__1d` |
| BINANCE:EGLDUSDT.P | EGLD | 2273 | 4 | 25.0 | 0.36 | -0.517 | 2.881 | -0.31 | -0.9 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-EGLDUSDT.P__1d` |
| BINANCE:IOUSDT.P | IO | 907 | 3 | 0.0 | 0.00 | -1.048 | -1.045 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-IOUSDT.P__1d` |
| BINANCE:ENSUSDT.P | ENS | 1831 | 2 | 50.0 | 1.49 | 0.250 | -0.521 | 0.07 | -0.6 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ENSUSDT.P__1d` |
| BINANCE:CATIUSDT.P | CATI | 806 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CATIUSDT.P__1d` |
| BINANCE:BLUAIUSDT.P | BLUAI | 410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BLUAIUSDT.P__1d` |
| BINANCE:RVNUSDT.P | RVN | 2111 | 3 | 0.0 | 0.00 | -1.081 | -0.785 | -0.49 | -0.7 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RVNUSDT.P__1d` |
| BINANCE:USUSDT.P | US | 358 | 1 | 0.0 | 0.00 | -1.012 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-USUSDT.P__1d` |
| BINANCE:XVGUSDT.P | XVG | 1249 | 0 |  |  |  | 3.337 | 0.00 | 0.0 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XVGUSDT.P__1d` |
| BINANCE:WALUSDT.P | WAL | 618 | 1 | 100.0 |  | 1.049 | -1.083 | 0.16 | -2.1 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-WALUSDT.P__1d` |
| BINANCE:SNXUSDT.P | SNX | 2304 | 3 | 0.0 | 0.00 | -1.024 | 0.778 | -0.46 | -0.5 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SNXUSDT.P__1d` |
| BINANCE:SIRENUSDT.P | SIREN | 623 | 0 |  |  |  | -1.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SIRENUSDT.P__1d` |
| BINANCE:WAXPUSDT.P | WAXP | 1144 | 2 | 0.0 | 0.00 | -1.053 | -1.068 | -0.32 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-WAXPUSDT.P__1d` |
| BINANCE:BRUSDT.P | BR | 624 | 3 | 33.3 | 0.20 | -0.545 | -1.024 | -0.25 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BRUSDT.P__1d` |
| BINANCE:TRADOORUSDT.P | TRADOOR | 442 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TRADOORUSDT.P__1d` |
| BINANCE:BBUSDT.P | BB | 936 | 0 |  |  |  | -0.994 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BBUSDT.P__1d` |
| BINANCE:STARUSDT.P | STAR | 205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-STARUSDT.P__1d` |
| BINANCE:TAKEUSDT.P | TAKE | 458 | 2 | 0.0 | 0.00 | -1.166 |  | -0.35 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TAKEUSDT.P__1d` |
| BINANCE:DOODUSDT.P | DOOD | 575 | 2 | 0.0 | 0.00 | -1.014 | -0.230 | -0.30 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DOODUSDT.P__1d` |
| BINANCE:RLCUSDT.P | RLC | 2318 | 5 | 0.0 | 0.00 | -1.043 | -0.926 | -0.78 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RLCUSDT.P__1d` |
| BINANCE:JASMYUSDT.P | JASMY | 1690 | 4 | 0.0 | 0.00 | -1.043 | 0.132 | -0.62 | -0.7 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-JASMYUSDT.P__1d` |
| BINANCE:PARTIUSDT.P | PARTI | 620 | 1 | 0.0 | 0.00 | -1.054 | -1.051 | -0.16 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PARTIUSDT.P__1d` |
| BINANCE:SOONUSDT.P | SOON | 561 | 1 | 100.0 |  | 2.577 | -0.580 | 0.39 | -1.1 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SOONUSDT.P__1d` |
| BINANCE:OPNUSDT.P | OPN | 287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-OPNUSDT.P__1d` |
| BINANCE:ZBTUSDT.P | ZBT | 414 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZBTUSDT.P__1d` |
| BINANCE:KASUSDT.P | KAS | 1114 | 2 | 50.0 | 2.51 | 0.773 | -1.090 | 0.23 | -0.6 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KASUSDT.P__1d` |
| BINANCE:TUTUSDT.P | TUT | 625 | 0 |  |  |  | -1.010 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TUTUSDT.P__1d` |
| BINANCE:1000XECUSDT.P | XEC | 1905 | 4 | 0.0 | 0.00 | -1.070 | -0.879 | -0.64 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000XECUSDT.P__1d` |
| BINANCE:AKTUSDT.P | AKT | 747 | 3 | 0.0 | 0.00 | -1.055 | -1.073 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AKTUSDT.P__1d` |
| BINANCE:MANTAUSDT.P | MANTA | 1052 | 1 | 0.0 | 0.00 | -1.242 | -1.060 | -0.19 | -0.7 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MANTAUSDT.P__1d` |
| BINANCE:COTIUSDT.P | COTI | 2096 | 4 | 0.0 | 0.00 | -1.060 | -0.005 | -0.63 | -1.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-COTIUSDT.P__1d` |
| BINANCE:GRTUSDT.P | GRT | 2177 | 5 | 20.0 | 0.32 | -0.585 | 0.332 | -0.44 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GRTUSDT.P__1d` |
| BINANCE:MANAUSDT.P | MANA | 2091 | 8 | 0.0 | 0.00 | -1.077 | 0.940 | -1.29 | -1.6 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MANAUSDT.P__1d` |
| BINANCE:EULUSDT.P | EUL | 418 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-EULUSDT.P__1d` |
| BINANCE:YGGUSDT.P | YGG | 1218 | 1 | 0.0 | 0.00 | -1.070 | -1.052 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-YGGUSDT.P__1d` |
| BINANCE:SUSHIUSDT.P | SUSHI | 2283 | 3 | 33.3 | 2.39 | 0.984 | 1.478 | 0.44 | -0.7 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SUSHIUSDT.P__1d` |
| BINANCE:1000RATSUSDT.P | RATS | 1086 | 0 |  |  |  | -1.053 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000RATSUSDT.P__1d` |
| BINANCE:PEOPLEUSDT.P | PEOPLE | 1807 | 3 | 0.0 | 0.00 | -1.032 | 1.808 | -0.46 | -0.6 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PEOPLEUSDT.P__1d` |
| BINANCE:LAUSDT.P | LA | 548 | 2 | 0.0 | 0.00 | -1.082 | -1.035 | -0.32 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LAUSDT.P__1d` |
| BINANCE:ZKCUSDT.P | ZKC | 446 | 1 | 0.0 | 0.00 | -1.015 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZKCUSDT.P__1d` |
| BINANCE:EDGEUSDT.P | EDGE | 261 | 0 |  |  |  | -1.020 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-EDGEUSDT.P__1d` |
| BINANCE:SONICUSDT.P | SONIC | 696 | 1 | 0.0 | 0.00 | -1.028 | -1.035 | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SONICUSDT.P__1d` |
| BINANCE:ALTUSDT.P | ALT | 1045 | 3 | 0.0 | 0.00 | -1.044 | -1.052 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ALTUSDT.P__1d` |
| BINANCE:CELOUSDT.P | CELO | 1895 | 4 | 0.0 | 0.00 | -1.131 | -0.972 | -0.68 | -1.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CELOUSDT.P__1d` |
| BINANCE:NEOUSDT.P | NEO | 2483 | 8 | 0.0 | 0.00 | -1.104 | -0.138 | -1.32 | -2.1 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NEOUSDT.P__1d` |
| BINANCE:PROVEUSDT.P | PROVE | 487 | 2 | 0.0 | 0.00 | -0.773 |  | -0.23 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PROVEUSDT.P__1d` |
| BINANCE:SYNUSDT.P | SYN | 841 | 0 |  |  |  | -1.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SYNUSDT.P__1d` |
| BINANCE:POPCATUSDT.P | POPCAT | 835 | 2 | 0.0 | 0.00 | -1.053 | -1.048 | -0.32 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-POPCATUSDT.P__1d` |
| BINANCE:TOWNSUSDT.P | TOWNS | 487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TOWNSUSDT.P__1d` |
| BINANCE:NMRUSDT.P | NMR | 1262 | 3 | 33.3 | 0.33 | -0.470 | 0.292 | -0.21 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NMRUSDT.P__1d` |
| BINANCE:ZKPUSDT.P | ZKP | 349 | 1 | 0.0 | 0.00 | -1.057 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZKPUSDT.P__1d` |
| BINANCE:API3USDT.P | API3 | 1747 | 3 | 0.0 | 0.00 | -1.065 | -0.962 | -0.48 | -1.1 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-API3USDT.P__1d` |
| BINANCE:YFIUSDT.P | YFI | 2287 | 6 | 0.0 | 0.00 | -1.099 | -0.948 | -0.99 | -1.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-YFIUSDT.P__1d` |
| BINANCE:PHAUSDT.P | PHA | 705 | 2 | 50.0 | 10.01 | 4.785 | -1.049 | 1.43 | -2.7 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PHAUSDT.P__1d` |
| BINANCE:IMXUSDT.P | IMX | 1758 | 7 | 0.0 | 0.00 | -1.112 | 3.055 | -1.16 | -1.7 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-IMXUSDT.P__1d` |
| BINANCE:LUNA2USDT.P | LUNA2 | 1547 | 1 | 0.0 | 0.00 | -1.029 | -1.050 | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LUNA2USDT.P__1d` |
| BINANCE:ZETAUSDT.P | ZETA | 1037 | 3 | 0.0 | 0.00 | -1.077 | -1.076 | -0.48 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZETAUSDT.P__1d` |
| BINANCE:HOMEUSDT.P | HOME | 543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HOMEUSDT.P__1d` |
| BINANCE:FORMUSDT.P | FORM | 626 | 1 | 0.0 | 0.00 | -1.034 | -1.074 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FORMUSDT.P__1d` |
| BINANCE:EDENUSDT.P | EDEN | 431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-EDENUSDT.P__1d` |
| BINANCE:COMPUSDT.P | COMP | 2349 | 5 | 0.0 | 0.00 | -0.913 | -0.255 | -0.68 | -0.7 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-COMPUSDT.P__1d` |
| BINANCE:OPENUSDT.P | OPEN | 453 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-OPENUSDT.P__1d` |
| BINANCE:AUCTIONUSDT.P | AUCTION | 1086 | 2 | 0.0 | 0.00 | -1.089 | -0.701 | -0.33 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AUCTIONUSDT.P__1d` |
| BINANCE:RAVEUSDT.P | RAVE | 356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RAVEUSDT.P__1d` |
| BINANCE:MEMEUSDT.P | MEME | 1128 | 2 | 0.0 | 0.00 | -1.030 | -1.026 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MEMEUSDT.P__1d` |
| BINANCE:SQDUSDT.P | SQD | 542 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SQDUSDT.P__1d` |
| BINANCE:MYXUSDT.P | MYX | 535 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MYXUSDT.P__1d` |
| BINANCE:ANIMEUSDT.P | ANIME | 681 | 0 |  |  |  | -1.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ANIMEUSDT.P__1d` |
| BINANCE:ARKMUSDT.P | ARKM | 1226 | 2 | 0.0 | 0.00 | -1.056 | 4.633 | -0.32 | -0.4 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ARKMUSDT.P__1d` |
| BINANCE:AVNTUSDT.P | AVNT | 452 | 1 | 0.0 | 0.00 | -1.040 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AVNTUSDT.P__1d` |
| BINANCE:HEMIUSDT.P | HEMI | 463 | 1 | 0.0 | 0.00 | -1.015 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HEMIUSDT.P__1d` |
| BINANCE:STOUSDT.P | STO | 602 | 0 |  |  |  | 1.678 | 0.00 | 0.0 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-STOUSDT.P__1d` |
| BINANCE:LINEAUSDT.P | LINEA | 460 | 3 | 0.0 | 0.00 | -1.097 |  | -0.49 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LINEAUSDT.P__1d` |
| BINANCE:AIXBTUSDT.P | AIXBT | 715 | 2 | 0.0 | 0.00 | -1.032 | -1.027 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AIXBTUSDT.P__1d` |
| BINANCE:BROCCOLI714USDT.P | BROCCOLI714 | 624 | 1 | 0.0 | 0.00 | -1.040 | 0.531 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BROCCOLI714USDT.P__1d` |
| BINANCE:B2USDT.P | B2 | 578 | 0 |  |  |  | 0.252 | 0.00 | 0.0 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-B2USDT.P__1d` |
| BINANCE:LPTUSDT.P | LPT | 1850 | 2 | 0.0 | 0.00 | -1.083 | 2.399 | -0.32 | -0.4 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LPTUSDT.P__1d` |
| BINANCE:ONGUSDT.P | ONG | 1104 | 1 | 0.0 | 0.00 | -1.004 | -1.055 | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ONGUSDT.P__1d` |
| BINANCE:BASEDUSDT.P | BASED | 250 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BASEDUSDT.P__1d` |
| BINANCE:ATHUSDT.P | ATH | 612 | 3 | 0.0 | 0.00 | -1.045 | -1.055 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ATHUSDT.P__1d` |
| BINANCE:1000SATSUSDT.P | SATS | 1089 | 1 | 0.0 | 0.00 | -1.059 | -0.860 | -0.16 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000SATSUSDT.P__1d` |
| BINANCE:CVXUSDT.P | CVX | 500 | 4 | 0.0 | 0.00 | -1.051 |  | -0.63 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CVXUSDT.P__1d` |
| BINANCE:AEVOUSDT.P | AEVO | 997 | 1 | 0.0 | 0.00 | -1.047 | -1.067 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AEVOUSDT.P__1d` |
| BINANCE:SXTUSDT.P | SXT | 582 | 1 | 0.0 | 0.00 | -1.029 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SXTUSDT.P__1d` |
| BINANCE:SKLUSDT.P | SKL | 2188 | 3 | 0.0 | 0.00 | -0.917 | 0.147 | -0.41 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SKLUSDT.P__1d` |
| BINANCE:LIGHTUSDT.P | LIGHT | 434 | 2 | 0.0 | 0.00 | -1.037 |  | -0.31 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LIGHTUSDT.P__1d` |
| BINANCE:KMNOUSDT.P | KMNO | 715 | 1 | 100.0 |  | 1.346 | -1.051 | 0.20 | -0.4 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KMNOUSDT.P__1d` |
| BINANCE:KAIAUSDT.P | KAIA | 731 | 1 | 100.0 |  | 6.859 | 0.595 | 1.03 | -3.9 | 5/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KAIAUSDT.P__1d` |
| BINANCE:1INCHUSDT.P | 1INCH | 2171 | 5 | 20.0 | 1.61 | 0.544 | -0.765 | 0.40 | -1.6 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1INCHUSDT.P__1d` |
| BINANCE:ARKUSDT.P | ARK | 1173 | 1 | 0.0 | 0.00 | -1.017 | -1.069 | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ARKUSDT.P__1d` |
| BINANCE:CKBUSDT.P | CKB | 1376 | 3 | 0.0 | 0.00 | -1.112 | 5.991 | -0.50 | -0.7 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CKBUSDT.P__1d` |
| BINANCE:SAPIENUSDT.P | SAPIEN | 472 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SAPIENUSDT.P__1d` |
| BINANCE:MOCAUSDT.P | MOCA | 719 | 2 | 0.0 | 0.00 | -1.066 | -1.060 | -0.32 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MOCAUSDT.P__1d` |
| BINANCE:AIAUSDT.P | AIA | 319 | 2 | 0.0 | 0.00 | -1.018 | -1.031 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AIAUSDT.P__1d` |
| BINANCE:ACUUSDT.P | ACU | 318 | 1 | 0.0 | 0.00 | -1.072 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ACUUSDT.P__1d` |
| BINANCE:CROSSUSDT.P | CROSS | 513 | 2 | 0.0 | 0.00 | -1.014 |  | -0.30 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CROSSUSDT.P__1d` |
| BINANCE:SUPERUSDT.P | SUPER | 1105 | 3 | 33.3 | 5.81 | 3.389 | -0.960 | 1.52 | -1.4 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SUPERUSDT.P__1d` |
| BINANCE:CHILLGUYUSDT.P | CHILLGUY | 738 | 1 | 0.0 | 0.00 | -1.047 | -1.025 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CHILLGUYUSDT.P__1d` |
| BINANCE:OGNUSDT.P | OGN | 2074 | 4 | 25.0 | 7.26 | 4.994 | -1.072 | 2.98 | -7.0 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-OGNUSDT.P__1d` |
| BINANCE:TACUSDT.P | TAC | 508 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TACUSDT.P__1d` |
| BINANCE:BANANAS31USDT.P | BANANAS31 | 623 | 0 |  |  |  | -1.012 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BANANAS31USDT.P__1d` |
| BINANCE:AIOUSDT.P | AIO | 479 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AIOUSDT.P__1d` |
| BINANCE:LQTYUSDT.P | LQTY | 1366 | 0 |  |  |  | -0.851 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LQTYUSDT.P__1d` |
| BINANCE:TURBOUSDT.P | TURBO | 919 | 2 | 0.0 | 0.00 | -1.043 | -0.221 | -0.31 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TURBOUSDT.P__1d` |
| BINANCE:MASKUSDT.P | MASK | 1926 | 5 | 0.0 | 0.00 | -1.075 | -1.034 | -0.80 | -1.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MASKUSDT.P__1d` |
| BINANCE:PLAYUSDT.P | PLAY | 492 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PLAYUSDT.P__1d` |
| BINANCE:GLMUSDT.P | GLM | 1017 | 1 | 100.0 |  | 1.292 | -1.052 | 0.19 | -0.3 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GLMUSDT.P__1d` |
| BINANCE:DYMUSDT.P | DYM | 1032 | 2 | 0.0 | 0.00 | -1.075 | -1.035 | -0.32 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DYMUSDT.P__1d` |
| BINANCE:VANAUSDT.P | VANA | 719 | 2 | 0.0 | 0.00 | -1.050 |  | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-VANAUSDT.P__1d` |
| BINANCE:NAORISUSDT.P | NAORIS | 492 | 1 | 0.0 | 0.00 | -1.037 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NAORISUSDT.P__1d` |
| BINANCE:GMTUSDT.P | GMT | 1726 | 2 | 0.0 | 0.00 | -1.051 | -1.013 | -0.32 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GMTUSDT.P__1d` |
| BINANCE:MERLUSDT.P | MERL | 555 | 2 | 0.0 | 0.00 | -1.024 | 8.136 | -0.31 | -0.3 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MERLUSDT.P__1d` |
| BINANCE:ZEREBROUSDT.P | ZEREBRO | 702 | 1 | 0.0 | 0.00 | -1.012 | -1.016 | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZEREBROUSDT.P__1d` |
| BINANCE:SUNUSDT.P | SUN | 835 | 0 |  |  |  | 0.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SUNUSDT.P__1d` |
| BINANCE:KSMUSDT.P | KSM | 2243 | 3 | 33.3 | 0.13 | -0.648 | 0.088 | -0.29 | -1.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KSMUSDT.P__1d` |
| BINANCE:KATUSDT.P | KAT | 278 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KATUSDT.P__1d` |
| BINANCE:FLUIDUSDT.P | FLUID | 437 | 5 | 20.0 | 0.64 | -0.313 |  | -0.24 | -1.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FLUIDUSDT.P__1d` |
| BINANCE:FLOCKUSDT.P | FLOCK | 452 | 2 | 50.0 | 0.46 | -0.276 |  | -0.08 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FLOCKUSDT.P__1d` |
| BINANCE:COWUSDT.P | COW | 759 | 1 | 0.0 | 0.00 | -1.066 | -0.615 | -0.16 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-COWUSDT.P__1d` |
| BINANCE:SKRUSDT.P | SKR | 317 | 1 | 0.0 | 0.00 | -1.007 |  | -0.12 | -0.1 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SKRUSDT.P__1d` |
| BINANCE:NXPCUSDT.P | NXPC | 569 | 1 | 0.0 | 0.00 | -1.066 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NXPCUSDT.P__1d` |
| BINANCE:WCTUSDT.P | WCT | 599 | 1 | 0.0 | 0.00 | -1.086 | -1.073 | -0.16 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-WCTUSDT.P__1d` |
| BINANCE:INUSDT.P | IN | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-INUSDT.P__1d` |
| BINANCE:SOMIUSDT.P | SOMI | 467 | 2 | 50.0 | 1.32 | 0.179 |  | 0.05 | -0.6 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SOMIUSDT.P__1d` |
| BINANCE:IDUSDT.P | ID | 1353 | 2 | 0.0 | 0.00 | -1.075 | -0.361 | -0.32 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-IDUSDT.P__1d` |
| BINANCE:ONTUSDT.P | ONT | 2489 | 5 | 0.0 | 0.00 | -1.067 | -0.190 | -0.80 | -1.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ONTUSDT.P__1d` |
| BINANCE:ORDERUSDT.P | ORDER | 435 | 2 | 0.0 | 0.00 | -1.107 |  | -0.33 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ORDERUSDT.P__1d` |
| BINANCE:SAFEUSDT.P | SAFE | 771 | 1 | 0.0 | 0.00 | -1.103 | -1.012 | -0.17 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SAFEUSDT.P__1d` |
| BINANCE:XANUSDT.P | XAN | 432 | 1 | 0.0 | 0.00 | -1.015 |  | -0.15 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XANUSDT.P__1d` |
| BINANCE:DRIFTUSDT.P | DRIFT | 757 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DRIFTUSDT.P__1d` |
| BINANCE:KOMAUSDT.P | KOMA | 725 | 0 |  |  |  | -1.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KOMAUSDT.P__1d` |
| BINANCE:FLOWUSDT.P | FLOW | 1759 | 2 | 0.0 | 0.00 | -1.068 | -0.748 | -0.32 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FLOWUSDT.P__1d` |
| BINANCE:GASUSDT.P | GAS | 1137 | 3 | 0.0 | 0.00 | -1.061 | -1.080 | -0.48 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GASUSDT.P__1d` |
| BINANCE:ESPUSDT.P | ESP | 298 | 1 | 0.0 | 0.00 | -1.040 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ESPUSDT.P__1d` |
| BINANCE:HIVEUSDT.P | HIVE | 712 | 0 |  |  |  | -1.075 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HIVEUSDT.P__1d` |
| BINANCE:ENJUSDT.P | ENJ | 2258 | 3 | 0.0 | 0.00 | -1.085 | 1.469 | -0.49 | -0.5 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ENJUSDT.P__1d` |
| BINANCE:SOLVUSDT.P | SOLV | 687 | 1 | 100.0 |  | 0.262 | -1.026 | 0.04 | -0.5 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SOLVUSDT.P__1d` |
| BINANCE:ZORAUSDT.P | ZORA | 498 | 1 | 0.0 | 0.00 | -1.025 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZORAUSDT.P__1d` |
| BINANCE:TNSRUSDT.P | TNSR | 971 | 2 | 0.0 | 0.00 | -1.081 | -1.040 | -0.32 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TNSRUSDT.P__1d` |
| BINANCE:TRUSTUSDT.P | TRUST | 395 | 2 | 0.0 | 0.00 | -1.033 |  | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TRUSTUSDT.P__1d` |
| BINANCE:UBUSDT.P | UB | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-UBUSDT.P__1d` |
| BINANCE:ANKRUSDT.P | ANKR | 2139 | 6 | 0.0 | 0.00 | -1.076 | -0.374 | -0.96 | -1.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ANKRUSDT.P__1d` |
| BINANCE:TRUTHUSDT.P | TRUTH | 430 | 2 | 0.0 | 0.00 | -1.030 |  | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TRUTHUSDT.P__1d` |
| BINANCE:STBLUSDT.P | STBL | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-STBLUSDT.P__1d` |
| BINANCE:RPLUSDT.P | RPL | 817 | 3 | 0.0 | 0.00 | -1.044 | -0.920 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RPLUSDT.P__1d` |
| BINANCE:TREEUSDT.P | TREE | 494 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TREEUSDT.P__1d` |
| BINANCE:JELLYJELLYUSDT.P | JELLYJELLY | 619 | 0 |  |  |  | 0.951 | 0.00 | 0.0 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-JELLYJELLYUSDT.P__1d` |
| BINANCE:SIGNUSDT.P | SIGN | 586 | 2 | 0.0 | 0.00 | -1.154 | -1.107 | -0.35 | -1.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SIGNUSDT.P__1d` |
| BINANCE:GOATUSDT.P | GOAT | 772 | 1 | 0.0 | 0.00 | -1.023 | -1.018 | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GOATUSDT.P__1d` |
| BINANCE:FHEUSDT.P | FHE | 602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FHEUSDT.P__1d` |
| BINANCE:TRIAUSDT.P | TRIA | 302 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TRIAUSDT.P__1d` |
| BINANCE:VTHOUSDT.P | VTHO | 682 | 1 | 100.0 |  | 3.667 |  | 0.55 | -1.1 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-VTHOUSDT.P__1d` |
| BINANCE:NOTUSDT.P | NOT | 933 | 2 | 0.0 | 0.00 | -1.040 | -1.032 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NOTUSDT.P__1d` |
| BINANCE:HOLOUSDT.P | HOLO | 450 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-HOLOUSDT.P__1d` |
| BINANCE:DUSKUSDT.P | DUSK | 1793 | 4 | 0.0 | 0.00 | -1.066 | 0.029 | -0.64 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DUSKUSDT.P__1d` |
| BINANCE:DOGSUSDT.P | DOGS | 831 | 2 | 0.0 | 0.00 | -1.040 | -1.026 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DOGSUSDT.P__1d` |
| BINANCE:MEWUSDT.P | MEW | 901 | 2 | 0.0 | 0.00 | -1.068 | -0.933 | -0.32 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MEWUSDT.P__1d` |
| BINANCE:QTUMUSDT.P | QTUM | 2480 | 4 | 25.0 | 0.75 | -0.201 | -0.362 | -0.12 | -1.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-QTUMUSDT.P__1d` |
| BINANCE:BANDUSDT.P | BAND | 2320 | 5 | 20.0 | 0.22 | -0.654 | -1.027 | -0.49 | -2.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BANDUSDT.P__1d` |
| BINANCE:AGLDUSDT.P | AGLD | 1225 | 2 | 50.0 | 0.06 | -0.490 | -0.946 | -0.15 | -0.7 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AGLDUSDT.P__1d` |
| BINANCE:TWTUSDT.P | TWT | 1128 | 5 | 0.0 | 0.00 | -0.974 | -0.583 | -0.73 | -0.7 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TWTUSDT.P__1d` |
| BINANCE:CLANKERUSDT.P | CLANKER | 388 | 1 | 0.0 | 0.00 | -1.019 |  | -0.15 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CLANKERUSDT.P__1d` |
| BINANCE:1MBABYDOGEUSDT.P | BABYDOGE | 810 | 2 | 0.0 | 0.00 | -1.047 | -0.934 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1MBABYDOGEUSDT.P__1d` |
| BINANCE:METISUSDT.P | METIS | 998 | 2 | 0.0 | 0.00 | -1.022 | -1.048 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-METISUSDT.P__1d` |
| BINANCE:EDUUSDT.P | EDU | 1315 | 3 | 33.3 | 1.53 | 0.374 | -0.975 | 0.17 | -0.6 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-EDUUSDT.P__1d` |
| BINANCE:SWARMSUSDT.P | SWARMS | 697 | 1 | 0.0 | 0.00 | -1.035 |  | -0.16 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SWARMSUSDT.P__1d` |
| BINANCE:USTCUSDT.P | USTC | 1104 | 1 | 0.0 | 0.00 | -1.056 | -1.037 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-USTCUSDT.P__1d` |
| BINANCE:POLYXUSDT.P | POLYX | 1137 | 0 |  |  |  | -0.985 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-POLYXUSDT.P__1d` |
| BINANCE:ZRXUSDT.P | ZRX | 2355 | 4 | 25.0 | 0.48 | -0.414 | -0.814 | -0.25 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ZRXUSDT.P__1d` |
| BINANCE:C98USDT.P | C98 | 1929 | 3 | 0.0 | 0.00 | -1.135 | 0.444 | -0.51 | -1.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-C98USDT.P__1d` |
| BINANCE:FOLKSUSDT.P | FOLKS | 394 | 1 | 0.0 | 0.00 | -1.030 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FOLKSUSDT.P__1d` |
| BINANCE:GRIFFAINUSDT.P | GRIFFAIN | 702 | 2 | 0.0 | 0.00 | -1.084 | -1.022 | -0.32 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-GRIFFAINUSDT.P__1d` |
| BINANCE:ACHUSDT.P | ACH | 1382 | 2 | 0.0 | 0.00 | -1.046 | -1.058 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ACHUSDT.P__1d` |
| BINANCE:LUMIAUSDT.P | LUMIA | 717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-LUMIAUSDT.P__1d` |
| BINANCE:ARCUSDT.P | ARC | 687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ARCUSDT.P__1d` |
| BINANCE:MAVIAUSDT.P | MAVIA | 619 | 0 |  |  |  | -1.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MAVIAUSDT.P__1d` |
| BINANCE:CARVUSDT.P | CARV | 485 | 1 | 100.0 |  | 0.118 |  | 0.02 | -2.2 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CARVUSDT.P__1d` |
| BINANCE:MIRAUSDT.P | MIRA | 435 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MIRAUSDT.P__1d` |
| BINANCE:DEEPUSDT.P | DEEP | 592 | 1 | 100.0 |  | 0.772 |  | 0.12 | -0.3 | 4/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DEEPUSDT.P__1d` |
| BINANCE:AXLUSDT.P | AXL | 1009 | 1 | 0.0 | 0.00 | -1.097 | -1.098 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AXLUSDT.P__1d` |
| BINANCE:BELUSDT.P | BEL | 2208 | 1 | 0.0 | 0.00 | -1.044 | -0.775 | -0.28 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BELUSDT.P__1d` |
| BINANCE:WETUSDT.P | WET | 360 | 1 | 0.0 | 0.00 | -1.035 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-WETUSDT.P__1d` |
| BINANCE:POWERUSDT.P | POWER | 364 | 1 | 0.0 | 0.00 | -1.017 |  | -0.15 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-POWERUSDT.P__1d` |
| BINANCE:COAIUSDT.P | COAI | 436 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-COAIUSDT.P__1d` |
| BINANCE:JOEUSDT.P | JOE | 1347 | 1 | 100.0 |  | 0.660 | -0.223 | 0.10 | -0.8 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-JOEUSDT.P__1d` |
| BINANCE:RECALLUSDT.P | RECALL | 416 | 1 | 0.0 | 0.00 | -1.070 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RECALLUSDT.P__1d` |
| BINANCE:FIDAUSDT.P | FIDA | 807 | 1 | 0.0 | 0.00 | -1.043 | -1.040 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FIDAUSDT.P__1d` |
| BINANCE:TURTLEUSDT.P | TURTLE | 409 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TURTLEUSDT.P__1d` |
| BINANCE:XNYUSDT.P | XNY | 479 | 1 | 0.0 | 0.00 | -1.087 |  | -0.16 | -0.4 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XNYUSDT.P__1d` |
| BINANCE:TOSHIUSDT.P | TOSHI | 444 | 1 | 0.0 | 0.00 | -1.017 |  | -0.15 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TOSHIUSDT.P__1d` |
| BINANCE:CELRUSDT.P | CELR | 2077 | 3 | 0.0 | 0.00 | -1.052 | -0.570 | -0.47 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CELRUSDT.P__1d` |
| BINANCE:ILVUSDT.P | ILV | 1121 | 2 | 0.0 | 0.00 | -1.031 | -1.047 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ILVUSDT.P__1d` |
| BINANCE:CGPTUSDT.P | CGPT | 715 | 0 |  |  |  | -1.126 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CGPTUSDT.P__1d` |
| BINANCE:SPORTFUNUSDT.P | SPORTFUN | 323 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SPORTFUNUSDT.P__1d` |
| BINANCE:MTLUSDT.P | MTL | 2075 | 7 | 0.0 | 0.00 | -1.079 | -1.067 | -1.13 | -1.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MTLUSDT.P__1d` |
| BINANCE:CHRUSDT.P | CHR | 2094 | 5 | 20.0 | 0.57 | -0.359 | 0.072 | -0.27 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CHRUSDT.P__1d` |
| BINANCE:RONINUSDT.P | RONIN | 1033 | 1 | 0.0 | 0.00 | -1.056 | -1.086 | -0.16 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-RONINUSDT.P__1d` |
| BINANCE:BASUSDT.P | BAS | 466 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BASUSDT.P__1d` |
| BINANCE:1000CHEEMSUSDT.P | CHEEMS | 740 | 1 | 0.0 | 0.00 | -1.052 | -1.045 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000CHEEMSUSDT.P__1d` |
| BINANCE:STEEMUSDT.P | STEEM | 1123 | 1 | 100.0 |  | 4.615 | -0.878 | 0.69 | -0.5 | 3/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-STEEMUSDT.P__1d` |
| BINANCE:WOOUSDT.P | WOO | 1702 | 2 | 0.0 | 0.00 | -1.048 | -0.898 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-WOOUSDT.P__1d` |
| BINANCE:BRETTUSDT.P | BRETT | 837 | 1 | 0.0 | 0.00 | -1.048 | -1.064 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BRETTUSDT.P__1d` |
| BINANCE:SLPUSDT.P | SLP | 500 | 2 | 0.0 | 0.00 | -1.032 |  | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SLPUSDT.P__1d` |
| BINANCE:TAIKOUSDT.P | TAIKO | 542 | 1 | 0.0 | 0.00 | -1.164 |  | -0.17 | -1.1 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-TAIKOUSDT.P__1d` |
| BINANCE:CTSIUSDT.P | CTSI | 1866 | 3 | 0.0 | 0.00 | -1.049 | -0.701 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CTSIUSDT.P__1d` |
| BINANCE:UMAUSDT.P | UMA | 1305 | 1 | 0.0 | 0.00 | -1.062 | -0.795 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-UMAUSDT.P__1d` |
| BINANCE:BSVUSDT.P | BSV | 1142 | 2 | 0.0 | 0.00 | -0.907 | -1.078 | -0.27 | -1.1 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BSVUSDT.P__1d` |
| BINANCE:OGUSDT.P | OG | 572 | 1 | 0.0 | 0.00 | -1.107 | -1.028 | -0.17 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-OGUSDT.P__1d` |
| BINANCE:AZTECUSDT.P | AZTEC | 297 | 1 | 0.0 | 0.00 | -1.033 |  | -0.15 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AZTECUSDT.P__1d` |
| BINANCE:FLUXUSDT.P | FLUX | 823 | 4 | 25.0 | 0.76 | -0.191 | -1.064 | -0.12 | -1.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FLUXUSDT.P__1d` |
| BINANCE:1000CATUSDT.P | CAT | 775 | 1 | 0.0 | 0.00 | -1.101 | -1.045 | -0.17 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000CATUSDT.P__1d` |
| BINANCE:XVSUSDT.P | XVS | 1332 | 3 | 0.0 | 0.00 | -1.082 | -0.931 | -0.49 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-XVSUSDT.P__1d` |
| BINANCE:PUNDIXUSDT.P | PUNDIX | 584 | 1 | 0.0 | 0.00 | -1.059 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-PUNDIXUSDT.P__1d` |
| BINANCE:KNCUSDT.P | KNC | 2357 | 2 | 0.0 | 0.00 | -1.052 | -1.012 | -0.32 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-KNCUSDT.P__1d` |
| BINANCE:ARPAUSDT.P | ARPA | 1873 | 3 | 0.0 | 0.00 | -1.043 | -0.748 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ARPAUSDT.P__1d` |
| BINANCE:ASTRUSDT.P | ASTR | 1390 | 1 | 0.0 | 0.00 | -1.092 | -1.058 | -0.16 | -0.6 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ASTRUSDT.P__1d` |
| BINANCE:ASRUSDT.P | ASR | 578 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ASRUSDT.P__1d` |
| BINANCE:AWEUSDT.P | AWE | 563 | 1 | 0.0 | 0.00 | -1.068 | 1.838 | -0.16 | -0.2 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-AWEUSDT.P__1d` |
| BINANCE:SPELLUSDT.P | SPELL | 1551 | 1 | 0.0 | 0.00 | -1.136 | -0.874 | -0.17 | -1.1 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SPELLUSDT.P__1d` |
| BINANCE:FIGHTUSDT.P | FIGHT | 316 | 1 | 0.0 | 0.00 | -1.090 |  | -0.16 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FIGHTUSDT.P__1d` |
| BINANCE:BANANAUSDT.P | BANANA | 842 | 1 | 0.0 | 0.00 | -1.064 | -1.049 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BANANAUSDT.P__1d` |
| BINANCE:ALPINEUSDT.P | ALPINE | 578 | 0 |  |  |  | -1.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ALPINEUSDT.P__1d` |
| BINANCE:IOTXUSDT.P | IOTX | 1941 | 5 | 0.0 | 0.00 | -1.042 | 0.145 | -0.78 | -0.8 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-IOTXUSDT.P__1d` |
| BINANCE:NEWTUSDT.P | NEWT | 534 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-NEWTUSDT.P__1d` |
| BINANCE:SANTOSUSDT.P | SANTOS | 768 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SANTOSUSDT.P__1d` |
| BINANCE:FRAXUSDT.P | FRAX | 324 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-FRAXUSDT.P__1d` |
| BINANCE:MAVUSDT.P | MAV | 1255 | 2 | 0.0 | 0.00 | -1.057 | -0.930 | -0.32 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-MAVUSDT.P__1d` |
| BINANCE:CETUSUSDT.P | CETUS | 759 | 3 | 0.0 | 0.00 | -1.039 | -1.073 | -0.47 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CETUSUSDT.P__1d` |
| BINANCE:1000000MOGUSDT.P | MOG | 758 | 1 | 0.0 | 0.00 | -1.018 | 0.788 | -0.15 | -0.2 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-1000000MOGUSDT.P__1d` |
| BINANCE:BNTUSDT.P | BNT | 1213 | 2 | 0.0 | 0.00 | -0.569 | 0.138 | -0.17 | -0.5 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BNTUSDT.P__1d` |
| BINANCE:DIAUSDT.P | DIA | 794 | 2 | 0.0 | 0.00 | -1.040 | -1.054 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-DIAUSDT.P__1d` |
| BINANCE:BROCCOLIF3BUSDT.P | BROCCOLIF3B | 624 | 1 | 0.0 | 0.00 | -1.046 |  | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-BROCCOLIF3BUSDT.P__1d` |
| BINANCE:ALCHUSDT.P | ALCH | 697 | 2 | 0.0 | 0.00 | -1.029 | -1.047 | -0.31 | -0.3 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ALCHUSDT.P__1d` |
| BINANCE:SFPUSDT.P | SFP | 2110 | 4 | 0.0 | 0.00 | -1.134 | -1.048 | -0.68 | -1.0 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-SFPUSDT.P__1d` |
| BINANCE:ETHWUSDT.P | ETHW | 1103 | 2 | 0.0 | 0.00 | -1.065 | 1.446 | -0.32 | -0.6 | 2/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-ETHWUSDT.P__1d` |
| BINANCE:CTKUSDT.P | CTK | 584 | 1 | 0.0 | 0.00 | -1.058 | -1.053 | -0.16 | -0.2 | 1/6 | iterate | `batch.2ca2dd3652ef.crypto-trend-donchian-v7__BINANCE-CTKUSDT.P__1d` |

## Not tested

- BINANCE:BTWUSDT.P: only 184 1d bars since 2018-01-01 (need at least 200)
- BINANCE:PONSUSDT.P: only 90 1d bars since 2018-01-01 (need at least 200)
- BINANCE:SLXUSDT.P: only 187 1d bars since 2018-01-01 (need at least 200)
- BINANCE:GRAMUSDT.P: only 156 1d bars since 2018-01-01 (need at least 200)
- BINANCE:DOSUSDT.P: only 116 1d bars since 2018-01-01 (need at least 200)
- BINANCE:MARSCOINUSDT.P: only 95 1d bars since 2018-01-01 (need at least 200)
- BINANCE:HOTUSDT.P: binance GET https://fapi.binance.com/fapi/v1/klines?symbol=HOTUSDT&interval=1d&startTime=1514764800000&limit=1000
- BINANCE:IRYSUSDT.P: binance GET https://fapi.binance.com/fapi/v1/klines?symbol=IRYSUSDT&interval=1d&startTime=1514764800000&limit=1000
- BINANCE:BMTUSDT.P: binance GET https://fapi.binance.com/fapi/v1/klines?symbol=BMTUSDT&interval=1d&startTime=1514764800000&limit=1000
- BINANCE:TRBUSDT.P: binance GET https://fapi.binance.com/fapi/v1/klines?symbol=TRBUSDT&interval=1d&startTime=1514764800000&limit=1000
- BINANCE:CTUSDT.P: only 65 1d bars since 2018-01-01 (need at least 200)
- BINANCE:CAPUSDT.P: only 161 1d bars since 2018-01-01 (need at least 200)
- BINANCE:GRVTUSDT.P: only 127 1d bars since 2018-01-01 (need at least 200)
- BINANCE:REUSDT.P: only 170 1d bars since 2018-01-01 (need at least 200)
- BINANCE:BTRUSDT.P: btc() failed in 'btc('close > sma(close, 200)')': binance GET https://api.binance.com/api/v3/klines?interval=1d&limit=1000&symbol=BTCUSDT&startTime=1501545600000
- BINANCE:BIOUSDT.P: btc() failed in 'btc('close > sma(close, 200)')': binance GET https://api.binance.com/api/v3/klines?interval=1d&limit=1000&symbol=BTCUSDT&startTime=1501545600000
- BINANCE:KGENUSDT.P: btc() failed in 'btc('close > sma(close, 200)')': binance GET https://api.binance.com/api/v3/klines?interval=1d&limit=1000&symbol=BTCUSDT&startTime=1501545600000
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
