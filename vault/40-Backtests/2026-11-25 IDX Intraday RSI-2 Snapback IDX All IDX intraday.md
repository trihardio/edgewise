---
type: backtest
strategy: "[[IDX Intraday RSI-2 Snapback]]"
symbols: [IDX All IDX]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday RSI-2 Snapback IDX All IDX intraday

**Pooled result: works on 112 of 487 stocks with trades (838 tested); pooled OOS expectancy -0.16R over 4105 trades: no edge**

Spec `strategies/idx-intraday-rsi2-snapback.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 838 / 487 / 112 |
| Positive share of stocks with trades | 23.0% |
| Median OOS expectancy (R) | -0.131 |
| Pooled OOS trades | 4105 |
| Pooled OOS expectancy (R) | -0.157 |
| Pooled OOS win rate | 41.9% |
| Pooled OOS profit factor (in R) | 0.42 |
| Average trade, % of the position (net) | -0.63 |
| Average winner, % of the position (net) | 1.55 |
| Trades reaching the 3% minimum | 5.3% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 130 / 1524 / -0.187 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 4105 | ✅ |
| min_profit_factor | 1.30 | 0.42 | ❌ |
| max_drawdown_pct | 25 | 99.90 | ❌ |
| min_expectancy_r | 0.15 | -0.16 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.28 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **53,086,145** (-46.91%), max drawdown -46.9%, 1111 trades taken, 2994 skipped for no room. Hit the 15.0% drawdown halt on 2026-07-20; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:MPXL | 7 | 85.7 | 69.45 | 0.592 |
| IDX:CSMI | 8 | 87.5 | 4.33 | 0.451 |
| IDX:BKDP | 4 | 100.0 |  | 0.450 |
| IDX:EURO | 4 | 100.0 |  | 0.434 |
| IDX:BOGA | 4 | 50.0 | 5.31 | 0.413 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BSSR | 17 | 11.8 | 0.04 | -0.842 |
| IDX:KDTN | 3 | 33.3 | 0.05 | -0.713 |
| IDX:MTEL | 4 | 0.0 | 0.00 | -0.677 |
| IDX:SMSM | 9 | 11.1 | 0.00 | -0.609 |
| IDX:NICL | 4 | 25.0 | 0.13 | -0.596 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 3136 | 17 | 35.3 | 0.35 | -0.190 | -0.407 | -1.60 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBCA__1h` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 3134 | 14 | 42.9 | 1.06 | 0.018 | -0.486 | 0.06 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBRI__1h` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 3133 | 13 | 15.4 | 0.19 | -0.402 | -0.271 | -2.58 | -3.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BMRI__1h` |
| IDX:DCII | PT DCI Indonesia Tbk | 1793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DCII__1h` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 3122 | 6 | 50.0 | 0.23 | -0.197 | -0.295 | -1.18 | -1.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BREN__1h` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2984 | 13 | 23.1 | 0.20 | -0.239 |  | -2.15 | -2.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BYAN__1h` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 3132 | 16 | 43.8 | 0.58 | -0.105 | -0.145 | -1.47 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AMMN__1h` |
| IDX:ASII | PT Astra International Tbk | 3130 | 14 | 57.1 | 0.53 | -0.132 | -0.176 | -1.06 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASII__1h` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 3130 | 13 | 15.4 | 0.07 | -0.505 | -0.245 | -3.51 | -3.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TLKM__1h` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2169 | 0 |  |  |  | 0.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DNET__1h` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1855 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMMA__1h` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 3133 | 19 | 10.5 | 0.09 | -0.257 | -0.402 | -1.98 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBNI__1h` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2314 | 0 |  |  |  | 0.396 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SRAJ__1h` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1545 | 0 |  |  |  | -0.292 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MPRO__1h` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 3131 | 6 | 33.3 | 0.21 | -0.478 | -0.111 | -2.73 | -2.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TPIA__1h` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 3128 | 12 | 25.0 | 0.11 | -0.220 | -0.053 | -2.54 | -2.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DSSA__1h` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2785 | 7 | 42.9 | 6.33 | 0.247 | 0.010 | 1.90 | -0.4 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CASA__1h` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 3131 | 15 | 20.0 | 0.13 | -0.358 | -0.243 | -2.32 | -2.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ICBP__1h` |
| IDX:UNTR | PT United Tractors Tbk | 3128 | 14 | 14.3 | 0.16 | -0.552 | -0.207 | -2.72 | -2.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UNTR__1h` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 3128 | 12 | 33.3 | 0.21 | -0.323 | -0.123 | -1.98 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AADI__1h` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 3130 | 14 | 50.0 | 0.15 | -0.289 | -0.101 | -2.53 | -3.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HMSP__1h` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 1894 | 7 | 71.4 | 0.81 | -0.058 | -0.116 | -0.18 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-EMAS__1h` |
| IDX:BRPT | PT Barito Pacific Tbk | 3131 | 10 | 40.0 | 0.41 | -0.190 | -0.102 | -1.19 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BRPT__1h` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 3132 | 14 | 57.1 | 0.66 | -0.065 | -0.093 | -0.43 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ADRO__1h` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 3128 | 8 | 50.0 | 0.34 | -0.259 | -0.382 | -1.70 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PANI__1h` |
| IDX:ANTM | PT Antam (Persero) Tbk | 3133 | 15 | 40.0 | 0.26 | -0.253 | -0.090 | -2.16 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ANTM__1h` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 3128 | 14 | 35.7 | 0.08 | -0.265 | -0.191 | -1.50 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INDF__1h` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 3128 | 17 | 17.6 | 0.09 | -0.334 | -0.012 | -2.46 | -2.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UNVR__1h` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 3128 | 11 | 36.4 | 0.22 | -0.305 | -0.357 | -2.20 | -2.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BRIS__1h` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 2812 | 2 | 50.0 | 1.23 | 0.039 | -0.040 | 0.09 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MORA__1h` |
| IDX:BNLI | PT Bank Permata Tbk | 3022 | 0 |  |  |  | 0.250 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BNLI__1h` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 2209 | 9 | 44.4 | 0.14 | -0.282 | -0.169 | -2.14 | -2.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CDIA__1h` |
| IDX:BUMI | PT Bumi Resources Tbk | 3133 | 15 | 46.7 | 0.15 | -0.326 | -0.046 | -4.35 | -4.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BUMI__1h` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 2440 | 5 | 60.0 | 1.67 | 0.073 | -0.735 | 0.21 | -0.7 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PGUN__1h` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 3132 | 9 | 44.4 | 0.29 | -0.176 | -0.154 | -0.83 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ADMR__1h` |
| IDX:MEGA | PT Bank Mega Tbk | 2623 | 0 |  |  |  | 0.183 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MEGA__1h` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 3128 | 20 | 40.0 | 0.17 | -0.306 | -0.291 | -3.01 | -3.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BDMN__1h` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 3130 | 9 | 33.3 | 0.63 | -0.096 | -0.265 | -0.36 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AMRT__1h` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 3130 | 12 | 33.3 | 0.38 | -0.127 | -0.095 | -1.28 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NCKL__1h` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 3131 | 13 | 38.5 | 0.39 | -0.188 | -0.112 | -2.28 | -2.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CUAN__1h` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 3129 | 12 | 33.3 | 0.17 | -0.418 | -0.070 | -4.19 | -4.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MDKA__1h` |
| IDX:ISAT | PT Indosat Tbk | 3128 | 12 | 33.3 | 0.28 | -0.212 | 0.058 | -2.22 | -2.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ISAT__1h` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 3131 | 15 | 53.3 | 0.98 | -0.014 | -0.032 | -0.06 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BRMS__1h` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 3048 | 6 | 50.0 | 0.50 | -0.164 | -0.183 | -1.10 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IMPC__1h` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 3107 | 2 | 0.0 | 0.00 | -0.871 | -0.209 | -1.26 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GEMS__1h` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 3128 | 21 | 14.3 | 0.22 | -0.319 | -0.445 | -1.76 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BNGA__1h` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 3130 | 14 | 42.9 | 0.22 | -0.247 | -0.104 | -3.22 | -3.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MBMA__1h` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 3129 | 2 | 0.0 | 0.00 | -0.078 | -0.247 | -0.11 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CPIN__1h` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 3125 | 11 | 27.3 | 0.16 | -0.315 | -0.106 | -2.18 | -2.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PGEO__1h` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 3128 | 13 | 23.1 | 0.13 | -0.394 | -0.151 | -1.99 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PGAS__1h` |
| IDX:INCO | PT Vale Indonesia Tbk | 3131 | 11 | 36.4 | 0.31 | -0.209 | -0.139 | -1.64 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INCO__1h` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 3131 | 12 | 66.7 | 0.60 | -0.094 | -0.337 | -0.49 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INKP__1h` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 3130 | 17 | 64.7 | 1.39 | 0.026 | -0.123 | 0.38 | -0.7 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KLBF__1h` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 3127 | 12 | 58.3 | 0.75 | -0.037 | -0.180 | -0.37 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PTBA__1h` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 3129 | 17 | 52.9 | 0.53 | -0.175 | -0.078 | -2.02 | -2.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TAPG__1h` |
| IDX:MYOR | PT Mayora Indah Tbk | 3130 | 7 | 42.9 | 0.18 | -0.352 | -0.279 | -1.09 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MYOR__1h` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 3127 | 14 | 42.9 | 0.19 | -0.252 | -0.095 | -1.71 | -1.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CMRY__1h` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 3130 | 10 | 20.0 | 0.31 | -0.201 | 0.047 | -1.27 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-EXCL__1h` |
| IDX:GGRM | PT Gudang Garam Tbk | 3128 | 20 | 45.0 | 0.48 | -0.134 | -0.204 | -1.83 | -2.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GGRM__1h` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 3132 | 11 | 45.5 | 0.43 | -0.111 | -0.069 | -1.28 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MEDC__1h` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 3133 | 2 | 0.0 | 0.00 | -0.061 | -0.258 | -0.12 | -0.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GOTO__1h` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 3110 | 6 | 50.0 | 0.37 | -0.216 | -0.065 | -0.54 | -0.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TBIG__1h` |
| IDX:BELI | PT Global Digital Niaga Tbk | 3025 | 0 |  |  |  | -0.100 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BELI__1h` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 3127 | 6 | 16.7 | 0.07 | -0.246 | -0.286 | -0.55 | -0.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NISP__1h` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 3128 | 11 | 27.3 | 0.07 | -0.346 | -0.489 | -1.10 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ITMG__1h` |
| IDX:AKRA | PT AKR Corporindo Tbk | 3128 | 16 | 25.0 | 0.20 | -0.271 | -0.303 | -1.97 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AKRA__1h` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2590 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BTPN__1h` |
| IDX:PTRO | PT Petrosea Tbk | 3126 | 13 | 69.2 | 0.72 | -0.065 | -0.201 | -0.61 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PTRO__1h` |
| IDX:FAPA | PT FAP Agri Tbk | 1762 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FAPA__1h` |
| IDX:TINS | PT TIMAH Tbk | 3055 | 17 | 35.3 | 0.18 | -0.292 | 0.012 | -3.26 | -3.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TINS__1h` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2173 | 6 | 16.7 | 0.06 | -0.118 | -0.534 | -0.37 | -0.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BINA__1h` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 3127 | 14 | 35.7 | 0.21 | -0.354 | -0.218 | -2.53 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SRTG__1h` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 3129 | 16 | 37.5 | 0.63 | -0.077 | -0.113 | -0.67 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TOWR__1h` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 3129 | 9 | 44.4 | 0.49 | -0.208 | -0.002 | -1.95 | -2.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ENRG__1h` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 3122 | 4 | 0.0 | 0.00 | -0.677 | -0.181 | -1.27 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MTEL__1h` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 3029 | 10 | 60.0 | 0.92 | 0.011 | -0.243 | -0.11 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JARR__1h` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 3124 | 19 | 31.6 | 0.35 | -0.174 | -0.219 | -1.52 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ULTJ__1h` |
| IDX:ARCI | PT Archi Indonesia Tbk | 3079 | 16 | 43.8 | 0.37 | -0.192 | -0.143 | -2.42 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ARCI__1h` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 3123 | 3 | 66.7 | 4.13 | 0.201 | -0.258 | 0.65 | -0.3 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SILO__1h` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 3127 | 15 | 33.3 | 0.79 | -0.108 | -0.360 | -0.31 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INTP__1h` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 3127 | 11 | 18.2 | 0.23 | -0.258 | -0.127 | -1.39 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MIKA__1h` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LIFE__1h` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 3127 | 15 | 40.0 | 0.09 | -0.398 | -0.477 | -3.64 | -3.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JSMR__1h` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 3001 | 1 | 0.0 | 0.00 | -0.294 | -0.360 | -0.23 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MDIY__1h` |
| IDX:AVIA | PT Avia Avian Tbk | 3127 | 12 | 33.3 | 0.19 | -0.296 | -0.165 | -1.93 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AVIA__1h` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 3129 | 22 | 50.0 | 0.37 | -0.165 | -0.230 | -1.69 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AALI__1h` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 3124 | 9 | 33.3 | 0.31 | -0.180 | -0.137 | -0.61 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PNBN__1h` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2995 | 6 | 50.0 | 0.55 | -0.159 | -0.107 | -0.93 | -1.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMAR__1h` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 3054 | 13 | 46.2 | 0.28 | -0.352 | 0.010 | -4.37 | -4.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VKTR__1h` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 3128 | 18 | 44.4 | 0.61 | -0.163 | -0.202 | -0.53 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MAPI__1h` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 3129 | 14 | 42.9 | 0.35 | -0.112 | -0.071 | -1.44 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MAPA__1h` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 3124 | 8 | 50.0 | 0.92 | -0.027 | -0.074 | -0.09 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TKIM__1h` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2459 | 4 | 0.0 | 0.00 | -0.577 | -0.130 | -2.29 | -2.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GIAA__1h` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1434 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MKPI__1h` |
| IDX:ADES | PT Akasha Wira International Tbk | 2900 | 13 | 61.5 | 1.99 | 0.122 | 0.062 | 1.49 | -1.4 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ADES__1h` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 3131 | 4 | 50.0 | 0.18 | -0.374 | -0.166 | -1.52 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-EMTK__1h` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 3127 | 10 | 50.0 | 0.34 | -0.171 | -0.024 | -1.10 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JPFA__1h` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 2964 | 13 | 30.8 | 0.44 | -0.176 | 0.029 | -2.27 | -4.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NSSS__1h` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 291 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BSWD__1h` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BSIM__1h` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MLPT__1h` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 3126 | 22 | 36.4 | 0.58 | -0.114 | -0.357 | -1.24 | -1.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-POWR__1h` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JRPT__1h` |
| IDX:AUTO | PT Astra Otoparts Tbk | 3125 | 13 | 0.0 | 0.00 | -0.353 | -0.136 | -1.89 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AUTO__1h` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 3134 | 9 | 33.3 | 0.57 | -0.088 | -0.148 | -0.38 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBTN__1h` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 2979 | 12 | 33.3 | 0.17 | -0.311 | -0.374 | -2.11 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CBDK__1h` |
| IDX:PWON | PT Pakuwon Jati Tbk | 3130 | 13 | 84.6 | 1.36 | 0.019 | -0.305 | 0.19 | -0.6 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PWON__1h` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2907 | 7 | 57.1 | 0.48 | -0.039 | -0.059 | -0.38 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MLBI__1h` |
| IDX:SOHO | PT Soho Global Health Tbk | 2625 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SOHO__1h` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 3130 | 13 | 15.4 | 0.22 | -0.483 | -0.058 | -4.04 | -4.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DSNG__1h` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 3125 | 17 | 11.8 | 0.04 | -0.842 | -0.396 | -3.83 | -3.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BSSR__1h` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 2692 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MCOL__1h` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 2554 | 10 | 70.0 | 1.63 | 0.093 |  | 0.88 | -1.4 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MGLV__1h` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 3098 | 7 | 28.6 | 0.14 | -0.191 | -0.038 | -0.94 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CMNT__1h` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 3092 | 1 | 0.0 | 0.00 | -0.117 | -0.172 | -0.12 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBHI__1h` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 3118 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BNII__1h` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 3033 | 1 | 0.0 | 0.00 | -1.060 | -0.237 | -1.06 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CARE__1h` |
| IDX:SINI | PT Singaraja Putra Tbk | 2097 | 0 |  |  |  | 0.065 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SINI__1h` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 1522 | 0 |  |  |  | -0.332 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SUPA__1h` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 2774 | 4 | 75.0 | 0.55 | -0.117 | -0.005 | -0.47 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PACK__1h` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 3132 | 20 | 25.0 | 0.18 | -0.225 | -0.169 | -3.16 | -3.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BFIN__1h` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 3018 | 3 | 66.7 | 0.24 | -0.282 | -0.018 | -0.79 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ALII__1h` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2527 | 4 | 25.0 | 0.03 | -0.302 | 0.102 | -1.20 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BNBR__1h` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2991 | 0 |  |  |  | 0.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CITA__1h` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 3119 | 17 | 41.2 | 0.46 | -0.112 | -0.424 | -0.95 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-STAA__1h` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 3128 | 23 | 43.5 | 0.22 | -0.352 | -0.259 | -4.15 | -4.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LSIP__1h` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 3128 | 10 | 50.0 | 0.74 | -0.070 | -0.291 | -0.29 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMGR__1h` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1514 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBSI__1h` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2947 | 0 |  |  |  | -0.109 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FORU__1h` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 3128 | 11 | 45.5 | 0.81 | -0.022 | -0.151 | -0.28 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BUKA__1h` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2908 | 9 | 77.8 | 3.90 | 0.324 | 0.158 | 2.81 | -0.9 | 5/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AGII__1h` |
| IDX:STTP | PT Siantar Top Tbk | 1264 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-STTP__1h` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 3129 | 16 | 43.8 | 0.18 | -0.344 | -0.074 | -4.31 | -4.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PSAB__1h` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 2339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PRAY__1h` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 3128 | 9 | 0.0 | 0.00 | -0.199 | -0.271 | -0.86 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SIDO__1h` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 3123 | 13 | 15.4 | 0.04 | -0.305 | -0.105 | -1.72 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TSPC__1h` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 2491 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-YUPI__1h` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 3019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GOOD__1h` |
| IDX:DEWA | PT Darma Henwa Tbk | 3127 | 8 | 62.5 | 0.60 | -0.089 | -0.087 | -0.51 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DEWA__1h` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 3127 | 8 | 25.0 | 0.15 | -0.214 | -0.138 | -1.33 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BSDE__1h` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 3019 | 2 | 50.0 | 0.43 | -0.082 | -0.189 | -0.07 | -0.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ADMF__1h` |
| IDX:RAJA | PT Rukun Raharja Tbk | 3123 | 12 | 33.3 | 0.23 | -0.236 | -0.169 | -2.75 | -3.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RAJA__1h` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 3125 | 9 | 11.1 | 0.00 | -0.609 | -0.268 | -1.70 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMSM__1h` |
| IDX:SGER | PT Sumber Global Energy Tbk | 3126 | 20 | 60.0 | 0.60 | -0.117 | 0.029 | -1.84 | -3.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SGER__1h` |
| IDX:CTRA | PT Ciputra Development Tbk | 3124 | 13 | 38.5 | 0.44 | -0.076 | -0.221 | -0.72 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CTRA__1h` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2963 | 7 | 57.1 | 1.47 | 0.086 | -0.319 | 0.59 | -1.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BUVA__1h` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 3126 | 11 | 45.5 | 0.42 | -0.104 | -0.190 | -0.81 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SIMP__1h` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 3121 | 13 | 23.1 | 0.08 | -0.400 | 0.006 | -4.22 | -4.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SSMS__1h` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 3128 | 10 | 30.0 | 0.08 | -0.290 | -0.248 | -2.50 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ESSA__1h` |
| IDX:HRUM | PT Harum Energy Tbk | 3130 | 13 | 46.2 | 0.17 | -0.311 | 0.082 | -3.27 | -4.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HRUM__1h` |
| IDX:SCMA | PT Surya Citra Media Tbk | 3130 | 4 | 0.0 | 0.00 | -0.132 | -0.179 | -0.47 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SCMA__1h` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 3124 | 7 | 14.3 | 0.06 | -0.371 | -0.168 | -1.83 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MIDI__1h` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2934 | 1 | 100.0 |  | 0.101 | -0.143 | 0.10 | -0.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CMNP__1h` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2652 | 6 | 50.0 | 0.40 | -0.157 | -0.116 | -0.93 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMMT__1h` |
| IDX:INDY | PT. Indika Energy Tbk | 3130 | 20 | 55.0 | 0.48 | -0.185 | -0.125 | -3.05 | -3.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INDY__1h` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2880 | 17 | 47.1 | 1.10 | -0.006 | -0.362 | 0.26 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PKPK__1h` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 3126 | 16 | 56.2 | 1.87 | 0.066 | -0.232 | 0.64 | -0.5 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BTPS__1h` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 3129 | 18 | 22.2 | 0.17 | -0.232 | -0.184 | -3.26 | -3.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ERAA__1h` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1307 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DUTI__1h` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 931 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBMD__1h` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 3129 | 18 | 33.3 | 0.08 | -0.489 | -0.356 | -5.36 | -5.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DMAS__1h` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 1830 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BMAS__1h` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 3128 | 11 | 63.6 | 0.39 | -0.083 | -0.209 | -0.29 | -0.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BJBR__1h` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 2495 | 2 | 100.0 |  | 0.385 | 0.413 | 0.56 | -0.2 | 5/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NATO__1h` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 3128 | 11 | 18.2 | 0.10 | -0.272 | -0.219 | -1.47 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BJTM__1h` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 2066 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CLAY__1h` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2849 | 4 | 50.0 | 0.55 | -0.025 | -0.185 | -0.10 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RISE__1h` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 3124 | 3 | 33.3 | 0.91 | 0.011 | -0.170 | -0.02 | -0.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HEAL__1h` |
| IDX:ABMM | PT ABM Investama Tbk | 3121 | 7 | 42.9 | 0.37 | -0.186 | -0.229 | -0.50 | -0.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ABMM__1h` |
| IDX:ARTO | PT Bank Jago Tbk | 3128 | 8 | 37.5 | 0.57 | -0.070 | -0.089 | -0.54 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ARTO__1h` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 1470 | 0 |  |  |  | -0.245 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RLCO__1h` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1980 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INPP__1h` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2921 | 0 |  |  |  | -0.110 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SGRO__1h` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2438 | 4 | 50.0 | 5.31 | 0.413 | 0.171 | 1.42 | -0.8 | 5/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BOGA__1h` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2681 | 0 |  |  |  | 0.417 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SHIP__1h` |
| IDX:BKSL | PT Sentul City Tbk | 3025 | 13 | 61.5 | 0.95 | -0.008 | -0.158 | -0.11 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BKSL__1h` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 3120 | 4 | 25.0 | 0.03 | -0.404 | -0.329 | -1.28 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TLDN__1h` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 3126 | 1 | 100.0 |  | 0.533 | -0.129 | 0.53 | -0.8 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TCPI__1h` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-EPMT__1h` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TFCO__1h` |
| IDX:RMKE | PT RMK Energy Tbk | 2898 | 6 | 0.0 | 0.00 | -0.522 | 0.295 | -2.42 | -2.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RMKE__1h` |
| IDX:TMAS | PT Temas Tbk. | 3123 | 0 |  |  |  | -0.120 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TMAS__1h` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 3130 | 3 | 66.7 | 0.72 | -0.059 | -0.006 | -0.18 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBKP__1h` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 2818 | 4 | 100.0 |  | 0.158 | -0.304 | 0.56 | -0.6 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VICI__1h` |
| IDX:POLU | PT Golden Flower Tbk | 2128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-POLU__1h` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 3132 | 16 | 18.8 | 0.14 | -0.342 | -0.202 | -3.26 | -3.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ACES__1h` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 3129 | 14 | 28.6 | 0.18 | -0.362 | -0.181 | -3.67 | -3.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HRTA__1h` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 3087 | 0 |  |  |  | -0.309 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MSIN__1h` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 2955 | 6 | 50.0 | 0.71 | -0.083 | -0.156 | -0.40 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RATU__1h` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-YULE__1h` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 3127 | 7 | 57.1 | 1.42 | 0.034 | -0.078 | 0.24 | -0.5 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CNMA__1h` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 2169 | 6 | 33.3 | 0.21 | -0.349 | -0.129 | -2.09 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-COIN__1h` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 3063 | 7 | 28.6 | 0.07 | -0.371 | -0.169 | -2.57 | -2.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BIPI__1h` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2429 | 3 | 100.0 |  | 0.237 | -0.703 | 0.71 | -0.4 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MTLA__1h` |
| IDX:PNLF | PT Panin Financial Tbk | 3125 | 8 | 37.5 | 0.25 | -0.258 | -0.112 | -1.59 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PNLF__1h` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2134 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UNIC__1h` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 3117 | 2 | 50.0 | 2.23 | 0.120 | -0.069 | 0.15 | -0.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MTDL__1h` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 3125 | 16 | 56.2 | 0.46 | -0.142 | -0.277 | -1.23 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMDR__1h` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2987 | 24 | 33.3 | 0.26 | -0.243 | -0.284 | -3.97 | -4.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MBSS__1h` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2524 | 18 | 38.9 | 1.21 | 0.020 | -0.270 | 0.35 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GMFI__1h` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 2296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DMND__1h` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 2604 | 9 | 44.4 | 0.13 | -0.253 | -0.111 | -1.70 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FORE__1h` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 3128 | 22 | 40.9 | 0.48 | -0.123 | -0.010 | -1.64 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SSIA__1h` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 3094 | 17 | 35.3 | 0.23 | -0.350 | -0.137 | -4.32 | -4.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WIFI__1h` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 3015 | 2 | 0.0 | 0.00 | -0.238 | -0.371 | -0.47 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-APIC__1h` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 3099 | 9 | 55.6 | 0.76 | -0.058 | -0.279 | -0.42 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-OMED__1h` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 3123 | 19 | 5.3 | 0.01 | -0.586 | -0.183 | -5.34 | -5.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MPMX__1h` |
| IDX:SMRA | PT Summarecon Agung Tbk | 3127 | 18 | 55.6 | 0.44 | -0.095 | -0.111 | -1.49 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMRA__1h` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 3104 | 9 | 33.3 | 0.15 | -0.131 |  | -1.01 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PBID__1h` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2451 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BALI__1h` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ALDO__1h` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2895 | 0 |  |  |  | -0.072 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TRIM__1h` |
| IDX:CYBR | PT ITSEC Asia Tbk | 3126 | 4 | 75.0 | 2.39 | 0.099 | -0.118 | 0.39 | -0.8 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CYBR__1h` |
| IDX:ELSA | PT Elnusa Tbk | 3126 | 13 | 76.9 | 3.07 | 0.246 | -0.110 | 2.64 | -1.2 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ELSA__1h` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TGKA__1h` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 3111 | 3 | 33.3 | 2.24 | 0.100 | -0.105 | 0.17 | -0.3 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DRMA__1h` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 3125 | 25 | 32.0 | 0.55 | -0.197 | -0.226 | -1.98 | -2.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TUGU__1h` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 3012 | 0 |  |  |  | -0.444 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ANJT__1h` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 3123 | 13 | 61.5 | 0.46 | -0.128 | -0.027 | -1.23 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TOTL__1h` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 2948 | 18 | 50.0 | 0.55 | -0.145 | 0.093 | -2.61 | -3.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INET__1h` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 3106 | 0 |  |  |  | -0.127 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MAYA__1h` |
| IDX:SURE | PT Super Energy Tbk | 1989 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SURE__1h` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 3125 | 15 | 26.7 | 0.07 | -0.441 | -0.236 | -2.29 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GJTL__1h` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 1770 | 1 | 100.0 |  | 0.167 |  | 0.17 | -0.0 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UNSP__1h` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 1606 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BPII__1h` |
| IDX:DKFT | PT Central Omega Resources Tbk | 3127 | 12 | 41.7 | 0.14 | -0.372 | -0.150 | -3.05 | -3.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DKFT__1h` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2829 | 3 | 0.0 | 0.00 | -0.577 |  | -0.65 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CASS__1h` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 2112 | 0 |  |  |  | 0.346 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GGRP__1h` |
| IDX:WBSA | PT BSA Logistics Indonesia Tbk | 993 | 1 | 100.0 |  | 0.054 | -0.287 | 0.05 | -0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WBSA__1h` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 3066 | 2 | 100.0 |  | 0.306 | 0.951 | 0.61 | -0.0 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ELPI__1h` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 3114 | 18 | 38.9 | 0.23 | -0.372 | -0.057 | -6.30 | -6.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HATM__1h` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 3129 | 10 | 50.0 | 0.67 | -0.123 | 0.006 | -1.15 | -2.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BULL__1h` |
| IDX:ARKO | PT Arkora Hydro Tbk | 2866 | 5 | 40.0 | 1.60 | 0.061 | 0.285 | 0.29 | -0.8 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ARKO__1h` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 3073 | 2 | 50.0 | 0.06 | -0.515 | -0.080 | -1.03 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SAME__1h` |
| IDX:LPPF | PT MDS Retailing Tbk | 3126 | 16 | 25.0 | 0.06 | -0.435 | -0.423 | -1.99 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LPPF__1h` |
| IDX:BIRD | PT Blue Bird Tbk | 3125 | 5 | 40.0 | 0.02 | -0.206 | -0.405 | -0.35 | -0.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BIRD__1h` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 2603 | 5 | 60.0 | 2.55 | 0.129 | -0.210 | 0.50 | -0.5 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MKAP__1h` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 3120 | 19 | 52.6 | 1.23 | -0.002 | -0.077 | 0.70 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMIL__1h` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 3124 | 9 | 44.4 | 0.36 | -0.090 | 0.016 | -0.45 | -0.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ARNA__1h` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 3111 | 12 | 33.3 | 0.23 | -0.116 | -0.161 | -0.90 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MSTI__1h` |
| IDX:ARGO | PT Argo Pantes Tbk | 2355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ARGO__1h` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MASB__1h` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 3125 | 23 | 47.8 | 0.91 | -0.053 | -0.274 | -0.38 | -2.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MARK__1h` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 3029 | 0 |  |  |  | -0.011 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PALM__1h` |
| IDX:PSGO | PT Palma Serasih Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PSGO__1h` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 3059 | 8 | 62.5 | 1.33 | 0.147 | -0.242 | 0.49 | -1.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BEEF__1h` |
| IDX:ASGR | PT Astra Graphia Tbk | 3111 | 29 | 41.4 | 1.05 | -0.024 | -0.199 | 0.19 | -2.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASGR__1h` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 3029 | 1 | 0.0 | 0.00 | -0.148 | -0.020 | -0.12 | -0.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JTPE__1h` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 3075 | 0 |  |  |  | -0.168 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AMAR__1h` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 3116 | 6 | 66.7 | 0.56 | -0.124 | -0.168 | -0.74 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DAAZ__1h` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 2536 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CBUT__1h` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 3121 | 4 | 25.0 | 0.05 | -0.140 | -0.265 | -0.34 | -0.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TBLA__1h` |
| IDX:LPLI | PT Star Pacific Tbk | 2662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LPLI__1h` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 2999 | 0 |  |  |  | -0.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KEJU__1h` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 3059 | 11 | 63.6 | 0.66 | -0.139 | -0.261 | -0.87 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KRAS__1h` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 3129 | 14 | 35.7 | 0.12 | -0.229 | -0.100 | -1.89 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WIIM__1h` |
| IDX:FILM | PT.MD Entertainment Tbk | 2896 | 0 |  |  |  | -0.196 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FILM__1h` |
| IDX:JECX | PT Nitrasanata Dharma | 680 | 1 | 100.0 |  | 0.518 | -0.099 | 0.51 | -0.1 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JECX__1h` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 3128 | 5 | 60.0 | 0.60 | -0.103 | -0.237 | -0.53 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KPIG__1h` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ABDA__1h` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 3129 | 6 | 16.7 | 0.12 | -0.219 | -0.164 | -1.31 | -1.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LPKR__1h` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 3111 | 3 | 66.7 | 4.65 | 0.367 | -0.215 | 0.89 | -0.3 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NOBU__1h` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 3124 | 16 | 18.8 | 0.18 | -0.233 | 0.024 | -2.06 | -2.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KEEN__1h` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 3107 | 16 | 18.8 | 0.10 | -0.346 | -0.367 | -3.39 | -3.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PRDA__1h` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2516 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JSPT__1h` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 3121 | 11 | 27.3 | 0.16 | -0.245 | 0.116 | -2.54 | -2.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TOBA__1h` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ROCK__1h` |
| IDX:NIRO | PT City Retail Developments Tbk | 2340 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NIRO__1h` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DAYA__1h` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 3106 | 2 | 50.0 | 0.22 | -0.408 | -0.227 | -0.84 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ISSP__1h` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 3128 | 0 |  |  |  | -0.149 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AGRO__1h` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 3067 | 2 | 50.0 | 0.21 | -0.486 | -0.219 | -0.61 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IMAS__1h` |
| IDX:SOCI | PT Soechi Lines Tbk | 3060 | 15 | 46.7 | 0.26 | -0.232 | -0.210 | -3.28 | -3.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SOCI__1h` |
| IDX:MDLA | PT Medela Potentia Tbk | 2588 | 0 |  |  |  | -0.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MDLA__1h` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 2896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SAMF__1h` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 2600 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SFAN__1h` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 2195 | 0 |  |  |  | -0.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PNGO__1h` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 3119 | 4 | 0.0 | 0.00 | -0.385 | -0.464 | -0.30 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HEXA__1h` |
| IDX:ARII | PT Atlas Resources Tbk | 2902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ARII__1h` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 3108 | 0 |  |  |  | 0.159 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AGRS__1h` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 3040 | 13 | 46.2 | 0.51 | -0.112 | -0.125 | -1.46 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BWPT__1h` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 3099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TOTO__1h` |
| IDX:UANG | PT Pakuan Tbk | 2784 | 5 | 40.0 | 0.43 | -0.164 | -0.525 | -0.78 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UANG__1h` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2507 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PORT__1h` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2678 | 1 | 0.0 | 0.00 | -0.047 | -0.263 | -0.05 | -0.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IATA__1h` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MDIA__1h` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2993 | 0 |  |  |  | -0.347 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BNBA__1h` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2582 | 10 | 40.0 | 0.20 | -0.344 | -0.242 | -3.40 | -4.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PSKT__1h` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MAPB__1h` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 3116 | 0 |  |  |  | -3.924 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ROTI__1h` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 3075 | 3 | 33.3 | 0.01 | -0.416 | -0.038 | -1.17 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INPC__1h` |
| IDX:PNIN | PT Paninvest Tbk | 3077 | 0 |  |  |  | 0.093 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PNIN__1h` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 3134 | 13 | 38.5 | 0.06 | -0.454 | -0.074 | -5.08 | -5.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBYB__1h` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2941 | 9 | 33.3 | 0.25 | -0.100 | -0.017 | -0.90 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CENT__1h` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SDRA__1h` |
| IDX:MGRO | PT Mahkota Group Tbk | 2881 | 10 | 60.0 | 0.15 | -0.237 | -0.112 | -1.64 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MGRO__1h` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 3102 | 0 |  |  |  | -0.424 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GOLF__1h` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 3120 | 1 | 100.0 |  | 0.156 | -0.010 | 0.16 | -0.3 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BANK__1h` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 3014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MBAP__1h` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BESS__1h` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 3122 | 4 | 0.0 | 0.00 | -0.277 | -0.218 | -0.44 | -0.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RALS__1h` |
| IDX:NICL | PT PAM Mineral Tbk | 3068 | 4 | 25.0 | 0.13 | -0.596 | 0.020 | -1.98 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NICL__1h` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 3121 | 11 | 45.5 | 0.83 | -0.068 | -0.135 | -0.33 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WINS__1h` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 3130 | 16 | 56.2 | 0.28 | -0.201 | -0.051 | -3.04 | -3.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KIJA__1h` |
| IDX:LINK | PT Link Net Tbk | 2356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LINK__1h` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FISH__1h` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 357 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BLTZ__1h` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SKRN__1h` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 3113 | 0 |  |  |  | -0.108 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MCOR__1h` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2548 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ALKA__1h` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-OMRE__1h` |
| IDX:MYOH | PT Samindo Resources Tbk | 2567 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MYOH__1h` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1961 | 0 |  |  |  | 0.181 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BCIC__1h` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 3050 | 0 |  |  |  | -0.188 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LPCK__1h` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2991 | 3 | 33.3 | 2.62 | 0.123 | 0.064 | 0.38 | -0.4 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FPNI__1h` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2556 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BUKK__1h` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2690 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SCCO__1h` |
| IDX:VICO | PT Victoria Investama Tbk | 2882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VICO__1h` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 3122 | 3 | 66.7 | 0.09 | -0.206 | 0.004 | -0.35 | -0.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MAHA__1h` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 3049 | 21 | 47.6 | 2.23 | 0.071 | -0.055 | 1.22 | -0.6 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AYAM__1h` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1456 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BRAM__1h` |
| IDX:EURO | PT Estee Gold Feet Tbk | 2827 | 4 | 100.0 |  | 0.434 | -0.097 | 1.65 | -0.3 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-EURO__1h` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 3097 | 2 | 50.0 | 2.18 | 0.067 | -0.112 | 0.13 | -0.5 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CPRO__1h` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 2912 | 6 | 33.3 | 0.35 | -0.172 | -0.177 | -0.62 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MSJA__1h` |
| IDX:BGTG | PT Bank Ganesha Tbk | 3126 | 4 | 50.0 | 1.10 | 0.021 | -0.047 | 0.04 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BGTG__1h` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 3126 | 8 | 37.5 | 0.19 | -0.201 | -0.012 | -1.56 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-APLN__1h` |
| IDX:KAEF | PT Kimia Farma Tbk | 3055 | 5 | 60.0 | 0.60 | -0.113 | 0.103 | -0.57 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KAEF__1h` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2832 | 0 |  |  |  | -0.511 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMDM__1h` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2664 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AMAG__1h` |
| IDX:KINO | PT Kino Indonesia Tbk | 2376 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KINO__1h` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 3125 | 11 | 54.5 | 0.88 | 0.014 | -0.155 | -0.10 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASRI__1h` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 3125 | 1 | 0.0 | 0.00 | -0.185 | -0.183 | -0.12 | -0.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IPCC__1h` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 3126 | 5 | 60.0 | 0.25 | -0.223 | -0.043 | -0.82 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASSA__1h` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2462 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BOLT__1h` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 3053 | 0 |  |  |  | -0.216 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PBSA__1h` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 2933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IFII__1h` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DVLA__1h` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KMTR__1h` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 3061 | 0 |  |  |  | -0.607 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BACA__1h` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 2976 | 10 | 30.0 | 0.25 | -0.506 | -0.168 | -2.32 | -2.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DGWG__1h` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 3028 | 10 | 20.0 | 0.17 | -0.214 | -0.159 | -2.10 | -2.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TEBE__1h` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LPGI__1h` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 3101 | 5 | 40.0 | 2.08 | 0.173 | -0.001 | 0.86 | -0.7 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JAWA__1h` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 2658 | 16 | 56.2 | 0.92 | 0.001 | -0.284 | -0.25 | -3.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CBRE__1h` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 3107 | 0 |  |  |  | -0.150 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DNAR__1h` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 3031 | 0 |  |  |  | -0.273 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MMLP__1h` |
| IDX:BMHS | PT Bundamedik Tbk | 3081 | 0 |  |  |  | -0.176 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BMHS__1h` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PSSI__1h` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 2938 | 5 | 80.0 | 0.97 | -0.006 | 0.065 | -0.04 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DOOH__1h` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 3112 | 12 | 50.0 | 0.41 | -0.136 | -0.246 | -1.60 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BLES__1h` |
| IDX:BISI | PT BISI International Tbk | 3049 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BISI__1h` |
| IDX:VISI | PT Satu Visi Putra Tbk | 3000 | 15 | 40.0 | 0.45 | -0.118 | -0.078 | -1.74 | -2.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VISI__1h` |
| IDX:MTMH | PT Murni Sadar Tbk | 2443 | 0 |  |  |  | -0.649 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MTMH__1h` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CTBN__1h` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 3107 | 0 |  |  |  | 0.067 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SPTO__1h` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2614 | 0 |  |  |  | -0.365 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INDR__1h` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 2701 | 0 |  |  |  | -0.150 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PMJS__1h` |
| IDX:NICK | PT Charnic Capital Tbk | 1941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NICK__1h` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 3070 | 0 |  |  |  | -0.097 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UCID__1h` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 3012 | 10 | 80.0 | 0.88 | -0.039 | 0.055 | -0.37 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MMIX__1h` |
| IDX:IFSH | PT Ifishdeco Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IFSH__1h` |
| IDX:MERK | PT Merck Tbk | 2593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MERK__1h` |
| IDX:VOKS | PT Voksel Electric Tbk | 2866 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VOKS__1h` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 3113 | 9 | 11.1 | 0.05 | -0.286 | -0.107 | -1.98 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IMJS__1h` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 3124 | 10 | 70.0 | 0.50 | -0.113 | -0.214 | -0.70 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ERAL__1h` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 2987 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SUNI__1h` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 3127 | 2 | 50.0 | 0.04 | -0.164 | -0.377 | -0.24 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KKGI__1h` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 3089 | 0 |  |  |  | -0.060 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BKSW__1h` |
| IDX:KETR | PT Ketrosden Triasmitra | 3057 | 17 | 64.7 | 2.12 | 0.129 | -0.146 | 2.12 | -1.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KETR__1h` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 3025 | 10 | 40.0 | 0.13 | -0.362 | 0.074 | -3.44 | -3.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HUMI__1h` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 3098 | 8 | 25.0 | 0.67 | -0.173 | -0.162 | -0.61 | -1.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NICE__1h` |
| IDX:PYFA | PT Pyridam Farma Tbk | 3048 | 12 | 41.7 | 0.55 | -0.073 | -0.229 | -0.88 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PYFA__1h` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2808 | 3 | 0.0 | 0.00 | -0.560 | -0.154 | -1.65 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MINA__1h` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2719 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SONA__1h` |
| IDX:INDS | PT Indospring Tbk | 2955 | 0 |  |  |  | -0.580 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INDS__1h` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FMII__1h` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CSAP__1h` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2298 | 0 |  |  |  | -0.924 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BHIT__1h` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AMFG__1h` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2299 | 5 | 80.0 | 31.96 | 0.292 | -0.339 | 1.47 | -0.8 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BEKS__1h` |
| IDX:TRST | PT Trias Sentosa Tbk | 1904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TRST__1h` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 3008 | 0 |  |  |  | -0.084 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PNBS__1h` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2959 | 2 | 0.0 | 0.00 | -0.140 |  | -0.28 | -0.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DWGL__1h` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2749 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DLTA__1h` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 2644 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AGAR__1h` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 2949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MKTR__1h` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2975 | 2 | 100.0 |  | 0.259 | -0.085 | 0.52 | -0.0 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FAST__1h` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 2981 | 0 |  |  |  | 0.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CSRA__1h` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 2868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DEPO__1h` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RONY__1h` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 3122 | 2 | 50.0 | 1.68 | 0.094 | -0.092 | 0.08 | -0.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CFIN__1h` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 3104 | 0 |  |  |  | -0.093 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IPCM__1h` |
| IDX:BVIC | PT Bank Victoria International Tbk | 3109 | 0 |  |  |  | -0.157 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BVIC__1h` |
| IDX:ACST | PT Acset Indonusa Tbk | 2649 | 0 |  |  |  | -0.341 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ACST__1h` |
| IDX:NEST | PT Esta Indonesia Tbk | 3108 | 30 | 50.0 | 0.70 | -0.095 | -0.094 | -1.51 | -3.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NEST__1h` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KBLI__1h` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-POLI__1h` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 3067 | 1 | 0.0 | 0.00 | -0.485 | -0.026 | -0.49 | -0.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CARS__1h` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2639 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CEKA__1h` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2214 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-STAR__1h` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HERO__1h` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 3123 | 8 | 25.0 | 0.22 | -0.090 | -0.108 | -0.68 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JKON__1h` |
| IDX:LTLS | PT Lautan Luas Tbk | 2655 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LTLS__1h` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 3126 | 2 | 50.0 | 0.17 | -0.071 | -0.140 | -0.10 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MAIN__1h` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 3127 | 4 | 0.0 | 0.00 | -0.110 | -0.044 | -0.41 | -0.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMBR__1h` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 3084 | 9 | 33.3 | 0.20 | -0.179 | 0.377 | -1.56 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PTSN__1h` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 2566 | 2 | 50.0 | 3.20 | 0.052 | 0.018 | 0.10 | -0.3 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASLI__1h` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 2484 | 14 | 64.3 | 0.85 | -0.060 | -0.457 | -0.50 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IRSX__1h` |
| IDX:DATA | PT Remala Abadi Tbk | 2995 | 8 | 62.5 | 0.42 | -0.232 | -0.161 | -1.86 | -2.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DATA__1h` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 2665 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TRGU__1h` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SIPD__1h` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 2960 | 3 | 33.3 | 1.08 | 0.004 | -0.084 | 0.01 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NETV__1h` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2615 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NFCX__1h` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2873 | 10 | 40.0 | 0.82 | -0.033 | -0.010 | -0.23 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GSMF__1h` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ATIC__1h` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MLIA__1h` |
| IDX:PANS | PT Panin Sekuritas Tbk | 3055 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PANS__1h` |
| IDX:DILD | PT Intiland Development Tbk | 3126 | 9 | 66.7 | 3.68 | 0.181 | -0.124 | 0.97 | -0.5 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DILD__1h` |
| IDX:GTSI | PT GTS Internasional Tbk | 2731 | 8 | 37.5 | 0.16 | -0.475 | 0.114 | -3.63 | -4.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GTSI__1h` |
| IDX:RANS | PT Rans Entertainmen Indonesia Tbk | 659 | 0 |  |  |  | 0.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RANS__1h` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 1927 | 4 | 100.0 |  | 0.450 |  | 1.73 | -0.1 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BKDP__1h` |
| IDX:SKLT | PT Sekar Laut Tbk | 2883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SKLT__1h` |
| IDX:BMTR | PT Global Mediacom Tbk | 3129 | 7 | 14.3 | 0.04 | -0.498 | -0.165 | -3.00 | -3.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BMTR__1h` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 2217 | 0 |  |  |  | -0.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BLOG__1h` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 3094 | 14 | 28.6 | 0.43 | -0.162 | -0.031 | -2.18 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-OASA__1h` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 2774 | 5 | 0.0 | 0.00 | -0.528 | -0.094 | -2.62 | -2.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-COCO__1h` |
| IDX:ARTA | PT Arthavest Tbk | 1883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ARTA__1h` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 2192 | 0 |  |  |  | -0.575 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PSAT__1h` |
| IDX:EKAD | PT Ekadharma International Tbk | 2977 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-EKAD__1h` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2957 | 14 | 64.3 | 0.72 | -0.042 | -0.131 | -0.57 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NRCA__1h` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 3058 | 0 |  |  |  | -0.141 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BABP__1h` |
| IDX:TPMA | PT Trans Power Marine Tbk | 3125 | 3 | 0.0 | 0.00 | -0.131 | -0.209 | -0.27 | -0.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TPMA__1h` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2870 | 0 |  |  |  | -0.076 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GWSA__1h` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TIFA__1h` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1662 | 8 | 37.5 | 0.13 | -0.290 |  | -2.30 | -2.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SQMI__1h` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1862 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TCID__1h` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2989 | 0 |  |  |  | -0.126 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ITMA__1h` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 3128 | 1 | 100.0 |  | 0.106 | -0.147 | 0.08 | -0.3 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MNCN__1h` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 3130 | 11 | 45.5 | 0.11 | -0.259 | -0.096 | -2.67 | -3.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BEST__1h` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 930 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RSGK__1h` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 3116 | 1 | 0.0 | 0.00 | -0.786 | -0.187 | -0.79 | -0.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WOOD__1h` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2845 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WOMF__1h` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 2711 | 0 |  |  |  | -0.147 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MINE__1h` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 3031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PDPP__1h` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 2832 | 4 | 75.0 | 8.15 | 0.188 | -0.034 | 0.75 | -0.3 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-STRK__1h` |
| IDX:BBLD | PT Buana Finance Tbk | 1889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBLD__1h` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2720 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BUDI__1h` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 2918 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BUAH__1h` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 3128 | 2 | 50.0 | 0.05 | -0.398 | -0.127 | -0.73 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DOID__1h` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 2965 | 5 | 40.0 | 0.23 | -0.495 | -0.060 | -2.46 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TRIN__1h` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 3006 | 7 | 57.1 | 0.48 | -0.128 | 0.037 | -0.90 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GRIA__1h` |
| IDX:PTPW | PT Pratama Widya Tbk | 1446 | 6 | 33.3 | 0.45 | -0.264 |  | -0.98 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PTPW__1h` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LFLO__1h` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 3098 | 7 | 14.3 | 0.06 | -0.161 | -0.045 | -1.06 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DMMX__1h` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 3095 | 6 | 33.3 | 0.32 | -0.189 | 0.034 | -1.11 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BSBK__1h` |
| IDX:TALF | PT Tunas Alfin Tbk | 2575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TALF__1h` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 960 | 5 | 0.0 | 0.00 | -0.033 |  | -0.16 | -0.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PPRO__1h` |
| IDX:MLPL | PT Multipolar Tbk | 3122 | 9 | 44.4 | 2.39 | 0.110 | -0.171 | 1.03 | -0.9 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MLPL__1h` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 3090 | 0 |  |  |  | -0.085 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RAAM__1h` |
| IDX:HGII | PT Hero Global Investment Tbk | 2965 | 0 |  |  |  | -0.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HGII__1h` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 3074 | 4 | 25.0 | 0.04 | -0.157 | -0.150 | -0.48 | -0.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DGIK__1h` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2441 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GHON__1h` |
| IDX:BACH | PT Bach Multi Global Tbk. | 673 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BACH__1h` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1865 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RELI__1h` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2796 | 8 | 50.0 | 0.53 | -0.097 | -0.116 | -0.96 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MPPA__1h` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 3110 | 0 |  |  |  | -0.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AXIO__1h` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2294 | 2 | 0.0 | 0.00 | -0.852 | -1.093 | -0.79 | -0.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ELTY__1h` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TAMU__1h` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 2841 | 5 | 60.0 | 0.89 | -0.004 | 0.447 | -0.03 | -0.8 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BLUE__1h` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2320 | 6 | 50.0 | 0.53 | -0.098 |  | -0.59 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MGNA__1h` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 2993 | 0 |  |  |  | 0.167 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BOLA__1h` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 3037 | 0 |  |  |  | -0.128 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BCAP__1h` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2841 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SKBM__1h` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2941 | 12 | 25.0 | 0.09 | -0.194 | -0.310 | -2.25 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GDST__1h` |
| IDX:GULA | PT Aman Agrindo Tbk | 3102 | 21 | 57.1 | 1.24 | -0.006 | -0.130 | 0.50 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GULA__1h` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2540 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TBMS__1h` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 3113 | 2 | 0.0 | 0.00 | -0.767 | -0.020 | -1.53 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CAMP__1h` |
| IDX:SPMA | PT Suparma Tbk | 3009 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SPMA__1h` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 2252 | 0 |  |  |  | 0.291 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PGJO__1h` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2453 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RANC__1h` |
| IDX:MITI | PT Mitra Investindo Tbk | 3076 | 10 | 70.0 | 0.80 | -0.044 | -0.097 | -0.46 | -1.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MITI__1h` |
| IDX:FUTR | PT Futura Energi Global Tbk | 2949 | 2 | 50.0 | 0.00 | -0.535 | -0.112 | -1.07 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FUTR__1h` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 2794 | 0 |  |  |  | -0.540 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KSIX__1h` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 3095 | 0 |  |  |  | -0.066 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JIHD__1h` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2238 | 5 | 60.0 | 0.79 | -0.044 | -1.016 | -0.23 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BLTA__1h` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2117 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GMTD__1h` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2988 | 9 | 66.7 | 0.66 | -0.114 | -0.267 | -0.77 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MOLI__1h` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2969 | 0 |  |  |  | 0.080 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ADMG__1h` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 2906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AMOR__1h` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 2292 | 0 |  |  |  | -0.842 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IPTV__1h` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 2997 | 0 |  |  |  | -0.212 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AMAN__1h` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KDSI__1h` |
| IDX:EMMI | PT Esa Medika Mandiri Tbk | 673 | 2 | 50.0 | 35.75 | 0.309 | -0.082 | 0.67 | -0.3 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-EMMI__1h` |
| IDX:PPRE | PT PP Presisi Tbk | 3101 | 7 | 57.1 | 0.18 | -0.272 | -0.007 | -1.90 | -2.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PPRE__1h` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MTWI__1h` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 2587 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-URBN__1h` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2457 | 4 | 25.0 | 0.19 | -0.071 | -0.047 | -0.28 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JGLE__1h` |
| IDX:BRNA | PT Berlina Tbk | 1992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BRNA__1h` |
| IDX:GZCO | PT Gozco Plantations Tbk | 3129 | 8 | 25.0 | 0.10 | -0.471 | 0.140 | -3.53 | -4.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GZCO__1h` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2675 | 0 |  |  |  | -0.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IPOL__1h` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2838 | 0 |  |  |  | -0.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PJAA__1h` |
| IDX:KOTA | PT DMS Propertindo Tbk | 2558 | 9 | 55.6 | 0.79 | -0.049 | 0.142 | -0.45 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KOTA__1h` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 924 | 1 | 0.0 | 0.00 | -0.038 |  | -0.04 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WMPP__1h` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 2473 | 0 |  |  |  | 0.244 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SOTS__1h` |
| IDX:CITY | PT Natura City Developments Tbk | 3040 | 0 |  |  |  | 0.062 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CITY__1h` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 3060 | 11 | 45.5 | 0.30 | -0.233 | -0.028 | -2.64 | -3.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RSCH__1h` |
| IDX:MPXL | PT MPX Logistics International Tbk | 3101 | 7 | 85.7 | 69.45 | 0.592 | -0.031 | 4.20 | -0.5 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MPXL__1h` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2438 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SHID__1h` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1813 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SOSS__1h` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2366 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BPFI__1h` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 3119 | 16 | 56.2 | 1.15 | -0.042 | -0.082 | 0.23 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INDO__1h` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2647 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IKBI__1h` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 2633 | 5 | 20.0 | 0.31 | -0.472 |  | -2.35 | -2.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KING__1h` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 3119 | 6 | 50.0 | 2.56 | 0.089 | -0.308 | 0.56 | -0.6 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASLC__1h` |
| IDX:ASPR | PT Asia Pramulia Tbk | 2177 | 10 | 50.0 | 1.10 | 0.003 | 0.023 | 0.10 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASPR__1h` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 2834 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CBPE__1h` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 3007 | 4 | 25.0 | 0.04 | -0.332 | -0.353 | -1.32 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IBOS__1h` |
| IDX:ZONE | PT Mega Perintis Tbk | 2379 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ZONE__1h` |
| IDX:PEVE | PT. Penta Valent Tbk | 2945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PEVE__1h` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 3073 | 2 | 0.0 | 0.00 | -0.636 | -0.376 | -1.26 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IRRA__1h` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2918 | 7 | 57.1 | 0.92 | -0.017 | -0.058 | -0.13 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BELL__1h` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 3121 | 1 | 100.0 |  | 0.074 | -0.139 | 0.07 | -0.1 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WTON__1h` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 3099 | 14 | 42.9 | 0.39 | -0.133 | -0.026 | -1.52 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VERN__1h` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 2397 | 4 | 75.0 | 0.62 | -0.111 | 0.191 | -0.45 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ATAP__1h` |
| IDX:SAFE | PT Steady Safe Tbk | 2877 | 0 |  |  |  | -0.229 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SAFE__1h` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HDFA__1h` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 2990 | 0 |  |  |  | -0.336 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GUNA__1h` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 3123 | 8 | 50.0 | 0.34 | -0.134 | -0.267 | -1.05 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMGA__1h` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 2143 | 4 | 0.0 | 0.00 | -0.398 | 0.320 | -1.59 | -2.1 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WMUU__1h` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 3118 | 14 | 35.7 | 0.23 | -0.229 | -0.054 | -2.71 | -3.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-APEX__1h` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 3014 | 1 | 0.0 | 0.00 | -0.361 | -0.002 | -0.36 | -0.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AREA__1h` |
| IDX:PBRX | PT Pan Brothers Tbk | 1836 | 0 |  |  |  | -1.637 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PBRX__1h` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KONI__1h` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 3113 | 5 | 20.0 | 0.35 | -0.213 |  | -1.06 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LABS__1h` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PTSP__1h` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2811 | 14 | 28.6 | 0.39 | -0.113 | -0.000 | -1.54 | -2.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SRSN__1h` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2296 | 2 | 50.0 | 0.95 | -0.008 | 0.545 | -0.02 | -0.4 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BTEK__1h` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 3131 | 13 | 46.2 | 0.38 | -0.098 | -0.131 | -1.28 | -1.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BDKR__1h` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 3130 | 21 | 81.0 | 2.09 | 0.147 | -0.201 | 2.56 | -1.3 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DEWI__1h` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 2807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASPI__1h` |
| IDX:AWAN | PT Era Digital Media Tbk | 3076 | 1 | 100.0 |  | 0.005 | -0.038 | 0.00 | -0.3 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AWAN__1h` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2720 | 0 |  |  |  | -0.154 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JECC__1h` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 3012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CLPI__1h` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 2972 | 9 | 33.3 | 0.22 | -0.182 | 0.141 | -1.34 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SWID__1h` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 3031 | 5 | 40.0 | 0.45 | -0.341 | -0.115 | -1.71 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BAJA__1h` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 3049 | 0 |  |  |  | -0.232 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GTRA__1h` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 3124 | 7 | 71.4 | 3.18 | 0.099 | -0.014 | 0.66 | -0.7 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UNIQ__1h` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 3084 | 0 |  |  |  | 0.089 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PZZA__1h` |
| IDX:BABY | PT Multitrend Indo Tbk | 3038 | 5 | 60.0 | 1.80 | 0.053 | -0.167 | 0.16 | -0.4 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BABY__1h` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2553 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GTBO__1h` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1709 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-YPAS__1h` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 2225 | 7 | 28.6 | 0.21 | -0.120 | -0.084 | -0.78 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PMUI__1h` |
| IDX:WIRG | PT WIR ASIA Tbk | 3106 | 12 | 58.3 | 1.16 | 0.020 | -0.048 | 0.23 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WIRG__1h` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 2760 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMKL__1h` |
| IDX:SEMA | PT Semacom Integrated Tbk | 3004 | 0 |  |  |  | -0.119 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SEMA__1h` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 3048 | 0 |  |  |  | -0.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LIVE__1h` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2903 | 0 |  |  |  | 0.009 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MDKI__1h` |
| IDX:RODA | PT Pikko Land Development Tbk | 2292 | 6 | 33.3 | 0.45 | -0.250 | -0.532 | -1.51 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RODA__1h` |
| IDX:TRIS | PT Trisula International Tbk | 2852 | 0 |  |  |  | 0.249 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TRIS__1h` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2212 | 7 | 28.6 | 0.45 | -0.155 |  | -1.08 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BIPP__1h` |
| IDX:PRIM | PT Royal Prima Tbk | 3080 | 10 | 60.0 | 0.55 | -0.055 | -0.030 | -0.70 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PRIM__1h` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2149 | 2 | 100.0 |  | 0.676 | -0.671 | 1.30 | -1.3 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VIVA__1h` |
| IDX:GLVA | PT Galva Technologies Tbk | 2431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GLVA__1h` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 2659 | 8 | 50.0 | 0.75 | -0.060 | 0.136 | -0.49 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FOLK__1h` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 3054 | 11 | 63.6 | 1.20 | 0.051 | -0.234 | 0.51 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PEGE__1h` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 3099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CHIP__1h` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2059 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GDYR__1h` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 2199 | 1 | 100.0 |  | 0.041 | -0.136 | 0.03 | -0.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CHEK__1h` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 2894 | 0 |  |  |  | 0.283 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IDEA__1h` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IDPR__1h` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2558 | 7 | 14.3 | 0.10 | -0.274 | -0.169 | -1.91 | -2.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PADI__1h` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 1196 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AKKU__1h` |
| IDX:MDLN | PT Modernland Realty Tbk | 2971 | 1 | 0.0 | 0.00 | -0.378 | 0.022 | -0.38 | -0.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MDLN__1h` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 2815 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KMDS__1h` |
| IDX:BAYU | PT Bayu Buana Tbk | 2856 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BAYU__1h` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 3082 | 0 |  |  |  | -0.122 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HAIS__1h` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 3004 | 3 | 100.0 |  | 0.210 |  | 0.63 | -0.3 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HYGN__1h` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 3097 | 7 | 42.9 | 1.01 | 0.001 | -0.122 | 0.01 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UNTD__1h` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 3026 | 12 | 41.7 | 0.34 | -0.146 | 0.015 | -1.61 | -2.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LEAD__1h` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 2632 | 0 |  |  |  | 0.008 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CRAB__1h` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2960 | 0 |  |  |  | -0.154 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PANR__1h` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 3033 | 0 |  |  |  | -0.277 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NELY__1h` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 3014 | 0 |  |  |  | -0.132 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DGNS__1h` |
| IDX:SULI | PT SLJ Global Tbk | 3031 | 4 | 25.0 | 1.04 | 0.005 | 0.194 | 0.02 | -0.6 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SULI__1h` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 3104 | 11 | 54.5 | 0.48 | -0.207 | -0.069 | -2.28 | -3.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ELIT__1h` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 3029 | 4 | 50.0 | 1.35 | 0.072 | -0.115 | 0.34 | -1.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SURI__1h` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2719 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SSTM__1h` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 2885 | 3 | 66.7 | 0.14 | -0.300 | -0.201 | -0.90 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CASH__1h` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2643 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VRNA__1h` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2805 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KBLM__1h` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 3101 | 9 | 44.4 | 0.14 | -0.310 | 0.052 | -2.51 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GPRA__1h` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 2678 | 0 |  |  |  | -0.090 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SCNP__1h` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2203 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TARA__1h` |
| IDX:EAST | PT Eastparc Hotel Tbk | 3092 | 0 |  |  |  | -0.201 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-EAST__1h` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DART__1h` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 3082 | 12 | 41.7 | 0.49 | -0.118 | 0.020 | -1.20 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MUTU__1h` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 3101 | 6 | 16.7 | 0.03 | -0.504 | -0.211 | -2.71 | -2.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AISA__1h` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 2778 | 4 | 0.0 | 0.00 | -0.340 | -0.167 | -1.35 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FUJI__1h` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 3091 | 7 | 28.6 | 0.40 | -0.151 | -0.093 | -1.06 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NIKL__1h` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 2639 | 1 | 0.0 | 0.00 | -0.163 |  | -0.16 | -0.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FITT__1h` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 2744 | 13 | 53.8 | 0.63 | -0.042 | -0.077 | -0.66 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KOCI__1h` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 2844 | 0 |  |  |  | -0.101 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBSS__1h` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2563 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RIGS__1h` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TYRE__1h` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2416 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AKPI__1h` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 2573 | 6 | 33.3 | 0.10 | -0.222 | -0.152 | -1.33 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ZATA__1h` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 2126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HRME__1h` |
| IDX:BOAT | PT Newport Marine Services TBK | 3100 | 4 | 50.0 | 2.25 | 0.070 | -0.092 | 0.28 | -0.3 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BOAT__1h` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 3094 | 1 | 0.0 | 0.00 | -0.225 | 0.370 | -0.22 | -0.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MHKI__1h` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 2901 | 1 | 100.0 |  | 0.999 |  | 1.00 | -0.2 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HBAT__1h` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2626 | 5 | 40.0 | 0.20 | -0.199 | -0.271 | -0.99 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DPUM__1h` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 945 | 1 | 0.0 | 0.00 | -0.255 | 0.220 | -0.25 | -0.3 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TGUK__1h` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-APLI__1h` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 2638 | 1 | 0.0 | 0.00 | -0.644 | 0.007 | -0.64 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UDNG__1h` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 3091 | 23 | 43.5 | 0.75 | -0.068 | -0.018 | -0.71 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BSML__1h` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 2980 | 7 | 28.6 | 0.21 | -0.307 |  | -2.13 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CCSI__1h` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 2712 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ENAK__1h` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 3028 | 11 | 27.3 | 0.08 | -0.268 | 0.105 | -2.80 | -2.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AHAP__1h` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 2575 | 9 | 33.3 | 0.05 | -0.513 | -0.315 | -4.53 | -4.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HOPE__1h` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 3078 | 6 | 50.0 | 0.12 | -0.217 | 0.021 | -1.06 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UVCR__1h` |
| IDX:KOKA | PT Koka Indonesia Tbk | 2899 | 3 | 33.3 | 0.41 | -0.049 | -0.046 | -0.15 | -0.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KOKA__1h` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2997 | 11 | 72.7 | 0.64 | -0.053 | 0.032 | -0.61 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BBRM__1h` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 3070 | 9 | 44.4 | 0.46 | -0.121 | 0.392 | -0.72 | -1.4 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KOBX__1h` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 2920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-UFOE__1h` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 2839 | 1 | 0.0 | 0.00 | -0.058 | -0.067 | -0.06 | -0.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ESTA__1h` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 2032 | 2 | 0.0 | 0.00 | -0.873 | -0.693 | -1.74 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TRUE__1h` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2689 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GOLD__1h` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NASA__1h` |
| IDX:HALO | PT Haloni Jane Tbk | 3003 | 10 | 70.0 | 4.91 | 0.163 | 0.077 | 1.63 | -0.6 | 5/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HALO__1h` |
| IDX:POLA | PT Pool Advista Finance Tbk | 2384 | 6 | 33.3 | 0.35 | -0.048 | 0.018 | -0.29 | -0.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-POLA__1h` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BMSR__1h` |
| IDX:CRSN | PT Carsurin Tbk | 2980 | 0 |  |  |  | -0.080 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CRSN__1h` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 3104 | 5 | 60.0 | 1.43 | 0.036 | -0.327 | 0.18 | -0.7 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HOKI__1h` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 3093 | 7 | 57.1 | 0.32 | -0.124 | -0.344 | -0.87 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MSKY__1h` |
| IDX:DYAN | PT Dyandra Media International Tbk | 3075 | 2 | 100.0 |  | 0.175 |  | 0.35 | -0.3 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DYAN__1h` |
| IDX:VAST | PT Vastland Indonesia Tbk | 3026 | 2 | 50.0 | 0.27 | -0.030 | -0.100 | -0.06 | -0.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VAST__1h` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 2981 | 13 | 38.5 | 0.27 | -0.429 | -0.155 | -5.33 | -6.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMLE__1h` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 2967 | 7 | 42.9 | 1.37 | 0.027 | 0.128 | 0.19 | -0.4 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INOV__1h` |
| IDX:WINE | PT HATTEN BALI Tbk | 2982 | 0 |  |  |  | -1.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WINE__1h` |
| IDX:PADA | PT Personel Alih Daya Tbk | 2577 | 6 | 50.0 | 1.33 | 0.034 | -0.206 | 0.20 | -0.7 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PADA__1h` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 3073 | 4 | 75.0 | 2.27 | 0.155 | -0.261 | 0.62 | -0.5 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WEGE__1h` |
| IDX:PIPA | PT Oxala Energy International Tbk | 2667 | 13 | 69.2 | 0.91 | 0.000 | 0.197 | -0.18 | -1.6 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PIPA__1h` |
| IDX:BATR | PT Benteng Api Technic Tbk | 3054 | 0 |  |  |  | -0.187 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BATR__1h` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 2946 | 11 | 27.3 | 0.46 | -0.105 | -0.186 | -1.16 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RMKO__1h` |
| IDX:MICE | PT Multi Indocitra Tbk | 2090 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MICE__1h` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 3099 | 1 | 100.0 |  | 0.270 | -0.407 | 0.27 | -0.0 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KLAS__1h` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 2978 | 5 | 40.0 | 0.17 | -0.243 | 0.099 | -1.22 | -1.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TOSK__1h` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 2980 | 7 | 28.6 | 0.31 | -0.242 | -0.324 | -1.69 | -1.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SOFA__1h` |
| IDX:ANDI | PT Andira Agro, Tbk | 2280 | 1 | 0.0 | 0.00 | -0.059 | 0.149 | -0.06 | -0.4 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ANDI__1h` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TRUS__1h` |
| IDX:SATU | PT Kota Satu Properti Tbk | 2891 | 0 |  |  |  | -0.302 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SATU__1h` |
| IDX:JELI | PT Niramas Utama Tbk. | 660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JELI__1h` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 2540 | 3 | 33.3 | 0.05 | -0.713 | 0.251 | -2.09 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KDTN__1h` |
| IDX:PTPS | PT Pulau Subur Tbk | 3098 | 0 |  |  |  | -0.129 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PTPS__1h` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASRM__1h` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 3097 | 4 | 25.0 | 0.56 | -0.040 | 0.125 | -0.16 | -0.5 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MPIX__1h` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 2949 | 6 | 50.0 | 0.60 | -0.096 | -0.020 | -0.58 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NAYZ__1h` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 3005 | 7 | 42.9 | 0.13 | -0.181 | -0.218 | -1.27 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TMPO__1h` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2932 | 0 |  |  |  | -0.193 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CSIS__1h` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SDPC__1h` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 2969 | 9 | 44.4 | 1.22 | 0.077 | -0.144 | 0.65 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NZIA__1h` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 2543 | 15 | 46.7 | 0.34 | -0.206 | -0.197 | -3.07 | -3.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MEJA__1h` |
| IDX:HOMI | PT Grand House Mulia Tbk | 2818 | 0 |  |  |  | 0.087 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HOMI__1h` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 3095 | 6 | 16.7 | 0.07 | -0.097 | -0.177 | -0.55 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-OKAS__1h` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2383 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PNSE__1h` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 1873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BTON__1h` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2270 | 1 | 100.0 |  | 0.258 | 2.705 | 0.26 | -0.0 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IKAI__1h` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2400 | 10 | 70.0 | 1.16 | 0.031 | -0.062 | 0.23 | -0.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ESTI__1h` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2280 | 4 | 75.0 | 2.73 | 0.208 |  | 0.83 | -0.9 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KREN__1h` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 3066 | 6 | 33.3 | 0.19 | -0.427 | 0.050 | -2.13 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DOSS__1h` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 2875 | 6 | 50.0 | 0.65 | -0.178 | -0.014 | -0.68 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JATI__1h` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 2284 | 8 | 87.5 | 4.33 | 0.451 | -0.152 | 3.62 | -1.1 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CSMI__1h` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 3040 | 13 | 53.8 | 1.24 | 0.022 | 0.408 | 0.39 | -2.1 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TRON__1h` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AMIN__1h` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 2940 | 1 | 0.0 | 0.00 | -0.071 | -0.079 | -0.07 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-YOII__1h` |
| IDX:BINO | PT Perma Plasindo Tbk | 2961 | 0 |  |  |  | 0.316 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BINO__1h` |
| IDX:PEHA | PT Phapros Tbk | 2817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PEHA__1h` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 3101 | 7 | 28.6 | 0.52 | -0.102 | -0.210 | -0.72 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PART__1h` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 2925 | 2 | 0.0 | 0.00 | -0.271 | -0.368 | -0.54 | -0.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SOLA__1h` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 2376 | 13 | 53.8 | 1.09 | 0.009 | -0.017 | 0.11 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DKHH__1h` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 1693 | 0 |  |  |  | -0.357 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PJHB__1h` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 3092 | 1 | 100.0 |  | 0.062 | -0.050 | 0.06 | -0.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NAIK__1h` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 3084 | 0 |  |  |  | 0.160 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HAJJ__1h` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 2973 | 0 |  |  |  | -0.137 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TFAS__1h` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 3099 | 8 | 50.0 | 0.35 | -0.187 | -0.251 | -1.50 | -2.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VTNY__1h` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 3071 | 0 |  |  |  | -0.063 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RELF__1h` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 3102 | 10 | 60.0 | 0.74 | -0.055 | 0.050 | -0.56 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IOTF__1h` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 3101 | 3 | 33.3 | 3.12 | 0.075 | -0.145 | 0.22 | -0.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CGAS__1h` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2897 | 2 | 50.0 | 0.13 | -0.264 | -0.240 | -0.53 | -0.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BPTR__1h` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KBAG__1h` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 2501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IKPM__1h` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2425 | 0 |  |  |  | 0.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASJT__1h` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 2737 | 3 | 66.7 | 3.06 | 0.063 | -0.079 | 0.19 | -0.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-REAL__1h` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 2959 | 6 | 83.3 | 6.49 | 0.257 | 0.597 | 1.39 | -0.6 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BAIK__1h` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SAPX__1h` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LPIN__1h` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 3027 | 0 |  |  |  | -0.228 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WAPO__1h` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1905 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PDES__1h` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-APII__1h` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 2938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BOBA__1h` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 3012 | 6 | 33.3 | 0.30 | -0.126 | -0.146 | -0.75 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BEER__1h` |
| IDX:MANG | PT Manggung Polahraya Tbk | 3090 | 0 |  |  |  | -1.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MANG__1h` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASMI__1h` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2685 | 0 |  |  |  | -0.186 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AIMS__1h` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 2931 | 6 | 33.3 | 0.59 | -0.189 |  | -1.15 | -3.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WGSH__1h` |
| IDX:PRDL | PT Prodia Diagnostic Line Tbk | 646 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PRDL__1h` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 3031 | 5 | 40.0 | 0.18 | -0.225 | -0.263 | -1.12 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AKSI__1h` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASDM__1h` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CAKK__1h` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 3061 | 11 | 36.4 | 0.38 | -0.068 | -0.035 | -0.75 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-EMDE__1h` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 2273 | 2 | 0.0 | 0.00 | -0.461 | 0.203 | -0.92 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PURA__1h` |
| IDX:CINT | PT Chitose Internasional Tbk | 2956 | 0 |  |  |  | -0.275 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CINT__1h` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 2652 | 5 | 40.0 | 2.35 | 0.076 | 0.021 | 0.38 | -0.9 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASHA__1h` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 2818 | 0 |  |  |  | -0.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MAXI__1h` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RDTX__1h` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 2146 | 5 | 60.0 | 0.39 | -0.159 |  | -0.80 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TAMA__1h` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 2359 | 2 | 50.0 | 1.32 | 0.006 | -0.033 | 0.01 | -0.2 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NTBK__1h` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 3027 | 0 |  |  |  | -0.062 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MCAS__1h` |
| IDX:VINS | PT Victoria Insurance Tbk | 2694 | 0 |  |  |  | 0.096 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-VINS__1h` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 2920 | 0 |  |  |  | 0.047 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-OBAT__1h` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2952 | 1 | 0.0 | 0.00 | -0.284 |  | -0.28 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HELI__1h` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2604 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INCI__1h` |
| IDX:ERTX | PT Eratex Djaja Tbk | 3075 | 0 |  |  |  | -0.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ERTX__1h` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 3102 | 0 |  |  |  | -0.077 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ACRO__1h` |
| IDX:LAPD | PT Leyand International Tbk | 2551 | 10 | 40.0 | 1.77 | 0.214 | -0.014 | 2.05 | -1.3 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LAPD__1h` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 3047 | 3 | 66.7 | 2.13 | 0.171 | 0.069 | 0.42 | -0.5 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ECII__1h` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MRAT__1h` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 3027 | 0 |  |  |  | -0.093 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ZYRX__1h` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 2985 | 0 |  |  |  | -0.121 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ITIC__1h` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 2271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SAGE__1h` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 2700 | 3 | 0.0 | 0.00 | -0.095 | 0.043 | -0.29 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NPGF__1h` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 2767 | 8 | 75.0 | 10.53 | 0.405 | -0.111 | 3.27 | -0.6 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AYLS__1h` |
| IDX:KBLV | PT First Media Tbk | 2674 | 6 | 50.0 | 0.91 | -0.018 | -0.096 | -0.11 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KBLV__1h` |
| IDX:TRJA | PT Transkon Jaya Tbk | 2927 | 0 |  |  |  | 0.101 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TRJA__1h` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 3011 | 0 |  |  |  | 0.144 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LPPS__1h` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 2417 | 1 | 100.0 |  | 0.140 |  | 0.14 | -0.0 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-EPAC__1h` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 2927 | 8 | 25.0 | 0.23 | -0.106 | -0.168 | -0.84 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SLIS__1h` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ASBI__1h` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 884 | 0 |  |  |  | -0.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FWCT__1h` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 2966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GRPM__1h` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 2670 | 0 |  |  |  | -0.601 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DADA__1h` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 3014 | 13 | 61.5 | 0.43 | -0.090 | 0.229 | -1.08 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PSDN__1h` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2993 | 0 |  |  |  | -0.232 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RUIS__1h` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 3103 | 11 | 54.5 | 0.98 | -0.004 | -0.228 | -0.04 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DIVA__1h` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 884 | 0 |  |  |  | -0.207 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DSFI__1h` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 2988 | 5 | 60.0 | 0.62 | -0.089 | -0.127 | -0.65 | -1.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GPSO__1h` |
| IDX:INTD | PT Inter Delta Tbk | 2696 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INTD__1h` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 3088 | 0 |  |  |  | -0.112 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WEHA__1h` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 3023 | 1 | 0.0 | 0.00 | -0.332 | -0.112 | -0.33 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ATLA__1h` |
| IDX:LION | PT Lion Metal Works Tbk | 2790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LION__1h` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2883 | 0 |  |  |  | 0.119 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LMPI__1h` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 2343 | 1 | 100.0 |  | 0.207 | -0.320 | 0.21 | -0.7 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NINE__1h` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2530 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PUDP__1h` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 2663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LUCY__1h` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 3027 | 7 | 28.6 | 0.06 | -0.151 | 0.004 | -1.05 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FIRE__1h` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 2819 | 0 |  |  |  | -0.138 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KLIN__1h` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 3062 | 5 | 20.0 | 0.53 | -0.026 | 0.061 | -0.13 | -0.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PAMG__1h` |
| IDX:TIRA | PT Tira Austenite Tbk | 2674 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TIRA__1h` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 2674 | 12 | 41.7 | 0.40 | -0.156 | 0.067 | -1.85 | -2.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KAQI__1h` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2489 | 12 | 50.0 | 2.32 | 0.069 | 0.064 | 0.83 | -0.9 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SDMU__1h` |
| IDX:PTMP | PT Mitra Pack Tbk | 3103 | 12 | 25.0 | 0.39 | -0.086 | -0.070 | -1.03 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PTMP__1h` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2918 | 0 |  |  |  | -0.278 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KOPI__1h` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 2272 | 0 |  |  |  | 0.254 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BAUT__1h` |
| IDX:OBMD | PT OBM Drilchem Tbk | 2994 | 0 |  |  |  | -0.096 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-OBMD__1h` |
| IDX:PTIS | PT Indo Straits Tbk | 769 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PTIS__1h` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 3092 | 6 | 66.7 | 1.02 | -0.050 | -0.109 | 0.02 | -0.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NASI__1h` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2518 | 7 | 71.4 | 1.95 | 0.204 |  | 1.42 | -1.1 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LAND__1h` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 2513 | 14 | 14.3 | 0.30 | -0.259 | 0.472 | -3.60 | -5.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-YELO__1h` |
| IDX:MBTO | PT Martina Berto Tbk | 2941 | 9 | 44.4 | 0.14 | -0.197 | 0.271 | -1.78 | -1.9 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MBTO__1h` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2454 | 3 | 100.0 |  | 0.229 | 0.036 | 0.69 | -0.3 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DFAM__1h` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2189 | 5 | 0.0 | 0.00 | -0.429 |  | -2.13 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RBMS__1h` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 2748 | 1 | 100.0 |  | 0.329 | -0.050 | 0.33 | -0.2 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WOWS__1h` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MSIE__1h` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 2701 | 3 | 66.7 | 0.95 | -0.107 |  | -0.09 | -1.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-FLMC__1h` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 3062 | 14 | 50.0 | 0.98 | 0.005 | -0.225 | -0.04 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-OILS__1h` |
| IDX:PURI | PT Puri Global Sukses Tbk | 2957 | 2 | 50.0 | 1.83 | 0.101 | -0.244 | 0.20 | -0.3 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PURI__1h` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 2787 | 0 |  |  |  | -0.575 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AMMS__1h` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 3100 | 7 | 28.6 | 0.54 | -0.062 | -0.038 | -0.43 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-NANO__1h` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2944 | 0 |  |  |  | 0.000 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GEMA__1h` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PGLI__1h` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2280 | 1 | 0.0 | 0.00 | -1.026 | -0.133 | -1.03 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TAXI__1h` |
| IDX:LABA | PT Green Power Group Tbk | 2664 | 15 | 40.0 | 0.34 | -0.164 | 0.088 | -2.34 | -2.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LABA__1h` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 2555 | 7 | 71.4 | 1.96 | 0.166 | 0.046 | 1.13 | -1.2 | 5/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ESIP__1h` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 2318 | 8 | 25.0 | 0.35 | -0.086 | -0.177 | -0.69 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ENZO__1h` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 3061 | 7 | 42.9 | 0.51 | -0.149 | -0.138 | -0.95 | -1.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JAYA__1h` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 3033 | 2 | 0.0 | 0.00 | -0.664 |  | -1.32 | -1.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SBMA__1h` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 3079 | 8 | 0.0 | 0.00 | -0.391 | 0.084 | -2.96 | -3.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ISEA__1h` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 2539 | 11 | 18.2 | 0.18 | -0.249 | 0.142 | -2.71 | -3.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MEDS__1h` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 2278 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BAPI__1h` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 2840 | 15 | 20.0 | 0.60 | -0.103 | -0.069 | -1.56 | -3.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LAJU__1h` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 3042 | 3 | 66.7 | 0.32 | -0.246 | -0.095 | -0.82 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RGAS__1h` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 2573 | 1 | 100.0 |  | 0.557 | 0.098 | 0.56 | -0.0 | 5/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-GRPH__1h` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 2996 | 0 |  |  |  | 0.254 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SMKM__1h` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2520 | 8 | 62.5 | 0.90 | -0.015 | -0.465 | -0.13 | -1.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ICON__1h` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 3018 | 3 | 33.3 | 2.05 | 0.092 |  | 0.27 | -0.3 | 3/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-OLIV__1h` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 2222 | 4 | 25.0 | 0.04 | -0.389 | -0.300 | -1.06 | -1.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MERI__1h` |
| IDX:CTTH | PT Citatah Tbk | 2176 | 7 | 28.6 | 0.11 | -0.368 | 0.063 | -2.55 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CTTH__1h` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 3111 | 5 | 0.0 | 0.00 | -0.211 | -0.167 | -1.05 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PPRI__1h` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 3112 | 8 | 62.5 | 2.15 | 0.039 | -0.250 | 0.41 | -0.5 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SICO__1h` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 3010 | 8 | 37.5 | 0.23 | -0.156 | 0.076 | -1.25 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TOOL__1h` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 2294 | 3 | 33.3 | 0.12 | -0.567 | 0.030 | -1.70 | -2.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WINR__1h` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 3107 | 4 | 50.0 | 0.47 | -0.086 | -0.272 | -0.35 | -0.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CHEM__1h` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 2262 | 6 | 33.3 | 0.66 | -0.046 |  | -0.28 | -0.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KKES__1h` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 3121 | 13 | 53.8 | 0.46 | -0.105 | 0.105 | -1.34 | -2.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-JAST__1h` |
| IDX:KUAS | PT Ace Oldfields Tbk | 3045 | 11 | 54.5 | 1.12 | 0.008 | -0.054 | 0.11 | -0.9 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KUAS__1h` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 1965 | 1 | 100.0 |  | 0.267 |  | 0.27 | -0.1 | 4/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PCAR__1h` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 3034 | 5 | 20.0 | 0.03 | -0.280 | -0.334 | -1.38 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SNLK__1h` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 2844 | 8 | 50.0 | 0.63 | -0.051 | 0.040 | -0.24 | -0.6 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-OPMS__1h` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 3126 | 0 |  |  |  | -0.064 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-ISAP__1h` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 3040 | 1 | 0.0 | 0.00 | -0.385 | -0.327 | -0.39 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BCIP__1h` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2774 | 0 |  |  |  | -0.033 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LRNA__1h` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2972 | 0 |  |  |  | 1.210 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-INAI__1h` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2648 | 16 | 43.8 | 0.30 | -0.131 | 0.032 | -2.00 | -2.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KIOS__1h` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 3016 | 14 | 42.9 | 0.60 | -0.074 | -0.053 | -1.04 | -1.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KRYA__1h` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 3057 | 7 | 14.3 | 0.03 | -0.313 | -0.204 | -2.16 | -2.5 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PICO__1h` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2283 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MIRA__1h` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 2947 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RUNS__1h` |
| IDX:MPOW | PT Megapower Makmur Tbk | 3120 | 11 | 54.5 | 1.41 | 0.029 | -0.047 | 0.49 | -0.7 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-MPOW__1h` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 3095 | 6 | 66.7 | 1.09 | -0.017 | -0.026 | 0.05 | -0.7 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LUCK__1h` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 2969 | 13 | 61.5 | 0.48 | -0.107 | -0.309 | -1.59 | -2.1 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KJEN__1h` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 3065 | 0 |  |  |  | -0.125 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-TNCA__1h` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2601 | 0 |  |  |  | -0.064 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BAPA__1h` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 2844 | 10 | 30.0 | 0.51 | -0.062 | -0.421 | -0.57 | -0.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-IKAN__1h` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 3041 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RCCC__1h` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 3008 | 7 | 28.6 | 0.21 | -0.188 | -0.412 | -1.32 | -1.4 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-KICI__1h` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1628 | 1 | 0.0 | 0.00 | -1.047 | -0.164 | -1.05 | -1.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-DEFI__1h` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 2631 | 1 | 0.0 | 0.00 | -0.278 | -0.146 | -0.28 | -0.3 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HDIT__1h` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 3018 | 0 |  |  |  | 0.082 | 0.00 | 0.0 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-SPRE__1h` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 3001 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LMAX__1h` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 2954 | 11 | 54.5 | 2.37 | 0.105 | -0.090 | 1.16 | -0.8 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BRRC__1h` |
| IDX:LOPI | PT Logisticsplus International Tbk | 3074 | 0 |  |  |  | 0.496 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-LOPI__1h` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2292 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-HADE__1h` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 2982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-PLAN__1h` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 3070 | 0 |  |  |  | 0.176 | 0.00 | 0.0 | 2/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-AEGS__1h` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2432 | 1 | 0.0 | 0.00 | -0.241 |  | -0.24 | -0.2 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-RICY__1h` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 3114 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-WIDI__1h` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 3078 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-BMBL__1h` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 3128 | 13 | 7.7 | 0.16 | -0.369 | -0.318 | -2.82 | -2.8 | 1/6 | iterate | `batch.11382a0801ba.idx-intraday-rsi-2-snapback__IDX-CLEO__1h` |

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
