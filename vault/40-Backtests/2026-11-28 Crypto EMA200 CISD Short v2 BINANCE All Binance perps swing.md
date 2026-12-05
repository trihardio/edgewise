---
type: backtest
strategy: "[[Crypto EMA200 CISD Short v2]]"
symbols: [BINANCE All Binance perps]
timeframe: 4h
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-11-28
---
# 2026-11-28 Crypto EMA200 CISD Short v2 BINANCE All Binance perps swing

**Pooled result: works on 13 of 33 coins with trades (81 tested); pooled OOS expectancy +0.04R over 47 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/crypto-ema200-cisd-short-v2.yaml` · swing mode (4h bars, holding capped at min(strategy's own time stop, 126 days (coins trade every day)); from 105 days it exits on the first close in profit) · universe All Binance perps, 496 coins · data from 2018-01-01 (the exchange public candles, funding charged) · costs: buy 0.1% / sell 0.1% / slippage 2.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 81 / 33 / 13 |
| Positive share of stocks with trades | 39.4% |
| Median OOS expectancy (R) | -1.043 |
| Pooled OOS trades | 47 |
| Pooled OOS expectancy (R) | 0.037 |
| Pooled OOS win rate | 38.3% |
| Pooled OOS profit factor (in R) | 1.06 |
| Average trade, % of the position (net) | -0.27 |
| Average winner, % of the position (net) | 11.23 |
| Trades reaching the 10% minimum | 21.3% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 2 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 47 | ❌ |
| min_profit_factor | 1.30 | 1.06 | ❌ |
| max_drawdown_pct | 25 | 8.50 | ✅ |
| min_expectancy_r | 0.15 | 0.04 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.12 | ❌ |
| must_survive_2x_costs | True | 0.10 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **10,351** (3.51%), max drawdown -7.4%, 46 trades taken, 1 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| BINANCE:UNIUSDT.P | 3 | 33.3 | 0.32 | -0.484 |
| BINANCE:KAVAUSDT.P | 4 | 0.0 | 0.00 | -1.081 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT.P | BTC | 15829 | 2 | 100.0 |  | 1.600 | 0.266 | 2.45 | -1.1 | 5/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-BTCUSDT.P__4h` |
| BINANCE:ETHUSDT.P | ETH | 15352 | 0 |  |  |  | 0.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ETHUSDT.P__4h` |
| BINANCE:ZECUSDT.P | ZEC | 14931 | 2 | 0.0 | 0.00 | -1.044 | -1.058 | -2.08 | -2.4 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ZECUSDT.P__4h` |
| BINANCE:SOLUSDT.P | SOL | 13600 | 2 | 0.0 | 0.00 | -1.115 | -1.047 | -1.78 | -2.6 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-SOLUSDT.P__4h` |
| BINANCE:PORTALUSDT.P | PORTAL | 6020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-PORTALUSDT.P__4h` |
| BINANCE:XRPUSDT.P | XRP | 15111 | 2 | 0.0 | 0.00 | -1.088 | 1.914 | -1.70 | -1.9 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-XRPUSDT.P__4h` |
| BINANCE:HYPEUSDT.P | HYPE | 3285 | 1 | 0.0 | 0.00 | -1.083 | -1.058 | -0.80 | -0.8 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-HYPEUSDT.P__4h` |
| BINANCE:WLFIUSDT.P | WLFI | 2775 | 1 | 100.0 |  | 2.084 | 2.261 | 2.08 | -0.7 | 5/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-WLFIUSDT.P__4h` |
| BINANCE:EVAAUSDT.P | EVAA | 2529 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-EVAAUSDT.P__4h` |
| BINANCE:NEARUSDT.P | NEAR | 13413 | 0 |  |  |  | 0.269 | 0.00 | 0.0 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-NEARUSDT.P__4h` |
| BINANCE:1000PEPEUSDT.P | PEPE | 7819 | 1 | 0.0 | 0.00 | -1.088 |  | -1.07 | -1.7 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-1000PEPEUSDT.P__4h` |
| BINANCE:DOGEUSDT.P | DOGE | 13995 | 0 |  |  |  | 2.957 | 0.00 | 0.0 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-DOGEUSDT.P__4h` |
| BINANCE:BNBUSDT.P | BNB | 14901 | 1 | 100.0 |  | 0.041 | -1.151 | 0.03 | -0.6 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-BNBUSDT.P__4h` |
| BINANCE:TRUMPUSDT.P | TRUMP | 4076 | 2 | 50.0 | 1.18 | 0.103 |  | 0.19 | -1.7 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-TRUMPUSDT.P__4h` |
| BINANCE:BTWUSDT.P | BTW | 1064 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-BTWUSDT.P__4h` |
| BINANCE:BULLAUSDT.P | BULLA | 3075 | 1 | 100.0 |  | 2.964 | 0.731 | 2.96 | -0.9 | 5/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-BULLAUSDT.P__4h` |
| BINANCE:XMRUSDT.P | XMR | 14943 | 1 | 0.0 | 0.00 | -1.028 | 0.798 | -1.03 | -1.6 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-XMRUSDT.P__4h` |
| BINANCE:PIEVERSEUSDT.P | PIEVERSE | 2277 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-PIEVERSEUSDT.P__4h` |
| BINANCE:MMTUSDT.P | MMT | 2336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-MMTUSDT.P__4h` |
| BINANCE:INITUSDT.P | INIT | 3550 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-INITUSDT.P__4h` |
| BINANCE:TAGUSDT.P | TAG | 2949 | 0 |  |  |  | -0.900 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-TAGUSDT.P__4h` |
| BINANCE:ENAUSDT.P | ENA | 5822 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ENAUSDT.P__4h` |
| BINANCE:CFGUSDT.P | CFG | 1544 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-CFGUSDT.P__4h` |
| BINANCE:UNIUSDT.P | UNI | 13576 | 3 | 33.3 | 0.32 | -0.484 | -1.069 | -1.46 | -3.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-UNIUSDT.P__4h` |
| BINANCE:AKEUSDT.P | AKE | 2570 | 0 |  |  |  | -1.057 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-AKEUSDT.P__4h` |
| BINANCE:LINKUSDT.P | LINK | 15045 | 1 | 100.0 |  | 2.877 | 1.387 | 2.27 | -0.8 | 5/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-LINKUSDT.P__4h` |
| BINANCE:SSVUSDT.P | SSV | 8240 | 0 |  |  |  | 2.976 | 0.00 | 0.0 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-SSVUSDT.P__4h` |
| BINANCE:BLURUSDT.P | BLUR | 7862 | 0 |  |  |  | 2.963 | 0.00 | 0.0 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-BLURUSDT.P__4h` |
| BINANCE:SUIUSDT.P | SUI | 7831 | 2 | 0.0 | 0.00 | -1.085 |  | -1.78 | -1.9 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-SUIUSDT.P__4h` |
| BINANCE:ADAUSDT.P | ADA | 14961 | 1 | 0.0 | 0.00 | -1.119 | -0.527 | -1.02 | -1.4 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ADAUSDT.P__4h` |
| BINANCE:ACEUSDT.P | ACE | 6459 | 0 |  |  |  | -0.603 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ACEUSDT.P__4h` |
| BINANCE:BLESSUSDT.P | BLESS | 2589 | 1 | 0.0 | 0.00 | -1.043 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-BLESSUSDT.P__4h` |
| BINANCE:THEUSDT.P | THE | 4388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-THEUSDT.P__4h` |
| BINANCE:KAVAUSDT.P | KAVA | 13888 | 4 | 0.0 | 0.00 | -1.081 | -0.276 | -3.97 | -5.4 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-KAVAUSDT.P__4h` |
| BINANCE:HAEDALUSDT.P | HAEDAL | 3461 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-HAEDALUSDT.P__4h` |
| BINANCE:WLDUSDT.P | WLD | 7340 | 0 |  |  |  | 2.989 | 0.00 | 0.0 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-WLDUSDT.P__4h` |
| BINANCE:TAOUSDT.P | TAO | 5768 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-TAOUSDT.P__4h` |
| BINANCE:LTCUSDT.P | LTC | 15093 | 2 | 100.0 |  | 1.800 | -0.094 | 3.40 | -0.5 | 4/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-LTCUSDT.P__4h` |
| BINANCE:AVAXUSDT.P | AVAX | 13546 | 2 | 100.0 |  | 1.766 |  | 3.31 | -0.8 | 4/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-AVAXUSDT.P__4h` |
| BINANCE:AAVEUSDT.P | AAVE | 13408 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-AAVEUSDT.P__4h` |
| BINANCE:PONSUSDT.P | PONS | 502 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-PONSUSDT.P__4h` |
| BINANCE:VELVETUSDT.P | VELVET | 3009 | 0 |  |  |  | -0.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-VELVETUSDT.P__4h` |
| BINANCE:INJUSDT.P | INJ | 9389 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-INJUSDT.P__4h` |
| BINANCE:FILUSDT.P | FIL | 13408 | 2 | 100.0 |  | 1.593 | 1.484 | 3.19 | -1.6 | 5/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-FILUSDT.P__4h` |
| BINANCE:BCHUSDT.P | BCH | 15219 | 0 |  |  |  | 0.617 | 0.00 | 0.0 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-BCHUSDT.P__4h` |
| BINANCE:BIGTIMEUSDT.P | BIGTIME | 6860 | 0 |  |  |  | -1.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-BIGTIMEUSDT.P__4h` |
| BINANCE:IDOLUSDT.P | IDOL | 3075 | 0 |  |  |  | 0.027 | 0.00 | 0.0 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-IDOLUSDT.P__4h` |
| BINANCE:PUMPUSDT.P | PUMP | 3040 | 0 |  |  |  | -1.052 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-PUMPUSDT.P__4h` |
| BINANCE:LISTAUSDT.P | LISTA | 5348 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-LISTAUSDT.P__4h` |
| BINANCE:FETUSDT.P | FET | 8471 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-FETUSDT.P__4h` |
| BINANCE:VVVUSDT.P | VVV | 4011 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-VVVUSDT.P__4h` |
| BINANCE:ROBOUSDT.P | ROBO | 1647 | 0 |  |  |  | 1.203 | 0.00 | 0.0 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ROBOUSDT.P__4h` |
| BINANCE:TRXUSDT.P | TRX | 15057 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-TRXUSDT.P__4h` |
| BINANCE:SKYUSDT.P | SKY | 2674 | 1 | 100.0 |  | 1.014 |  | 1.01 | -0.6 | 4/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-SKYUSDT.P__4h` |
| BINANCE:SEIUSDT.P | SEI | 7199 | 1 | 100.0 |  | 2.935 | -1.080 | 2.93 | -0.5 | 4/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-SEIUSDT.P__4h` |
| BINANCE:TLMUSDT.P | TLM | 8036 | 0 |  |  |  | 2.187 | 0.00 | 0.0 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-TLMUSDT.P__4h` |
| BINANCE:LITUSDT.P | LIT | 2041 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-LITUSDT.P__4h` |
| BINANCE:ARBUSDT.P | ARB | 8078 | 0 |  |  |  | -0.642 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ARBUSDT.P__4h` |
| BINANCE:ICNTUSDT.P | ICNT | 3080 | 1 | 0.0 | 0.00 | -1.120 |  | -1.12 | -3.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ICNTUSDT.P__4h` |
| BINANCE:HEIUSDT.P | HEI | 3921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-HEIUSDT.P__4h` |
| BINANCE:COOKIEUSDT.P | COOKIE | 4143 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-COOKIEUSDT.P__4h` |
| BINANCE:DOTUSDT.P | DOT | 13738 | 1 | 0.0 | 0.00 | -0.573 |  | -0.57 | -1.5 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-DOTUSDT.P__4h` |
| BINANCE:ZROUSDT.P | ZRO | 5348 | 0 |  |  |  | 1.467 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ZROUSDT.P__4h` |
| BINANCE:QNTUSDT.P | QNT | 9005 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-QNTUSDT.P__4h` |
| BINANCE:XLMUSDT.P | XLM | 15027 | 1 | 0.0 | 0.00 | -1.080 | 0.710 | -0.90 | -1.1 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-XLMUSDT.P__4h` |
| BINANCE:ONDOUSDT.P | ONDO | 6260 | 1 | 0.0 | 0.00 | -1.081 | 2.243 | -1.08 | -2.1 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ONDOUSDT.P__4h` |
| BINANCE:ELSAUSDT.P | ELSA | 1864 | 0 |  |  |  | -1.068 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ELSAUSDT.P__4h` |
| BINANCE:ETHFIUSDT.P | ETHFI | 5912 | 1 | 0.0 | 0.00 | -1.089 | -1.055 | -1.09 | -2.5 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ETHFIUSDT.P__4h` |
| BINANCE:HBARUSDT.P | HBAR | 12496 | 1 | 0.0 | 0.00 | -1.081 | -0.610 | -0.87 | -0.9 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-HBARUSDT.P__4h` |
| BINANCE:AIOTUSDT.P | AIOT | 3464 | 1 | 0.0 | 0.00 | -1.049 |  | -1.05 | -1.2 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-AIOTUSDT.P__4h` |
| BINANCE:MANTRAUSDT.P | MANTRA | 1617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-MANTRAUSDT.P__4h` |
| BINANCE:ASTERUSDT.P | ASTER | 2612 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ASTERUSDT.P__4h` |
| BINANCE:ICPUSDT.P | ICP | 9143 | 1 | 100.0 |  | 2.901 | 2.909 | 2.15 | -0.3 | 5/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-ICPUSDT.P__4h` |
| BINANCE:SOPHUSDT.P | SOPH | 3296 | 1 | 0.0 | 0.00 | -1.043 | 2.910 | -1.04 | -1.1 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-SOPHUSDT.P__4h` |
| BINANCE:1000SHIBUSDT.P | SHIB | 12169 | 1 | 100.0 |  | 2.193 | -0.197 | 2.19 | -0.9 | 4/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-1000SHIBUSDT.P__4h` |
| BINANCE:TIAUSDT.P | TIA | 6745 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-TIAUSDT.P__4h` |
| BINANCE:NIGHTUSDT.P | NIGHT | 2121 | 0 |  |  |  | -1.140 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-NIGHTUSDT.P__4h` |
| BINANCE:APTUSDT.P | APT | 9011 | 0 |  |  |  | -0.523 | 0.00 | 0.0 | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-APTUSDT.P__4h` |
| BINANCE:XPINUSDT.P | XPIN | 2655 | 1 | 0.0 | 0.00 | -1.057 | 2.925 | -1.06 | -1.1 | 2/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-XPINUSDT.P__4h` |
| BINANCE:SENTUSDT.P | SENT | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-SENTUSDT.P__4h` |
| BINANCE:MOVEUSDT.P | MOVE | 4316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a7b3d400dd8c.crypto-ema200-cisd-short-v2__BINANCE-MOVEUSDT.P__4h` |

