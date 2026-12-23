---
type: backtest
strategy: "[[Crypto Delisting Notice Short]]"
symbols: [BINANCE Binance delisting notices, dead coins included]
timeframe: 1h
period: 2022-03-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, crypto, batch]
source: edgewise
updated: 2026-12-22
---
# 2026-12-22 Crypto Delisting Notice Short BINANCE Binance delisting notices, dead coins included intraday

**Pooled result: works on 31 of 101 coins with trades (131 tested); pooled OOS expectancy +1.27R over 112 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/crypto-delisting-notice-short.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 days (coins trade every day)); from 5 days it exits on the first close in profit) · universe Binance delisting notices, dead coins included, 131 coins · data from 2022-03-01 (the exchange public candles, funding charged) · costs: buy 0.05% / sell 0.05% / slippage 10.0 bps · lot 0 · long and short · account USDT 10,000 · out-of-sample = every trade entered from 2025-01-01.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 131 / 101 / 31 |
| Positive share of stocks with trades | 30.7% |
| Median OOS expectancy (R) | -1.042 |
| Pooled OOS trades | 112 |
| Pooled OOS expectancy (R) | 1.270 |
| Pooled OOS win rate | 30.4% |
| Pooled OOS profit factor (in R) | 2.75 |
| Average trade, % of the position (net) | 5.98 |
| Average winner, % of the position (net) | 30.70 |
| Trades reaching the 3% minimum | 29.5% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: forward-test**, 6 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 112 | ✅ |
| min_profit_factor | 1.30 | 2.75 | ✅ |
| max_drawdown_pct | 25 | 7.30 | ✅ |
| min_expectancy_r | 0.15 | 1.27 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.60 | ✅ |
| must_survive_2x_costs | True | 1.21 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USDT 10,000 → **27,502** (175.02%), max drawdown -7.9%, 95 trades taken, 17 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BINANCE:1000000BOBUSDT.P | BOB | 13574 | 1 | 0.0 | 0.00 | -1.099 |  | -0.55 | -4.2 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-1000000BOBUSDT.P__1h` |
| BINANCE:1000XUSDT.P | X | 18466 | 1 | 0.0 | 0.00 | -1.079 |  | -0.54 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-1000XUSDT.P__1h` |
| BINANCE:42USDT.P | 42 | 10116 | 1 | 0.0 | 0.00 | -1.043 |  | -0.52 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-42USDT.P__1h` |
| BINANCE:A2ZUSDT.P | A2Z | 12254 | 1 | 0.0 | 0.00 | -1.051 |  | -0.53 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-A2ZUSDT.P__1h` |
| BINANCE:ACXUSDT.P | ACX | 17911 | 1 | 0.0 | 0.00 | -1.140 |  | -0.57 | -0.6 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-ACXUSDT.P__1h` |
| BINANCE:AIAUSDT.P | AIA | 8075 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-AIAUSDT.P__1h` |
| BINANCE:AIUSDT.P | AI | 25906 | 1 | 0.0 | 0.00 | -1.082 |  | -0.54 | -0.9 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-AIUSDT.P__1h` |
| BINANCE:ALPACAUSDT.P | ALPACA | 20460 | 1 | 0.0 | 0.00 | -1.028 |  | -0.51 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-ALPACAUSDT.P__1h` |
| BINANCE:ALPHAUSDT.P | ALPHA | 42190 | 2 | 0.0 | 0.00 | -1.066 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-ALPHAUSDT.P__1h` |
| BINANCE:AMBUSDT.P | AMB | 32722 | 1 | 100.0 |  | 4.764 |  | 2.38 | -0.6 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-AMBUSDT.P__1h` |
| BINANCE:ANTUSDT.P | ANT | 852 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-ANTUSDT.P__1h` |
| BINANCE:ATAUSDT.P | ATA | 42190 | 1 | 0.0 | 0.00 | -1.063 |  | -0.53 | -2.6 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-ATAUSDT.P__1h` |
| BINANCE:B3USDT.P | B3 | 16259 | 1 | 0.0 | 0.00 | -1.066 |  | -0.53 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-B3USDT.P__1h` |
| BINANCE:BADGERUSDT.P | BADGER | 27346 | 1 | 100.0 |  | 1.673 |  | 0.84 | -1.1 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-BADGERUSDT.P__1h` |
| BINANCE:BAKEUSDT.P | BAKE | 42190 | 2 | 100.0 |  | 7.850 |  | 7.92 | -1.4 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-BAKEUSDT.P__1h` |
| BINANCE:BALUSDT.P | BAL | 42190 | 1 | 0.0 | 0.00 | -1.029 |  | -0.51 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-BALUSDT.P__1h` |
| BINANCE:BIDUSDT.P | BID | 15421 | 1 | 100.0 |  | 15.174 |  | 7.59 | -1.2 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-BIDUSDT.P__1h` |
| BINANCE:BLZUSDT.P | BLZ | 42190 | 0 |  |  |  | 6.463 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-BLZUSDT.P__1h` |
| BINANCE:BOBUSDT.P | BOB | 9516 | 1 | 0.0 | 0.00 | -1.074 |  | -0.54 | -1.1 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-BOBUSDT.P__1h` |
| BINANCE:BONDUSDT.P | BOND | 27944 | 0 |  |  |  | 1.914 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-BONDUSDT.P__1h` |
| BINANCE:BSWUSDT.P | BSW | 20128 | 2 | 0.0 | 0.00 | -1.048 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-BSWUSDT.P__1h` |
| BINANCE:CHESSUSDT.P | CHESS | 20295 | 1 | 0.0 | 0.00 | -1.050 |  | -0.52 | -2.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-CHESSUSDT.P__1h` |
| BINANCE:COMBOUSDT.P | COMBO | 31186 | 1 | 100.0 |  | 6.069 |  | 3.03 | -0.4 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-COMBOUSDT.P__1h` |
| BINANCE:COMMONUSDT.P | COMMON | 10114 | 1 | 100.0 |  | 11.558 |  | 5.78 | -0.8 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-COMMONUSDT.P__1h` |
| BINANCE:COSUSDT.P | COS | 19521 | 1 | 100.0 |  | 3.537 |  | 1.77 | -0.8 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-COSUSDT.P__1h` |
| BINANCE:CTKUSDT.P | CTK | 14436 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-CTKUSDT.P__1h` |
| BINANCE:CUDISUSDT.P | CUDIS | 11747 | 1 | 0.0 | 0.00 | -1.102 |  | -0.55 | -4.7 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-CUDISUSDT.P__1h` |
| BINANCE:CVCUSDT.P | CVC | 14054 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-CVCUSDT.P__1h` |
| BINANCE:CVXUSDT.P | CVX | 12419 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-CVXUSDT.P__1h` |
| BINANCE:DAMUSDT.P | DAM | 11794 | 1 | 0.0 | 0.00 | -1.069 |  | -0.53 | -3.6 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-DAMUSDT.P__1h` |
| BINANCE:DEGENUSDT.P | DEGEN | 18419 | 1 | 0.0 | 0.00 | -1.068 |  | -0.53 | -0.9 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-DEGENUSDT.P__1h` |
| BINANCE:DEGOUSDT.P | DEGO | 17745 | 1 | 100.0 |  | 9.784 |  | 4.89 | -1.7 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-DEGOUSDT.P__1h` |
| BINANCE:DENTUSDT.P | DENT | 42190 | 1 | 100.0 |  | 11.319 |  | 5.66 | -0.8 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-DENTUSDT.P__1h` |
| BINANCE:DFUSDT.P | DF | 17339 | 1 | 0.0 | 0.00 | -1.047 |  | -0.52 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-DFUSDT.P__1h` |
| BINANCE:DGBUSDT.P | DGB | 42190 | 0 |  |  |  | -1.088 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-DGBUSDT.P__1h` |
| BINANCE:DMCUSDT.P | DMC | 13113 | 1 | 100.0 |  | 8.795 |  | 4.40 | -1.9 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-DMCUSDT.P__1h` |
| BINANCE:DUSDT.P | D | 17100 | 1 | 0.0 | 0.00 | -1.050 |  | -0.52 | -2.8 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-DUSDT.P__1h` |
| BINANCE:EPICUSDT.P | EPIC | 15590 | 1 | 100.0 |  | 7.911 |  | 3.96 | -3.8 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-EPICUSDT.P__1h` |
| BINANCE:EPTUSDT.P | EPT | 14649 | 1 | 0.0 | 0.00 | -1.050 |  | -0.53 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-EPTUSDT.P__1h` |
| BINANCE:FIOUSDT.P | FIO | 19763 | 1 | 100.0 |  | 6.996 |  | 3.50 | -1.6 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-FIOUSDT.P__1h` |
| BINANCE:FISUSDT.P | FIS | 14559 | 2 | 50.0 | 3.89 | 1.581 |  | 1.57 | -2.7 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-FISUSDT.P__1h` |
| BINANCE:FLMUSDT.P | FLM | 42190 | 2 | 50.0 | 8.18 | 3.903 |  | 3.88 | -1.6 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-FLMUSDT.P__1h` |
| BINANCE:FORTHUSDT.P | FORTH | 14966 | 1 | 0.0 | 0.00 | -1.118 |  | -0.56 | -0.6 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-FORTHUSDT.P__1h` |
| BINANCE:FTTUSDT.P | FTT | 41107 | 0 |  |  |  | 0.567 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-FTTUSDT.P__1h` |
| BINANCE:FUNUSDT.P | FUN | 15158 | 1 | 100.0 |  | 6.395 |  | 3.20 | -0.9 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-FUNUSDT.P__1h` |
| BINANCE:GHSTUSDT.P | GHST | 19689 | 1 | 0.0 | 0.00 | -1.037 |  | -0.52 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-GHSTUSDT.P__1h` |
| BINANCE:GLMRUSDT.P | GLMR | 28413 | 0 |  |  |  | -1.078 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-GLMRUSDT.P__1h` |
| BINANCE:GUAUSDT.P | GUA | 8796 | 1 | 100.0 |  | 11.324 |  | 5.66 | -0.6 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-GUAUSDT.P__1h` |
| BINANCE:HEIUSDT.P | HEI | 16261 | 1 | 0.0 | 0.00 | -1.063 |  | -0.53 | -1.2 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-HEIUSDT.P__1h` |
| BINANCE:HFTUSDT.P | HFT | 32554 | 1 | 0.0 | 0.00 | -1.063 |  | -0.53 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-HFTUSDT.P__1h` |
| BINANCE:HIFIUSDT.P | HIFI | 28640 | 2 | 100.0 |  | 4.951 |  | 4.96 | -3.0 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-HIFIUSDT.P__1h` |
| BINANCE:HIGHUSDT.P | HIGH | 33956 | 1 | 0.0 | 0.00 | -1.034 |  | -0.52 | -1.7 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-HIGHUSDT.P__1h` |
| BINANCE:HIPPOUSDT.P | HIPPO | 18466 | 1 | 0.0 | 0.00 | -1.067 |  | -0.53 | -2.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-HIPPOUSDT.P__1h` |
| BINANCE:HOOKUSDT.P | HOOK | 34315 | 1 | 100.0 |  | 2.864 |  | 1.43 | -1.2 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-HOOKUSDT.P__1h` |
| BINANCE:ICPUSDT.P | ICP | 37148 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-ICPUSDT.P__1h` |
| BINANCE:ICXUSDT.P | ICX | 42190 | 1 | 0.0 | 0.00 | -1.076 |  | -0.54 | -0.7 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-ICXUSDT.P__1h` |
| BINANCE:IDEXUSDT.P | IDEX | 31906 | 0 |  |  |  | -1.045 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-IDEXUSDT.P__1h` |
| BINANCE:IRUSDT.P | IR | 8796 | 1 | 100.0 |  | 3.035 |  | 1.52 | -0.2 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-IRUSDT.P__1h` |
| BINANCE:KDAUSDT.P | KDA | 19809 | 2 | 100.0 |  | 4.131 |  | 4.17 | -1.4 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-KDAUSDT.P__1h` |
| BINANCE:KEYUSDT.P | KEY | 31402 | 0 |  |  |  | 1.747 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-KEYUSDT.P__1h` |
| BINANCE:LEVERUSDT.P | LEVER | 32722 | 2 | 0.0 | 0.00 | -1.068 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-LEVERUSDT.P__1h` |
| BINANCE:LINAUSDT.P | LINA | 42190 | 1 | 0.0 | 0.00 | -1.038 |  | -0.52 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-LINAUSDT.P__1h` |
| BINANCE:LOOMUSDT.P | LOOM | 28040 | 0 |  |  |  | -1.070 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-LOOMUSDT.P__1h` |
| BINANCE:LRCUSDT.P | LRC | 42190 | 1 | 0.0 | 0.00 | -1.111 |  | -0.56 | -0.6 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-LRCUSDT.P__1h` |
| BINANCE:LYNUSDT.P | LYN | 10623 | 1 | 0.0 | 0.00 | -1.025 |  | -0.51 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-LYNUSDT.P__1h` |
| BINANCE:MAVIAUSDT.P | MAVIA | 15269 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-MAVIAUSDT.P__1h` |
| BINANCE:MBOXUSDT.P | MBOX | 20317 | 1 | 0.0 | 0.00 | -1.028 |  | -0.51 | -1.1 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-MBOXUSDT.P__1h` |
| BINANCE:MDTUSDT.P | MDT | 1501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-MDTUSDT.P__1h` |
| BINANCE:MEMEFIUSDT.P | MEMEFI | 14559 | 1 | 0.0 | 0.00 | -1.081 |  | -0.54 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-MEMEFIUSDT.P__1h` |
| BINANCE:MILKUSDT.P | MILK | 14289 | 1 | 100.0 |  | 5.596 |  | 2.80 | -0.3 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-MILKUSDT.P__1h` |
| BINANCE:MITOUSDT.P | MITO | 11550 | 1 | 100.0 |  | 5.664 |  | 2.83 | -2.0 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-MITOUSDT.P__1h` |
| BINANCE:MLNUSDT.P | MLN | 15158 | 1 | 0.0 | 0.00 | -1.064 |  | -0.53 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-MLNUSDT.P__1h` |
| BINANCE:MOVRUSDT.P | MOVR | 26218 | 1 | 0.0 | 0.00 | -1.065 |  | -0.53 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-MOVRUSDT.P__1h` |
| BINANCE:MYROUSDT.P | MYRO | 24542 | 1 | 0.0 | 0.00 | -1.070 |  | -0.53 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-MYROUSDT.P__1h` |
| BINANCE:NEIROETHUSDT.P | NEIROETH | 20096 | 1 | 100.0 |  | 7.826 |  | 3.91 | -0.7 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-NEIROETHUSDT.P__1h` |
| BINANCE:NFPUSDT.P | NFP | 26193 | 1 | 0.0 | 0.00 | -1.029 |  | -0.51 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-NFPUSDT.P__1h` |
| BINANCE:NKNUSDT.P | NKN | 42190 | 1 | 0.0 | 0.00 | -1.032 |  | -0.52 | -0.6 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-NKNUSDT.P__1h` |
| BINANCE:NTRNUSDT.P | NTRN | 27226 | 1 | 0.0 | 0.00 | -1.046 |  | -0.52 | -1.7 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-NTRNUSDT.P__1h` |
| BINANCE:NULSUSDT.P | NULS | 20366 | 1 | 0.0 | 0.00 | -1.025 |  | -0.51 | -1.6 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-NULSUSDT.P__1h` |
| BINANCE:OBOLUSDT.P | OBOL | 14268 | 1 | 100.0 |  | 4.120 |  | 2.06 | -0.8 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-OBOLUSDT.P__1h` |
| BINANCE:OLUSDT.P | OL | 13091 | 1 | 0.0 | 0.00 | -1.071 |  | -0.54 | -2.1 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-OLUSDT.P__1h` |
| BINANCE:OMGUSDT.P | OMG | 42190 | 0 |  |  |  | 4.261 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-OMGUSDT.P__1h` |
| BINANCE:ORBSUSDT.P | ORBS | 27904 | 0 |  |  |  | -1.085 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-ORBSUSDT.P__1h` |
| BINANCE:OXTUSDT.P | OXT | 29506 | 1 | 0.0 | 0.00 | -1.095 |  | -0.55 | -2.9 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-OXTUSDT.P__1h` |
| BINANCE:PERPUSDT.P | PERP | 33298 | 2 | 50.0 | 3.81 | 1.529 |  | 1.52 | -0.8 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-PERPUSDT.P__1h` |
| BINANCE:PHBUSDT.P | PHB | 33728 | 1 | 100.0 |  | 3.789 |  | 1.89 | -1.7 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-PHBUSDT.P__1h` |
| BINANCE:PNUTUSDT.P | PNUT | 18514 | 1 | 100.0 |  | 17.373 |  | 8.69 | -1.2 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-PNUTUSDT.P__1h` |
| BINANCE:PONKEUSDT.P | PONKE | 18682 | 1 | 0.0 | 0.00 | -1.066 |  | -0.53 | -1.1 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-PONKEUSDT.P__1h` |
| BINANCE:PORT3USDT.P | PORT3 | 13598 | 1 | 0.0 | 0.00 | -0.008 |  | -0.00 | -0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-PORT3USDT.P__1h` |
| BINANCE:PROMPTUSDT.P | PROMPT | 14896 | 1 | 0.0 | 0.00 | -1.068 |  | -0.53 | -0.7 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-PROMPTUSDT.P__1h` |
| BINANCE:PTBUSDT.P | PTB | 11410 | 1 | 0.0 | 0.00 | -1.065 |  | -0.53 | -2.6 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-PTBUSDT.P__1h` |
| BINANCE:PUFFERUSDT.P | PUFFER | 13598 | 1 | 0.0 | 0.00 | -1.027 |  | -0.51 | -0.8 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-PUFFERUSDT.P__1h` |
| BINANCE:PUMPBTCUSDT.P | PUMPBTC | 13380 | 1 | 0.0 | 0.00 | -1.077 |  | -0.54 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-PUMPBTCUSDT.P__1h` |
| BINANCE:QUICKUSDT.P | QUICK | 20105 | 1 | 0.0 | 0.00 | -1.079 |  | -0.54 | -1.9 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-QUICKUSDT.P__1h` |
| BINANCE:RADUSDT.P | RAD | 31738 | 0 |  |  |  | -1.103 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-RADUSDT.P__1h` |
| BINANCE:RAYUSDT.P | RAY | 42190 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-RAYUSDT.P__1h` |
| BINANCE:RDNTUSDT.P | RDNT | 32578 | 1 | 0.0 | 0.00 | -1.140 |  | -0.57 | -3.7 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-RDNTUSDT.P__1h` |
| BINANCE:REEFUSDT.P | REEF | 42190 | 1 | 0.0 | 0.00 | -1.062 | -1.061 | -0.53 | -0.6 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-REEFUSDT.P__1h` |
| BINANCE:REIUSDT.P | REI | 19595 | 2 | 50.0 | 2.58 | 0.841 |  | 0.83 | -1.4 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-REIUSDT.P__1h` |
| BINANCE:RENUSDT.P | REN | 42190 | 0 |  |  |  | -1.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-RENUSDT.P__1h` |
| BINANCE:RLSUSDT.P | RLS | 9252 | 1 | 0.0 | 0.00 | -1.043 |  | -0.52 | -3.2 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-RLSUSDT.P__1h` |
| BINANCE:RVVUSDT.P | RVV | 10329 | 1 | 100.0 |  | 6.264 |  | 3.13 | -1.0 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-RVVUSDT.P__1h` |
| BINANCE:SCRTUSDT.P | SCRT | 18275 | 1 | 0.0 | 0.00 | -1.038 |  | -0.52 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-SCRTUSDT.P__1h` |
| BINANCE:SCUSDT.P | SC | 42190 | 0 |  |  |  | 13.230 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-SCUSDT.P__1h` |
| BINANCE:SKATEUSDT.P | SKATE | 13476 | 1 | 0.0 | 0.00 | -1.038 |  | -0.52 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-SKATEUSDT.P__1h` |
| BINANCE:SLPUSDT.P | SLP | 12419 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-SLPUSDT.P__1h` |
| BINANCE:SNTUSDT.P | SNT | 27514 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-SNTUSDT.P__1h` |
| BINANCE:STMXUSDT.P | STMX | 42190 | 1 | 0.0 | 0.00 | -1.059 |  | -0.53 | -1.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-STMXUSDT.P__1h` |
| BINANCE:STORJUSDT.P | STORJ | 42190 | 1 | 0.0 | 0.00 | -1.078 |  | -0.54 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-STORJUSDT.P__1h` |
| BINANCE:STPTUSDT.P | STPT | 27872 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-STPTUSDT.P__1h` |
| BINANCE:SWELLUSDT.P | SWELL | 18582 | 1 | 0.0 | 0.00 | -1.077 |  | -0.54 | -1.8 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-SWELLUSDT.P__1h` |
| BINANCE:SYSUSDT.P | SYS | 20530 | 1 | 0.0 | 0.00 | -1.049 |  | -0.52 | -2.1 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-SYSUSDT.P__1h` |
| BINANCE:TANSSIUSDT.P | TANSSI | 12755 | 1 | 0.0 | 0.00 | -1.050 |  | -0.52 | -3.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-TANSSIUSDT.P__1h` |
| BINANCE:TLMUSDT.P | TLM | 32722 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-TLMUSDT.P__1h` |
| BINANCE:TOKENUSDT.P | TOKEN | 27487 | 1 | 100.0 |  | 0.263 |  | 0.13 | -2.0 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-TOKENUSDT.P__1h` |
| BINANCE:TROYUSDT.P | TROY | 18777 | 1 | 0.0 | 0.00 | -1.030 |  | -0.52 | -2.2 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-TROYUSDT.P__1h` |
| BINANCE:TRUUSDT.P | TRU | 33274 | 1 | 100.0 |  | 7.802 |  | 3.90 | -0.7 | 4/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-TRUUSDT.P__1h` |
| BINANCE:UNFIUSDT.P | UNFI | 42190 | 0 |  |  |  | -1.061 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-UNFIUSDT.P__1h` |
| BINANCE:UXLINKUSDT.P | UXLINK | 19879 | 1 | 0.0 | 0.00 | -1.008 |  | -0.50 | -0.7 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-UXLINKUSDT.P__1h` |
| BINANCE:VANRYUSDT.P | VANRY | 24341 | 1 | 0.0 | 0.00 | -1.073 |  | -0.54 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-VANRYUSDT.P__1h` |
| BINANCE:VICUSDT.P | VIC | 15605 | 1 | 0.0 | 0.00 | -1.121 |  | -0.56 | -0.6 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-VICUSDT.P__1h` |
| BINANCE:VIDTUSDT.P | VIDT | 20437 | 1 | 0.0 | 0.00 | -1.024 |  | -0.51 | -1.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-VIDTUSDT.P__1h` |
| BINANCE:VINEUSDT.P | VINE | 16740 | 1 | 0.0 | 0.00 | -0.760 |  | -0.38 | -1.8 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-VINEUSDT.P__1h` |
| BINANCE:VOXELUSDT.P | VOXEL | 20508 | 2 | 0.0 | 0.00 | -1.063 |  | -1.06 | -1.9 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-VOXELUSDT.P__1h` |
| BINANCE:WAVESUSDT.P | WAVES | 42190 | 0 |  |  |  | 10.327 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-WAVESUSDT.P__1h` |
| BINANCE:XCNUSDT.P | XCN | 14887 | 1 | 0.0 | 0.00 | -1.042 |  | -0.52 | -0.5 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-XCNUSDT.P__1h` |
| BINANCE:XEMUSDT.P | XEM | 42190 | 0 |  |  |  | 3.895 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-XEMUSDT.P__1h` |
| BINANCE:XMRUSDT.P | XMR | 42190 | 0 |  |  |  | 10.170 | 0.00 | 0.0 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-XMRUSDT.P__1h` |
| BINANCE:YALAUSDT.P | YALA | 12054 | 1 | 0.0 | 0.00 | -1.039 |  | -0.52 | -2.1 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-YALAUSDT.P__1h` |
| BINANCE:ZKJUSDT.P | ZKJ | 14125 | 1 | 0.0 | 0.00 | -1.053 |  | -0.53 | -0.9 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-ZKJUSDT.P__1h` |
| BINANCE:ZRCUSDT.P | ZRC | 12277 | 1 | 0.0 | 0.00 | -1.087 |  | -0.54 | -1.3 | 1/6 | iterate | `batch.5411575d97dd.crypto-delisting-notice-short__BINANCE-ZRCUSDT.P__1h` |

## Caveats

- **Survivorship bias.** Binance delisting notices, dead coins included is today's list (config/universe/binance_top.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 131 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Spot bars stand in for perpetuals.** Costs: the tested symbol's taker fee each side (spot, or the perp fee for `.P`), slippage 2 bps on BTC and ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze can charge them far more).
- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account.
- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that died or were delisted are missing from the past, which flatters longs and hurts shorts.
- **Bars**: 1h bars, 24/7 in UTC; the rule windows count bars.
- **Filter: none.** Every bar of every stock could trade, junk included.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
