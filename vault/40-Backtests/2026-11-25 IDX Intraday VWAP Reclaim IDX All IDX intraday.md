---
type: backtest
strategy: "[[IDX Intraday VWAP Reclaim]]"
symbols: [IDX All IDX]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday VWAP Reclaim IDX All IDX intraday

**Pooled result: works on 54 of 516 stocks with trades (838 tested); pooled OOS expectancy -0.46R over 8561 trades: no edge**

Spec `strategies/idx-intraday-vwap-reclaim.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 838 / 516 / 54 |
| Positive share of stocks with trades | 10.5% |
| Median OOS expectancy (R) | -0.531 |
| Pooled OOS trades | 8561 |
| Pooled OOS expectancy (R) | -0.461 |
| Pooled OOS win rate | 27.7% |
| Pooled OOS profit factor (in R) | 0.50 |
| Average trade, % of the position (net) | -0.92 |
| Average winner, % of the position (net) | 3.35 |
| Trades reaching the 3% minimum | 24.5% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 130 / 3052 / -0.372 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 8561 | ✅ |
| min_profit_factor | 1.30 | 0.50 | ❌ |
| max_drawdown_pct | 25 | 100.00 | ❌ |
| min_expectancy_r | 0.15 | -0.46 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.71 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **35,426,919** (-64.57%), max drawdown -64.8%, 1070 trades taken, 7491 skipped for no room. Hit the 15.0% drawdown halt on 2026-06-04; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:CASA | 10 | 40.0 | 2.56 | 1.343 |
| IDX:BIRD | 3 | 66.7 | 22.88 | 1.112 |
| IDX:AKKU | 4 | 75.0 | 4.18 | 0.996 |
| IDX:DWGL | 4 | 75.0 | 4.19 | 0.995 |
| IDX:WEGE | 5 | 40.0 | 2.04 | 0.834 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:LOPI | 3 | 0.0 | 0.00 | -2.397 |
| IDX:KKGI | 4 | 0.0 | 0.00 | -1.689 |
| IDX:BSSR | 6 | 0.0 | 0.00 | -1.472 |
| IDX:BBSS | 5 | 0.0 | 0.00 | -1.372 |
| IDX:BLTA | 6 | 0.0 | 0.00 | -1.346 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 3107 | 15 | 46.7 | 1.04 | 0.028 | -0.299 | 0.16 | -1.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBCA__1h` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 3106 | 16 | 18.8 | 0.34 | -0.626 | -0.525 | -3.94 | -4.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBRI__1h` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 3106 | 9 | 44.4 | 0.66 | -0.234 | -0.513 | -0.82 | -2.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BMRI__1h` |
| IDX:DCII | PT DCI Indonesia Tbk | 1782 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DCII__1h` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 3102 | 21 | 38.1 | 0.78 | -0.174 | -0.187 | -1.43 | -2.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BREN__1h` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2964 | 14 | 35.7 | 0.85 | -0.114 | -0.300 | -0.62 | -2.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BYAN__1h` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 3105 | 31 | 25.8 | 0.56 | -0.409 | -0.688 | -4.92 | -6.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AMMN__1h` |
| IDX:ASII | PT Astra International Tbk | 3104 | 25 | 28.0 | 0.49 | -0.459 | -0.405 | -4.45 | -6.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASII__1h` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 3105 | 18 | 27.8 | 0.48 | -0.503 | -0.414 | -3.60 | -5.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TLKM__1h` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2156 | 0 |  |  |  | -0.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DNET__1h` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1843 | 0 |  |  |  | 0.748 | 0.00 | 0.0 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMMA__1h` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 3105 | 22 | 27.3 | 0.59 | -0.329 | -0.697 | -2.84 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBNI__1h` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2295 | 3 | 33.3 | 0.38 | -0.913 | -0.220 | -1.10 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SRAJ__1h` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1539 | 0 |  |  |  | 0.723 | 0.00 | 0.0 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MPRO__1h` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 3107 | 17 | 23.5 | 0.46 | -0.473 | -0.373 | -3.16 | -3.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TPIA__1h` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 3104 | 27 | 44.4 | 1.07 | 0.054 | -0.278 | 0.53 | -1.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DSSA__1h` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2766 | 10 | 40.0 | 2.56 | 1.343 | -0.244 | 5.47 | -3.0 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CASA__1h` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 3105 | 16 | 56.2 | 1.29 | 0.157 | -0.561 | 0.98 | -2.3 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ICBP__1h` |
| IDX:UNTR | PT United Tractors Tbk | 3103 | 12 | 41.7 | 0.69 | -0.204 | -0.617 | -1.01 | -1.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UNTR__1h` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 3105 | 24 | 45.8 | 1.10 | 0.065 | -0.545 | 0.61 | -2.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AADI__1h` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 3105 | 25 | 44.0 | 0.65 | -0.279 | -0.364 | -2.79 | -4.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HMSP__1h` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 1865 | 19 | 26.3 | 0.35 | -0.725 | -0.230 | -5.24 | -6.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-EMAS__1h` |
| IDX:BRPT | PT Barito Pacific Tbk | 3105 | 15 | 20.0 | 0.37 | -0.623 | 0.306 | -3.67 | -4.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BRPT__1h` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 3106 | 15 | 33.3 | 0.28 | -0.590 | -0.497 | -3.49 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ADRO__1h` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 3104 | 12 | 25.0 | 0.29 | -1.046 | -0.200 | -4.90 | -5.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PANI__1h` |
| IDX:ANTM | PT Antam (Persero) Tbk | 3107 | 27 | 11.1 | 0.16 | -0.986 | -0.322 | -10.04 | -10.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ANTM__1h` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 3104 | 10 | 50.0 | 0.72 | -0.150 | -0.342 | -0.60 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INDF__1h` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 3105 | 16 | 43.8 | 0.85 | -0.110 | -0.276 | -0.73 | -3.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UNVR__1h` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 3105 | 20 | 20.0 | 0.40 | -0.606 | -0.289 | -4.77 | -5.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BRIS__1h` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 2791 | 13 | 0.0 | 0.00 | -1.247 | 0.035 | -6.21 | -6.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MORA__1h` |
| IDX:BNLI | PT Bank Permata Tbk | 3002 | 0 |  |  |  | -0.137 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BNLI__1h` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 2182 | 13 | 23.1 | 0.51 | -0.432 | -0.410 | -2.24 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CDIA__1h` |
| IDX:BUMI | PT Bumi Resources Tbk | 3108 | 26 | 46.2 | 1.27 | 0.172 | 0.092 | 1.76 | -1.7 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BUMI__1h` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 2417 | 7 | 0.0 | 0.00 | -1.093 | -0.819 | -2.95 | -3.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PGUN__1h` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 3105 | 24 | 29.2 | 0.57 | -0.388 | -0.516 | -3.68 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ADMR__1h` |
| IDX:MEGA | PT Bank Mega Tbk | 2602 | 0 |  |  |  | -0.772 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MEGA__1h` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 3102 | 18 | 22.2 | 0.32 | -0.829 | -0.193 | -5.74 | -5.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BDMN__1h` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 3106 | 34 | 23.5 | 0.40 | -0.567 | -0.368 | -7.44 | -8.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AMRT__1h` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 3105 | 22 | 27.3 | 0.50 | -0.445 | -0.018 | -3.86 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NCKL__1h` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 3105 | 29 | 34.5 | 0.74 | -0.216 | -0.426 | -2.51 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CUAN__1h` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 3103 | 24 | 16.7 | 0.26 | -0.837 | -0.242 | -7.69 | -7.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MDKA__1h` |
| IDX:ISAT | PT Indosat Tbk | 3104 | 24 | 29.2 | 0.55 | -0.417 | -0.170 | -3.89 | -5.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ISAT__1h` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 3106 | 24 | 20.8 | 0.37 | -0.625 | -0.414 | -5.86 | -6.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BRMS__1h` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 3022 | 25 | 32.0 | 0.65 | -0.290 | -0.034 | -3.24 | -4.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IMPC__1h` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 3087 | 3 | 66.7 | 2.28 | 0.559 | -0.842 | 0.64 | -0.6 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GEMS__1h` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 3104 | 4 | 25.0 | 0.66 | -0.221 | 0.414 | -0.35 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BNGA__1h` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 3105 | 27 | 22.2 | 0.43 | -0.556 | -0.154 | -5.86 | -7.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MBMA__1h` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 3104 | 18 | 16.7 | 0.29 | -0.740 | -0.180 | -5.18 | -5.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CPIN__1h` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 3105 | 27 | 22.2 | 0.24 | -0.765 | 0.034 | -7.95 | -8.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PGEO__1h` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 3104 | 11 | 36.4 | 0.73 | -0.210 | -0.064 | -0.93 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PGAS__1h` |
| IDX:INCO | PT Vale Indonesia Tbk | 3102 | 24 | 20.8 | 0.41 | -0.578 | -0.123 | -5.39 | -5.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INCO__1h` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 3105 | 22 | 31.8 | 0.66 | -0.259 | -0.174 | -2.25 | -2.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INKP__1h` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 3108 | 29 | 27.6 | 0.27 | -0.787 | -0.740 | -8.79 | -9.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KLBF__1h` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 3105 | 20 | 40.0 | 0.99 | -0.005 | -0.157 | -0.06 | -2.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PTBA__1h` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 3104 | 24 | 33.3 | 0.47 | -0.566 | -0.197 | -5.40 | -5.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TAPG__1h` |
| IDX:MYOR | PT Mayora Indah Tbk | 3105 | 14 | 28.6 | 0.36 | -0.658 | -0.603 | -3.61 | -4.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MYOR__1h` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 3105 | 19 | 15.8 | 0.29 | -0.682 | -0.477 | -5.03 | -5.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CMRY__1h` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 3105 | 15 | 20.0 | 0.35 | -0.649 | -0.836 | -3.81 | -4.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-EXCL__1h` |
| IDX:GGRM | PT Gudang Garam Tbk | 3103 | 24 | 50.0 | 1.37 | 0.209 | -0.076 | 1.87 | -2.9 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GGRM__1h` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 3106 | 25 | 36.0 | 0.62 | -0.392 | -0.327 | -3.91 | -6.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MEDC__1h` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 3107 | 15 | 26.7 | 0.54 | -0.400 | -0.590 | -2.29 | -2.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GOTO__1h` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 3087 | 22 | 18.2 | 0.37 | -0.662 | -0.265 | -5.64 | -6.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TBIG__1h` |
| IDX:BELI | PT Global Digital Niaga Tbk | 3003 | 0 |  |  |  | -0.662 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BELI__1h` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 3105 | 8 | 12.5 | 0.24 | -0.708 | -0.065 | -2.25 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NISP__1h` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 3103 | 3 | 33.3 | 0.08 | -0.764 | -0.159 | -0.84 | -1.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ITMG__1h` |
| IDX:AKRA | PT AKR Corporindo Tbk | 3128 | 26 | 26.9 | 0.45 | -0.480 | -0.254 | -4.88 | -5.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AKRA__1h` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2590 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BTPN__1h` |
| IDX:PTRO | PT Petrosea Tbk | 3126 | 27 | 44.4 | 1.11 | 0.082 | -0.195 | 0.85 | -2.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PTRO__1h` |
| IDX:FAPA | PT FAP Agri Tbk | 1762 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FAPA__1h` |
| IDX:TINS | PT TIMAH Tbk | 3055 | 35 | 28.6 | 0.54 | -0.380 | -0.364 | -5.18 | -5.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TINS__1h` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2173 | 16 | 25.0 | 0.50 | -0.548 | -1.310 | -3.53 | -5.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BINA__1h` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 3127 | 20 | 20.0 | 0.23 | -0.704 | -0.601 | -5.46 | -5.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SRTG__1h` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 3129 | 29 | 37.9 | 0.68 | -0.250 | -0.435 | -2.88 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TOWR__1h` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 3129 | 29 | 37.9 | 0.57 | -0.489 | -0.133 | -5.67 | -6.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ENRG__1h` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 3122 | 20 | 15.0 | 0.23 | -0.891 | -0.321 | -6.87 | -6.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MTEL__1h` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 3029 | 32 | 28.1 | 0.46 | -0.526 | -0.062 | -6.53 | -8.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JARR__1h` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 3124 | 20 | 30.0 | 0.44 | -0.391 | -0.728 | -3.10 | -3.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ULTJ__1h` |
| IDX:ARCI | PT Archi Indonesia Tbk | 3079 | 28 | 39.3 | 0.85 | -0.124 | -0.266 | -1.38 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ARCI__1h` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 3123 | 12 | 8.3 | 0.17 | -0.903 | -0.329 | -4.24 | -4.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SILO__1h` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 3127 | 24 | 41.7 | 0.48 | -0.583 | -0.526 | -5.52 | -7.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INTP__1h` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 3127 | 25 | 36.0 | 0.68 | -0.234 | -0.383 | -2.33 | -4.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MIKA__1h` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LIFE__1h` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 3127 | 14 | 35.7 | 0.62 | -0.299 | -0.165 | -1.68 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JSMR__1h` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 3001 | 3 | 0.0 | 0.00 | -1.246 | -0.820 | -1.49 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MDIY__1h` |
| IDX:AVIA | PT Avia Avian Tbk | 3127 | 25 | 40.0 | 0.39 | -0.580 | -0.529 | -5.69 | -6.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AVIA__1h` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 3129 | 14 | 42.9 | 1.04 | 0.026 | -0.209 | 0.13 | -2.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AALI__1h` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 3124 | 8 | 25.0 | 0.25 | -0.792 | -0.602 | -2.51 | -3.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PNBN__1h` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2995 | 12 | 8.3 | 0.00 | -1.303 | -0.563 | -5.96 | -6.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMAR__1h` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 3054 | 23 | 39.1 | 0.89 | -0.077 | -0.492 | -0.74 | -3.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VKTR__1h` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 3128 | 19 | 15.8 | 0.24 | -0.761 | -0.251 | -5.61 | -5.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MAPI__1h` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 3129 | 41 | 17.1 | 0.30 | -0.704 | -0.608 | -10.95 | -11.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MAPA__1h` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 3124 | 25 | 36.0 | 0.75 | -0.188 | -0.344 | -1.86 | -3.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TKIM__1h` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2459 | 19 | 26.3 | 0.50 | -0.460 | 0.036 | -3.45 | -4.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GIAA__1h` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1434 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MKPI__1h` |
| IDX:ADES | PT Akasha Wira International Tbk | 2900 | 34 | 20.6 | 0.28 | -0.782 | -0.988 | -9.42 | -9.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ADES__1h` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 3131 | 12 | 33.3 | 0.72 | -0.229 | -0.081 | -1.13 | -2.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-EMTK__1h` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 3127 | 25 | 36.0 | 0.79 | -0.147 | -0.318 | -1.47 | -2.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JPFA__1h` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 2964 | 43 | 37.2 | 0.89 | -0.080 | -0.119 | -1.45 | -5.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NSSS__1h` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 291 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BSWD__1h` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BSIM__1h` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MLPT__1h` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 3126 | 30 | 43.3 | 0.85 | -0.100 | -0.330 | -1.23 | -5.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-POWR__1h` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JRPT__1h` |
| IDX:AUTO | PT Astra Otoparts Tbk | 3125 | 11 | 36.4 | 0.47 | -0.415 | -0.335 | -1.81 | -2.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AUTO__1h` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 3134 | 15 | 33.3 | 0.54 | -0.338 | -0.429 | -1.84 | -3.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBTN__1h` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 2979 | 18 | 22.2 | 0.28 | -0.921 | -0.538 | -6.40 | -6.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CBDK__1h` |
| IDX:PWON | PT Pakuwon Jati Tbk | 3130 | 30 | 23.3 | 0.43 | -0.514 | -0.512 | -6.01 | -7.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PWON__1h` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2907 | 2 | 0.0 | 0.00 | -0.978 | -0.936 | -0.77 | -0.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MLBI__1h` |
| IDX:SOHO | PT Soho Global Health Tbk | 2625 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SOHO__1h` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 3130 | 22 | 36.4 | 0.73 | -0.205 | -0.208 | -1.80 | -3.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DSNG__1h` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 3125 | 6 | 0.0 | 0.00 | -1.472 |  | -3.42 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BSSR__1h` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 2692 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MCOL__1h` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 2554 | 31 | 25.8 | 0.41 | -0.631 | 0.248 | -7.40 | -7.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MGLV__1h` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 3098 | 26 | 19.2 | 0.27 | -0.679 | -0.314 | -6.84 | -6.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CMNT__1h` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 3092 | 3 | 0.0 | 0.00 | -0.931 | -0.632 | -1.11 | -1.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBHI__1h` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 3118 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BNII__1h` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 3033 | 10 | 10.0 | 0.08 | -1.301 | -0.215 | -5.11 | -5.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CARE__1h` |
| IDX:SINI | PT Singaraja Putra Tbk | 2097 | 10 | 50.0 | 1.24 | 0.195 | 0.122 | 0.69 | -1.5 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SINI__1h` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 1522 | 7 | 14.3 | 0.04 | -1.029 | -0.708 | -2.86 | -3.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SUPA__1h` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 2774 | 25 | 24.0 | 0.40 | -0.619 | -0.350 | -6.04 | -6.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PACK__1h` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 3132 | 39 | 17.9 | 0.30 | -0.721 | -0.598 | -10.51 | -10.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BFIN__1h` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 3018 | 9 | 22.2 | 0.40 | -0.582 | -0.266 | -2.08 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ALII__1h` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2527 | 13 | 15.4 | 0.27 | -0.713 | -0.250 | -3.65 | -4.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BNBR__1h` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2991 | 4 | 0.0 | 0.00 | -1.009 | -0.549 | -1.59 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CITA__1h` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 3119 | 19 | 31.6 | 0.43 | -0.491 | -0.371 | -3.67 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-STAA__1h` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 3128 | 23 | 47.8 | 1.00 | 0.005 | -0.272 | 0.01 | -2.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LSIP__1h` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 3128 | 29 | 31.0 | 0.52 | -0.496 | -0.713 | -5.63 | -5.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMGR__1h` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1514 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBSI__1h` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2947 | 4 | 25.0 | 0.47 | -0.497 | -0.498 | -0.79 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FORU__1h` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 3128 | 26 | 38.5 | 0.68 | -0.261 | -0.199 | -2.74 | -5.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BUKA__1h` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2908 | 10 | 10.0 | 0.15 | -0.995 | -0.819 | -3.85 | -4.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AGII__1h` |
| IDX:STTP | PT Siantar Top Tbk | 1264 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-STTP__1h` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 3129 | 24 | 25.0 | 0.36 | -0.653 | -0.216 | -6.12 | -6.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PSAB__1h` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 2339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PRAY__1h` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 3128 | 7 | 28.6 | 0.48 | -0.298 | -0.647 | -0.84 | -1.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SIDO__1h` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 3123 | 10 | 20.0 | 0.32 | -0.509 | -0.382 | -2.01 | -2.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TSPC__1h` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 2491 | 0 |  |  |  | 0.141 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-YUPI__1h` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 3019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GOOD__1h` |
| IDX:DEWA | PT Darma Henwa Tbk | 3127 | 25 | 28.0 | 0.54 | -0.410 | 0.143 | -4.05 | -4.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DEWA__1h` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 3127 | 22 | 27.3 | 0.46 | -0.534 | -0.387 | -4.59 | -5.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BSDE__1h` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 3019 | 1 | 0.0 | 0.00 | -1.004 | -0.073 | -0.29 | -0.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ADMF__1h` |
| IDX:RAJA | PT Rukun Raharja Tbk | 3123 | 25 | 36.0 | 0.78 | -0.170 | 0.029 | -1.73 | -3.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RAJA__1h` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 3125 | 1 | 0.0 | 0.00 | -1.247 | -0.719 | -0.50 | -0.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMSM__1h` |
| IDX:SGER | PT Sumber Global Energy Tbk | 3126 | 50 | 32.0 | 0.61 | -0.335 | -0.498 | -6.55 | -9.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SGER__1h` |
| IDX:CTRA | PT Ciputra Development Tbk | 3124 | 20 | 35.0 | 0.56 | -0.436 | -0.116 | -3.43 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CTRA__1h` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2963 | 28 | 32.1 | 0.69 | -0.265 | -0.153 | -2.93 | -4.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BUVA__1h` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 3126 | 30 | 26.7 | 0.40 | -0.559 | -0.126 | -6.49 | -6.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SIMP__1h` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 3121 | 33 | 36.4 | 0.76 | -0.194 | -0.131 | -2.56 | -5.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SSMS__1h` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 3128 | 26 | 23.1 | 0.39 | -0.635 | -0.579 | -6.41 | -6.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ESSA__1h` |
| IDX:HRUM | PT Harum Energy Tbk | 3130 | 23 | 21.7 | 0.40 | -0.556 | -0.411 | -5.00 | -6.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HRUM__1h` |
| IDX:SCMA | PT Surya Citra Media Tbk | 3130 | 19 | 21.1 | 0.40 | -0.543 | -0.299 | -4.04 | -4.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SCMA__1h` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 3124 | 25 | 24.0 | 0.42 | -0.581 | -0.311 | -5.67 | -6.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MIDI__1h` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2934 | 1 | 0.0 | 0.00 | -1.247 | -1.246 | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CMNP__1h` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2652 | 17 | 35.3 | 0.76 | -0.191 | -0.735 | -1.32 | -2.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMMT__1h` |
| IDX:INDY | PT. Indika Energy Tbk | 3130 | 28 | 32.1 | 0.64 | -0.304 | -0.197 | -3.38 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INDY__1h` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2880 | 48 | 29.2 | 0.57 | -0.386 | -0.516 | -7.04 | -7.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PKPK__1h` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 3126 | 23 | 39.1 | 0.49 | -0.455 | -0.476 | -4.17 | -6.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BTPS__1h` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 3129 | 40 | 37.5 | 0.76 | -0.199 | -0.391 | -3.22 | -4.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ERAA__1h` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1307 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DUTI__1h` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 931 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBMD__1h` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 3129 | 33 | 39.4 | 0.86 | -0.107 | -0.582 | -1.49 | -3.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DMAS__1h` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 1830 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BMAS__1h` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 3128 | 10 | 20.0 | 0.12 | -0.795 | 0.096 | -3.16 | -3.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BJBR__1h` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 2495 | 15 | 53.3 | 1.59 | 0.317 | -1.245 | 1.95 | -1.6 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NATO__1h` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 3128 | 19 | 26.3 | 0.21 | -0.550 | -0.528 | -4.09 | -4.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BJTM__1h` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 2066 | 0 |  |  |  | -1.245 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CLAY__1h` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2849 | 8 | 12.5 | 0.20 | -0.872 | -0.015 | -2.76 | -2.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RISE__1h` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 3124 | 11 | 27.3 | 0.37 | -0.566 | -0.223 | -2.49 | -2.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HEAL__1h` |
| IDX:ABMM | PT ABM Investama Tbk | 3121 | 4 | 25.0 | 0.64 | -0.257 | -0.622 | -0.41 | -1.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ABMM__1h` |
| IDX:ARTO | PT Bank Jago Tbk | 3128 | 25 | 28.0 | 0.55 | -0.401 | -0.670 | -3.95 | -4.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ARTO__1h` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 1470 | 8 | 25.0 | 0.44 | -0.556 | -0.392 | -1.78 | -2.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RLCO__1h` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1980 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INPP__1h` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2921 | 0 |  |  |  | -0.237 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SGRO__1h` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2438 | 6 | 50.0 | 1.81 | 0.598 | -0.562 | 1.41 | -1.3 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BOGA__1h` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2681 | 0 |  |  |  | -0.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SHIP__1h` |
| IDX:BKSL | PT Sentul City Tbk | 3025 | 25 | 24.0 | 0.45 | -0.528 | -0.494 | -5.17 | -6.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BKSL__1h` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 3120 | 3 | 66.7 | 2.10 | 0.469 | -0.806 | 0.56 | -1.0 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TLDN__1h` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 3126 | 15 | 20.0 | 0.22 | -1.232 | 0.081 | -7.21 | -7.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TCPI__1h` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-EPMT__1h` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TFCO__1h` |
| IDX:RMKE | PT RMK Energy Tbk | 2898 | 19 | 21.1 | 0.40 | -0.534 | 0.162 | -4.00 | -4.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RMKE__1h` |
| IDX:TMAS | PT Temas Tbk. | 3123 | 4 | 0.0 | 0.00 | -1.326 | -0.302 | -2.11 | -2.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TMAS__1h` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 3130 | 25 | 20.0 | 0.26 | -0.726 | -0.422 | -7.07 | -7.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBKP__1h` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 2818 | 28 | 7.1 | 0.13 | -0.986 | -0.308 | -10.52 | -10.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VICI__1h` |
| IDX:POLU | PT Golden Flower Tbk | 2128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-POLU__1h` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 3132 | 19 | 31.6 | 0.37 | -0.645 | -0.401 | -4.83 | -6.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ACES__1h` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 3129 | 20 | 25.0 | 0.53 | -0.463 | -0.068 | -3.64 | -4.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HRTA__1h` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 3087 | 14 | 14.3 | 0.25 | -0.751 | -0.356 | -4.13 | -4.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MSIN__1h` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 2955 | 19 | 36.8 | 0.71 | -0.231 | -0.067 | -1.71 | -1.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RATU__1h` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-YULE__1h` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 3127 | 29 | 24.1 | 0.41 | -0.523 | -0.479 | -5.91 | -6.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CNMA__1h` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 2169 | 19 | 52.6 | 1.73 | 0.448 | -0.394 | 3.39 | -2.5 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-COIN__1h` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 3063 | 17 | 35.3 | 0.63 | -0.302 | -0.192 | -2.03 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BIPI__1h` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2429 | 9 | 22.2 | 0.31 | -0.715 | -0.887 | -2.52 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MTLA__1h` |
| IDX:PNLF | PT Panin Financial Tbk | 3125 | 13 | 61.5 | 2.32 | 0.389 | -0.241 | 2.03 | -1.2 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PNLF__1h` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2134 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UNIC__1h` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 3117 | 11 | 9.1 | 0.01 | -1.323 | -0.337 | -5.67 | -5.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MTDL__1h` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 3125 | 25 | 36.0 | 0.77 | -0.173 | -0.081 | -1.74 | -4.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMDR__1h` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2987 | 39 | 15.4 | 0.26 | -0.771 | -0.393 | -11.25 | -12.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MBSS__1h` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2524 | 19 | 10.5 | 0.11 | -0.953 | -0.084 | -7.01 | -7.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GMFI__1h` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 2296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DMND__1h` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 2604 | 25 | 32.0 | 0.65 | -0.296 | -0.349 | -2.93 | -3.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FORE__1h` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 3128 | 25 | 20.0 | 0.35 | -0.623 | -0.002 | -6.00 | -6.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SSIA__1h` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 3094 | 21 | 19.0 | 0.34 | -0.644 | 0.006 | -5.28 | -5.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WIFI__1h` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 3015 | 13 | 23.1 | 0.42 | -0.556 | -0.386 | -2.86 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-APIC__1h` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 3099 | 29 | 41.4 | 0.75 | -0.212 | -0.105 | -2.41 | -3.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-OMED__1h` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 3123 | 3 | 33.3 | 0.08 | -0.767 | -0.390 | -0.91 | -1.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MPMX__1h` |
| IDX:SMRA | PT Summarecon Agung Tbk | 3127 | 29 | 37.9 | 0.65 | -0.295 | -0.366 | -3.42 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMRA__1h` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 3104 | 15 | 40.0 | 0.38 | -0.437 |  | -2.60 | -3.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PBID__1h` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2451 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BALI__1h` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ALDO__1h` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2895 | 0 |  |  |  | -0.191 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TRIM__1h` |
| IDX:CYBR | PT ITSEC Asia Tbk | 3126 | 18 | 22.2 | 0.32 | -0.671 | -0.110 | -4.74 | -4.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CYBR__1h` |
| IDX:ELSA | PT Elnusa Tbk | 3126 | 33 | 33.3 | 0.60 | -0.369 | -0.089 | -4.81 | -5.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ELSA__1h` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TGKA__1h` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 3111 | 6 | 0.0 | 0.00 | -1.247 | -0.631 | -2.95 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DRMA__1h` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 3125 | 28 | 25.0 | 0.42 | -0.519 | -0.407 | -5.64 | -6.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TUGU__1h` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 3012 | 0 |  |  |  | 0.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ANJT__1h` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 3123 | 26 | 42.3 | 1.04 | 0.034 | -0.064 | 0.32 | -3.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TOTL__1h` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 2948 | 28 | 32.1 | 0.66 | -0.285 | 0.098 | -3.16 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INET__1h` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 3106 | 0 |  |  |  | -0.769 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MAYA__1h` |
| IDX:SURE | PT Super Energy Tbk | 1989 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SURE__1h` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 3125 | 10 | 40.0 | 0.74 | -0.147 | -0.477 | -0.60 | -2.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GJTL__1h` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 1770 | 5 | 20.0 | 0.35 | -0.649 |  | -1.29 | -1.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UNSP__1h` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 1606 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BPII__1h` |
| IDX:DKFT | PT Central Omega Resources Tbk | 3127 | 36 | 19.4 | 0.26 | -0.736 | -0.036 | -10.13 | -10.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DKFT__1h` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2829 | 2 | 50.0 | 1.28 | 0.183 |  | 0.15 | -0.5 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CASS__1h` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 2112 | 0 |  |  |  | -0.568 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GGRP__1h` |
| IDX:WBSA | PT BSA Logistics Indonesia Tbk | 993 | 5 | 0.0 | 0.00 | -1.246 | -0.498 | -2.46 | -2.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WBSA__1h` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 3066 | 9 | 0.0 | 0.00 | -1.298 | -0.914 | -4.61 | -4.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ELPI__1h` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 3114 | 48 | 35.4 | 0.77 | -0.190 | -0.471 | -3.51 | -4.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HATM__1h` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 3129 | 25 | 32.0 | 0.65 | -0.295 | -0.270 | -2.94 | -4.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BULL__1h` |
| IDX:ARKO | PT Arkora Hydro Tbk | 2866 | 23 | 30.4 | 0.59 | -0.355 | -0.223 | -3.26 | -4.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ARKO__1h` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 3073 | 2 | 50.0 | 1.43 | 0.251 | -0.365 | 0.21 | -0.7 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SAME__1h` |
| IDX:LPPF | PT MDS Retailing Tbk | 3126 | 3 | 66.7 | 1.80 | 0.332 | -0.721 | 0.39 | -0.6 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LPPF__1h` |
| IDX:BIRD | PT Blue Bird Tbk | 3125 | 3 | 66.7 | 22.88 | 1.112 | -0.420 | 1.33 | -0.2 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BIRD__1h` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 2603 | 4 | 25.0 | 0.46 | -0.500 | -1.276 | -0.80 | -1.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MKAP__1h` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 3120 | 39 | 25.6 | 0.45 | -0.506 | -0.084 | -7.60 | -8.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMIL__1h` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 3124 | 21 | 14.3 | 0.14 | -0.813 | -0.795 | -6.62 | -6.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ARNA__1h` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 3111 | 10 | 40.0 | 0.90 | -0.062 | -0.116 | -0.25 | -2.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MSTI__1h` |
| IDX:ARGO | PT Argo Pantes Tbk | 2355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ARGO__1h` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MASB__1h` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 3125 | 24 | 33.3 | 0.64 | -0.302 | -0.405 | -2.90 | -3.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MARK__1h` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 3029 | 0 |  |  |  | -0.819 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PALM__1h` |
| IDX:PSGO | PT Palma Serasih Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PSGO__1h` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 3059 | 19 | 15.8 | 0.26 | -0.794 | -0.579 | -5.88 | -6.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BEEF__1h` |
| IDX:ASGR | PT Astra Graphia Tbk | 3111 | 28 | 28.6 | 0.62 | -0.337 | -0.444 | -3.71 | -5.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASGR__1h` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 3029 | 6 | 33.3 | 0.13 | -0.725 | -0.476 | -1.98 | -2.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JTPE__1h` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 3075 | 0 |  |  |  | -0.897 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AMAR__1h` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 3116 | 12 | 25.0 | 0.46 | -0.527 | -0.280 | -2.47 | -2.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DAAZ__1h` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 2536 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CBUT__1h` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 3121 | 9 | 33.3 | 0.40 | -0.677 | -0.106 | -2.41 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TBLA__1h` |
| IDX:LPLI | PT Star Pacific Tbk | 2662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LPLI__1h` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 2999 | 0 |  |  |  | -0.404 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KEJU__1h` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 3059 | 18 | 27.8 | 0.43 | -0.507 | -0.201 | -3.61 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KRAS__1h` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 3129 | 22 | 18.2 | 0.27 | -0.706 | -0.030 | -5.98 | -6.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WIIM__1h` |
| IDX:FILM | PT.MD Entertainment Tbk | 2896 | 11 | 36.4 | 0.79 | -0.160 | -0.398 | -0.73 | -2.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FILM__1h` |
| IDX:JECX | PT Nitrasanata Dharma | 680 | 1 | 0.0 | 0.00 | -7.046 | -0.277 | -2.80 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JECX__1h` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 3128 | 20 | 20.0 | 0.35 | -0.648 | -0.169 | -5.09 | -6.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KPIG__1h` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ABDA__1h` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 3129 | 41 | 19.5 | 0.34 | -0.682 | -0.426 | -10.62 | -10.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LPKR__1h` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 3111 | 4 | 50.0 | 0.84 | -0.095 | -0.667 | -0.16 | -1.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NOBU__1h` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 3124 | 18 | 22.2 | 0.46 | -0.523 | -0.126 | -3.71 | -4.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KEEN__1h` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 3107 | 26 | 26.9 | 0.49 | -0.523 | -0.679 | -5.28 | -6.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PRDA__1h` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2516 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JSPT__1h` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 3121 | 26 | 34.6 | 0.74 | -0.211 | -0.412 | -2.21 | -2.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TOBA__1h` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ROCK__1h` |
| IDX:NIRO | PT City Retail Developments Tbk | 2340 | 0 |  |  |  | -1.189 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NIRO__1h` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DAYA__1h` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 3106 | 9 | 22.2 | 0.41 | -0.556 | -0.236 | -2.01 | -2.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ISSP__1h` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 3128 | 7 | 28.6 | 0.56 | -0.392 | -0.718 | -1.10 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AGRO__1h` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 3067 | 2 | 0.0 | 0.00 | -1.351 | -0.770 | -1.07 | -1.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IMAS__1h` |
| IDX:SOCI | PT Soechi Lines Tbk | 3060 | 38 | 42.1 | 1.04 | 0.031 | 0.161 | 0.40 | -3.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SOCI__1h` |
| IDX:MDLA | PT Medela Potentia Tbk | 2588 | 0 |  |  |  | -0.365 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MDLA__1h` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 2896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SAMF__1h` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 2600 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SFAN__1h` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 2195 | 0 |  |  |  | 0.539 | 0.00 | 0.0 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PNGO__1h` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 3119 | 1 | 0.0 | 0.00 | -1.247 | -0.749 | -0.49 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HEXA__1h` |
| IDX:ARII | PT Atlas Resources Tbk | 2902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ARII__1h` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 3108 | 0 |  |  |  | -1.090 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AGRS__1h` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 3040 | 40 | 20.0 | 0.35 | -0.654 | -0.255 | -9.96 | -10.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BWPT__1h` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 3099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TOTO__1h` |
| IDX:UANG | PT Pakuan Tbk | 2784 | 10 | 20.0 | 0.36 | -0.648 | -0.742 | -2.53 | -3.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UANG__1h` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2507 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PORT__1h` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2678 | 14 | 35.7 | 0.80 | -0.158 | -0.185 | -0.90 | -2.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IATA__1h` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2301 | 10 | 50.0 | 1.40 | 0.249 | 0.249 | 0.99 | -1.3 | 4/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MDIA__1h` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2993 | 0 |  |  |  | -0.543 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BNBA__1h` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2582 | 31 | 32.3 | 0.72 | -0.238 | -0.641 | -2.93 | -3.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PSKT__1h` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MAPB__1h` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 3116 | 0 |  |  |  | -0.611 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ROTI__1h` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 3075 | 8 | 0.0 | 0.00 | -1.246 | -0.298 | -3.92 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INPC__1h` |
| IDX:PNIN | PT Paninvest Tbk | 3077 | 0 |  |  |  | -0.802 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PNIN__1h` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 3134 | 30 | 26.7 | 0.52 | -0.417 | -0.403 | -4.93 | -5.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBYB__1h` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2941 | 10 | 10.0 | 0.15 | -0.948 | -0.410 | -3.72 | -3.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CENT__1h` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SDRA__1h` |
| IDX:MGRO | PT Mahkota Group Tbk | 2881 | 33 | 30.3 | 0.38 | -0.492 | -0.675 | -6.31 | -6.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MGRO__1h` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 3102 | 1 | 0.0 | 0.00 | -1.247 | -0.732 | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GOLF__1h` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 3120 | 14 | 28.6 | 0.55 | -0.400 | -0.521 | -2.22 | -2.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BANK__1h` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 3014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MBAP__1h` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BESS__1h` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 3122 | 2 | 0.0 | 0.00 | -0.642 | -0.023 | -0.52 | -1.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RALS__1h` |
| IDX:NICL | PT PAM Mineral Tbk | 3068 | 14 | 21.4 | 0.38 | -0.606 | -0.256 | -3.35 | -4.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NICL__1h` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 3121 | 22 | 27.3 | 0.46 | -0.475 | -0.436 | -4.11 | -4.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WINS__1h` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 3130 | 23 | 26.1 | 0.48 | -0.489 | -0.576 | -4.45 | -5.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KIJA__1h` |
| IDX:LINK | PT Link Net Tbk | 2356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LINK__1h` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FISH__1h` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 357 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BLTZ__1h` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SKRN__1h` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 3113 | 0 |  |  |  | -0.693 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MCOR__1h` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2548 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ALKA__1h` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-OMRE__1h` |
| IDX:MYOH | PT Samindo Resources Tbk | 2567 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MYOH__1h` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1961 | 0 |  |  |  | -0.776 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BCIC__1h` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 3050 | 0 |  |  |  | -0.850 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LPCK__1h` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2991 | 8 | 12.5 | 0.20 | -0.872 | -0.892 | -2.76 | -2.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FPNI__1h` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2556 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BUKK__1h` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2690 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SCCO__1h` |
| IDX:VICO | PT Victoria Investama Tbk | 2882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VICO__1h` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 3122 | 5 | 0.0 | 0.00 | -1.142 | -0.451 | -2.27 | -2.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MAHA__1h` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 3049 | 47 | 42.6 | 0.72 | -0.193 | -0.232 | -3.61 | -7.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AYAM__1h` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1456 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BRAM__1h` |
| IDX:EURO | PT Estee Gold Feet Tbk | 2827 | 21 | 23.8 | 0.42 | -0.579 | -0.435 | -4.75 | -6.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-EURO__1h` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 3097 | 19 | 21.1 | 0.29 | -0.628 | -0.329 | -4.68 | -5.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CPRO__1h` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 2912 | 25 | 24.0 | 0.39 | -0.543 | -0.257 | -5.29 | -6.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MSJA__1h` |
| IDX:BGTG | PT Bank Ganesha Tbk | 3126 | 4 | 0.0 | 0.00 | -1.247 | -0.288 | -1.98 | -2.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BGTG__1h` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 3126 | 13 | 15.4 | 0.26 | -0.787 | -0.277 | -4.00 | -4.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-APLN__1h` |
| IDX:KAEF | PT Kimia Farma Tbk | 3055 | 4 | 0.0 | 0.00 | -1.246 | 0.139 | -1.98 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KAEF__1h` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2832 | 0 |  |  |  | -0.806 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMDM__1h` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2664 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AMAG__1h` |
| IDX:KINO | PT Kino Indonesia Tbk | 2376 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KINO__1h` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 3125 | 21 | 28.6 | 0.42 | -0.526 | -0.586 | -4.34 | -4.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASRI__1h` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 3125 | 3 | 33.3 | 0.34 | -1.145 | -0.265 | -1.36 | -1.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IPCC__1h` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 3126 | 22 | 18.2 | 0.24 | -0.765 | -0.361 | -6.52 | -6.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASSA__1h` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2462 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BOLT__1h` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 3053 | 4 | 0.0 | 0.00 | -1.265 | -0.002 | -2.00 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PBSA__1h` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 2933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IFII__1h` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DVLA__1h` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KMTR__1h` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 3061 | 0 |  |  |  | -0.403 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BACA__1h` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 2976 | 18 | 61.1 | 1.60 | 0.309 | -0.207 | 2.22 | -1.2 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DGWG__1h` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 3028 | 30 | 46.7 | 0.81 | -0.186 | -0.373 | -2.28 | -5.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TEBE__1h` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LPGI__1h` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 3101 | 11 | 36.4 | 0.73 | -0.242 | -0.389 | -1.08 | -1.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JAWA__1h` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 2658 | 30 | 16.7 | 0.37 | -0.656 | -0.792 | -7.60 | -7.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CBRE__1h` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 3107 | 0 |  |  |  | -0.530 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DNAR__1h` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 3031 | 0 |  |  |  | -0.801 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MMLP__1h` |
| IDX:BMHS | PT Bundamedik Tbk | 3081 | 0 |  |  |  | -1.081 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BMHS__1h` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PSSI__1h` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 2938 | 28 | 35.7 | 0.77 | -0.179 | -0.101 | -2.04 | -5.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DOOH__1h` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 3112 | 28 | 21.4 | 0.33 | -0.801 | -1.247 | -8.62 | -9.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BLES__1h` |
| IDX:BISI | PT BISI International Tbk | 3049 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BISI__1h` |
| IDX:VISI | PT Satu Visi Putra Tbk | 3000 | 31 | 16.1 | 0.25 | -0.811 | -0.319 | -9.60 | -10.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VISI__1h` |
| IDX:MTMH | PT Murni Sadar Tbk | 2443 | 0 |  |  |  | -0.446 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MTMH__1h` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CTBN__1h` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 3107 | 1 | 0.0 | 0.00 | -1.247 | -0.043 | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SPTO__1h` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2614 | 0 |  |  |  | -0.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INDR__1h` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 2701 | 0 |  |  |  | -0.820 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PMJS__1h` |
| IDX:NICK | PT Charnic Capital Tbk | 1941 | 0 |  |  |  | -1.463 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NICK__1h` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 3070 | 0 |  |  |  | -0.745 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UCID__1h` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 3012 | 24 | 45.8 | 1.11 | 0.083 | -0.233 | 0.71 | -1.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MMIX__1h` |
| IDX:IFSH | PT Ifishdeco Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IFSH__1h` |
| IDX:MERK | PT Merck Tbk | 2593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MERK__1h` |
| IDX:VOKS | PT Voksel Electric Tbk | 2866 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VOKS__1h` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 3113 | 8 | 0.0 | 0.00 | -1.194 | -0.592 | -3.76 | -3.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IMJS__1h` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 3124 | 23 | 21.7 | 0.21 | -0.966 | -0.343 | -8.56 | -9.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ERAL__1h` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 2987 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SUNI__1h` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 3127 | 4 | 0.0 | 0.00 | -1.689 | -0.198 | -2.67 | -2.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KKGI__1h` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 3089 | 0 |  |  |  | -0.516 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BKSW__1h` |
| IDX:KETR | PT Ketrosden Triasmitra | 3057 | 47 | 31.9 | 0.65 | -0.301 | -0.279 | -5.52 | -6.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KETR__1h` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 3025 | 29 | 34.5 | 0.77 | -0.188 | -0.225 | -2.17 | -4.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HUMI__1h` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 3098 | 11 | 0.0 | 0.00 | -1.247 | -0.269 | -5.33 | -5.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NICE__1h` |
| IDX:PYFA | PT Pyridam Farma Tbk | 3048 | 34 | 20.6 | 0.36 | -0.654 | -0.364 | -8.54 | -9.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PYFA__1h` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2808 | 23 | 13.0 | 0.21 | -0.856 | -0.332 | -7.61 | -7.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MINA__1h` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2719 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SONA__1h` |
| IDX:INDS | PT Indospring Tbk | 2955 | 1 | 0.0 | 0.00 | -1.247 | -1.246 | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INDS__1h` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FMII__1h` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CSAP__1h` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2298 | 0 |  |  |  | -1.311 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BHIT__1h` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AMFG__1h` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2299 | 16 | 6.2 | 0.08 | -1.149 | 3.391 | -7.19 | -7.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BEKS__1h` |
| IDX:TRST | PT Trias Sentosa Tbk | 1904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TRST__1h` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 3008 | 3 | 0.0 | 0.00 | -0.612 | -0.577 | -0.24 | -0.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PNBS__1h` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2959 | 4 | 75.0 | 4.19 | 0.995 | -0.702 | 1.59 | -0.5 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DWGL__1h` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2749 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DLTA__1h` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 2644 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AGAR__1h` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 2949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MKTR__1h` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2975 | 12 | 0.0 | 0.00 | -1.246 | -0.459 | -5.83 | -5.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FAST__1h` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 2981 | 0 |  |  |  | -0.230 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CSRA__1h` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 2868 | 0 |  |  |  | -1.243 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DEPO__1h` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RONY__1h` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 3122 | 2 | 0.0 | 0.00 | -4.334 | -0.364 | -3.44 | -3.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CFIN__1h` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 3104 | 0 |  |  |  | -1.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IPCM__1h` |
| IDX:BVIC | PT Bank Victoria International Tbk | 3109 | 0 |  |  |  | -0.496 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BVIC__1h` |
| IDX:ACST | PT Acset Indonusa Tbk | 2649 | 0 |  |  |  | -0.346 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ACST__1h` |
| IDX:NEST | PT Esta Indonesia Tbk | 3108 | 38 | 31.6 | 0.56 | -0.430 | -0.243 | -6.38 | -7.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NEST__1h` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KBLI__1h` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-POLI__1h` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 3067 | 2 | 0.0 | 0.00 | -1.246 | -0.945 | -1.00 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CARS__1h` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2639 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CEKA__1h` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2214 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-STAR__1h` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HERO__1h` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 3123 | 14 | 7.1 | 0.11 | -0.964 | -0.463 | -5.29 | -5.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JKON__1h` |
| IDX:LTLS | PT Lautan Luas Tbk | 2655 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LTLS__1h` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 3126 | 8 | 12.5 | 0.01 | -0.965 | -0.449 | -3.05 | -3.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MAIN__1h` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 3127 | 2 | 0.0 | 0.00 | -1.246 | -0.619 | -1.00 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMBR__1h` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 3084 | 11 | 27.3 | 0.42 | -0.645 | -1.246 | -2.83 | -3.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PTSN__1h` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 2566 | 11 | 36.4 | 0.75 | -0.198 | -0.614 | -0.89 | -3.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASLI__1h` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 2484 | 30 | 23.3 | 0.42 | -0.570 | -0.316 | -6.65 | -6.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IRSX__1h` |
| IDX:DATA | PT Remala Abadi Tbk | 2995 | 16 | 25.0 | 0.47 | -0.499 | 0.008 | -3.13 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DATA__1h` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 2665 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TRGU__1h` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 1651 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SIPD__1h` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 2940 | 11 | 9.1 | 0.37 | -0.716 | 0.081 | -3.12 | -3.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NETV__1h` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NFCX__1h` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2852 | 22 | 9.1 | 0.14 | -0.938 | -0.377 | -7.95 | -8.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GSMF__1h` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ATIC__1h` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2776 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MLIA__1h` |
| IDX:PANS | PT Panin Sekuritas Tbk | 3035 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PANS__1h` |
| IDX:DILD | PT Intiland Development Tbk | 3103 | 11 | 45.5 | 0.84 | -0.106 | -0.575 | -0.47 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DILD__1h` |
| IDX:GTSI | PT GTS Internasional Tbk | 2706 | 21 | 23.8 | 0.45 | -0.521 | -0.686 | -4.33 | -4.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GTSI__1h` |
| IDX:RANS | PT Rans Entertainmen Indonesia Tbk | 639 | 0 |  |  |  | 1.743 | 0.00 | 0.0 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RANS__1h` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 1907 | 4 | 50.0 | 1.39 | 0.248 |  | 0.39 | -1.0 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BKDP__1h` |
| IDX:SKLT | PT Sekar Laut Tbk | 2862 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SKLT__1h` |
| IDX:BMTR | PT Global Mediacom Tbk | 3104 | 22 | 27.3 | 0.38 | -0.559 | -0.601 | -4.81 | -6.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BMTR__1h` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 2192 | 0 |  |  |  | -0.178 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BLOG__1h` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 3075 | 29 | 17.2 | 0.29 | -0.732 | -0.192 | -8.18 | -9.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-OASA__1h` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 2752 | 19 | 31.6 | 0.64 | -0.313 | 0.036 | -2.37 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-COCO__1h` |
| IDX:ARTA | PT Arthavest Tbk | 1869 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ARTA__1h` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 2171 | 0 |  |  |  | -1.010 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PSAT__1h` |
| IDX:EKAD | PT Ekadharma International Tbk | 2958 | 1 | 0.0 | 0.00 | -1.245 |  | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-EKAD__1h` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2936 | 23 | 30.4 | 0.69 | -0.258 | -0.207 | -2.35 | -3.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NRCA__1h` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 3037 | 2 | 0.0 | 0.00 | -1.244 | -0.505 | -1.00 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BABP__1h` |
| IDX:TPMA | PT Trans Power Marine Tbk | 3104 | 4 | 25.0 | 0.58 | -0.321 | -0.510 | -0.51 | -1.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TPMA__1h` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2847 | 1 | 0.0 | 0.00 | -1.247 | 0.035 | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GWSA__1h` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2003 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TIFA__1h` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1642 | 12 | 25.0 | 0.47 | -0.492 |  | -2.37 | -3.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SQMI__1h` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1854 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TCID__1h` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2971 | 0 |  |  |  | -0.181 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ITMA__1h` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 3104 | 15 | 40.0 | 0.91 | -0.063 | -0.501 | -0.42 | -2.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MNCN__1h` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 3103 | 18 | 33.3 | 0.70 | -0.249 | -0.317 | -1.80 | -4.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BEST__1h` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 910 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RSGK__1h` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 3094 | 3 | 33.3 | 0.73 | -0.220 | -0.542 | -0.27 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WOOD__1h` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2826 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WOMF__1h` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 2691 | 0 |  |  |  | -0.479 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MINE__1h` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 3008 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PDPP__1h` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 2805 | 20 | 20.0 | 0.35 | -0.648 | -0.214 | -5.06 | -6.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-STRK__1h` |
| IDX:BBLD | PT Buana Finance Tbk | 1874 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBLD__1h` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2703 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BUDI__1h` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 2899 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BUAH__1h` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 3104 | 2 | 0.0 | 0.00 | -1.248 | -0.514 | -0.99 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DOID__1h` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 2944 | 22 | 22.7 | 0.40 | -0.567 | -0.542 | -4.89 | -6.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TRIN__1h` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 2986 | 11 | 45.5 | 1.16 | 0.114 | -0.206 | 0.49 | -1.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GRIA__1h` |
| IDX:PTPW | PT Pratama Widya Tbk | 1436 | 6 | 16.7 | 0.28 | -0.754 |  | -1.79 | -1.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PTPW__1h` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 2260 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LFLO__1h` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 3077 | 10 | 20.0 | 0.37 | -0.590 | -0.459 | -2.35 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DMMX__1h` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 3070 | 16 | 12.5 | 0.22 | -0.756 | -0.752 | -4.75 | -5.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BSBK__1h` |
| IDX:TALF | PT Tunas Alfin Tbk | 2556 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TALF__1h` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 946 | 9 | 22.2 | 0.47 | -0.603 |  | -2.10 | -4.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PPRO__1h` |
| IDX:MLPL | PT Multipolar Tbk | 3099 | 23 | 17.4 | 0.30 | -0.726 | -0.168 | -6.48 | -7.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MLPL__1h` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 3068 | 0 |  |  |  | -0.307 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RAAM__1h` |
| IDX:HGII | PT Hero Global Investment Tbk | 2943 | 0 |  |  |  | -0.547 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HGII__1h` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 3052 | 8 | 12.5 | 0.21 | -0.846 | -0.250 | -2.67 | -2.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DGIK__1h` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GHON__1h` |
| IDX:BACH | PT Bach Multi Global Tbk. | 653 | 2 | 50.0 | 1.41 | 0.249 |  | 0.20 | -0.6 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BACH__1h` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1860 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RELI__1h` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2777 | 4 | 25.0 | 0.20 | -0.800 | -0.693 | -1.27 | -1.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MPPA__1h` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 3090 | 0 |  |  |  | -2.614 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AXIO__1h` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2277 | 5 | 0.0 | 0.00 | -1.327 | -2.464 | -2.62 | -2.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ELTY__1h` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TAMU__1h` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 2817 | 28 | 39.3 | 0.90 | -0.072 | 0.759 | -0.87 | -2.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BLUE__1h` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2307 | 6 | 33.3 | 0.70 | -0.252 |  | -0.59 | -1.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MGNA__1h` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 2973 | 0 |  |  |  | -0.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BOLA__1h` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 3009 | 2 | 0.0 | 0.00 | -1.247 | -0.511 | -0.99 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BCAP__1h` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2818 | 0 |  |  |  | -1.245 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SKBM__1h` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2921 | 17 | 23.5 | 0.42 | -0.570 | -0.644 | -3.84 | -4.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GDST__1h` |
| IDX:GULA | PT Aman Agrindo Tbk | 3081 | 46 | 34.8 | 0.70 | -0.238 | -0.262 | -4.33 | -8.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GULA__1h` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2522 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TBMS__1h` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 3094 | 5 | 0.0 | 0.00 | -1.247 | -0.217 | -2.46 | -2.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CAMP__1h` |
| IDX:SPMA | PT Suparma Tbk | 2988 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SPMA__1h` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 2234 | 0 |  |  |  | -0.748 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PGJO__1h` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2435 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RANC__1h` |
| IDX:MITI | PT Mitra Investindo Tbk | 3054 | 20 | 10.0 | 0.24 | -0.852 | -0.466 | -6.64 | -7.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MITI__1h` |
| IDX:FUTR | PT Futura Energi Global Tbk | 2923 | 11 | 9.1 | 0.13 | -0.993 | -0.374 | -4.31 | -4.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FUTR__1h` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 2780 | 0 |  |  |  | 0.317 | 0.00 | 0.0 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KSIX__1h` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 3073 | 0 |  |  |  | -1.086 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JIHD__1h` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2221 | 6 | 0.0 | 0.00 | -1.346 | 3.827 | -3.22 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BLTA__1h` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2114 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GMTD__1h` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2968 | 25 | 36.0 | 0.75 | -0.202 | -0.370 | -2.03 | -3.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MOLI__1h` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2947 | 0 |  |  |  | -0.782 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ADMG__1h` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 2886 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AMOR__1h` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 2278 | 0 |  |  |  | -2.003 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IPTV__1h` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 2978 | 0 |  |  |  | -0.270 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AMAN__1h` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2070 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KDSI__1h` |
| IDX:EMMI | PT Esa Medika Mandiri Tbk | 653 | 2 | 0.0 | 0.00 | -1.247 | -1.247 | -0.99 | -1.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-EMMI__1h` |
| IDX:PPRE | PT PP Presisi Tbk | 3080 | 19 | 36.8 | 1.17 | 0.131 | -0.728 | 0.97 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PPRE__1h` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2415 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MTWI__1h` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 2572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-URBN__1h` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2435 | 15 | 26.7 | 0.51 | -0.448 | -0.519 | -2.69 | -3.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JGLE__1h` |
| IDX:BRNA | PT Berlina Tbk | 1965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BRNA__1h` |
| IDX:GZCO | PT Gozco Plantations Tbk | 3103 | 17 | 11.8 | 0.18 | -0.923 | -0.396 | -6.10 | -6.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GZCO__1h` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2654 | 0 |  |  |  | -1.245 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IPOL__1h` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2822 | 0 |  |  |  | -1.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PJAA__1h` |
| IDX:KOTA | PT DMS Propertindo Tbk | 2539 | 32 | 18.8 | 0.31 | -0.706 | 0.127 | -8.68 | -8.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KOTA__1h` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 910 | 10 | 20.0 | 0.37 | -0.631 | -0.104 | -2.50 | -3.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WMPP__1h` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 2456 | 0 |  |  |  | -0.748 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SOTS__1h` |
| IDX:CITY | PT Natura City Developments Tbk | 3016 | 0 |  |  |  | -0.606 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CITY__1h` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 3037 | 45 | 42.2 | 0.83 | -0.136 | -0.339 | -2.56 | -4.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RSCH__1h` |
| IDX:MPXL | PT MPX Logistics International Tbk | 3080 | 12 | 41.7 | 0.54 | -0.592 | -0.382 | -2.88 | -4.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MPXL__1h` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SHID__1h` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1803 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SOSS__1h` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2349 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BPFI__1h` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 3097 | 19 | 26.3 | 0.55 | -0.329 | -0.295 | -2.48 | -3.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INDO__1h` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2629 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IKBI__1h` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 2614 | 8 | 37.5 | 0.70 | -0.343 |  | -1.11 | -2.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KING__1h` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 3096 | 12 | 41.7 | 1.01 | 0.010 | -0.232 | 0.02 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASLC__1h` |
| IDX:ASPR | PT Asia Pramulia Tbk | 2157 | 27 | 29.6 | 0.56 | -0.383 | -0.108 | -4.08 | -4.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASPR__1h` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 2816 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CBPE__1h` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 2990 | 7 | 28.6 | 0.38 | -0.780 | -0.633 | -2.22 | -2.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IBOS__1h` |
| IDX:ZONE | PT Mega Perintis Tbk | 2356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ZONE__1h` |
| IDX:PEVE | PT. Penta Valent Tbk | 2924 | 0 |  |  |  | -0.249 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PEVE__1h` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 3051 | 2 | 50.0 | 1.55 | 0.341 | 0.032 | 0.27 | -0.8 | 4/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IRRA__1h` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2898 | 25 | 16.0 | 0.29 | -0.729 | -0.209 | -7.05 | -8.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BELL__1h` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 3103 | 2 | 0.0 | 0.00 | -1.248 | -0.506 | -0.99 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WTON__1h` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 3076 | 29 | 27.6 | 0.42 | -0.668 | -0.575 | -7.54 | -7.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VERN__1h` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 2375 | 0 |  |  |  | -1.242 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ATAP__1h` |
| IDX:SAFE | PT Steady Safe Tbk | 2864 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SAFE__1h` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2642 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HDFA__1h` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 2972 | 0 |  |  |  | -0.499 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GUNA__1h` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 3101 | 13 | 30.8 | 0.62 | -0.326 | -0.336 | -1.71 | -1.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMGA__1h` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 2122 | 7 | 28.6 | 0.57 | -0.391 | -0.248 | -1.08 | -1.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WMUU__1h` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 3091 | 22 | 40.9 | 1.01 | 0.013 | -0.416 | 0.08 | -2.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-APEX__1h` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 2991 | 0 |  |  |  | -0.636 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AREA__1h` |
| IDX:PBRX | PT Pan Brothers Tbk | 1820 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PBRX__1h` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KONI__1h` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 3092 | 7 | 28.6 | 0.53 | -0.435 |  | -1.22 | -1.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LABS__1h` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PTSP__1h` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2789 | 34 | 38.2 | 0.84 | -0.126 | -0.625 | -1.75 | -2.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SRSN__1h` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2281 | 17 | 29.4 | 0.38 | -0.911 | -2.883 | -5.83 | -5.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BTEK__1h` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 3104 | 30 | 40.0 | 0.96 | -0.027 | -0.486 | -0.35 | -2.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BDKR__1h` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 3103 | 38 | 31.6 | 0.57 | -0.432 | -0.788 | -6.48 | -8.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DEWI__1h` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 2781 | 3 | 33.3 | 0.69 | -0.253 |  | -0.31 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASPI__1h` |
| IDX:AWAN | PT Era Digital Media Tbk | 3055 | 3 | 33.3 | 0.69 | -0.250 | -0.540 | -0.30 | -0.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AWAN__1h` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2702 | 0 |  |  |  | -1.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JECC__1h` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CLPI__1h` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 2950 | 15 | 33.3 | 0.73 | -0.218 | -0.504 | -1.29 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SWID__1h` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 3007 | 8 | 25.0 | 0.61 | -0.368 | 0.249 | -1.15 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BAJA__1h` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 3030 | 0 |  |  |  | -0.912 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GTRA__1h` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 3102 | 15 | 40.0 | 0.93 | -0.051 | -0.429 | -0.33 | -2.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UNIQ__1h` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 3064 | 0 |  |  |  | -0.793 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PZZA__1h` |
| IDX:BABY | PT Multitrend Indo Tbk | 3014 | 8 | 25.0 | 0.47 | -0.498 | -0.512 | -1.60 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BABY__1h` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2552 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GTBO__1h` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-YPAS__1h` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 2204 | 24 | 25.0 | 0.46 | -0.508 | -0.326 | -4.79 | -4.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PMUI__1h` |
| IDX:WIRG | PT WIR ASIA Tbk | 3106 | 34 | 32.4 | 0.67 | -0.278 | -0.427 | -3.71 | -5.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WIRG__1h` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 2760 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMKL__1h` |
| IDX:SEMA | PT Semacom Integrated Tbk | 3004 | 3 | 33.3 | 0.67 | -0.253 | -0.943 | -0.33 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SEMA__1h` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 3048 | 1 | 100.0 |  | 2.268 | -0.524 | 0.91 | -0.0 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LIVE__1h` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2903 | 0 |  |  |  | -0.560 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MDKI__1h` |
| IDX:RODA | PT Pikko Land Development Tbk | 2292 | 10 | 40.0 | 0.94 | -0.049 | 1.739 | -0.17 | -1.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RODA__1h` |
| IDX:TRIS | PT Trisula International Tbk | 2852 | 0 |  |  |  | -0.998 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TRIS__1h` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2212 | 19 | 31.6 | 0.69 | -0.288 |  | -2.20 | -4.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BIPP__1h` |
| IDX:PRIM | PT Royal Prima Tbk | 3080 | 16 | 37.5 | 0.73 | -0.211 | -0.731 | -1.37 | -1.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PRIM__1h` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2149 | 6 | 16.7 | 0.40 | -0.954 |  | -2.36 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VIVA__1h` |
| IDX:GLVA | PT Galva Technologies Tbk | 2431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GLVA__1h` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 2659 | 14 | 28.6 | 0.58 | -0.371 | -0.628 | -2.09 | -2.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FOLK__1h` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 3054 | 33 | 42.4 | 1.00 | -0.001 | -0.634 | -0.04 | -4.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PEGE__1h` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 3099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CHIP__1h` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2059 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GDYR__1h` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 2199 | 3 | 33.3 | 0.70 | -0.251 | -0.685 | -0.30 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CHEK__1h` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 2894 | 1 | 0.0 | 0.00 | -1.244 | -0.702 | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IDEA__1h` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IDPR__1h` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2558 | 16 | 18.8 | 0.34 | -0.674 | -0.073 | -4.23 | -4.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PADI__1h` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 1196 | 4 | 75.0 | 4.18 | 0.996 |  | 1.59 | -0.5 | 4/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AKKU__1h` |
| IDX:MDLN | PT Modernland Realty Tbk | 2971 | 0 |  |  |  | -0.520 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MDLN__1h` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 2815 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KMDS__1h` |
| IDX:BAYU | PT Bayu Buana Tbk | 2856 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BAYU__1h` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 3082 | 0 |  |  |  | -0.684 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HAIS__1h` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 3004 | 8 | 12.5 | 0.20 | -0.873 |  | -2.75 | -3.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HYGN__1h` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 3097 | 22 | 36.4 | 0.71 | -0.234 | -0.657 | -2.01 | -3.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UNTD__1h` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 3026 | 26 | 15.4 | 0.26 | -0.765 | -0.436 | -7.69 | -7.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LEAD__1h` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 2632 | 0 |  |  |  | -1.246 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CRAB__1h` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2960 | 0 |  |  |  | -0.632 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PANR__1h` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 3033 | 0 |  |  |  | -0.051 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NELY__1h` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 3014 | 0 |  |  |  | -0.781 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DGNS__1h` |
| IDX:SULI | PT SLJ Global Tbk | 3031 | 7 | 0.0 | 0.00 | -1.247 | -0.526 | -3.43 | -3.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SULI__1h` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 3104 | 15 | 13.3 | 0.21 | -0.848 | -0.213 | -4.96 | -5.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ELIT__1h` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 3029 | 3 | 66.7 | 2.16 | 0.457 | -0.703 | 0.57 | -0.5 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SURI__1h` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2719 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SSTM__1h` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 2885 | 1 | 0.0 | 0.00 | -1.242 | -0.648 | -0.50 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CASH__1h` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2643 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VRNA__1h` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2805 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KBLM__1h` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 3101 | 30 | 26.7 | 0.46 | -0.498 | -0.294 | -5.85 | -5.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GPRA__1h` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 2678 | 0 |  |  |  | -1.242 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SCNP__1h` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2203 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TARA__1h` |
| IDX:EAST | PT Eastparc Hotel Tbk | 3092 | 0 |  |  |  | -0.746 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-EAST__1h` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DART__1h` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 3082 | 23 | 17.4 | 0.30 | -0.721 | -0.735 | -6.45 | -6.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MUTU__1h` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 3101 | 11 | 18.2 | 0.32 | -0.672 | -0.742 | -2.93 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AISA__1h` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 2778 | 12 | 25.0 | 0.45 | -0.539 | -0.373 | -2.54 | -3.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FUJI__1h` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 3091 | 10 | 30.0 | 0.59 | -0.350 | -0.543 | -1.42 | -1.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NIKL__1h` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 2639 | 0 |  |  |  | -1.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FITT__1h` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 2744 | 34 | 47.1 | 1.23 | 0.154 | -0.480 | 2.08 | -2.3 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KOCI__1h` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 2844 | 5 | 0.0 | 0.00 | -1.372 | -0.403 | -2.72 | -2.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBSS__1h` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2563 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RIGS__1h` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TYRE__1h` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2416 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AKPI__1h` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 2573 | 15 | 20.0 | 0.34 | -0.648 | -0.450 | -3.84 | -5.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ZATA__1h` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 2126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HRME__1h` |
| IDX:BOAT | PT Newport Marine Services TBK | 3100 | 6 | 66.7 | 2.12 | 0.465 | -0.606 | 1.11 | -1.0 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BOAT__1h` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 3094 | 0 |  |  |  | -0.186 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MHKI__1h` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 2901 | 18 | 16.7 | 0.27 | -0.760 | 1.751 | -5.41 | -5.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HBAT__1h` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2626 | 23 | 21.7 | 0.44 | -0.553 | -0.347 | -4.99 | -5.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DPUM__1h` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 945 | 0 |  |  |  | 0.744 | 0.00 | 0.0 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TGUK__1h` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-APLI__1h` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 2638 | 0 |  |  |  | -1.394 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UDNG__1h` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 3091 | 36 | 22.2 | 0.25 | -0.695 | 0.029 | -9.54 | -10.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BSML__1h` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 2980 | 9 | 11.1 | 0.17 | -0.920 |  | -3.26 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CCSI__1h` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 2712 | 5 | 0.0 | 0.00 | -1.250 |  | -2.44 | -2.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ENAK__1h` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 3028 | 33 | 27.3 | 0.51 | -0.459 | -0.638 | -5.88 | -6.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AHAP__1h` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 2575 | 21 | 23.8 | 0.44 | -0.528 | -0.015 | -4.37 | -4.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HOPE__1h` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 3078 | 31 | 41.9 | 1.06 | 0.048 | -0.116 | 0.54 | -2.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UVCR__1h` |
| IDX:KOKA | PT Koka Indonesia Tbk | 2899 | 17 | 17.6 | 0.30 | -0.724 | -0.556 | -4.81 | -5.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KOKA__1h` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2997 | 14 | 21.4 | 0.38 | -0.606 | -0.824 | -3.35 | -3.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BBRM__1h` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 3070 | 16 | 18.8 | 0.25 | -0.713 | -0.912 | -4.48 | -5.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KOBX__1h` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 2920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-UFOE__1h` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 2839 | 4 | 50.0 | 1.38 | 0.249 | -1.245 | 0.39 | -0.5 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ESTA__1h` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 2032 | 9 | 22.2 | 0.84 | -0.148 | 0.586 | -0.57 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TRUE__1h` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2689 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GOLD__1h` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NASA__1h` |
| IDX:HALO | PT Haloni Jane Tbk | 3003 | 17 | 11.8 | 0.19 | -0.895 | -0.631 | -5.93 | -6.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HALO__1h` |
| IDX:POLA | PT Pool Advista Finance Tbk | 2384 | 24 | 33.3 | 0.72 | -0.237 | -0.649 | -2.22 | -2.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-POLA__1h` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BMSR__1h` |
| IDX:CRSN | PT Carsurin Tbk | 2980 | 0 |  |  |  | -0.200 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CRSN__1h` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 3104 | 16 | 31.2 | 0.64 | -0.262 | -0.544 | -1.71 | -3.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HOKI__1h` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 3093 | 23 | 26.1 | 0.54 | -0.404 | -0.511 | -3.66 | -3.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MSKY__1h` |
| IDX:DYAN | PT Dyandra Media International Tbk | 3075 | 2 | 0.0 | 0.00 | -1.244 |  | -1.00 | -1.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DYAN__1h` |
| IDX:VAST | PT Vastland Indonesia Tbk | 3026 | 6 | 0.0 | 0.00 | -1.246 | -0.286 | -2.96 | -3.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VAST__1h` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 2981 | 49 | 32.7 | 0.69 | -0.265 | -0.378 | -5.03 | -6.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMLE__1h` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 2967 | 10 | 10.0 | 0.16 | -0.883 | -0.466 | -3.49 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INOV__1h` |
| IDX:WINE | PT HATTEN BALI Tbk | 2982 | 0 |  |  |  | -1.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WINE__1h` |
| IDX:PADA | PT Personel Alih Daya Tbk | 2577 | 18 | 38.9 | 0.89 | -0.084 | -0.748 | -0.62 | -1.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PADA__1h` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 3073 | 5 | 40.0 | 2.04 | 0.834 | -0.435 | 1.59 | -1.0 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WEGE__1h` |
| IDX:PIPA | PT Oxala Energy International Tbk | 2667 | 34 | 23.5 | 0.42 | -0.578 | -0.346 | -7.59 | -7.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PIPA__1h` |
| IDX:BATR | PT Benteng Api Technic Tbk | 3054 | 0 |  |  |  | -1.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BATR__1h` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 2946 | 19 | 26.3 | 0.50 | -0.460 | -0.531 | -3.47 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RMKO__1h` |
| IDX:MICE | PT Multi Indocitra Tbk | 2090 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MICE__1h` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 3099 | 5 | 40.0 | 0.94 | -0.048 | -0.621 | -0.09 | -1.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KLAS__1h` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 2978 | 19 | 21.1 | 0.38 | -0.617 | -0.469 | -4.61 | -5.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TOSK__1h` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 2980 | 10 | 0.0 | 0.00 | -1.246 | -0.190 | -4.88 | -4.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SOFA__1h` |
| IDX:ANDI | PT Andira Agro, Tbk | 2280 | 3 | 0.0 | 0.00 | -1.241 |  | -1.51 | -1.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ANDI__1h` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TRUS__1h` |
| IDX:SATU | PT Kota Satu Properti Tbk | 2891 | 0 |  |  |  | -0.555 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SATU__1h` |
| IDX:JELI | PT Niramas Utama Tbk. | 660 | 0 |  |  |  | -1.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JELI__1h` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 2540 | 14 | 57.1 | 1.84 | 0.461 | -0.501 | 2.58 | -2.0 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KDTN__1h` |
| IDX:PTPS | PT Pulau Subur Tbk | 3098 | 0 |  |  |  | -0.382 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PTPS__1h` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASRM__1h` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 3097 | 29 | 31.0 | 0.63 | -0.307 | -0.767 | -3.50 | -5.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MPIX__1h` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 2949 | 13 | 7.7 | 0.12 | -1.017 | -0.975 | -5.15 | -5.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NAYZ__1h` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 3005 | 19 | 36.8 | 1.17 | 0.141 | 0.110 | 1.02 | -3.7 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TMPO__1h` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2932 | 0 |  |  |  | -0.387 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CSIS__1h` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SDPC__1h` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 2969 | 16 | 25.0 | 0.63 | -0.366 | -0.377 | -2.31 | -3.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NZIA__1h` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 2543 | 29 | 20.7 | 0.30 | -0.853 | -0.162 | -9.50 | -10.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MEJA__1h` |
| IDX:HOMI | PT Grand House Mulia Tbk | 2818 | 0 |  |  |  | -0.679 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HOMI__1h` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 3095 | 6 | 16.7 | 0.28 | -0.747 | -0.773 | -1.79 | -1.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-OKAS__1h` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2383 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PNSE__1h` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 1873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BTON__1h` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2270 | 8 | 37.5 | 0.95 | -0.077 | 2.322 | -0.13 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IKAI__1h` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2400 | 19 | 21.1 | 0.48 | -0.580 | -0.432 | -4.27 | -7.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ESTI__1h` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2280 | 9 | 11.1 | 0.18 | -0.911 |  | -3.23 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KREN__1h` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 3066 | 7 | 57.1 | 2.14 | 0.610 | -0.492 | 1.72 | -1.2 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DOSS__1h` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 2875 | 15 | 33.3 | 0.53 | -0.391 | -0.754 | -2.32 | -2.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JATI__1h` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 2284 | 15 | 26.7 | 0.48 | -0.494 | -0.541 | -2.93 | -5.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CSMI__1h` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 3040 | 22 | 22.7 | 0.49 | -0.486 | -0.500 | -4.21 | -5.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TRON__1h` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AMIN__1h` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 2940 | 4 | 0.0 | 0.00 | -1.246 | -1.247 | -1.98 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-YOII__1h` |
| IDX:BINO | PT Perma Plasindo Tbk | 2961 | 0 |  |  |  | -0.249 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BINO__1h` |
| IDX:PEHA | PT Phapros Tbk | 2817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PEHA__1h` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 3101 | 21 | 33.3 | 0.73 | -0.222 | -0.474 | -1.88 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PART__1h` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 2925 | 6 | 33.3 | 0.87 | -0.093 | -0.392 | -0.21 | -1.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SOLA__1h` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 2376 | 27 | 25.9 | 0.52 | -0.436 | -0.481 | -4.56 | -5.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DKHH__1h` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 1693 | 0 |  |  |  | -0.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PJHB__1h` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 3092 | 2 | 0.0 | 0.00 | -1.245 | -0.442 | -1.00 | -1.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NAIK__1h` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 3084 | 0 |  |  |  | -0.422 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HAJJ__1h` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 2973 | 0 |  |  |  | -0.531 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TFAS__1h` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 3099 | 8 | 12.5 | 0.20 | -0.874 | -0.224 | -2.75 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VTNY__1h` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 3071 | 0 |  |  |  | -0.892 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RELF__1h` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 3102 | 13 | 38.5 | 0.87 | -0.095 | -0.431 | -0.52 | -2.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IOTF__1h` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 3101 | 3 | 0.0 | 0.00 | -1.246 | -0.495 | -1.49 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CGAS__1h` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2897 | 7 | 14.3 | 0.05 | -1.084 |  | -3.01 | -3.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BPTR__1h` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KBAG__1h` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 2501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IKPM__1h` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2425 | 0 |  |  |  | -1.245 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASJT__1h` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 2737 | 18 | 5.6 | 0.09 | -1.079 | -0.592 | -7.51 | -7.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-REAL__1h` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 2959 | 9 | 22.2 | 0.46 | -0.477 | 0.450 | -1.70 | -2.0 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BAIK__1h` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SAPX__1h` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LPIN__1h` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 3027 | 2 | 0.0 | 0.00 | -1.246 | -0.263 | -1.00 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WAPO__1h` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1905 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PDES__1h` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-APII__1h` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 2938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BOBA__1h` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 3012 | 7 | 42.9 | 1.04 | 0.036 | -0.145 | 0.08 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BEER__1h` |
| IDX:MANG | PT Manggung Polahraya Tbk | 3090 | 0 |  |  |  | -0.308 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MANG__1h` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASMI__1h` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2685 | 0 |  |  |  | -0.751 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AIMS__1h` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 2931 | 21 | 19.0 | 0.31 | -0.759 |  | -6.19 | -6.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WGSH__1h` |
| IDX:PRDL | PT Prodia Diagnostic Line Tbk | 646 | 0 |  |  |  | -1.248 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PRDL__1h` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 3031 | 1 | 0.0 | 0.00 | -1.247 | -1.242 | -0.50 | -0.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AKSI__1h` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASDM__1h` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CAKK__1h` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 3061 | 19 | 31.6 | 0.56 | -0.375 | -0.935 | -2.80 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-EMDE__1h` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 2273 | 1 | 0.0 | 0.00 | -1.241 | -1.627 | -0.51 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PURA__1h` |
| IDX:CINT | PT Chitose Internasional Tbk | 2956 | 0 |  |  |  | -0.606 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CINT__1h` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 2652 | 18 | 33.3 | 0.78 | -0.189 | -0.212 | -1.33 | -2.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASHA__1h` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 2818 | 0 |  |  |  | -0.810 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MAXI__1h` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RDTX__1h` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 2146 | 15 | 40.0 | 0.93 | -0.051 |  | -0.33 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TAMA__1h` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 2359 | 6 | 16.7 | 0.28 | -0.748 | -0.236 | -1.78 | -1.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NTBK__1h` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 3027 | 1 | 0.0 | 0.00 | -1.247 | -1.241 | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MCAS__1h` |
| IDX:VINS | PT Victoria Insurance Tbk | 2694 | 0 |  |  |  | -0.374 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-VINS__1h` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 2920 | 0 |  |  |  | -0.703 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-OBAT__1h` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2952 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HELI__1h` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2604 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INCI__1h` |
| IDX:ERTX | PT Eratex Djaja Tbk | 3075 | 0 |  |  |  | -0.556 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ERTX__1h` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 3102 | 1 | 100.0 |  | 1.743 | -0.469 | 0.70 | 0.0 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ACRO__1h` |
| IDX:LAPD | PT Leyand International Tbk | 2551 | 27 | 22.2 | 0.41 | -0.581 | -0.600 | -6.11 | -6.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LAPD__1h` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 3047 | 5 | 0.0 | 0.00 | -1.058 | -0.767 | -2.09 | -2.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ECII__1h` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MRAT__1h` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 3027 | 0 |  |  |  | -0.367 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ZYRX__1h` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 2985 | 0 |  |  |  | -0.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ITIC__1h` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 2271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SAGE__1h` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 2700 | 11 | 0.0 | 0.00 | -1.246 | -0.310 | -5.36 | -5.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NPGF__1h` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 2767 | 11 | 18.2 | 0.28 | -0.875 | 0.223 | -3.75 | -4.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AYLS__1h` |
| IDX:KBLV | PT First Media Tbk | 2674 | 13 | 46.2 | 0.82 | -0.195 | -0.569 | -1.03 | -3.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KBLV__1h` |
| IDX:TRJA | PT Transkon Jaya Tbk | 2927 | 0 |  |  |  | -1.246 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TRJA__1h` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 3011 | 0 |  |  |  | -1.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LPPS__1h` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 2417 | 18 | 27.8 | 0.54 | -0.414 | 1.743 | -2.98 | -4.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-EPAC__1h` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 2927 | 22 | 31.8 | 0.62 | -0.326 | -0.389 | -2.86 | -4.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SLIS__1h` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ASBI__1h` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 884 | 4 | 0.0 | 0.00 | -1.009 | -0.006 | -1.60 | -1.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FWCT__1h` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 2966 | 2 | 0.0 | 0.00 | -1.246 |  | -1.00 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GRPM__1h` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 2670 | 3 | 0.0 | 0.00 | -1.242 | -1.245 | -1.51 | -1.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DADA__1h` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 3014 | 21 | 19.0 | 0.40 | -0.610 | -0.182 | -5.01 | -5.3 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PSDN__1h` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2993 | 0 |  |  |  | -0.555 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RUIS__1h` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 3103 | 23 | 26.1 | 0.50 | -0.461 | -0.167 | -4.20 | -4.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DIVA__1h` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 884 | 1 | 0.0 | 0.00 | -1.247 | -0.349 | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DSFI__1h` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 2988 | 25 | 24.0 | 0.38 | -0.686 | -0.497 | -6.71 | -8.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GPSO__1h` |
| IDX:INTD | PT Inter Delta Tbk | 2696 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INTD__1h` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 3088 | 7 | 57.1 | 1.44 | 0.242 | -0.729 | 0.67 | -1.0 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WEHA__1h` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 3023 | 8 | 25.0 | 0.55 | -0.376 | -0.337 | -1.17 | -1.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ATLA__1h` |
| IDX:LION | PT Lion Metal Works Tbk | 2790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LION__1h` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2883 | 0 |  |  |  | -0.495 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LMPI__1h` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 2343 | 1 | 0.0 | 0.00 | -1.243 | -0.041 | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NINE__1h` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2530 | 0 |  |  |  | 0.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PUDP__1h` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 2663 | 11 | 9.1 | 0.21 | -0.932 |  | -4.03 | -5.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LUCY__1h` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 3027 | 22 | 27.3 | 0.53 | -0.414 | -0.455 | -3.61 | -4.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FIRE__1h` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 2819 | 0 |  |  |  | -1.010 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KLIN__1h` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 3062 | 16 | 18.8 | 0.35 | -0.615 | -0.493 | -3.92 | -4.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PAMG__1h` |
| IDX:TIRA | PT Tira Austenite Tbk | 2674 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TIRA__1h` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 2674 | 29 | 34.5 | 0.75 | -0.208 | -0.508 | -2.40 | -4.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KAQI__1h` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2489 | 30 | 16.7 | 0.28 | -0.762 | -0.606 | -8.74 | -9.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SDMU__1h` |
| IDX:PTMP | PT Mitra Pack Tbk | 3103 | 19 | 36.8 | 0.79 | -0.176 | -0.439 | -1.32 | -3.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PTMP__1h` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2918 | 0 |  |  |  | -1.253 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KOPI__1h` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 2272 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BAUT__1h` |
| IDX:OBMD | PT OBM Drilchem Tbk | 2994 | 0 |  |  |  | -0.517 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-OBMD__1h` |
| IDX:PTIS | PT Indo Straits Tbk | 769 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PTIS__1h` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 3092 | 11 | 18.2 | 0.31 | -0.703 | -0.561 | -3.05 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NASI__1h` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2518 | 13 | 7.7 | 0.12 | -1.016 | -1.243 | -5.17 | -5.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LAND__1h` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 2513 | 34 | 20.6 | 0.36 | -0.631 | -0.297 | -8.23 | -8.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-YELO__1h` |
| IDX:MBTO | PT Martina Berto Tbk | 2941 | 14 | 14.3 | 0.13 | -0.870 | -0.524 | -4.76 | -4.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MBTO__1h` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2454 | 20 | 25.0 | 0.49 | -0.453 | -0.414 | -3.53 | -4.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DFAM__1h` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2189 | 10 | 30.0 | 0.55 | -0.399 | -0.498 | -1.58 | -3.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RBMS__1h` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 2748 | 5 | 0.0 | 0.00 | -1.247 | -0.862 | -2.46 | -2.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WOWS__1h` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MSIE__1h` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-FLMC__1h` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 3062 | 34 | 35.3 | 1.40 | 0.315 | -0.767 | 4.35 | -4.1 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-OILS__1h` |
| IDX:PURI | PT Puri Global Sukses Tbk | 2957 | 7 | 0.0 | 0.00 | -1.288 | -0.975 | -3.55 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PURI__1h` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 2787 | 0 |  |  |  | -0.731 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AMMS__1h` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 3100 | 45 | 8.9 | 0.14 | -1.015 | 0.037 | -16.83 | -16.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-NANO__1h` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2944 | 0 |  |  |  | -0.774 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GEMA__1h` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PGLI__1h` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2280 | 6 | 33.3 | 0.80 | -0.310 | 2.184 | -0.58 | -2.9 | 2/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TAXI__1h` |
| IDX:LABA | PT Green Power Group Tbk | 2664 | 28 | 28.6 | 0.54 | -0.411 | -0.897 | -4.51 | -5.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LABA__1h` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 2555 | 17 | 41.2 | 0.76 | -0.175 | -0.297 | -1.21 | -2.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ESIP__1h` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 2318 | 14 | 21.4 | 0.37 | -0.632 | -0.251 | -3.50 | -4.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ENZO__1h` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 3061 | 12 | 58.3 | 1.93 | 0.498 | -0.482 | 2.40 | -2.2 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JAYA__1h` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 3033 | 3 | 33.3 | 0.70 | -0.250 |  | -0.30 | -1.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SBMA__1h` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 3079 | 13 | 15.4 | 0.25 | -0.785 | -0.348 | -4.02 | -4.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ISEA__1h` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 2539 | 15 | 33.3 | 0.61 | -0.373 | -0.704 | -2.24 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MEDS__1h` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 2278 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BAPI__1h` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 2840 | 28 | 21.4 | 0.35 | -0.640 | -0.593 | -6.92 | -6.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LAJU__1h` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 3021 | 12 | 50.0 | 1.39 | 0.248 | -0.231 | 1.21 | -1.2 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RGAS__1h` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 2550 | 11 | 18.2 | 0.31 | -0.703 | -0.541 | -3.05 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-GRPH__1h` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 2971 | 0 |  |  |  | -1.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SMKM__1h` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2499 | 21 | 42.9 | 1.05 | 0.035 | -0.055 | 0.28 | -1.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ICON__1h` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 2996 | 0 |  |  |  | -1.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-OLIV__1h` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 2202 | 12 | 33.3 | 0.39 | -0.477 | -0.786 | -2.27 | -2.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MERI__1h` |
| IDX:CTTH | PT Citatah Tbk | 2150 | 12 | 16.7 | 0.45 | -0.569 | 0.465 | -2.72 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CTTH__1h` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 3087 | 2 | 50.0 | 1.37 | 0.247 | -0.513 | 0.19 | -0.5 | 3/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PPRI__1h` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 3090 | 7 | 14.3 | 0.02 | -1.127 | -0.881 | -3.12 | -3.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SICO__1h` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 2988 | 27 | 29.6 | 0.66 | -0.286 | -0.461 | -3.08 | -4.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TOOL__1h` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 2278 | 0 |  |  |  | -1.891 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WINR__1h` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 3086 | 13 | 38.5 | 0.61 | -0.356 | -0.279 | -1.91 | -3.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CHEM__1h` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 2245 | 12 | 25.0 | 0.46 | -0.498 |  | -2.41 | -3.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KKES__1h` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 3099 | 16 | 25.0 | 0.37 | -0.591 | -0.977 | -3.68 | -3.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-JAST__1h` |
| IDX:KUAS | PT Ace Oldfields Tbk | 889 | 0 |  |  |  | -0.449 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KUAS__1h` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 1951 | 11 | 27.3 | 0.53 | -0.434 |  | -1.84 | -2.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PCAR__1h` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 3017 | 35 | 25.7 | 0.52 | -0.403 | -0.684 | -5.53 | -5.6 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SNLK__1h` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 2817 | 19 | 26.3 | 0.50 | -0.459 | -0.470 | -3.41 | -3.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-OPMS__1h` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 3103 | 1 | 0.0 | 0.00 | -1.247 | -1.245 | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-ISAP__1h` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 3009 | 1 | 0.0 | 0.00 | -1.243 | -0.327 | -0.50 | -0.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BCIP__1h` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2756 | 0 |  |  |  | -1.244 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LRNA__1h` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2956 | 0 |  |  |  | -1.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-INAI__1h` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2633 | 33 | 36.4 | 0.85 | -0.127 | -0.350 | -1.70 | -3.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KIOS__1h` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 2996 | 32 | 37.5 | 0.87 | -0.097 | -0.821 | -1.25 | -4.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KRYA__1h` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 3037 | 6 | 33.3 | 0.65 | -0.439 | -1.021 | -1.08 | -2.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PICO__1h` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2268 | 1 | 0.0 | 0.00 | -1.247 |  | -0.50 | -0.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MIRA__1h` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 2927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RUNS__1h` |
| IDX:MPOW | PT Megapower Makmur Tbk | 3099 | 13 | 23.1 | 0.42 | -0.557 | -0.646 | -2.80 | -3.5 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-MPOW__1h` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 3077 | 8 | 12.5 | 0.24 | -0.690 | -0.184 | -2.20 | -3.2 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LUCK__1h` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 2951 | 42 | 28.6 | 0.58 | -0.354 | -0.335 | -5.84 | -7.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KJEN__1h` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 3042 | 0 |  |  |  | -0.856 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-TNCA__1h` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2580 | 6 | 0.0 | 0.00 | -1.310 | -0.616 | -3.09 | -3.1 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BAPA__1h` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 2820 | 25 | 16.0 | 0.27 | -0.734 | -0.581 | -7.11 | -7.8 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-IKAN__1h` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RCCC__1h` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2988 | 19 | 36.8 | 0.80 | -0.160 | -1.247 | -1.24 | -2.4 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-KICI__1h` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1602 | 11 | 27.3 | 0.35 | -0.609 | -0.703 | -2.66 | -2.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-DEFI__1h` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 2609 | 2 | 0.0 | 0.00 | -0.768 | -1.096 | -0.62 | -0.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HDIT__1h` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 2999 | 0 |  |  |  | 0.071 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-SPRE__1h` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 2985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LMAX__1h` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 2933 | 16 | 18.8 | 0.25 | -0.827 | -0.582 | -5.33 | -5.7 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BRRC__1h` |
| IDX:LOPI | PT Logisticsplus International Tbk | 3057 | 3 | 0.0 | 0.00 | -2.397 | -0.539 | -2.85 | -2.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-LOPI__1h` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-HADE__1h` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 2959 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-PLAN__1h` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 3045 | 0 |  |  |  | -0.492 | 0.00 | 0.0 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-AEGS__1h` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2410 | 1 | 100.0 |  | 1.746 |  | 0.71 | -0.3 | 4/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-RICY__1h` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 3087 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-WIDI__1h` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 3056 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-BMBL__1h` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 3105 | 20 | 25.0 | 0.29 | -0.624 | -0.800 | -4.88 | -4.9 | 1/6 | iterate | `batch.7ed7a202a54b.idx-intraday-vwap-reclaim__IDX-CLEO__1h` |

## Caveats

- **Survivorship bias.** All IDX is today's list (Yahoo's Jakarta listing via the IDX Brief's cache). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 838 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1h bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
