---
type: backtest
strategy: "[[NASDAQ Gap Drift]]"
symbols: [NASDAQ Nasdaq-100]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, us, batch]
source: edgewise
updated: 2026-11-29
---
# 2026-11-29 NASDAQ Gap Drift NASDAQ Nasdaq-100 swing

**Pooled result: works on 24 of 36 stocks with trades (99 tested); pooled OOS expectancy +0.54R over 54 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/nasdaq-gap-drift.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading it exits on the first close in profit) · universe Nasdaq-100, 101 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.0% / sell 0.0% / slippage 2.0 bps · lot 1 · long only · account USD 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 99 / 36 / 24 |
| Positive share of stocks with trades | 66.7% |
| Median OOS expectancy (R) | 0.679 |
| Pooled OOS trades | 54 |
| Pooled OOS expectancy (R) | 0.543 |
| Pooled OOS win rate | 55.6% |
| Pooled OOS profit factor (in R) | 2.28 |
| Average trade, % of the position (net) | 2.74 |
| Average winner, % of the position (net) | 9.42 |
| Trades reaching the 10% minimum | 14.8% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 54 | ❌ |
| min_profit_factor | 1.30 | 2.28 | ✅ |
| max_drawdown_pct | 25 | 7.20 | ✅ |
| min_expectancy_r | 0.15 | 0.54 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.99 | ✅ |
| must_survive_2x_costs | True | 0.54 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USD 10,000 → **11,673** (16.73%), max drawdown -8.1%, 52 trades taken, 2 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| NASDAQ:TER | 3 | 33.3 | 2.81 | 1.278 |
| NASDAQ:DDOG | 3 | 33.3 | 2.33 | 0.980 |
| NASDAQ:MRVL | 3 | 33.3 | 1.67 | 0.359 |
| NASDAQ:IDXX | 3 | 33.3 | 0.38 | -0.317 |
| NASDAQ:AXON | 4 | 50.0 | 0.31 | -0.352 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NASDAQ:AAPL | Apple Inc. | 2239 | 0 |  |  |  | 5.159 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-AAPL__1d` |
| NASDAQ:ABNB | Airbnb | 1498 | 2 | 50.0 | 0.19 | -0.409 | -1.163 | -0.78 | -1.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ABNB__1d` |
| NASDAQ:ADBE | Adobe Inc. | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ADBE__1d` |
| NASDAQ:ADI | Analog Devices | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ADI__1d` |
| NASDAQ:ADP | Automatic Data Processing | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ADP__1d` |
| NASDAQ:ADSK | Autodesk | 2239 | 0 |  |  |  | -1.004 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ADSK__1d` |
| NASDAQ:AEP | American Electric Power | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-AEP__1d` |
| NASDAQ:ALAB | Astera Labs | 676 | 0 |  |  |  | 18.159 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ALAB__1d` |
| NASDAQ:ALNY | Alnylam Pharmaceuticals | 2239 | 1 | 100.0 |  | 0.799 | 1.141 | 0.69 | -1.6 | 5/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ALNY__1d` |
| NASDAQ:AMAT | Applied Materials | 2239 | 0 |  |  |  | -1.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-AMAT__1d` |
| NASDAQ:AMD | Advanced Micro Devices | 2239 | 0 |  |  |  | 1.364 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-AMD__1d` |
| NASDAQ:AMGN | Amgen | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-AMGN__1d` |
| NASDAQ:AMZN | Amazon | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-AMZN__1d` |
| NASDAQ:APP | AppLovin | 1413 | 1 | 100.0 |  | 2.245 | 0.571 | 2.06 | -3.1 | 5/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-APP__1d` |
| NASDAQ:ARM | Arm Holdings | 805 | 1 | 0.0 | 0.00 | -1.003 | 1.000 | -0.96 | -1.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ARM__1d` |
| NASDAQ:ASML | ASML Holding | 2239 | 0 |  |  |  | 0.558 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ASML__1d` |
| NASDAQ:AVGO | Broadcom | 2239 | 1 | 100.0 |  | 0.271 | 3.904 | 0.26 | -2.1 | 4/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-AVGO__1d` |
| NASDAQ:AXON | Axon Enterprise | 2239 | 4 | 50.0 | 0.31 | -0.352 | 0.261 | -1.14 | -2.9 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-AXON__1d` |
| NASDAQ:BKNG | Booking Holdings | 2239 | 0 |  |  |  | -1.003 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-BKNG__1d` |
| NASDAQ:BKR | Baker Hughes | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-BKR__1d` |
| NASDAQ:CCEP | Coca-Cola Europacific Partners | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-CCEP__1d` |
| NASDAQ:CDNS | Cadence Design Systems | 2239 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-CDNS__1d` |
| NASDAQ:CEG | Constellation Energy | 1220 | 1 | 0.0 | 0.00 | -1.005 | 2.213 | -0.91 | -1.7 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-CEG__1d` |
| NASDAQ:CMCSA | Comcast | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-CMCSA__1d` |
| NASDAQ:COST | Costco | 2239 | 0 |  |  |  | 4.120 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-COST__1d` |
| NASDAQ:CPRT | Copart | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-CPRT__1d` |
| NASDAQ:CRWD | CrowdStrike | 1877 | 0 |  |  |  | 1.028 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-CRWD__1d` |
| NASDAQ:CRWV | CoreWeave | 420 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-CRWV__1d` |
| NASDAQ:CSCO | Cisco | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-CSCO__1d` |
| NASDAQ:CSX | CSX Corporation | 2239 | 0 |  |  |  | -1.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-CSX__1d` |
| NASDAQ:CTAS | Cintas | 2239 | 0 |  |  |  | -1.005 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-CTAS__1d` |
| NASDAQ:DASH | DoorDash | 1499 | 0 |  |  |  | 0.009 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-DASH__1d` |
| NASDAQ:DDOG | Datadog | 1808 | 3 | 33.3 | 2.33 | 0.980 | 0.099 | 2.61 | -3.7 | 5/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-DDOG__1d` |
| NASDAQ:DXCM | DexCom | 2239 | 0 |  |  |  | 1.065 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-DXCM__1d` |
| NASDAQ:EXC | Exelon | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-EXC__1d` |
| NASDAQ:FANG | Diamondback Energy | 2239 | 0 |  |  |  | 2.904 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-FANG__1d` |
| NASDAQ:FAST | Fastenal | 2239 | 1 | 100.0 |  | 1.231 | 0.409 | 1.22 | -0.4 | 5/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-FAST__1d` |
| NASDAQ:FER | Ferrovial | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-FER__1d` |
| NASDAQ:FTNT | Fortinet | 2239 | 1 | 100.0 |  | 1.209 | 3.550 | 1.15 | -0.2 | 4/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-FTNT__1d` |
| NASDAQ:GEHC | GE HealthCare | 991 | 0 |  |  |  | 0.488 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-GEHC__1d` |
| NASDAQ:GILD | Gilead Sciences | 2239 | 0 |  |  |  | 1.353 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-GILD__1d` |
| NASDAQ:GOOG | Alphabet Inc. | 2239 | 1 | 100.0 |  | 2.387 | -1.008 | 2.36 | -1.7 | 4/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-GOOG__1d` |
| NASDAQ:GOOGL | Alphabet Inc. | 2239 | 1 | 100.0 |  | 2.427 | -1.012 | 2.36 | -1.7 | 4/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-GOOGL__1d` |
| NASDAQ:HON | Honeywell Technologies | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-HON__1d` |
| NASDAQ:IDXX | Idexx Laboratories | 2239 | 3 | 33.3 | 0.38 | -0.317 |  | -0.93 | -1.5 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-IDXX__1d` |
| NASDAQ:INTC | Intel | 2239 | 0 |  |  |  | -1.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-INTC__1d` |
| NASDAQ:INTU | Intuit | 2239 | 1 | 100.0 |  | 4.187 |  | 3.92 | -2.0 | 4/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-INTU__1d` |
| NASDAQ:ISRG | Intuitive Surgical | 2239 | 1 | 100.0 |  | 0.297 | -1.006 | 0.25 | -0.5 | 3/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ISRG__1d` |
| NASDAQ:KDP | Keurig Dr Pepper | 2239 | 0 |  |  |  | 0.815 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-KDP__1d` |
| NASDAQ:KLAC | KLA Corporation | 2239 | 0 |  |  |  | -1.004 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-KLAC__1d` |
| NASDAQ:LIN | Linde plc | 2239 | 0 |  |  |  | 0.370 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-LIN__1d` |
| NASDAQ:LITE | Lumentum | 2239 | 1 | 0.0 | 0.00 | -1.005 | 2.338 | -1.00 | -4.3 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-LITE__1d` |
| NASDAQ:LRCX | Lam Research | 2239 | 0 |  |  |  | 0.821 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-LRCX__1d` |
| NASDAQ:MAR | Marriott International | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MAR__1d` |
| NASDAQ:MCHP | Microchip Technology | 2239 | 0 |  |  |  | -1.011 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MCHP__1d` |
| NASDAQ:MDLZ | Mondelez International | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MDLZ__1d` |
| NASDAQ:MELI | Mercado Libre | 2239 | 1 | 100.0 |  | 2.179 | 2.256 | 1.94 | -4.6 | 5/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MELI__1d` |
| NASDAQ:META | Meta Platforms | 2239 | 1 | 0.0 | 0.00 | -1.005 | -0.527 | -0.86 | -0.9 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-META__1d` |
| NASDAQ:MNST | Monster Beverage | 2239 | 1 | 100.0 |  | 1.239 | -1.017 | 1.24 | -0.6 | 4/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MNST__1d` |
| NASDAQ:MPWR | Monolithic Power Systems | 2239 | 0 |  |  |  | -0.437 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MPWR__1d` |
| NASDAQ:MRNA | Moderna | 2004 | 0 |  |  |  | 0.703 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MRNA__1d` |
| NASDAQ:MRVL | Marvell Technology | 2239 | 3 | 33.3 | 1.67 | 0.359 | -1.004 | 1.17 | -1.5 | 3/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MRVL__1d` |
| NASDAQ:MSFT | Microsoft | 2239 | 1 | 100.0 |  | 2.770 |  | 2.24 | -1.0 | 4/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MSFT__1d` |
| NASDAQ:MSTR | MicroStrategy | 2239 | 0 |  |  |  | -1.003 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MSTR__1d` |
| NASDAQ:MU | Micron Technology | 2239 | 0 |  |  |  | 3.194 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-MU__1d` |
| NASDAQ:NBIS | Nebius Group | 528 | 0 |  |  |  | -0.470 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-NBIS__1d` |
| NASDAQ:NFLX | Netflix, Inc. | 2239 | 2 | 50.0 | 3.88 | 0.621 | 0.543 | 1.23 | -1.4 | 5/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-NFLX__1d` |
| NASDAQ:NVDA | Nvidia | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-NVDA__1d` |
| NASDAQ:NXPI | NXP Semiconductors | 2239 | 1 | 100.0 |  | 3.563 | -1.005 | 3.15 | -1.0 | 4/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-NXPI__1d` |
| NASDAQ:ODFL | Old Dominion Freight Line | 2239 | 0 |  |  |  | -1.096 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ODFL__1d` |
| NASDAQ:ORLY | O'Reilly Automotive | 2239 | 0 |  |  |  | 0.513 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ORLY__1d` |
| NASDAQ:PANW | Palo Alto Networks | 2239 | 0 |  |  |  | 0.463 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-PANW__1d` |
| NASDAQ:PAYX | Paychex | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-PAYX__1d` |
| NASDAQ:PCAR | Paccar | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-PCAR__1d` |
| NASDAQ:PDD | PDD Holdings | 2097 | 2 | 50.0 | 0.31 | -0.349 | 0.217 | -0.65 | -4.4 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-PDD__1d` |
| NASDAQ:PEP | PepsiCo | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-PEP__1d` |
| NASDAQ:PLTR | Palantir Technologies | 1548 | 1 | 100.0 |  | 0.737 | 1.281 | 0.68 | -0.4 | 5/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-PLTR__1d` |
| NASDAQ:PYPL | PayPal | 2239 | 2 | 50.0 | 1.88 | 0.445 | 1.441 | 0.88 | -1.4 | 4/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-PYPL__1d` |
| NASDAQ:QCOM | Qualcomm | 2239 | 2 | 50.0 | 3.04 | 1.092 | 0.684 | 2.10 | -2.4 | 5/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-QCOM__1d` |
| NASDAQ:REGN | Regeneron Pharmaceuticals | 2239 | 1 | 100.0 |  | 0.716 | -0.336 | 0.66 | -0.7 | 4/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-REGN__1d` |
| NASDAQ:RKLB | Rocket Lab | 1509 | 1 | 100.0 |  | 0.643 | -0.934 | 0.54 | -1.6 | 3/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-RKLB__1d` |
| NASDAQ:ROP | Roper Technologies | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ROP__1d` |
| NASDAQ:ROST | Ross Stores | 2239 | 0 |  |  |  | 2.962 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-ROST__1d` |
| NASDAQ:SBUX | Starbucks | 2239 | 2 | 50.0 | 0.77 | -0.091 | 1.500 | -0.18 | -1.2 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-SBUX__1d` |
| NASDAQ:SHOP | Shopify | 2239 | 2 | 0.0 | 0.00 | -1.005 | 0.705 | -1.90 | -4.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-SHOP__1d` |
| NASDAQ:SNDK | Sandisk | 445 | 0 |  |  |  | 8.694 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-SNDK__1d` |
| NASDAQ:SNPS | Synopsys | 2239 | 1 | 100.0 |  | 1.130 | -0.390 | 0.82 | -0.9 | 3/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-SNPS__1d` |
| NASDAQ:STX | Seagate Technology | 2239 | 1 | 0.0 | 0.00 | -1.001 | -1.027 | -0.57 | -0.6 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-STX__1d` |
| NASDAQ:TER | Teradyne | 2239 | 3 | 33.3 | 2.81 | 1.278 | 0.575 | 3.66 | -2.2 | 5/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-TER__1d` |
| NASDAQ:TMUS | T-Mobile US | 2239 | 0 |  |  |  | -1.009 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-TMUS__1d` |
| NASDAQ:TRI | Thomson Reuters | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-TRI__1d` |
| NASDAQ:TSLA | Tesla, Inc. | 2239 | 0 |  |  |  | 3.655 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-TSLA__1d` |
| NASDAQ:TTWO | Take-Two Interactive | 2239 | 1 | 0.0 | 0.00 | -0.601 | -1.005 | -0.57 | -1.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-TTWO__1d` |
| NASDAQ:TXN | Texas Instruments | 2239 | 1 | 100.0 |  | 0.798 | -1.008 | 0.76 | -0.9 | 3/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-TXN__1d` |
| NASDAQ:VRTX | Vertex Pharmaceuticals | 2239 | 0 |  |  |  | 1.120 | 0.00 | 0.0 | 2/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-VRTX__1d` |
| NASDAQ:WDAY | Workday, Inc. | 2239 | 0 |  |  |  | -0.598 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-WDAY__1d` |
| NASDAQ:WDC | Western Digital | 2239 | 0 |  |  |  | -1.004 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-WDC__1d` |
| NASDAQ:WMT | Walmart | 2239 | 0 |  |  |  | -0.782 | 0.00 | 0.0 | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-WMT__1d` |
| NASDAQ:XEL | Xcel Energy | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ad0b1a2def38.nasdaq-gap-drift__NASDAQ-XEL__1d` |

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
