---
type: backtest
strategy: "[[NASDAQ Elliott Wave 3 Swing v2]]"
symbols: [NASDAQ Nasdaq-100]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, us, batch]
source: edgewise
updated: 2026-11-29
---
# 2026-11-29 NASDAQ Elliott Wave 3 Swing v2 NASDAQ Nasdaq-100 swing

**Pooled result: works on 48 of 91 stocks with trades (99 tested); pooled OOS expectancy +0.08R over 354 trades: positive but below the gates (needs 0.15R and profit factor 1.3)**

Spec `strategies/nasdaq-elliott-wave3-swing-v2.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading it exits on the first close in profit) · universe Nasdaq-100, 101 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.0% / sell 0.0% / slippage 2.0 bps · lot 1 · long only · account USD 10,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 99 / 91 / 48 |
| Positive share of stocks with trades | 52.7% |
| Median OOS expectancy (R) | 0.006 |
| Pooled OOS trades | 354 |
| Pooled OOS expectancy (R) | 0.076 |
| Pooled OOS win rate | 52.0% |
| Pooled OOS profit factor (in R) | 1.17 |
| Average trade, % of the position (net) | 1.09 |
| Average winner, % of the position (net) | 11.01 |
| Trades reaching the 10% minimum | 33.6% |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 3 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 354 | ✅ |
| min_profit_factor | 1.30 | 1.17 | ❌ |
| max_drawdown_pct | 25 | 17.00 | ✅ |
| min_expectancy_r | 0.15 | 0.08 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.37 | ❌ |
| must_survive_2x_costs | True | 0.16 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

USD 10,000 → **10,150** (1.50%), max drawdown -6.8%, 174 trades taken, 180 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| NASDAQ:MRNA | 3 | 33.3 | 9.69 | 2.071 |
| NASDAQ:AMGN | 4 | 100.0 |  | 1.437 |
| NASDAQ:WMT | 5 | 80.0 | 6.67 | 1.332 |
| NASDAQ:AEP | 6 | 100.0 |  | 1.321 |
| NASDAQ:FER | 3 | 66.7 | 4.45 | 1.202 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| NASDAQ:WDAY | 3 | 0.0 | 0.00 | -1.278 |
| NASDAQ:SBUX | 3 | 0.0 | 0.00 | -1.035 |
| NASDAQ:AMZN | 7 | 28.6 | 0.00 | -0.848 |
| NASDAQ:ODFL | 3 | 33.3 | 0.00 | -0.667 |
| NASDAQ:MCHP | 3 | 33.3 | 0.00 | -0.667 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NASDAQ:AAPL | Apple Inc. | 2239 | 4 | 25.0 | 0.02 | -0.272 | 0.248 | -0.92 | -1.7 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-AAPL__1d` |
| NASDAQ:ABNB | Airbnb | 1498 | 1 | 100.0 |  | 0.368 | -0.604 | 0.32 | -0.8 | 3/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ABNB__1d` |
| NASDAQ:ADBE | Adobe Inc. | 2239 | 2 | 0.0 | 0.00 | -1.002 | 0.301 | -1.47 | -1.6 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ADBE__1d` |
| NASDAQ:ADI | Analog Devices | 2239 | 8 | 50.0 | 1.02 | -0.044 | -0.231 | 0.07 | -1.7 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ADI__1d` |
| NASDAQ:ADP | Automatic Data Processing | 2239 | 5 | 60.0 | 1.54 | 0.185 | -0.252 | 0.87 | -1.6 | 3/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ADP__1d` |
| NASDAQ:ADSK | Autodesk | 2239 | 2 | 0.0 | 0.00 | -0.819 | 0.020 | -1.37 | -2.0 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ADSK__1d` |
| NASDAQ:AEP | American Electric Power | 2239 | 6 | 100.0 |  | 1.321 | 0.552 | 7.22 | -1.4 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-AEP__1d` |
| NASDAQ:ALAB | Astera Labs | 676 | 3 | 33.3 | 0.29 | -0.462 | -1.001 | -1.27 | -1.8 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ALAB__1d` |
| NASDAQ:ALNY | Alnylam Pharmaceuticals | 2239 | 6 | 33.3 | 1.26 | 0.087 | -0.834 | 0.64 | -3.0 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ALNY__1d` |
| NASDAQ:AMAT | Applied Materials | 2239 | 4 | 100.0 |  | 0.702 | 0.278 | 2.00 | -1.3 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-AMAT__1d` |
| NASDAQ:AMD | Advanced Micro Devices | 2239 | 5 | 40.0 | 0.76 | -0.161 | 0.748 | -0.53 | -3.4 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-AMD__1d` |
| NASDAQ:AMGN | Amgen | 2239 | 4 | 100.0 |  | 1.437 | 0.352 | 5.24 | -0.7 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-AMGN__1d` |
| NASDAQ:AMZN | Amazon | 2239 | 7 | 28.6 | 0.00 | -0.848 | -0.513 | -5.13 | -5.9 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-AMZN__1d` |
| NASDAQ:APP | AppLovin | 1413 | 0 |  |  |  | 0.495 | 0.00 | 0.0 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-APP__1d` |
| NASDAQ:ARM | Arm Holdings | 805 | 1 | 100.0 |  | 0.772 | 0.094 | 0.41 | 0.0 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ARM__1d` |
| NASDAQ:ASML | ASML Holding | 2239 | 2 | 50.0 | 1.59 | 0.391 | 0.768 | 0.39 | -1.2 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ASML__1d` |
| NASDAQ:AVGO | Broadcom | 2239 | 8 | 50.0 | 1.20 | -0.018 | 0.600 | 0.57 | -2.9 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-AVGO__1d` |
| NASDAQ:AXON | Axon Enterprise | 2239 | 2 | 50.0 | 0.50 | -0.079 | 0.685 | -0.49 | -1.0 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-AXON__1d` |
| NASDAQ:BKNG | Booking Holdings | 2239 | 3 | 66.7 | 6.85 | 0.453 | 0.444 | 1.15 | -2.2 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-BKNG__1d` |
| NASDAQ:BKR | Baker Hughes | 2239 | 5 | 20.0 | 0.37 | -0.445 | 0.096 | -2.15 | -2.6 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-BKR__1d` |
| NASDAQ:CCEP | Coca-Cola Europacific Partners | 2239 | 5 | 60.0 | 77.30 | 0.879 | 0.164 | 4.40 | -2.2 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-CCEP__1d` |
| NASDAQ:CDNS | Cadence Design Systems | 2239 | 5 | 20.0 | 0.32 | -0.549 | -0.012 | -2.10 | -2.4 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-CDNS__1d` |
| NASDAQ:CEG | Constellation Energy | 1220 | 0 |  |  |  | 0.151 | 0.00 | 0.0 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-CEG__1d` |
| NASDAQ:CMCSA | Comcast | 2239 | 1 | 0.0 | 0.00 | -1.002 | -0.037 | -1.00 | -1.2 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-CMCSA__1d` |
| NASDAQ:COST | Costco | 2239 | 7 | 57.1 | 1.18 | -0.078 | 0.804 | 0.30 | -3.3 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-COST__1d` |
| NASDAQ:CPRT | Copart | 2239 | 0 |  |  |  | 0.578 | 0.00 | 0.0 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-CPRT__1d` |
| NASDAQ:CRWD | CrowdStrike | 1877 | 4 | 100.0 |  | 0.643 | 0.166 | 2.11 | -0.7 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-CRWD__1d` |
| NASDAQ:CRWV | CoreWeave | 420 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-CRWV__1d` |
| NASDAQ:CSCO | Cisco | 2239 | 4 | 50.0 | 2.87 | 0.905 | -0.625 | 2.82 | -1.7 | 3/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-CSCO__1d` |
| NASDAQ:CSX | CSX Corporation | 2239 | 3 | 66.7 | 1.95 | 0.326 | -0.192 | 0.94 | -1.3 | 3/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-CSX__1d` |
| NASDAQ:CTAS | Cintas | 2239 | 3 | 33.3 | 0.97 | -0.098 | 0.940 | -0.06 | -2.8 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-CTAS__1d` |
| NASDAQ:DASH | DoorDash | 1499 | 1 | 100.0 |  | 0.810 | -0.020 | 0.61 | -0.6 | 4/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-DASH__1d` |
| NASDAQ:DDOG | Datadog | 1808 | 4 | 50.0 | 1.77 | 0.176 | 0.738 | 1.14 | -1.0 | 4/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-DDOG__1d` |
| NASDAQ:DXCM | DexCom | 2239 | 2 | 0.0 | 0.00 | -0.736 | -0.350 | -1.40 | -2.1 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-DXCM__1d` |
| NASDAQ:EXC | Exelon | 2239 | 2 | 50.0 | 1.53 | 0.325 | -0.152 | 0.53 | -1.7 | 3/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-EXC__1d` |
| NASDAQ:FANG | Diamondback Energy | 2239 | 5 | 60.0 | 0.71 | -0.178 | 0.372 | -0.46 | -1.7 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-FANG__1d` |
| NASDAQ:FAST | Fastenal | 2239 | 4 | 50.0 | 0.61 | -0.200 | 0.294 | -0.75 | -2.2 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-FAST__1d` |
| NASDAQ:FER | Ferrovial | 2239 | 3 | 66.7 | 4.45 | 1.202 |  | 3.55 | -1.0 | 4/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-FER__1d` |
| NASDAQ:FTNT | Fortinet | 2239 | 2 | 50.0 | 0.14 | -0.620 | -0.212 | -1.18 | -2.0 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-FTNT__1d` |
| NASDAQ:GEHC | GE HealthCare | 991 | 1 | 0.0 | 0.00 | -0.181 | 0.555 | -0.17 | -0.9 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-GEHC__1d` |
| NASDAQ:GILD | Gilead Sciences | 2239 | 6 | 83.3 | 7.46 | 1.059 | -0.104 | 6.28 | -1.2 | 4/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-GILD__1d` |
| NASDAQ:GOOG | Alphabet Inc. | 2239 | 6 | 50.0 | 1.05 | 0.082 | 1.058 | 0.13 | -2.6 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-GOOG__1d` |
| NASDAQ:GOOGL | Alphabet Inc. | 2239 | 6 | 50.0 | 1.52 | 0.213 | 0.622 | 1.36 | -2.5 | 4/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-GOOGL__1d` |
| NASDAQ:HON | Honeywell Technologies | 2239 | 3 | 66.7 | 0.01 | -0.332 | 0.529 | -0.85 | -2.5 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-HON__1d` |
| NASDAQ:IDXX | Idexx Laboratories | 2239 | 5 | 40.0 | 1.98 | 0.497 | 0.204 | 2.49 | -2.0 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-IDXX__1d` |
| NASDAQ:INTC | Intel | 2239 | 5 | 60.0 | 1.04 | 0.006 | 0.046 | 0.07 | -1.5 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-INTC__1d` |
| NASDAQ:INTU | Intuit | 2239 | 4 | 25.0 | 0.13 | -0.626 | 0.220 | -2.16 | -2.5 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-INTU__1d` |
| NASDAQ:ISRG | Intuitive Surgical | 2239 | 4 | 75.0 | 1.16 | 0.221 | 0.460 | 0.14 | -1.4 | 3/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ISRG__1d` |
| NASDAQ:KDP | Keurig Dr Pepper | 2239 | 3 | 33.3 | 0.95 | -0.025 | 0.321 | -0.08 | -2.0 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-KDP__1d` |
| NASDAQ:KLAC | KLA Corporation | 2239 | 4 | 50.0 | 1.11 | 0.072 | 0.195 | 0.18 | -1.2 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-KLAC__1d` |
| NASDAQ:LIN | Linde plc | 2239 | 5 | 40.0 | 0.60 | -0.220 | 0.307 | -1.14 | -3.6 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-LIN__1d` |
| NASDAQ:LITE | Lumentum | 2239 | 2 | 50.0 | 0.83 | -0.100 | 0.467 | -0.16 | -1.5 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-LITE__1d` |
| NASDAQ:LRCX | Lam Research | 2239 | 5 | 80.0 | 4.43 | 0.367 | 0.176 | 2.09 | -1.6 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-LRCX__1d` |
| NASDAQ:MAR | Marriott International | 2239 | 6 | 50.0 | 1.25 | 0.124 | 0.466 | 0.66 | -2.3 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MAR__1d` |
| NASDAQ:MCHP | Microchip Technology | 2239 | 3 | 33.3 | 0.00 | -0.667 | 0.145 | -1.98 | -2.1 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MCHP__1d` |
| NASDAQ:MDLZ | Mondelez International | 2239 | 5 | 40.0 | 0.19 | -0.500 | 0.202 | -2.45 | -3.6 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MDLZ__1d` |
| NASDAQ:MELI | Mercado Libre | 2239 | 0 |  |  |  | -1.001 | 0.00 | 0.0 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MELI__1d` |
| NASDAQ:META | Meta Platforms | 2239 | 4 | 50.0 | 0.85 | 0.059 | 0.299 | -0.16 | -1.2 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-META__1d` |
| NASDAQ:MNST | Monster Beverage | 2239 | 5 | 80.0 | 4.07 | 0.463 | 0.017 | 2.26 | -1.4 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MNST__1d` |
| NASDAQ:MPWR | Monolithic Power Systems | 2239 | 0 |  |  |  | -0.244 | 0.00 | 0.0 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MPWR__1d` |
| NASDAQ:MRNA | Moderna | 2004 | 3 | 33.3 | 9.69 | 2.071 | 0.411 | 5.82 | -0.7 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MRNA__1d` |
| NASDAQ:MRVL | Marvell Technology | 2239 | 3 | 66.7 | 1.68 | 0.134 | -0.059 | 0.57 | -1.1 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MRVL__1d` |
| NASDAQ:MSFT | Microsoft | 2239 | 3 | 33.3 | 0.21 | -0.536 | 0.160 | -1.27 | -1.6 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MSFT__1d` |
| NASDAQ:MSTR | MicroStrategy | 2239 | 4 | 50.0 | 0.78 | -0.157 | 0.108 | -0.39 | -1.9 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MSTR__1d` |
| NASDAQ:MU | Micron Technology | 2239 | 3 | 66.7 | 1.54 | 0.194 | 0.557 | 0.46 | -0.9 | 4/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-MU__1d` |
| NASDAQ:NBIS | Nebius Group | 528 | 0 |  |  |  | 0.463 | 0.00 | 0.0 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-NBIS__1d` |
| NASDAQ:NFLX | Netflix, Inc. | 2239 | 2 | 50.0 | 0.67 | -0.160 | -0.220 | -0.32 | -1.4 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-NFLX__1d` |
| NASDAQ:NVDA | Nvidia | 2239 | 7 | 28.6 | 0.46 | -0.384 | 0.956 | -2.25 | -3.6 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-NVDA__1d` |
| NASDAQ:NXPI | NXP Semiconductors | 2239 | 3 | 33.3 | 0.40 | -0.382 | 0.110 | -1.08 | -1.8 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-NXPI__1d` |
| NASDAQ:ODFL | Old Dominion Freight Line | 2239 | 3 | 33.3 | 0.00 | -0.667 | 0.289 | -1.70 | -2.2 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ODFL__1d` |
| NASDAQ:ORLY | O'Reilly Automotive | 2239 | 3 | 66.7 | 5.03 | 0.751 | 0.519 | 2.20 | -1.6 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ORLY__1d` |
| NASDAQ:PANW | Palo Alto Networks | 2239 | 5 | 40.0 | 0.19 | -0.407 | -0.433 | -1.72 | -2.8 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-PANW__1d` |
| NASDAQ:PAYX | Paychex | 2239 | 5 | 40.0 | 0.00 | -0.407 | 0.343 | -1.70 | -2.1 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-PAYX__1d` |
| NASDAQ:PCAR | Paccar | 2239 | 5 | 60.0 | 0.98 | 0.004 | 0.330 | -0.04 | -2.0 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-PCAR__1d` |
| NASDAQ:PDD | PDD Holdings | 2097 | 1 | 100.0 |  | 0.268 | 0.565 | 0.23 | -0.6 | 4/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-PDD__1d` |
| NASDAQ:PEP | PepsiCo | 2239 | 3 | 100.0 |  | 0.004 | -0.114 | 0.01 | -1.4 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-PEP__1d` |
| NASDAQ:PLTR | Palantir Technologies | 1548 | 2 | 100.0 |  | 0.740 | 0.504 | 1.31 | -0.2 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-PLTR__1d` |
| NASDAQ:PYPL | PayPal | 2239 | 7 | 28.6 | 0.52 | -0.330 | -0.022 | -2.22 | -2.9 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-PYPL__1d` |
| NASDAQ:QCOM | Qualcomm | 2239 | 2 | 50.0 | 1.84 | 0.146 | 0.652 | 0.45 | -0.5 | 3/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-QCOM__1d` |
| NASDAQ:REGN | Regeneron Pharmaceuticals | 2239 | 1 | 100.0 |  | 3.472 | 0.164 | 2.98 | -0.9 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-REGN__1d` |
| NASDAQ:RKLB | Rocket Lab | 1509 | 6 | 83.3 | 2.98 | 0.335 | -0.444 | 1.87 | -1.1 | 4/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-RKLB__1d` |
| NASDAQ:ROP | Roper Technologies | 2239 | 3 | 33.3 | 0.00 | -0.401 | -0.436 | -0.73 | -1.4 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ROP__1d` |
| NASDAQ:ROST | Ross Stores | 2239 | 7 | 57.1 | 1.98 | 0.342 | 0.397 | 2.57 | -1.9 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-ROST__1d` |
| NASDAQ:SBUX | Starbucks | 2239 | 3 | 0.0 | 0.00 | -1.035 | 0.161 | -2.99 | -3.4 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-SBUX__1d` |
| NASDAQ:SHOP | Shopify | 2239 | 3 | 66.7 | 2.23 | 0.561 | 0.143 | 1.55 | -1.3 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-SHOP__1d` |
| NASDAQ:SNDK | Sandisk | 445 | 2 | 50.0 | 0.46 | -0.297 | 0.536 | -0.33 | -0.6 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-SNDK__1d` |
| NASDAQ:SNPS | Synopsys | 2239 | 0 |  |  |  | 0.183 | 0.00 | 0.0 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-SNPS__1d` |
| NASDAQ:STX | Seagate Technology | 2239 | 4 | 75.0 | 2.74 | 0.450 | 0.439 | 1.39 | -1.5 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-STX__1d` |
| NASDAQ:TER | Teradyne | 2239 | 6 | 83.3 | 4.46 | 0.487 | 0.603 | 2.55 | -1.2 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-TER__1d` |
| NASDAQ:TMUS | T-Mobile US | 2239 | 2 | 50.0 | 1.59 | 0.380 | -0.318 | 0.51 | -1.5 | 3/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-TMUS__1d` |
| NASDAQ:TRI | Thomson Reuters | 2239 | 4 | 25.0 | 0.40 | -0.368 | 1.245 | -1.39 | -3.1 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-TRI__1d` |
| NASDAQ:TSLA | Tesla, Inc. | 2239 | 1 | 100.0 |  | 0.698 | 0.460 | 0.39 | -0.3 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-TSLA__1d` |
| NASDAQ:TTWO | Take-Two Interactive | 2239 | 4 | 25.0 | 0.31 | -0.470 | -0.397 | -1.48 | -3.2 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-TTWO__1d` |
| NASDAQ:TXN | Texas Instruments | 2239 | 3 | 33.3 | 1.10 | 0.118 | -0.054 | 0.23 | -2.5 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-TXN__1d` |
| NASDAQ:VRTX | Vertex Pharmaceuticals | 2239 | 7 | 14.3 | 0.34 | -0.468 | 0.230 | -2.62 | -4.4 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-VRTX__1d` |
| NASDAQ:WDAY | Workday, Inc. | 2239 | 3 | 0.0 | 0.00 | -1.278 | 0.332 | -3.36 | -3.5 | 1/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-WDAY__1d` |
| NASDAQ:WDC | Western Digital | 2239 | 6 | 83.3 | 3.12 | 0.294 | 0.253 | 1.45 | -1.0 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-WDC__1d` |
| NASDAQ:WMT | Walmart | 2239 | 5 | 80.0 | 6.67 | 1.332 | 0.078 | 5.51 | -1.6 | 5/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-WMT__1d` |
| NASDAQ:XEL | Xcel Energy | 2239 | 5 | 60.0 | 0.69 | -0.072 | 0.164 | -0.37 | -2.7 | 2/6 | iterate | `batch.6dc304003a17.nasdaq-elliott-wave-3-swing-v2__NASDAQ-XEL__1d` |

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
