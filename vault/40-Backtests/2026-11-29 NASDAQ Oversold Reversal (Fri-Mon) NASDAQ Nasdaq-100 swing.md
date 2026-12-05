---
type: backtest
strategy: "[[NASDAQ Oversold Reversal (Fri/Mon)]]"
symbols: [NASDAQ Nasdaq-100]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, us, batch]
source: edgewise
updated: 2026-11-29
---
# 2026-11-29 NASDAQ Oversold Reversal (Fri-Mon) NASDAQ Nasdaq-100 swing

**Pooled result: works on 54 of 71 stocks with trades (99 tested); pooled OOS expectancy +0.17R over 139 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/nasdaq-oversold-reversal.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading it exits on the first close in profit) · universe Nasdaq-100, 101 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.0% / sell 0.0% / slippage 2.0 bps · lot 1 · long only · account USD 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 99 / 71 / 54 |
| Positive share of stocks with trades | 76.1% |
| Median OOS expectancy (R) | 0.262 |
| Pooled OOS trades | 139 |
| Pooled OOS expectancy (R) | 0.167 |
| Pooled OOS win rate | 71.9% |
| Pooled OOS profit factor (in R) | 2.54 |
| Average trade, % of the position (net) | 2.95 |
| Average winner, % of the position (net) | 7.43 |
| Trades reaching the 10% minimum | 16.5% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: forward-test**, 6 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 139 | ✅ |
| min_profit_factor | 1.30 | 2.54 | ✅ |
| max_drawdown_pct | 25 | 3.40 | ✅ |
| min_expectancy_r | 0.15 | 0.17 | ✅ |
| min_oos_to_is_ratio | 0.50 | 1.72 | ✅ |
| must_survive_2x_costs | True | 0.12 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USD 10,000 → **11,072** (10.72%), max drawdown -2.8%, 105 trades taken, 34 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| NASDAQ:TRI | 3 | 100.0 |  | 0.353 |
| NASDAQ:ISRG | 4 | 100.0 |  | 0.302 |
| NASDAQ:ROP | 3 | 100.0 |  | 0.262 |
| NASDAQ:SHOP | 3 | 100.0 |  | 0.228 |
| NASDAQ:HON | 4 | 75.0 | 4.07 | 0.191 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| NASDAQ:DDOG | 3 | 33.3 | 0.45 | -0.167 |
| NASDAQ:LRCX | 4 | 50.0 | 0.72 | -0.057 |
| NASDAQ:ADBE | 4 | 25.0 | 0.50 | -0.049 |
| NASDAQ:PYPL | 5 | 40.0 | 0.95 | -0.006 |
| NASDAQ:ALNY | 4 | 75.0 | 1.64 | -0.001 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NASDAQ:AAPL | Apple Inc. | 2239 | 1 | 100.0 |  | 0.599 | 0.421 | 0.46 | -0.2 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-AAPL__1d` |
| NASDAQ:ABNB | Airbnb | 1498 | 2 | 100.0 |  | 0.439 | 0.118 | 0.83 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ABNB__1d` |
| NASDAQ:ADBE | Adobe Inc. | 2239 | 4 | 25.0 | 0.50 | -0.049 | 0.214 | -0.26 | -0.8 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ADBE__1d` |
| NASDAQ:ADI | Analog Devices | 2239 | 2 | 50.0 | 1.18 | 0.094 | 0.092 | 0.07 | -0.7 | 3/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ADI__1d` |
| NASDAQ:ADP | Automatic Data Processing | 2239 | 2 | 100.0 |  | 0.384 | 0.231 | 0.65 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ADP__1d` |
| NASDAQ:ADSK | Autodesk | 2239 | 2 | 100.0 |  | 0.342 | 0.111 | 0.61 | -0.2 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ADSK__1d` |
| NASDAQ:AEP | American Electric Power | 2239 | 1 | 100.0 |  | 0.395 | 0.134 | 0.38 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-AEP__1d` |
| NASDAQ:ALAB | Astera Labs | 676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ALAB__1d` |
| NASDAQ:ALNY | Alnylam Pharmaceuticals | 2239 | 4 | 75.0 | 1.64 | -0.001 | 0.107 | 0.21 | -0.7 | 3/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ALNY__1d` |
| NASDAQ:AMAT | Applied Materials | 2239 | 2 | 50.0 | 0.24 | -0.406 | -0.112 | -0.62 | -1.1 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-AMAT__1d` |
| NASDAQ:AMD | Advanced Micro Devices | 2239 | 0 |  |  |  | 0.103 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-AMD__1d` |
| NASDAQ:AMGN | Amgen | 2239 | 2 | 100.0 |  | 0.265 | 0.393 | 0.31 | -0.4 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-AMGN__1d` |
| NASDAQ:AMZN | Amazon | 2239 | 1 | 100.0 |  | 0.598 | 0.616 | 0.47 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-AMZN__1d` |
| NASDAQ:APP | AppLovin | 1413 | 0 |  |  |  | 0.150 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-APP__1d` |
| NASDAQ:ARM | Arm Holdings | 805 | 1 | 0.0 | 0.00 | -1.000 |  | -0.87 | -0.9 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ARM__1d` |
| NASDAQ:ASML | ASML Holding | 2239 | 0 |  |  |  | 0.490 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ASML__1d` |
| NASDAQ:AVGO | Broadcom | 2239 | 1 | 100.0 |  | 0.462 | 0.509 | 0.37 | -0.0 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-AVGO__1d` |
| NASDAQ:AXON | Axon Enterprise | 2239 | 0 |  |  |  | 0.128 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-AXON__1d` |
| NASDAQ:BKNG | Booking Holdings | 2239 | 1 | 100.0 |  | 0.336 | 0.364 | 0.23 | -0.3 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-BKNG__1d` |
| NASDAQ:BKR | Baker Hughes | 2239 | 1 | 100.0 |  | 0.205 | 0.197 | 0.19 | -0.4 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-BKR__1d` |
| NASDAQ:CCEP | Coca-Cola Europacific Partners | 2239 | 0 |  |  |  | -0.366 | 0.00 | 0.0 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-CCEP__1d` |
| NASDAQ:CDNS | Cadence Design Systems | 2239 | 1 | 100.0 |  | 0.612 | -0.092 | 0.46 | -0.1 | 4/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-CDNS__1d` |
| NASDAQ:CEG | Constellation Energy | 1220 | 1 | 100.0 |  | 0.599 |  | 0.42 | -0.1 | 4/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-CEG__1d` |
| NASDAQ:CMCSA | Comcast | 2239 | 2 | 50.0 | 0.67 | -0.047 | 0.111 | -0.09 | -0.7 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-CMCSA__1d` |
| NASDAQ:COST | Costco | 2239 | 1 | 100.0 |  | 0.135 | -1.001 | 0.11 | -0.2 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-COST__1d` |
| NASDAQ:CPRT | Copart | 2239 | 2 | 50.0 | 0.74 | -0.074 | 0.515 | -0.15 | -0.8 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-CPRT__1d` |
| NASDAQ:CRWD | CrowdStrike | 1877 | 0 |  |  |  | 0.176 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-CRWD__1d` |
| NASDAQ:CRWV | CoreWeave | 420 | 1 | 0.0 | 0.00 | -0.219 |  | -0.21 | -0.3 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-CRWV__1d` |
| NASDAQ:CSCO | Cisco | 2239 | 2 | 100.0 |  | 0.723 | -0.257 | 1.44 | -0.2 | 4/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-CSCO__1d` |
| NASDAQ:CSX | CSX Corporation | 2239 | 0 |  |  |  | -0.270 | 0.00 | 0.0 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-CSX__1d` |
| NASDAQ:CTAS | Cintas | 2239 | 1 | 100.0 |  | 0.305 | 0.200 | 0.26 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-CTAS__1d` |
| NASDAQ:DASH | DoorDash | 1499 | 2 | 50.0 | 0.59 | -0.201 | 0.032 | -0.39 | -1.0 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-DASH__1d` |
| NASDAQ:DDOG | Datadog | 1808 | 3 | 33.3 | 0.45 | -0.167 | -0.010 | -0.42 | -0.6 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-DDOG__1d` |
| NASDAQ:DXCM | DexCom | 2239 | 4 | 75.0 | 3.95 | 0.128 | -0.124 | 0.42 | -0.9 | 3/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-DXCM__1d` |
| NASDAQ:EXC | Exelon | 2239 | 2 | 50.0 | 20.68 | 0.108 | 0.216 | 0.21 | -0.3 | 3/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-EXC__1d` |
| NASDAQ:FANG | Diamondback Energy | 2239 | 2 | 100.0 |  | 0.471 | 0.479 | 0.86 | -0.3 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-FANG__1d` |
| NASDAQ:FAST | Fastenal | 2239 | 2 | 50.0 | 4.73 | 0.400 | 0.277 | 0.78 | -0.6 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-FAST__1d` |
| NASDAQ:FER | Ferrovial | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-FER__1d` |
| NASDAQ:FTNT | Fortinet | 2239 | 3 | 100.0 |  | 0.174 | 0.114 | 0.49 | -0.2 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-FTNT__1d` |
| NASDAQ:GEHC | GE HealthCare | 991 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-GEHC__1d` |
| NASDAQ:GILD | Gilead Sciences | 2239 | 0 |  |  |  | -0.125 | 0.00 | 0.0 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-GILD__1d` |
| NASDAQ:GOOG | Alphabet Inc. | 2239 | 3 | 66.7 | 2.30 | 0.100 | 0.362 | 0.18 | -0.6 | 3/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-GOOG__1d` |
| NASDAQ:GOOGL | Alphabet Inc. | 2239 | 2 | 50.0 | 4.41 | 0.067 | 0.310 | 0.18 | -0.5 | 3/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-GOOGL__1d` |
| NASDAQ:HON | Honeywell Technologies | 2239 | 4 | 75.0 | 4.07 | 0.191 | -0.251 | 0.65 | -0.6 | 4/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-HON__1d` |
| NASDAQ:IDXX | Idexx Laboratories | 2239 | 1 | 100.0 |  | 0.531 | 0.215 | 0.32 | -0.2 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-IDXX__1d` |
| NASDAQ:INTC | Intel | 2239 | 2 | 0.0 | 0.00 | -0.558 | -0.213 | -1.07 | -1.2 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-INTC__1d` |
| NASDAQ:INTU | Intuit | 2239 | 2 | 50.0 | 24.82 | 0.285 | -0.426 | 0.53 | -0.3 | 3/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-INTU__1d` |
| NASDAQ:ISRG | Intuitive Surgical | 2239 | 4 | 100.0 |  | 0.302 | 0.205 | 1.04 | -0.5 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ISRG__1d` |
| NASDAQ:KDP | Keurig Dr Pepper | 2239 | 2 | 0.0 | 0.00 | -1.002 | 0.315 | -1.96 | -2.0 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-KDP__1d` |
| NASDAQ:KLAC | KLA Corporation | 2239 | 1 | 0.0 | 0.00 | -0.190 | 0.089 | -0.19 | -0.3 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-KLAC__1d` |
| NASDAQ:LIN | Linde plc | 2239 | 1 | 100.0 |  | 0.456 | -0.525 | 0.42 | -0.3 | 3/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-LIN__1d` |
| NASDAQ:LITE | Lumentum | 2239 | 1 | 100.0 |  | 0.878 | 0.267 | 0.84 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-LITE__1d` |
| NASDAQ:LRCX | Lam Research | 2239 | 4 | 50.0 | 0.72 | -0.057 | 0.291 | -0.35 | -1.1 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-LRCX__1d` |
| NASDAQ:MAR | Marriott International | 2239 | 0 |  |  |  | 0.369 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MAR__1d` |
| NASDAQ:MCHP | Microchip Technology | 2239 | 1 | 100.0 |  | 0.599 | 0.077 | 0.58 | -0.2 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MCHP__1d` |
| NASDAQ:MDLZ | Mondelez International | 2239 | 2 | 100.0 |  | 0.470 | 0.436 | 0.94 | -0.3 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MDLZ__1d` |
| NASDAQ:MELI | Mercado Libre | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MELI__1d` |
| NASDAQ:META | Meta Platforms | 2239 | 0 |  |  |  | 0.263 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-META__1d` |
| NASDAQ:MNST | Monster Beverage | 2239 | 1 | 100.0 |  | 0.301 | 0.225 | 0.29 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MNST__1d` |
| NASDAQ:MPWR | Monolithic Power Systems | 2239 | 0 |  |  |  | -0.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MPWR__1d` |
| NASDAQ:MRNA | Moderna | 2004 | 0 |  |  |  | 0.599 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MRNA__1d` |
| NASDAQ:MRVL | Marvell Technology | 2239 | 2 | 100.0 |  | 0.399 | 0.245 | 0.73 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MRVL__1d` |
| NASDAQ:MSFT | Microsoft | 2239 | 1 | 100.0 |  | 0.598 | 0.372 | 0.55 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MSFT__1d` |
| NASDAQ:MSTR | MicroStrategy | 2239 | 1 | 100.0 |  | 0.315 | 0.358 | 0.31 | -0.2 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MSTR__1d` |
| NASDAQ:MU | Micron Technology | 2239 | 0 |  |  |  | 0.321 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-MU__1d` |
| NASDAQ:NBIS | Nebius Group | 528 | 1 | 0.0 | 0.00 | -0.244 |  | -0.21 | -0.3 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-NBIS__1d` |
| NASDAQ:NFLX | Netflix, Inc. | 2239 | 1 | 100.0 |  | 0.221 | 0.098 | 0.18 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-NFLX__1d` |
| NASDAQ:NVDA | Nvidia | 2239 | 1 | 100.0 |  | 0.475 | 0.251 | 0.47 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-NVDA__1d` |
| NASDAQ:NXPI | NXP Semiconductors | 2239 | 3 | 66.7 | 2.67 | 0.035 | -0.157 | 0.10 | -0.3 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-NXPI__1d` |
| NASDAQ:ODFL | Old Dominion Freight Line | 2239 | 2 | 100.0 |  | 0.368 | 0.094 | 0.67 | -0.2 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ODFL__1d` |
| NASDAQ:ORLY | O'Reilly Automotive | 2239 | 0 |  |  |  | 0.314 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ORLY__1d` |
| NASDAQ:PANW | Palo Alto Networks | 2239 | 2 | 100.0 |  | 0.483 |  | 0.76 | -0.2 | 4/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-PANW__1d` |
| NASDAQ:PAYX | Paychex | 2239 | 2 | 100.0 |  | 0.561 | 0.110 | 1.06 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-PAYX__1d` |
| NASDAQ:PCAR | Paccar | 2239 | 0 |  |  |  | 0.408 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-PCAR__1d` |
| NASDAQ:PDD | PDD Holdings | 2097 | 1 | 100.0 |  | 0.225 | 0.284 | 0.19 | -0.1 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-PDD__1d` |
| NASDAQ:PEP | PepsiCo | 2239 | 1 | 0.0 | 0.00 | -0.133 | 0.344 | -0.13 | -0.6 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-PEP__1d` |
| NASDAQ:PLTR | Palantir Technologies | 1548 | 0 |  |  |  | -0.602 | 0.00 | 0.0 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-PLTR__1d` |
| NASDAQ:PYPL | PayPal | 2239 | 5 | 40.0 | 0.95 | -0.006 | -0.170 | -0.03 | -1.1 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-PYPL__1d` |
| NASDAQ:QCOM | Qualcomm | 2239 | 5 | 80.0 | 1.28 | 0.107 | 0.294 | 0.30 | -1.2 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-QCOM__1d` |
| NASDAQ:REGN | Regeneron Pharmaceuticals | 2239 | 0 |  |  |  | 0.305 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-REGN__1d` |
| NASDAQ:RKLB | Rocket Lab | 1509 | 0 |  |  |  | -0.188 | 0.00 | 0.0 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-RKLB__1d` |
| NASDAQ:ROP | Roper Technologies | 2239 | 3 | 100.0 |  | 0.262 | -0.078 | 0.54 | -0.4 | 4/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ROP__1d` |
| NASDAQ:ROST | Ross Stores | 2239 | 0 |  |  |  | 0.218 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-ROST__1d` |
| NASDAQ:SBUX | Starbucks | 2239 | 2 | 50.0 | 6.70 | 0.257 | 0.008 | 0.46 | -0.5 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-SBUX__1d` |
| NASDAQ:SHOP | Shopify | 2239 | 3 | 100.0 |  | 0.228 | 0.110 | 0.65 | -0.2 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-SHOP__1d` |
| NASDAQ:SNDK | Sandisk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-SNDK__1d` |
| NASDAQ:SNPS | Synopsys | 2239 | 4 | 50.0 | 2.79 | 0.164 | 0.055 | 0.62 | -0.5 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-SNPS__1d` |
| NASDAQ:STX | Seagate Technology | 2239 | 0 |  |  |  | -0.217 | 0.00 | 0.0 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-STX__1d` |
| NASDAQ:TER | Teradyne | 2239 | 1 | 100.0 |  | 0.615 | 0.020 | 0.61 | 0.0 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-TER__1d` |
| NASDAQ:TMUS | T-Mobile US | 2239 | 2 | 100.0 |  | 0.272 | -1.001 | 0.49 | -0.4 | 3/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-TMUS__1d` |
| NASDAQ:TRI | Thomson Reuters | 2239 | 3 | 100.0 |  | 0.353 | -0.280 | 0.95 | -0.2 | 4/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-TRI__1d` |
| NASDAQ:TSLA | Tesla, Inc. | 2239 | 1 | 100.0 |  | 0.104 | -1.000 | 0.09 | -0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-TSLA__1d` |
| NASDAQ:TTWO | Take-Two Interactive | 2239 | 0 |  |  |  | 0.117 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-TTWO__1d` |
| NASDAQ:TXN | Texas Instruments | 2239 | 2 | 50.0 | 6.21 | 0.236 | 0.140 | 0.46 | -0.3 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-TXN__1d` |
| NASDAQ:VRTX | Vertex Pharmaceuticals | 2239 | 1 | 100.0 |  | 0.265 | 0.309 | 0.22 | -0.2 | 5/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-VRTX__1d` |
| NASDAQ:WDAY | Workday, Inc. | 2239 | 1 | 0.0 | 0.00 | -0.024 | -1.001 | -0.02 | -0.2 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-WDAY__1d` |
| NASDAQ:WDC | Western Digital | 2239 | 0 |  |  |  | -0.409 | 0.00 | 0.0 | 1/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-WDC__1d` |
| NASDAQ:WMT | Walmart | 2239 | 0 |  |  |  | 0.067 | 0.00 | 0.0 | 2/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-WMT__1d` |
| NASDAQ:XEL | Xcel Energy | 2239 | 1 | 100.0 |  | 0.309 | -0.082 | 0.30 | -0.2 | 4/6 | iterate | `batch.2137f0b18e24.nasdaq-oversold-reversal-fri-mon__NASDAQ-XEL__1d` |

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
