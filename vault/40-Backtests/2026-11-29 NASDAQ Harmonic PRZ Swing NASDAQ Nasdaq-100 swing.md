---
type: backtest
strategy: "[[NASDAQ Harmonic PRZ Swing]]"
symbols: [NASDAQ Nasdaq-100]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, us, batch]
source: edgewise
updated: 2026-11-29
---
# 2026-11-29 NASDAQ Harmonic PRZ Swing NASDAQ Nasdaq-100 swing

**Pooled result: works on 31 of 60 stocks with trades (99 tested); pooled OOS expectancy +0.35R over 91 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/nasdaq-harmonic-prz-swing.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading it exits on the first close in profit) · universe Nasdaq-100, 101 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.0% / sell 0.0% / slippage 2.0 bps · lot 1 · long only · account USD 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 99 / 60 / 31 |
| Positive share of stocks with trades | 51.7% |
| Median OOS expectancy (R) | 0.323 |
| Pooled OOS trades | 91 |
| Pooled OOS expectancy (R) | 0.349 |
| Pooled OOS win rate | 47.3% |
| Pooled OOS profit factor (in R) | 1.63 |
| Average trade, % of the position (net) | 1.67 |
| Average winner, % of the position (net) | 10.87 |
| Trades reaching the 10% minimum | 38.5% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 91 | ❌ |
| min_profit_factor | 1.30 | 1.63 | ✅ |
| max_drawdown_pct | 25 | 11.70 | ✅ |
| min_expectancy_r | 0.15 | 0.35 | ✅ |
| min_oos_to_is_ratio | 0.50 | 1.33 | ✅ |
| must_survive_2x_costs | True | 0.29 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USD 10,000 → **12,035** (20.35%), max drawdown -6.4%, 77 trades taken, 14 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| NASDAQ:HON | 3 | 66.7 | 5.72 | 1.711 |
| NASDAQ:FAST | 4 | 75.0 | 7.26 | 1.228 |
| NASDAQ:NFLX | 6 | 50.0 | 2.51 | 0.740 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NASDAQ:AAPL | Apple Inc. | 2239 | 1 | 100.0 |  | 1.149 | -1.003 | 0.88 | -0.7 | 3/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-AAPL__1d` |
| NASDAQ:ABNB | Airbnb | 1498 | 0 |  |  |  | -1.002 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ABNB__1d` |
| NASDAQ:ADBE | Adobe Inc. | 2239 | 0 |  |  |  | -1.004 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ADBE__1d` |
| NASDAQ:ADI | Analog Devices | 2239 | 2 | 0.0 | 0.00 | -1.003 | 1.382 | -1.91 | -2.4 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ADI__1d` |
| NASDAQ:ADP | Automatic Data Processing | 2239 | 0 |  |  |  | 0.636 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ADP__1d` |
| NASDAQ:ADSK | Autodesk | 2239 | 0 |  |  |  | -0.819 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ADSK__1d` |
| NASDAQ:AEP | American Electric Power | 2239 | 1 | 0.0 | 0.00 | -0.226 | 0.719 | -0.19 | -2.3 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-AEP__1d` |
| NASDAQ:ALAB | Astera Labs | 676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ALAB__1d` |
| NASDAQ:ALNY | Alnylam Pharmaceuticals | 2239 | 0 |  |  |  | 1.668 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ALNY__1d` |
| NASDAQ:AMAT | Applied Materials | 2239 | 2 | 0.0 | 0.00 | -1.105 | 0.067 | -1.84 | -1.8 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-AMAT__1d` |
| NASDAQ:AMD | Advanced Micro Devices | 2239 | 1 | 100.0 |  | 1.536 | 0.307 | 1.52 | -0.4 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-AMD__1d` |
| NASDAQ:AMGN | Amgen | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-AMGN__1d` |
| NASDAQ:AMZN | Amazon | 2239 | 2 | 0.0 | 0.00 | -1.003 | -0.342 | -1.83 | -1.8 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-AMZN__1d` |
| NASDAQ:APP | AppLovin | 1413 | 0 |  |  |  | 1.701 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-APP__1d` |
| NASDAQ:ARM | Arm Holdings | 805 | 0 |  |  |  | 0.276 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ARM__1d` |
| NASDAQ:ASML | ASML Holding | 2239 | 1 | 100.0 |  | 1.657 | -1.003 | 1.03 | -0.7 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ASML__1d` |
| NASDAQ:AVGO | Broadcom | 2239 | 2 | 50.0 | 1.16 | -0.014 | 1.465 | 0.12 | -1.1 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-AVGO__1d` |
| NASDAQ:AXON | Axon Enterprise | 2239 | 0 |  |  |  | -0.335 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-AXON__1d` |
| NASDAQ:BKNG | Booking Holdings | 2239 | 1 | 0.0 | 0.00 | -2.692 | -1.012 | -2.19 | -2.3 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-BKNG__1d` |
| NASDAQ:BKR | Baker Hughes | 2239 | 2 | 0.0 | 0.00 | -1.003 | 0.187 | -1.97 | -3.1 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-BKR__1d` |
| NASDAQ:CCEP | Coca-Cola Europacific Partners | 2239 | 1 | 0.0 | 0.00 | -1.004 | -1.005 | -0.90 | -1.2 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-CCEP__1d` |
| NASDAQ:CDNS | Cadence Design Systems | 2239 | 1 | 0.0 | 0.00 | -1.003 | 2.371 | -0.96 | -1.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-CDNS__1d` |
| NASDAQ:CEG | Constellation Energy | 1220 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-CEG__1d` |
| NASDAQ:CMCSA | Comcast | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-CMCSA__1d` |
| NASDAQ:COST | Costco | 2239 | 1 | 0.0 | 0.00 | -1.005 | -1.270 | -0.84 | -0.9 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-COST__1d` |
| NASDAQ:CPRT | Copart | 2239 | 0 |  |  |  | 3.099 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-CPRT__1d` |
| NASDAQ:CRWD | CrowdStrike | 1877 | 1 | 0.0 | 0.00 | -1.002 | 1.365 | -0.92 | -1.2 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-CRWD__1d` |
| NASDAQ:CRWV | CoreWeave | 420 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-CRWV__1d` |
| NASDAQ:CSCO | Cisco | 2239 | 1 | 100.0 |  | 1.702 | -1.003 | 1.64 | -0.8 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-CSCO__1d` |
| NASDAQ:CSX | CSX Corporation | 2239 | 0 |  |  |  | -1.156 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-CSX__1d` |
| NASDAQ:CTAS | Cintas | 2239 | 1 | 0.0 | 0.00 | -1.006 | 1.564 | -0.67 | -0.7 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-CTAS__1d` |
| NASDAQ:DASH | DoorDash | 1499 | 1 | 100.0 |  | 1.234 |  | 1.07 | -0.5 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-DASH__1d` |
| NASDAQ:DDOG | Datadog | 1808 | 0 |  |  |  | -1.001 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-DDOG__1d` |
| NASDAQ:DXCM | DexCom | 2239 | 1 | 0.0 | 0.00 | -1.003 |  | -0.95 | -0.9 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-DXCM__1d` |
| NASDAQ:EXC | Exelon | 2239 | 0 |  |  |  | 1.355 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-EXC__1d` |
| NASDAQ:FANG | Diamondback Energy | 2239 | 2 | 50.0 | 1.72 | 0.436 | 0.117 | 0.68 | -1.9 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-FANG__1d` |
| NASDAQ:FAST | Fastenal | 2239 | 4 | 75.0 | 7.26 | 1.228 | -1.005 | 4.64 | -1.6 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-FAST__1d` |
| NASDAQ:FER | Ferrovial | 2239 | 1 | 100.0 |  | 3.489 |  | 2.36 | -1.0 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-FER__1d` |
| NASDAQ:FTNT | Fortinet | 2239 | 2 | 50.0 | 0.61 | -0.178 |  | -0.38 | -1.6 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-FTNT__1d` |
| NASDAQ:GEHC | GE HealthCare | 991 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-GEHC__1d` |
| NASDAQ:GILD | Gilead Sciences | 2239 | 1 | 100.0 |  | 2.233 | 0.081 | 2.10 | -1.3 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-GILD__1d` |
| NASDAQ:GOOG | Alphabet Inc. | 2239 | 0 |  |  |  | -0.151 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-GOOG__1d` |
| NASDAQ:GOOGL | Alphabet Inc. | 2239 | 1 | 100.0 |  | 1.703 | -0.242 | 1.61 | -0.1 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-GOOGL__1d` |
| NASDAQ:HON | Honeywell Technologies | 2239 | 3 | 66.7 | 5.72 | 1.711 |  | 3.36 | -1.0 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-HON__1d` |
| NASDAQ:IDXX | Idexx Laboratories | 2239 | 2 | 0.0 | 0.00 | -1.004 |  | -1.41 | -1.4 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-IDXX__1d` |
| NASDAQ:INTC | Intel | 2239 | 1 | 0.0 | 0.00 | -1.001 | -1.050 | -0.84 | -1.2 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-INTC__1d` |
| NASDAQ:INTU | Intuit | 2239 | 2 | 0.0 | 0.00 | -1.005 | 0.874 | -1.44 | -1.4 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-INTU__1d` |
| NASDAQ:ISRG | Intuitive Surgical | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ISRG__1d` |
| NASDAQ:KDP | Keurig Dr Pepper | 2239 | 0 |  |  |  | 0.291 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-KDP__1d` |
| NASDAQ:KLAC | KLA Corporation | 2239 | 0 |  |  |  | 0.551 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-KLAC__1d` |
| NASDAQ:LIN | Linde plc | 2239 | 0 |  |  |  | 0.439 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-LIN__1d` |
| NASDAQ:LITE | Lumentum | 2239 | 0 |  |  |  | 1.023 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-LITE__1d` |
| NASDAQ:LRCX | Lam Research | 2239 | 1 | 0.0 | 0.00 | -1.002 |  | -0.98 | -1.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-LRCX__1d` |
| NASDAQ:MAR | Marriott International | 2239 | 0 |  |  |  | -1.002 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MAR__1d` |
| NASDAQ:MCHP | Microchip Technology | 2239 | 1 | 100.0 |  | 1.970 | -1.003 | 1.90 | 0.0 | 3/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MCHP__1d` |
| NASDAQ:MDLZ | Mondelez International | 2239 | 0 |  |  |  | -0.093 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MDLZ__1d` |
| NASDAQ:MELI | Mercado Libre | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MELI__1d` |
| NASDAQ:META | Meta Platforms | 2239 | 2 | 50.0 | 2.32 | 0.591 |  | 1.22 | -1.8 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-META__1d` |
| NASDAQ:MNST | Monster Beverage | 2239 | 1 | 100.0 |  | 3.067 | 0.170 | 2.40 | -0.8 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MNST__1d` |
| NASDAQ:MPWR | Monolithic Power Systems | 2239 | 1 | 100.0 |  | 1.154 | 0.265 | 0.99 | -0.5 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MPWR__1d` |
| NASDAQ:MRNA | Moderna | 2004 | 0 |  |  |  | 0.239 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MRNA__1d` |
| NASDAQ:MRVL | Marvell Technology | 2239 | 0 |  |  |  | 0.480 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MRVL__1d` |
| NASDAQ:MSFT | Microsoft | 2239 | 2 | 0.0 | 0.00 | -1.005 |  | -1.35 | -1.6 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MSFT__1d` |
| NASDAQ:MSTR | MicroStrategy | 2239 | 1 | 100.0 |  | 0.582 | -1.003 | 0.41 | -0.5 | 3/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MSTR__1d` |
| NASDAQ:MU | Micron Technology | 2239 | 1 | 100.0 |  | 1.469 | -0.212 | 1.41 | -0.4 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-MU__1d` |
| NASDAQ:NBIS | Nebius Group | 528 | 1 | 0.0 | 0.00 | -1.001 |  | -0.74 | -1.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-NBIS__1d` |
| NASDAQ:NFLX | Netflix, Inc. | 2239 | 6 | 50.0 | 2.51 | 0.740 | -1.002 | 4.40 | -2.2 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-NFLX__1d` |
| NASDAQ:NVDA | Nvidia | 2239 | 1 | 100.0 |  | 1.457 | 0.328 | 1.24 | -1.1 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-NVDA__1d` |
| NASDAQ:NXPI | NXP Semiconductors | 2239 | 2 | 100.0 |  | 1.718 | 1.136 | 3.20 | -0.6 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-NXPI__1d` |
| NASDAQ:ODFL | Old Dominion Freight Line | 2239 | 1 | 100.0 |  | 1.275 | 1.783 | 1.25 | -0.2 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ODFL__1d` |
| NASDAQ:ORLY | O'Reilly Automotive | 2239 | 2 | 100.0 |  | 3.079 | 0.147 | 4.67 | -1.5 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ORLY__1d` |
| NASDAQ:PANW | Palo Alto Networks | 2239 | 2 | 0.0 | 0.00 | -1.002 | 0.572 | -1.85 | -2.7 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-PANW__1d` |
| NASDAQ:PAYX | Paychex | 2239 | 0 |  |  |  | 0.150 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-PAYX__1d` |
| NASDAQ:PCAR | Paccar | 2239 | 2 | 50.0 | 2.71 | 0.648 | 0.696 | 1.41 | -2.4 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-PCAR__1d` |
| NASDAQ:PDD | PDD Holdings | 2097 | 1 | 0.0 | 0.00 | -1.046 | -1.002 | -1.01 | -2.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-PDD__1d` |
| NASDAQ:PEP | PepsiCo | 2239 | 2 | 50.0 | 4.41 | 1.420 | 1.007 | 1.78 | -2.1 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-PEP__1d` |
| NASDAQ:PLTR | Palantir Technologies | 1548 | 0 |  |  |  | -0.092 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-PLTR__1d` |
| NASDAQ:PYPL | PayPal | 2239 | 0 |  |  |  | -0.493 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-PYPL__1d` |
| NASDAQ:QCOM | Qualcomm | 2239 | 2 | 100.0 |  | 1.073 |  | 1.98 | -0.8 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-QCOM__1d` |
| NASDAQ:REGN | Regeneron Pharmaceuticals | 2239 | 2 | 50.0 | 0.21 | -0.766 | -0.032 | -1.37 | -2.6 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-REGN__1d` |
| NASDAQ:RKLB | Rocket Lab | 1509 | 1 | 100.0 |  | 0.799 | -1.001 | 0.75 | -0.5 | 3/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-RKLB__1d` |
| NASDAQ:ROP | Roper Technologies | 2239 | 0 |  |  |  | 0.495 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ROP__1d` |
| NASDAQ:ROST | Ross Stores | 2239 | 1 | 100.0 |  | 1.904 | -0.152 | 1.78 | -0.2 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-ROST__1d` |
| NASDAQ:SBUX | Starbucks | 2239 | 2 | 0.0 | 0.00 | -1.004 | 2.413 | -1.93 | -1.9 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-SBUX__1d` |
| NASDAQ:SHOP | Shopify | 2239 | 1 | 0.0 | 0.00 | -1.002 | 0.620 | -0.93 | -1.4 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-SHOP__1d` |
| NASDAQ:SNDK | Sandisk | 445 | 0 |  |  |  | 0.708 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-SNDK__1d` |
| NASDAQ:SNPS | Synopsys | 2239 | 2 | 50.0 | 1.77 | 0.387 | 1.156 | 0.78 | -1.0 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-SNPS__1d` |
| NASDAQ:STX | Seagate Technology | 2239 | 0 |  |  |  | 0.475 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-STX__1d` |
| NASDAQ:TER | Teradyne | 2239 | 0 |  |  |  | -2.411 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-TER__1d` |
| NASDAQ:TMUS | T-Mobile US | 2239 | 0 |  |  |  | 0.007 | 0.00 | 0.0 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-TMUS__1d` |
| NASDAQ:TRI | Thomson Reuters | 2239 | 1 | 100.0 |  | 0.259 | 0.425 | 0.25 | -0.9 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-TRI__1d` |
| NASDAQ:TSLA | Tesla, Inc. | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-TSLA__1d` |
| NASDAQ:TTWO | Take-Two Interactive | 2239 | 1 | 0.0 | 0.00 | -1.004 |  | -0.87 | -1.2 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-TTWO__1d` |
| NASDAQ:TXN | Texas Instruments | 2239 | 0 |  |  |  | -1.004 | 0.00 | 0.0 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-TXN__1d` |
| NASDAQ:VRTX | Vertex Pharmaceuticals | 2239 | 1 | 0.0 | 0.00 | -1.003 |  | -0.97 | -1.6 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-VRTX__1d` |
| NASDAQ:WDAY | Workday, Inc. | 2239 | 1 | 0.0 | 0.00 | -1.003 | -1.003 | -0.91 | -0.9 | 1/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-WDAY__1d` |
| NASDAQ:WDC | Western Digital | 2239 | 1 | 0.0 | 0.00 | -1.003 | 1.207 | -0.98 | -1.8 | 2/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-WDC__1d` |
| NASDAQ:WMT | Walmart | 2239 | 1 | 100.0 |  | 2.007 |  | 1.58 | -1.6 | 4/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-WMT__1d` |
| NASDAQ:XEL | Xcel Energy | 2239 | 2 | 100.0 |  | 3.043 | 1.887 | 4.75 | -1.3 | 5/6 | iterate | `batch.a30cc4f06a67.nasdaq-harmonic-prz-swing__NASDAQ-XEL__1d` |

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
