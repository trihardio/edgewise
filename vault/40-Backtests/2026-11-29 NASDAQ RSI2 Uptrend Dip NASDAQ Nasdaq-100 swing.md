---
type: backtest
strategy: "[[NASDAQ RSI2 Uptrend Dip]]"
symbols: [NASDAQ Nasdaq-100]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, us, batch]
source: edgewise
updated: 2026-11-29
---
# 2026-11-29 NASDAQ RSI2 Uptrend Dip NASDAQ Nasdaq-100 swing

**Pooled result: works on 55 of 98 stocks with trades (99 tested); pooled OOS expectancy +0.02R over 1688 trades: positive but below the gates (needs 0.15R and profit factor 1.3)**

Spec `strategies/nasdaq-rsi2-uptrend-dip.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading it exits on the first close in profit) · universe Nasdaq-100, 101 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.0% / sell 0.0% / slippage 2.0 bps · lot 1 · long only · account USD 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 99 / 98 / 55 |
| Positive share of stocks with trades | 56.1% |
| Median OOS expectancy (R) | 0.013 |
| Pooled OOS trades | 1688 |
| Pooled OOS expectancy (R) | 0.021 |
| Pooled OOS win rate | 62.6% |
| Pooled OOS profit factor (in R) | 1.13 |
| Average trade, % of the position (net) | 0.28 |
| Average winner, % of the position (net) | 2.86 |
| Trades reaching the 10% minimum | 2.0% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 2 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 1688 | ✅ |
| min_profit_factor | 1.30 | 1.13 | ❌ |
| max_drawdown_pct | 25 | 28.70 | ❌ |
| min_expectancy_r | 0.15 | 0.02 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.48 | ❌ |
| must_survive_2x_costs | True | 0.03 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USD 10,000 → **10,942** (9.42%), max drawdown -7.6%, 769 trades taken, 919 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| NASDAQ:CEG | 8 | 75.0 | 4.72 | 0.247 |
| NASDAQ:KLAC | 21 | 76.2 | 4.99 | 0.241 |
| NASDAQ:ASML | 8 | 75.0 | 7.41 | 0.221 |
| NASDAQ:TTWO | 21 | 71.4 | 3.21 | 0.177 |
| NASDAQ:NBIS | 9 | 88.9 | 3.59 | 0.173 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| NASDAQ:GEHC | 3 | 33.3 | 0.37 | -0.258 |
| NASDAQ:ARM | 4 | 25.0 | 0.20 | -0.240 |
| NASDAQ:CPRT | 13 | 30.8 | 0.43 | -0.238 |
| NASDAQ:ODFL | 14 | 42.9 | 0.30 | -0.199 |
| NASDAQ:APP | 7 | 42.9 | 0.44 | -0.183 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NASDAQ:AAPL | Apple Inc. | 2239 | 27 | 70.4 | 1.63 | 0.074 | 0.022 | 1.86 | -1.4 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-AAPL__1d` |
| NASDAQ:ABNB | Airbnb | 1498 | 16 | 62.5 | 0.96 | -0.008 | -0.032 | -0.14 | -1.4 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ABNB__1d` |
| NASDAQ:ADBE | Adobe Inc. | 2239 | 2 | 50.0 | 0.64 | -0.086 | -0.045 | -0.11 | -0.6 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ADBE__1d` |
| NASDAQ:ADI | Analog Devices | 2239 | 27 | 70.4 | 2.20 | 0.095 | 0.037 | 2.47 | -1.1 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ADI__1d` |
| NASDAQ:ADP | Automatic Data Processing | 2239 | 21 | 71.4 | 3.96 | 0.172 | -0.069 | 3.42 | -0.9 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ADP__1d` |
| NASDAQ:ADSK | Autodesk | 2239 | 15 | 66.7 | 1.00 | 0.007 | -0.029 | -0.00 | -1.6 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ADSK__1d` |
| NASDAQ:AEP | American Electric Power | 2239 | 25 | 60.0 | 0.88 | -0.019 | -0.083 | -0.49 | -1.9 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-AEP__1d` |
| NASDAQ:ALAB | Astera Labs | 676 | 3 | 33.3 | 0.75 | -0.036 | -0.047 | -0.11 | -0.5 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ALAB__1d` |
| NASDAQ:ALNY | Alnylam Pharmaceuticals | 2239 | 15 | 33.3 | 0.36 | -0.144 | -0.035 | -1.80 | -2.1 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ALNY__1d` |
| NASDAQ:AMAT | Applied Materials | 2239 | 15 | 60.0 | 0.96 | -0.038 | 0.016 | -0.07 | -1.5 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-AMAT__1d` |
| NASDAQ:AMD | Advanced Micro Devices | 2239 | 21 | 71.4 | 1.13 | 0.013 | 0.132 | 0.41 | -1.9 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-AMD__1d` |
| NASDAQ:AMGN | Amgen | 2239 | 25 | 68.0 | 1.94 | 0.090 | -0.112 | 2.00 | -1.1 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-AMGN__1d` |
| NASDAQ:AMZN | Amazon | 2239 | 32 | 68.8 | 1.06 | 0.009 | -0.089 | 0.24 | -1.7 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-AMZN__1d` |
| NASDAQ:APP | AppLovin | 1413 | 7 | 42.9 | 0.44 | -0.183 | 0.362 | -1.20 | -1.9 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-APP__1d` |
| NASDAQ:ARM | Arm Holdings | 805 | 4 | 25.0 | 0.20 | -0.240 | -0.155 | -0.49 | -0.7 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ARM__1d` |
| NASDAQ:ASML | ASML Holding | 2239 | 8 | 75.0 | 7.41 | 0.221 | 0.078 | 1.65 | -0.3 | 5/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ASML__1d` |
| NASDAQ:AVGO | Broadcom | 2239 | 27 | 70.4 | 2.07 | 0.104 | 0.009 | 2.54 | -1.3 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-AVGO__1d` |
| NASDAQ:AXON | Axon Enterprise | 2239 | 22 | 72.7 | 0.86 | -0.025 | 0.027 | -0.67 | -2.6 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-AXON__1d` |
| NASDAQ:BKNG | Booking Holdings | 2239 | 20 | 60.0 | 1.14 | 0.020 | -0.164 | 0.41 | -1.7 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-BKNG__1d` |
| NASDAQ:BKR | Baker Hughes | 2239 | 27 | 55.6 | 0.91 | -0.016 | -0.100 | -0.43 | -2.9 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-BKR__1d` |
| NASDAQ:CCEP | Coca-Cola Europacific Partners | 2239 | 27 | 66.7 | 1.05 | 0.009 | 0.070 | 0.19 | -1.7 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-CCEP__1d` |
| NASDAQ:CDNS | Cadence Design Systems | 2239 | 21 | 66.7 | 0.70 | -0.041 | 0.075 | -0.74 | -1.2 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-CDNS__1d` |
| NASDAQ:CEG | Constellation Energy | 1220 | 8 | 75.0 | 4.72 | 0.247 | 0.096 | 1.26 | -0.4 | 5/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-CEG__1d` |
| NASDAQ:CMCSA | Comcast | 2239 | 4 | 50.0 | 1.34 | 0.041 | 0.111 | 0.16 | -0.8 | 3/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-CMCSA__1d` |
| NASDAQ:COST | Costco | 2239 | 20 | 60.0 | 1.28 | 0.032 | 0.052 | 0.46 | -1.2 | 3/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-COST__1d` |
| NASDAQ:CPRT | Copart | 2239 | 13 | 30.8 | 0.43 | -0.238 | -0.015 | -3.03 | -3.1 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-CPRT__1d` |
| NASDAQ:CRWD | CrowdStrike | 1877 | 19 | 63.2 | 2.21 | 0.103 | 0.020 | 1.73 | -1.2 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-CRWD__1d` |
| NASDAQ:CRWV | CoreWeave | 420 | 2 | 50.0 | 0.12 | -0.273 | -0.123 | -0.44 | -0.5 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-CRWV__1d` |
| NASDAQ:CSCO | Cisco | 2239 | 25 | 60.0 | 0.94 | -0.008 | -0.130 | -0.22 | -1.4 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-CSCO__1d` |
| NASDAQ:CSX | CSX Corporation | 2239 | 21 | 47.6 | 0.53 | -0.095 | -0.001 | -1.98 | -3.0 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-CSX__1d` |
| NASDAQ:CTAS | Cintas | 2239 | 21 | 57.1 | 0.91 | -0.013 | 0.104 | -0.24 | -1.7 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-CTAS__1d` |
| NASDAQ:DASH | DoorDash | 1499 | 10 | 70.0 | 1.19 | 0.050 | 0.001 | 0.38 | -1.8 | 3/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-DASH__1d` |
| NASDAQ:DDOG | Datadog | 1808 | 19 | 68.4 | 1.04 | 0.018 | 0.065 | 0.11 | -1.5 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-DDOG__1d` |
| NASDAQ:DXCM | DexCom | 2239 | 11 | 36.4 | 0.59 | -0.097 | 0.034 | -1.04 | -1.5 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-DXCM__1d` |
| NASDAQ:EXC | Exelon | 2239 | 19 | 57.9 | 0.55 | -0.107 | 0.063 | -2.04 | -3.0 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-EXC__1d` |
| NASDAQ:FANG | Diamondback Energy | 2239 | 20 | 65.0 | 1.79 | 0.102 | 0.020 | 1.80 | -1.3 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-FANG__1d` |
| NASDAQ:FAST | Fastenal | 2239 | 31 | 67.7 | 1.17 | 0.030 | -0.029 | 0.87 | -2.3 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-FAST__1d` |
| NASDAQ:FER | Ferrovial | 2239 | 11 | 54.5 | 1.01 | -0.002 |  | 0.01 | -1.9 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-FER__1d` |
| NASDAQ:FTNT | Fortinet | 2239 | 21 | 66.7 | 1.08 | 0.013 | 0.134 | 0.41 | -3.0 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-FTNT__1d` |
| NASDAQ:GEHC | GE HealthCare | 991 | 3 | 33.3 | 0.37 | -0.258 | 0.003 | -0.76 | -1.2 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-GEHC__1d` |
| NASDAQ:GILD | Gilead Sciences | 2239 | 19 | 63.2 | 1.29 | 0.031 | -0.050 | 0.56 | -1.1 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-GILD__1d` |
| NASDAQ:GOOG | Alphabet Inc. | 2239 | 24 | 66.7 | 1.14 | 0.019 | 0.187 | 0.44 | -1.4 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-GOOG__1d` |
| NASDAQ:GOOGL | Alphabet Inc. | 2239 | 24 | 66.7 | 1.07 | 0.013 | 0.183 | 0.21 | -1.3 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-GOOGL__1d` |
| NASDAQ:HON | Honeywell Technologies | 2239 | 23 | 47.8 | 0.55 | -0.084 | 0.126 | -1.83 | -2.5 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-HON__1d` |
| NASDAQ:IDXX | Idexx Laboratories | 2239 | 16 | 62.5 | 1.90 | 0.171 | 0.051 | 1.91 | -1.0 | 5/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-IDXX__1d` |
| NASDAQ:INTC | Intel | 2239 | 12 | 41.7 | 0.47 | -0.117 | 0.003 | -1.35 | -1.3 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-INTC__1d` |
| NASDAQ:INTU | Intuit | 2239 | 11 | 63.6 | 0.66 | -0.067 | 0.088 | -0.78 | -1.6 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-INTU__1d` |
| NASDAQ:ISRG | Intuitive Surgical | 2239 | 18 | 61.1 | 1.67 | 0.097 | 0.051 | 1.51 | -1.3 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ISRG__1d` |
| NASDAQ:KDP | Keurig Dr Pepper | 2239 | 14 | 64.3 | 0.66 | -0.091 | 0.007 | -1.27 | -2.8 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-KDP__1d` |
| NASDAQ:KLAC | KLA Corporation | 2239 | 21 | 76.2 | 4.99 | 0.241 | 0.038 | 4.87 | -0.9 | 5/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-KLAC__1d` |
| NASDAQ:LIN | Linde plc | 2239 | 27 | 74.1 | 1.57 | 0.076 | 0.082 | 1.46 | -1.6 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-LIN__1d` |
| NASDAQ:LITE | Lumentum | 2239 | 10 | 70.0 | 1.32 | 0.084 | -0.018 | 0.62 | -1.2 | 3/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-LITE__1d` |
| NASDAQ:LRCX | Lam Research | 2239 | 20 | 70.0 | 2.06 | 0.126 | 0.005 | 2.44 | -1.6 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-LRCX__1d` |
| NASDAQ:MAR | Marriott International | 2239 | 28 | 75.0 | 2.43 | 0.143 | 0.079 | 3.80 | -1.4 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MAR__1d` |
| NASDAQ:MCHP | Microchip Technology | 2239 | 21 | 76.2 | 1.74 | 0.092 | 0.081 | 1.85 | -1.7 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MCHP__1d` |
| NASDAQ:MDLZ | Mondelez International | 2239 | 15 | 66.7 | 1.08 | 0.011 | 0.066 | 0.15 | -1.1 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MDLZ__1d` |
| NASDAQ:MELI | Mercado Libre | 2239 | 0 |  |  |  | 0.152 | 0.00 | 0.0 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MELI__1d` |
| NASDAQ:META | Meta Platforms | 2239 | 21 | 57.1 | 0.52 | -0.112 | 0.117 | -1.65 | -2.2 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-META__1d` |
| NASDAQ:MNST | Monster Beverage | 2239 | 18 | 44.4 | 0.50 | -0.129 | 0.016 | -2.31 | -2.6 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MNST__1d` |
| NASDAQ:MPWR | Monolithic Power Systems | 2239 | 10 | 80.0 | 6.49 | 0.152 | 0.012 | 1.18 | -0.3 | 5/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MPWR__1d` |
| NASDAQ:MRNA | Moderna | 2004 | 9 | 55.6 | 2.83 | 0.102 | 0.054 | 0.88 | -0.5 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MRNA__1d` |
| NASDAQ:MRVL | Marvell Technology | 2239 | 18 | 61.1 | 0.99 | -0.006 | 0.077 | -0.04 | -1.8 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MRVL__1d` |
| NASDAQ:MSFT | Microsoft | 2239 | 17 | 52.9 | 0.89 | -0.002 | 0.146 | -0.25 | -2.0 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MSFT__1d` |
| NASDAQ:MSTR | MicroStrategy | 2239 | 19 | 68.4 | 1.41 | 0.030 | -0.003 | 0.69 | -1.0 | 3/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MSTR__1d` |
| NASDAQ:MU | Micron Technology | 2239 | 12 | 58.3 | 0.63 | -0.077 | 0.189 | -0.85 | -1.1 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-MU__1d` |
| NASDAQ:NBIS | Nebius Group | 528 | 9 | 88.9 | 3.59 | 0.173 | 0.391 | 1.09 | -0.8 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-NBIS__1d` |
| NASDAQ:NFLX | Netflix, Inc. | 2239 | 19 | 73.7 | 2.03 | 0.143 | -0.045 | 2.64 | -1.5 | 3/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-NFLX__1d` |
| NASDAQ:NVDA | Nvidia | 2239 | 29 | 75.9 | 2.11 | 0.127 | 0.168 | 3.60 | -1.6 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-NVDA__1d` |
| NASDAQ:NXPI | NXP Semiconductors | 2239 | 15 | 66.7 | 1.17 | 0.016 | 0.120 | 0.29 | -1.9 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-NXPI__1d` |
| NASDAQ:ODFL | Old Dominion Freight Line | 2239 | 14 | 42.9 | 0.30 | -0.199 | 0.124 | -2.58 | -3.3 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ODFL__1d` |
| NASDAQ:ORLY | O'Reilly Automotive | 2239 | 19 | 57.9 | 0.73 | -0.056 | 0.129 | -1.02 | -2.8 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ORLY__1d` |
| NASDAQ:PANW | Palo Alto Networks | 2239 | 21 | 66.7 | 1.24 | 0.031 | -0.009 | 0.57 | -1.3 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-PANW__1d` |
| NASDAQ:PAYX | Paychex | 2239 | 18 | 55.6 | 0.64 | -0.102 | -0.131 | -1.91 | -3.5 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-PAYX__1d` |
| NASDAQ:PCAR | Paccar | 2239 | 16 | 50.0 | 0.42 | -0.138 | 0.175 | -2.16 | -2.9 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-PCAR__1d` |
| NASDAQ:PDD | PDD Holdings | 2097 | 10 | 40.0 | 0.37 | -0.179 | 0.204 | -1.53 | -2.0 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-PDD__1d` |
| NASDAQ:PEP | PepsiCo | 2239 | 14 | 35.7 | 0.52 | -0.111 | -0.018 | -1.51 | -2.6 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-PEP__1d` |
| NASDAQ:PLTR | Palantir Technologies | 1548 | 17 | 58.8 | 1.16 | 0.034 | 0.317 | 0.46 | -1.3 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-PLTR__1d` |
| NASDAQ:PYPL | PayPal | 2239 | 15 | 73.3 | 2.40 | 0.161 | 0.092 | 2.33 | -1.3 | 5/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-PYPL__1d` |
| NASDAQ:QCOM | Qualcomm | 2239 | 13 | 30.8 | 0.37 | -0.093 | 0.073 | -1.15 | -1.3 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-QCOM__1d` |
| NASDAQ:REGN | Regeneron Pharmaceuticals | 2239 | 17 | 41.2 | 1.25 | 0.050 | -0.009 | 0.31 | -1.1 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-REGN__1d` |
| NASDAQ:RKLB | Rocket Lab | 1509 | 11 | 54.5 | 0.56 | -0.127 | 0.108 | -1.27 | -1.6 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-RKLB__1d` |
| NASDAQ:ROP | Roper Technologies | 2239 | 11 | 72.7 | 1.53 | 0.075 | 0.080 | 0.58 | -1.0 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ROP__1d` |
| NASDAQ:ROST | Ross Stores | 2239 | 21 | 38.1 | 0.51 | -0.096 | -0.084 | -1.84 | -2.2 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-ROST__1d` |
| NASDAQ:SBUX | Starbucks | 2239 | 17 | 58.8 | 0.58 | -0.130 | 0.059 | -2.19 | -3.2 | 1/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-SBUX__1d` |
| NASDAQ:SHOP | Shopify | 2239 | 24 | 45.8 | 0.54 | -0.101 | 0.149 | -2.32 | -2.7 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-SHOP__1d` |
| NASDAQ:SNDK | Sandisk | 445 | 8 | 75.0 | 1.39 | 0.050 | 0.342 | 0.33 | -1.1 | 3/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-SNDK__1d` |
| NASDAQ:SNPS | Synopsys | 2239 | 12 | 75.0 | 1.51 | 0.067 | -0.031 | 0.65 | -1.1 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-SNPS__1d` |
| NASDAQ:STX | Seagate Technology | 2239 | 19 | 78.9 | 1.97 | 0.101 | 0.021 | 1.56 | -1.5 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-STX__1d` |
| NASDAQ:TER | Teradyne | 2239 | 17 | 82.4 | 2.16 | 0.133 | 0.025 | 1.86 | -1.2 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-TER__1d` |
| NASDAQ:TMUS | T-Mobile US | 2239 | 14 | 64.3 | 0.93 | -0.004 | 0.106 | -0.16 | -1.7 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-TMUS__1d` |
| NASDAQ:TRI | Thomson Reuters | 2239 | 19 | 73.7 | 3.78 | 0.168 | -0.019 | 3.32 | -1.1 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-TRI__1d` |
| NASDAQ:TSLA | Tesla, Inc. | 2239 | 21 | 61.9 | 1.46 | 0.086 | 0.024 | 1.49 | -1.6 | 4/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-TSLA__1d` |
| NASDAQ:TTWO | Take-Two Interactive | 2239 | 21 | 71.4 | 3.21 | 0.177 | 0.078 | 3.33 | -0.7 | 5/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-TTWO__1d` |
| NASDAQ:TXN | Texas Instruments | 2239 | 20 | 60.0 | 0.49 | -0.119 | 0.147 | -2.32 | -4.3 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-TXN__1d` |
| NASDAQ:VRTX | Vertex Pharmaceuticals | 2239 | 21 | 57.1 | 3.06 | 0.164 | 0.151 | 2.89 | -0.6 | 5/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-VRTX__1d` |
| NASDAQ:WDAY | Workday, Inc. | 2239 | 12 | 58.3 | 2.14 | 0.064 | -0.082 | 0.73 | -0.6 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-WDAY__1d` |
| NASDAQ:WDC | Western Digital | 2239 | 14 | 71.4 | 0.81 | -0.031 | 0.033 | -0.54 | -2.5 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-WDC__1d` |
| NASDAQ:WMT | Walmart | 2239 | 26 | 69.2 | 2.04 | 0.069 | -0.027 | 1.74 | -1.0 | 2/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-WMT__1d` |
| NASDAQ:XEL | Xcel Energy | 2239 | 22 | 72.7 | 2.00 | 0.123 | -0.062 | 2.68 | -1.5 | 3/6 | iterate | `batch.3d24bbd57607.nasdaq-rsi2-uptrend-dip__NASDAQ-XEL__1d` |

## Not tested

- NASDAQ:HONA: only 116 1d bars since 2018-01-01 (need at least 200)
- NASDAQ:SPCX: only 117 1d bars since 2018-01-01 (need at least 200)

## Caveats

- **Survivorship bias.** Nasdaq-100 is today's list (config/universe/ndx100.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 101 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Costs are thin.** `config/markets.yaml` charges no US commission (a placeholder; most US brokers charge none, the small SEC/FINRA sell fees are not charged) and 2 bps slippage per fill.
- **Long only**: shorts are removed because borrow fees and short availability are not modelled. The rule windows run unchanged on 1d bars (they count bars, not days).
- **Regular hours only**: Yahoo's hourly US bars skip pre- and post-market, so overnight gaps open the day.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.us` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