## Not tested

- BINANCE:OPUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ARIAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:WIFUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:RENDERUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:PENGUUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ONEUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:CRVUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:XPLUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:OPGUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ATOMUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:1000BONKUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ETCUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:MONUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:STRKUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:VIRTUALUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:RIFUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:SLXUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:JCTUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:1000LUNCUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:DASHUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:BANKUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:GALAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:SPACEUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:LDOUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:TAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:MEUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:FARTCOINUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:GRAMUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:MELANIAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:AEROUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:HUMAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:USELESSUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:PENDLEUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:PYTHUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ATUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:MAGICUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:PROMUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:DOSUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:STXUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:YBUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:NOMUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:AGTUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:RIVERUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:REZUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:SANDUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:JTOUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:GUNUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:CYBERUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:SKYAIUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ALGOUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:MARSCOINUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:FFUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:0GUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:PIPPINUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:RAYSOLUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ERAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:INXUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:RUNEUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:LABUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:BERAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ACTUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:SAHARAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:METUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:DODOXUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:BREVUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:MOODENGUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:AIGENSYNUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:CCUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:BEATUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ENSOUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:AVAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:CAKEUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:KITEUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ZAMAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:EIGENUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:VETUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:BARDUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:CLOUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:BATUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ZILUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:STABLEUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:HOTUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:IRYSUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:BMTUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:TRBUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:AVAAIUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:POLUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ORDIUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:CFXUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:GRASSUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:BABYUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:GUAUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:ONUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:SPKUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:GTCUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:BOMEUSDT.P: binance 429 Too Many Requests {"code":-1003,"msg":"Too many requests; current limit of IP(redacted) is 2400 requests per minute. Please use the websocket for live updates to avoid polling the API."}
- BINANCE:CTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:ALICEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:JSTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:MEGAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:ARUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:BEAMXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:CHIPUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:LAYERUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:COLLECTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:2ZUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:CYSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:LSKUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:SAGAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:PIXELUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900132075. Please use the websocket for live updates to avoid bans."}
- BINANCE:PRLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:MAGMAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:APRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900372332. Please use the websocket for live updates to avoid bans."}
- BINANCE:HYPERUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:GMXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:ZENUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:AXSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:GIGGLEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:APEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:XTZUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:AINUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:FOGOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:CHZUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:GPSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:RAREUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:UAIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:CAPUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:MUBARAKUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:XAIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:BANUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:HANAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:BICOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:KAITOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:RESOLVUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:USUALUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:MINAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:ZKUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:ESPORTSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:SPXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:PNUTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:1000FLOKIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:KERNELUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:GRVTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:PHAROSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:THETAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:ORCAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:MORPHOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:BIRBUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:IOTAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:SHELLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:DEXEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:NEIROUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:CVCUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:SCRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:IOSTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:PLUMEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:TSTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:DOLOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:DYDXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:BILLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:POWRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:HMSTRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:BSBUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:ALLOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:GENIUSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:REUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:GWEIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:REDUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:NILUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:LYNUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:MOVRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:RSRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:ROSEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:EGLDUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:IOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:ENSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:BTRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:BIOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:KGENUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:CATIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:BLUAIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:RVNUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:USUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:XVGUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:WALUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:SNXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:SIRENUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:WAXPUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:BRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:TRADOORUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:BBUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:STARUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:TAKEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:DOODUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:RLCUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:JASMYUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:PARTIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:SOONUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:OPNUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:ZBTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:KASUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:TUTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:1000XECUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:AKTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:MANTAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:COTIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:GRTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:MANAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:ARXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:EULUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:YGGUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:SUSHIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:DATAIPUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:1000RATSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:PEOPLEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:LAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:ZKCUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:EDGEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:SONICUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:ALTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:CELOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:NEOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:PROVEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:SYNUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:POPCATUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:TOWNSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:NMRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:ZKPUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:API3USDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:YFIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:PHAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:IMXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:LUNA2USDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:ZETAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:HOMEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:FORMUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:EDENUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:COMPUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:OPENUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:AUCTIONUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:RAVEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:MEMEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:SQDUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:MYXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:ANIMEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:ARKMUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:AVNTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:HEMIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:STOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:LINEAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:AIXBTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:BROCCOLI714USDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:B2USDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:LPTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:ONGUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:BASEDUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:ATHUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:1000SATSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:CVXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:AEVOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:SXTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:SKLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:LIGHTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:KMNOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:KAIAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:1INCHUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:ARKUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:CKBUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:SAPIENUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:MOCAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:AIAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:ACUUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:CROSSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:SUPERUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:CHILLGUYUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:OGNUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:TACUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:BANANAS31USDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:AIOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:LQTYUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:TURBOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:MASKUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:PLAYUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:GLMUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:DYMUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:VANAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:NAORISUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:GMTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:MERLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:ZEREBROUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:SUNUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:KSMUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:KATUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:FLUIDUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:FLOCKUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:COWUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:SKRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:NXPCUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:WCTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:INUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:SOMIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:IDUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:ONTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:ORDERUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:SAFEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:XANUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:DRIFTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:KOMAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:FLOWUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:GASUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:ESPUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:HIVEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:ENJUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:SOLVUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:ZORAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:TNSRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:TRUSTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:UBUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:ANKRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:TRUTHUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:STBLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:RPLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:TREEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:JELLYJELLYUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:SIGNUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:GOATUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:FHEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:TRIAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:VTHOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:NOTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:HOLOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:DUSKUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:DOGSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:MEWUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:QTUMUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:BANDUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:AGLDUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:TWTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:CLANKERUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:1MBABYDOGEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:METISUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:EDUUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:CTRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:SWARMSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:USTCUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:POLYXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:ZRXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:C98USDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:FOLKSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:GRIFFAINUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:ACHUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:LUMIAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:ARCUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:MAVIAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:CARVUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:MIRAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:DEEPUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:AXLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:BELUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:WETUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:POWERUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:COAIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:JOEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:RECALLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:FIDAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:TURTLEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:XNYUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:TOSHIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:CELRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:ILVUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:CGPTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:SPORTFUNUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:MTLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:CHRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:RONINUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:BASUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:1000CHEEMSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:STEEMUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:ZESTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:WOOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:BRETTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:SLPUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:TAIKOUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:CTSIUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:UMAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:BSVUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:OGUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:AZTECUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:FLUXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}
- BINANCE:1000CATUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:XVSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:PUNDIXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:KNCUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:ARPAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:ASTRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:ASRUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:AWEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:SPELLUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900853362. Please use the websocket for live updates to avoid bans."}
- BINANCE:FIGHTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:BANANAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:ALPINEUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:IOTXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:NEWTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:SANTOSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900733104. Please use the websocket for live updates to avoid bans."}
- BINANCE:FRAXUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:MAVUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899771291. Please use the websocket for live updates to avoid bans."}
- BINANCE:CETUSUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:1000000MOGUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899651290. Please use the websocket for live updates to avoid bans."}
- BINANCE:BNTUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899531174. Please use the websocket for live updates to avoid bans."}
- BINANCE:DIAUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:BROCCOLIF3BUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900011554. Please use the websocket for live updates to avoid bans."}
- BINANCE:ALCHUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795899891292. Please use the websocket for live updates to avoid bans."}
- BINANCE:SFPUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900492333. Please use the websocket for live updates to avoid bans."}
- BINANCE:ETHWUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900613101. Please use the websocket for live updates to avoid bans."}
- BINANCE:CTKUSDT.P: binance 418 I'm a teapot {"code":-1003,"msg":"Way too many requests; IP(redacted) banned until 1795900252076. Please use the websocket for live updates to avoid bans."}

## Caveats

- **Survivorship bias.** All Binance perps is today's list (config/universe/binance_top.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 496 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Spot bars stand in for perpetuals.** Costs: the spot taker fee each side, slippage 2 bps on BTC and ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze can charge them far more).
- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account.
- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that died or were delisted are missing from the past, which flatters longs and hurts shorts.
- **Bars**: 4h bars, 24/7 in UTC; the rule windows count bars.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.crypto` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
