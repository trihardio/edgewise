---
type: backtest
strategy: "[[NASDAQ Intraday ABCD Reversal]]"
symbols: [NASDAQ Nasdaq-100]
timeframe: 1h
period: 2024-12-09 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, us, batch]
source: edgewise
updated: 2026-11-29
---
# 2026-11-29 NASDAQ Intraday ABCD Reversal NASDAQ Nasdaq-100 intraday

**Pooled result: works on 22 of 53 stocks with trades (101 tested); pooled OOS expectancy -0.14R over 84 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `strategies/nasdaq-intraday-abcd-reversal.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading it exits on the first close in profit) · universe Nasdaq-100, 101 stocks · data from 2024-12-09 (Yahoo, dividend-adjusted) · costs: buy 0.0% / sell 0.0% / slippage 2.0 bps · lot 1 · long only · account USD 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 101 / 53 / 22 |
| Positive share of stocks with trades | 41.5% |
| Median OOS expectancy (R) | -0.691 |
| Pooled OOS trades | 84 |
| Pooled OOS expectancy (R) | -0.143 |
| Pooled OOS win rate | 35.7% |
| Pooled OOS profit factor (in R) | 0.83 |
| Average trade, % of the position (net) | -0.22 |
| Average winner, % of the position (net) | 2.83 |
| Trades reaching the 3% minimum | 10.7% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 2 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 84 | ❌ |
| min_profit_factor | 1.30 | 0.83 | ❌ |
| max_drawdown_pct | 25 | 24.50 | ✅ |
| min_expectancy_r | 0.15 | -0.14 | ❌ |
| min_oos_to_is_ratio | 0.50 | -1.18 | ❌ |
| must_survive_2x_costs | True | 0.01 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USD 10,000 → **9,679** (-3.21%), max drawdown -6.3%, 84 trades taken, 0 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| NASDAQ:CSX | 3 | 100.0 |  | 1.841 |
| NASDAQ:AMZN | 4 | 50.0 | 1.79 | 0.379 |
| NASDAQ:COST | 3 | 33.3 | 0.56 | -0.013 |
| NASDAQ:TSLA | 3 | 33.3 | 1.01 | -0.013 |
| NASDAQ:SHOP | 4 | 50.0 | 0.95 | -0.064 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| NASDAQ:CDNS | 3 | 0.0 | 0.00 | -1.192 |
| NASDAQ:NBIS | 3 | 0.0 | 0.00 | -1.013 |
| NASDAQ:LITE | 3 | 0.0 | 0.00 | -1.013 |
| NASDAQ:FAST | 3 | 0.0 | 0.00 | -0.691 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NASDAQ:AAPL | Apple Inc. | 3437 | 1 | 100.0 |  | 0.996 | -1.013 | 0.30 | -0.2 | 3/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-AAPL__1h` |
| NASDAQ:ABNB | Airbnb | 3437 | 1 | 0.0 | 0.00 | -1.013 | 1.312 | -0.29 | -0.3 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ABNB__1h` |
| NASDAQ:ADBE | Adobe Inc. | 3437 | 0 |  |  |  | -1.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ADBE__1h` |
| NASDAQ:ADI | Analog Devices | 3437 | 0 |  |  |  | -0.515 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ADI__1h` |
| NASDAQ:ADP | Automatic Data Processing | 3437 | 1 | 100.0 |  | 1.986 | 0.820 | 0.54 | -0.1 | 5/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ADP__1h` |
| NASDAQ:ADSK | Autodesk | 3437 | 1 | 0.0 | 0.00 | -1.013 |  | -0.29 | -0.6 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ADSK__1h` |
| NASDAQ:AEP | American Electric Power | 3437 | 0 |  |  |  | -1.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-AEP__1h` |
| NASDAQ:ALAB | Astera Labs | 3437 | 0 |  |  |  | 1.986 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ALAB__1h` |
| NASDAQ:ALNY | Alnylam Pharmaceuticals | 3437 | 0 |  |  |  | -1.597 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ALNY__1h` |
| NASDAQ:AMAT | Applied Materials | 3437 | 0 |  |  |  | 2.032 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-AMAT__1h` |
| NASDAQ:AMD | Advanced Micro Devices | 3437 | 1 | 100.0 |  | 1.986 | 3.803 | 0.58 | -0.1 | 5/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-AMD__1h` |
| NASDAQ:AMGN | Amgen | 3437 | 0 |  |  |  | 0.093 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-AMGN__1h` |
| NASDAQ:AMZN | Amazon | 3437 | 4 | 50.0 | 1.79 | 0.379 | -1.289 | 0.45 | -0.4 | 3/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-AMZN__1h` |
| NASDAQ:APP | AppLovin | 3437 | 1 | 0.0 | 0.00 | -1.013 | -1.013 | -0.27 | -0.3 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-APP__1h` |
| NASDAQ:ARM | Arm Holdings | 3437 | 0 |  |  |  | -1.668 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ARM__1h` |
| NASDAQ:ASML | ASML Holding | 3437 | 2 | 50.0 | 1.86 | 0.507 | -1.478 | 0.21 | -0.2 | 3/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ASML__1h` |
| NASDAQ:AVGO | Broadcom | 3437 | 2 | 0.0 | 0.00 | -1.013 | -1.013 | -0.53 | -0.5 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-AVGO__1h` |
| NASDAQ:AXON | Axon Enterprise | 3437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-AXON__1h` |
| NASDAQ:BKNG | Booking Holdings | 3434 | 0 |  |  |  | 0.697 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-BKNG__1h` |
| NASDAQ:BKR | Baker Hughes | 3437 | 1 | 0.0 | 0.00 | -1.013 | 0.360 | -0.30 | -0.4 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-BKR__1h` |
| NASDAQ:CCEP | Coca-Cola Europacific Partners | 3437 | 0 |  |  |  | 1.486 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-CCEP__1h` |
| NASDAQ:CDNS | Cadence Design Systems | 3437 | 3 | 0.0 | 0.00 | -1.192 | -1.013 | -0.95 | -1.1 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-CDNS__1h` |
| NASDAQ:CEG | Constellation Energy | 3437 | 1 | 100.0 |  | 1.986 | -0.013 | 0.59 | 0.0 | 4/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-CEG__1h` |
| NASDAQ:CMCSA | Comcast | 3437 | 1 | 0.0 | 0.00 | -1.013 | -0.421 | -0.30 | -0.3 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-CMCSA__1h` |
| NASDAQ:COST | Costco | 3437 | 3 | 33.3 | 0.56 | -0.013 | 1.361 | -0.26 | -0.6 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-COST__1h` |
| NASDAQ:CPRT | Copart | 3428 | 1 | 100.0 |  | 0.990 | 0.533 | 0.30 | -0.4 | 5/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-CPRT__1h` |
| NASDAQ:CRWD | CrowdStrike | 3437 | 1 | 0.0 | 0.00 | -1.013 | -1.013 | -0.29 | -0.3 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-CRWD__1h` |
| NASDAQ:CRWV | CoreWeave | 2920 | 1 | 0.0 | 0.00 | -4.453 | 0.487 | -1.32 | -1.6 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-CRWV__1h` |
| NASDAQ:CSCO | Cisco | 3437 | 0 |  |  |  | -0.218 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-CSCO__1h` |
| NASDAQ:CSX | CSX Corporation | 3437 | 3 | 100.0 |  | 1.841 | 1.236 | 1.64 | -0.3 | 5/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-CSX__1h` |
| NASDAQ:CTAS | Cintas | 3437 | 0 |  |  |  | 0.594 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-CTAS__1h` |
| NASDAQ:DASH | DoorDash | 3437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-DASH__1h` |
| NASDAQ:DDOG | Datadog | 3437 | 1 | 0.0 | 0.00 | -1.013 | 0.369 | -0.30 | -0.3 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-DDOG__1h` |
| NASDAQ:DXCM | DexCom | 3437 | 0 |  |  |  | -0.181 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-DXCM__1h` |
| NASDAQ:EXC | Exelon | 3441 | 2 | 50.0 | 0.81 | -0.103 | 1.986 | -0.06 | -0.3 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-EXC__1h` |
| NASDAQ:FANG | Diamondback Energy | 3437 | 1 | 100.0 |  | 1.986 | -1.346 | 0.56 | -0.3 | 3/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-FANG__1h` |
| NASDAQ:FAST | Fastenal | 3437 | 3 | 0.0 | 0.00 | -0.691 | -1.093 | -0.61 | -0.6 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-FAST__1h` |
| NASDAQ:FER | Ferrovial | 3438 | 0 |  |  |  | 0.066 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-FER__1h` |
| NASDAQ:FTNT | Fortinet | 3437 | 1 | 0.0 | 0.00 | -1.013 | 1.986 | -0.29 | -0.3 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-FTNT__1h` |
| NASDAQ:GEHC | GE HealthCare | 3437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-GEHC__1h` |
| NASDAQ:GILD | Gilead Sciences | 3437 | 1 | 100.0 |  | 1.986 | 1.369 | 0.57 | -0.1 | 5/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-GILD__1h` |
| NASDAQ:GOOG | Alphabet Inc. | 3437 | 0 |  |  |  | -0.365 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-GOOG__1h` |
| NASDAQ:GOOGL | Alphabet Inc. | 3437 | 1 | 100.0 |  | 1.986 | -0.357 | 0.51 | -0.2 | 4/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-GOOGL__1h` |
| NASDAQ:HON | Honeywell Technologies | 3437 | 2 | 50.0 | 2.17 | 0.612 | -1.013 | 0.35 | -0.3 | 3/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-HON__1h` |
| NASDAQ:HONA | Honeywell Aerospace | 744 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-HONA__1h` |
| NASDAQ:IDXX | Idexx Laboratories | 3437 | 0 |  |  |  | 2.358 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-IDXX__1h` |
| NASDAQ:INTC | Intel | 3437 | 1 | 0.0 | 0.00 | -1.013 | -1.264 | -0.30 | -0.5 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-INTC__1h` |
| NASDAQ:INTU | Intuit | 3437 | 0 |  |  |  | 0.123 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-INTU__1h` |
| NASDAQ:ISRG | Intuitive Surgical | 3437 | 2 | 50.0 | 1.48 | 0.240 | -1.013 | 0.12 | -0.4 | 3/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ISRG__1h` |
| NASDAQ:KDP | Keurig Dr Pepper | 3437 | 1 | 0.0 | 0.00 | -1.013 | -1.013 | -0.30 | -0.7 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-KDP__1h` |
| NASDAQ:KLAC | KLA Corporation | 3437 | 0 |  |  |  | -0.263 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-KLAC__1h` |
| NASDAQ:LIN | Linde plc | 3437 | 1 | 0.0 | 0.00 | -1.121 | 0.108 | -0.33 | -0.5 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-LIN__1h` |
| NASDAQ:LITE | Lumentum | 3437 | 3 | 0.0 | 0.00 | -1.013 | 1.767 | -0.70 | -0.8 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-LITE__1h` |
| NASDAQ:LRCX | Lam Research | 3437 | 2 | 0.0 | 0.00 | -1.643 | 1.018 | -0.96 | -1.1 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-LRCX__1h` |
| NASDAQ:MAR | Marriott International | 3437 | 0 |  |  |  | -0.906 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MAR__1h` |
| NASDAQ:MCHP | Microchip Technology | 3437 | 1 | 100.0 |  | 2.581 | 2.161 | 0.77 | -0.0 | 5/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MCHP__1h` |
| NASDAQ:MDLZ | Mondelez International | 3437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MDLZ__1h` |
| NASDAQ:MELI | Mercado Libre | 3436 | 1 | 100.0 |  | 1.986 |  | 0.53 | -0.2 | 4/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MELI__1h` |
| NASDAQ:META | Meta Platforms | 3437 | 0 |  |  |  | 1.986 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-META__1h` |
| NASDAQ:MNST | Monster Beverage | 3437 | 2 | 50.0 | 2.24 | 0.694 | -1.013 | 0.40 | -0.5 | 4/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MNST__1h` |
| NASDAQ:MPWR | Monolithic Power Systems | 3437 | 0 |  |  |  | -1.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MPWR__1h` |
| NASDAQ:MRNA | Moderna | 3437 | 0 |  |  |  | 1.986 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MRNA__1h` |
| NASDAQ:MRVL | Marvell Technology | 3437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MRVL__1h` |
| NASDAQ:MSFT | Microsoft | 3437 | 1 | 100.0 |  | 2.063 | 0.838 | 0.48 | -0.1 | 5/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MSFT__1h` |
| NASDAQ:MSTR | MicroStrategy | 3437 | 0 |  |  |  | -1.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MSTR__1h` |
| NASDAQ:MU | Micron Technology | 3437 | 1 | 0.0 | 0.00 | -5.114 | 1.044 | -1.48 | -1.5 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-MU__1h` |
| NASDAQ:NBIS | Nebius Group | 3437 | 3 | 0.0 | 0.00 | -1.013 | 1.986 | -0.87 | -0.9 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-NBIS__1h` |
| NASDAQ:NFLX | Netflix, Inc. | 3437 | 0 |  |  |  | -1.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-NFLX__1h` |
| NASDAQ:NVDA | Nvidia | 3437 | 1 | 100.0 |  | 1.986 | -1.013 | 0.59 | -0.3 | 4/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-NVDA__1h` |
| NASDAQ:NXPI | NXP Semiconductors | 3437 | 1 | 0.0 | 0.00 | -1.583 | -1.013 | -0.46 | -0.5 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-NXPI__1h` |
| NASDAQ:ODFL | Old Dominion Freight Line | 3437 | 0 |  |  |  | -0.127 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ODFL__1h` |
| NASDAQ:ORLY | O'Reilly Automotive | 3437 | 1 | 0.0 | 0.00 | -1.013 |  | -0.30 | -0.3 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ORLY__1h` |
| NASDAQ:PANW | Palo Alto Networks | 3437 | 2 | 50.0 | 1.70 | 0.487 | -1.013 | 0.21 | -0.3 | 3/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-PANW__1h` |
| NASDAQ:PAYX | Paychex | 3437 | 2 | 0.0 | 0.00 | -1.013 | 0.488 | -0.60 | -0.7 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-PAYX__1h` |
| NASDAQ:PCAR | Paccar | 3437 | 2 | 50.0 | 1.52 | 0.353 | -0.401 | 0.20 | -0.6 | 3/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-PCAR__1h` |
| NASDAQ:PDD | PDD Holdings | 3437 | 0 |  |  |  | -1.490 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-PDD__1h` |
| NASDAQ:PEP | PepsiCo | 3437 | 1 | 100.0 |  | 2.211 | 0.487 | 0.66 | -0.0 | 5/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-PEP__1h` |
| NASDAQ:PLTR | Palantir Technologies | 3437 | 0 |  |  |  | 0.487 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-PLTR__1h` |
| NASDAQ:PYPL | PayPal | 3437 | 0 |  |  |  | -1.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-PYPL__1h` |
| NASDAQ:QCOM | Qualcomm | 3437 | 0 |  |  |  | 1.986 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-QCOM__1h` |
| NASDAQ:REGN | Regeneron Pharmaceuticals | 3436 | 1 | 0.0 | 0.00 | -1.318 | 0.487 | -0.32 | -0.3 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-REGN__1h` |
| NASDAQ:RKLB | Rocket Lab | 3437 | 1 | 0.0 | 0.00 | -1.713 | -1.013 | -0.51 | -0.6 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-RKLB__1h` |
| NASDAQ:ROP | Roper Technologies | 3437 | 1 | 0.0 | 0.00 | -1.013 | -1.013 | -0.26 | -0.5 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ROP__1h` |
| NASDAQ:ROST | Ross Stores | 3437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-ROST__1h` |
| NASDAQ:SBUX | Starbucks | 3437 | 1 | 100.0 |  | 1.986 | 0.564 | 0.59 | -0.3 | 5/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-SBUX__1h` |
| NASDAQ:SHOP | Shopify | 3437 | 4 | 50.0 | 0.95 | -0.064 | -0.685 | -0.06 | -1.4 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-SHOP__1h` |
| NASDAQ:SNDK | Sandisk | 3091 | 0 |  |  |  | 1.986 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-SNDK__1h` |
| NASDAQ:SNPS | Synopsys | 3437 | 2 | 0.0 | 0.00 | -1.013 | -1.020 | -0.47 | -0.5 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-SNPS__1h` |
| NASDAQ:SPCX | SpaceX | 812 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-SPCX__1h` |
| NASDAQ:STX | Seagate Technology | 3437 | 0 |  |  |  | -0.270 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-STX__1h` |
| NASDAQ:TER | Teradyne | 3437 | 1 | 0.0 | 0.00 | -2.466 | 3.141 | -0.63 | -0.6 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-TER__1h` |
| NASDAQ:TMUS | T-Mobile US | 3437 | 0 |  |  |  | -2.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-TMUS__1h` |
| NASDAQ:TRI | Thomson Reuters | 3437 | 0 |  |  |  | 0.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-TRI__1h` |
| NASDAQ:TSLA | Tesla, Inc. | 3437 | 3 | 33.3 | 1.01 | -0.013 | -1.013 | 0.01 | -0.7 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-TSLA__1h` |
| NASDAQ:TTWO | Take-Two Interactive | 3437 | 0 |  |  |  | 1.986 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-TTWO__1h` |
| NASDAQ:TXN | Texas Instruments | 3437 | 0 |  |  |  | 0.811 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-TXN__1h` |
| NASDAQ:VRTX | Vertex Pharmaceuticals | 3437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-VRTX__1h` |
| NASDAQ:WDAY | Workday, Inc. | 3437 | 0 |  |  |  | -1.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-WDAY__1h` |
| NASDAQ:WDC | Western Digital | 3437 | 0 |  |  |  | 1.236 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-WDC__1h` |
| NASDAQ:WMT | Walmart | 3437 | 0 |  |  |  | -1.097 | 0.00 | 0.0 | 1/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-WMT__1h` |
| NASDAQ:XEL | Xcel Energy | 3437 | 0 |  |  |  | 1.077 | 0.00 | 0.0 | 2/6 | iterate | `batch.1d290a2136c4.nasdaq-intraday-abcd-reversal__NASDAQ-XEL__1h` |

## Caveats

- **Survivorship bias.** Nasdaq-100 is today's list (config/universe/ndx100.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 101 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Costs are thin.** `config/markets.yaml` charges no US commission (a placeholder; most US brokers charge none, the small SEC/FINRA sell fees are not charged) and 2 bps slippage per fill.
- **Long only**: shorts are removed because borrow fees and short availability are not modelled. The rule windows run unchanged on 1h bars (they count bars, not days).
- **Regular hours only**: Yahoo's hourly US bars skip pre- and post-market, so overnight gaps open the day.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.us` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
