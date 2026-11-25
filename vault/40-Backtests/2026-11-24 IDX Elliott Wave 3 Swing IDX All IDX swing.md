---
type: backtest
strategy: "[[IDX Elliott Wave 3 Swing]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX Elliott Wave 3 Swing IDX All IDX swing

**Pooled result: works on 331 of 658 stocks with trades (831 tested); pooled OOS expectancy +0.11R over 1769 trades: positive but below the gates (needs 0.15R and profit factor 1.3)**

Spec `strategies/idx-elliott-wave3-swing.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe All IDX, 838 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 831 / 658 / 331 |
| Positive share of stocks with trades | 50.3% |
| Median OOS expectancy (R) | 0.005 |
| Pooled OOS trades | 1769 |
| Pooled OOS expectancy (R) | 0.110 |
| Pooled OOS win rate | 49.5% |
| Pooled OOS profit factor (in R) | 1.23 |
| Average trade, % of the position (net) | 1.09 |
| Average winner, % of the position (net) | 18.77 |
| Trades reaching the 10% minimum | 45.0% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 159 / 355 / 0.083 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 1769 | ✅ |
| min_profit_factor | 1.30 | 1.23 | ❌ |
| min_expectancy_r | 0.15 | 0.11 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:IATA | 3 | 100.0 |  | 3.422 |
| IDX:CLPI | 5 | 80.0 | 6.87 | 2.831 |
| IDX:MAIN | 3 | 100.0 |  | 2.359 |
| IDX:CPRO | 3 | 66.7 | 11.44 | 1.975 |
| IDX:UNIC | 5 | 80.0 | 7.65 | 1.947 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:MLIA | 3 | 0.0 | 0.00 | -1.162 |
| IDX:ARTA | 4 | 0.0 | 0.00 | -1.142 |
| IDX:SMSM | 3 | 0.0 | 0.00 | -1.130 |
| IDX:BJBR | 3 | 0.0 | 0.00 | -1.115 |
| IDX:CINT | 3 | 0.0 | 0.00 | -1.104 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2181 | 2 | 50.0 | 0.82 | -0.095 | -0.072 | -0.19 | -1.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -1.033 | 0.529 | -1.01 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2181 | 4 | 25.0 | 0.22 | -0.624 | 0.092 | -2.40 | -3.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1418 | 1 | 100.0 |  | 9.099 | 1.670 | 4.46 | 0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2181 | 1 | 0.0 | 0.00 | -0.540 | 1.468 | -0.46 | -0.5 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 809 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 2180 | 2 | 0.0 | 0.00 | -1.078 | -0.227 | -2.08 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2180 | 2 | 100.0 |  | 1.678 | -0.093 | 3.36 | -0.8 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2181 | 3 | 33.3 | 0.30 | -0.381 | -0.075 | -1.02 | -2.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2181 | 4 | 50.0 | 5.72 | 1.274 | -0.354 | 5.11 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2181 | 2 | 50.0 | 0.61 | -0.208 | -0.274 | -0.40 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2181 | 0 |  |  |  | -0.471 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1978 | 1 | 0.0 | 0.00 | -0.486 | -2.773 | -0.27 | -0.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2181 | 0 |  |  |  | 0.260 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2181 | 3 | 33.3 | 0.41 | -0.491 | 0.001 | -1.42 | -2.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2180 | 3 | 100.0 |  | 1.281 | -0.096 | 3.86 | -0.8 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2180 | 3 | 0.0 | 0.00 | -0.950 | -0.109 | -2.73 | -3.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2180 | 5 | 40.0 | 0.29 | -0.447 | 1.885 | -2.07 | -3.4 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 467 | 2 | 50.0 | 2.01 | 0.420 | -1.028 | 0.88 | -1.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2181 | 3 | 33.3 | 0.48 | -0.363 | -1.078 | -1.10 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 284 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2181 | 2 | 50.0 | 0.57 | -0.202 | 1.297 | -0.45 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2180 | 5 | 60.0 | 1.44 | 0.308 | 0.152 | 1.49 | -3.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1995 | 2 | 50.0 | 2.62 | 0.349 | 0.112 | 1.00 | -0.9 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2181 | 4 | 50.0 | 2.13 | 0.504 | -0.445 | 1.96 | -1.9 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2181 | 2 | 50.0 | 0.23 | -0.402 | -0.301 | -0.77 | -1.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.044 | -1.068 | -1.03 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2088 | 3 | 66.7 | 1.22 | 0.076 | 0.775 | 0.22 | -1.3 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1031 | 3 | 66.7 | 1.94 | 0.235 |  | 0.81 | -0.8 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2181 | 3 | 100.0 |  | 1.026 | 0.139 | 3.03 | -0.3 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2181 | 2 | 50.0 | 0.52 | -0.239 | -0.237 | -0.49 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1537 | 3 | 66.7 | 1.40 | 0.102 | -0.226 | 0.38 | -0.9 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1173 | 2 | 100.0 |  | 1.554 | 0.305 | 3.10 | -0.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 2181 | 2 | 0.0 | 0.00 | -1.048 | 3.244 | -2.04 | -2.6 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2181 | 3 | 33.3 | 1.24 | 0.042 | 2.110 | 0.37 | -2.3 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2181 | 1 | 0.0 | 0.00 | -1.062 | 0.501 | -1.05 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 859 | 1 | 100.0 |  | 1.727 | -1.031 | 1.72 | -0.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 881 | 1 | 0.0 | 0.00 | -1.019 | -1.020 | -1.00 | -1.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2181 | 3 | 33.3 | 0.88 | -0.041 | 1.374 | -0.13 | -1.3 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2181 | 1 | 0.0 | 0.00 | -1.042 | 0.428 | -1.04 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2181 | 4 | 75.0 | 3.94 | 0.745 | 0.328 | 2.98 | -1.6 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2181 | 2 | 50.0 | 0.67 | -0.149 | 0.462 | -0.35 | -1.3 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2181 | 3 | 66.7 | 4.50 | 1.613 | 0.193 | 3.70 | -1.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2180 | 2 | 50.0 | 1.68 | 0.142 | 0.164 | 0.28 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 855 | 2 | 50.0 | 1.84 | 0.420 | 1.269 | 0.84 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2180 | 1 | 100.0 |  | 0.100 | -0.532 | 0.10 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 889 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2180 | 4 | 50.0 | 0.47 | -0.223 | 0.343 | -0.89 | -2.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2180 | 3 | 66.7 | 2.56 | 0.550 | -0.120 | 1.60 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2180 | 2 | 50.0 | 1.42 | 0.136 | -0.405 | 0.35 | -0.8 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.038 | -0.280 | -1.03 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2180 | 2 | 0.0 | 0.00 | -0.895 | -0.145 | -1.55 | -2.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1353 | 2 | 100.0 |  | 2.244 | 0.280 | 4.52 | -0.7 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2181 | 3 | 0.0 | 0.00 | -0.804 | -0.092 | -2.37 | -3.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1192 | 2 | 50.0 | 1.45 | 0.208 | -0.233 | 0.43 | -0.9 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2181 | 3 | 33.3 | 1.80 | 0.889 | -0.357 | 1.67 | -3.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2180 | 2 | 50.0 | 5.10 | 0.411 | -0.904 | 0.74 | -0.8 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2181 | 5 | 60.0 | 2.14 | 0.481 | 1.647 | 2.37 | -2.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1106 | 0 |  |  |  | -0.551 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2181 | 3 | 33.3 | 0.67 | -0.333 | 0.245 | -0.59 | -1.5 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 966 | 2 | 0.0 | 0.00 | -1.066 | -0.727 | -2.12 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2181 | 5 | 0.0 | 0.00 | -0.847 | -0.030 | -3.97 | -4.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2181 | 2 | 100.0 |  | 0.279 | 1.092 | 0.49 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2181 | 5 | 20.0 | 0.46 | -0.479 | 0.364 | -2.10 | -6.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2180 | 4 | 0.0 | 0.00 | -0.852 | -0.834 | -3.33 | -3.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2181 | 3 | 66.7 | 1.58 | 0.174 | 1.153 | 0.52 | -1.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1420 | 2 | 0.0 | 0.00 | -1.033 | 3.738 | -0.67 | -1.5 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 2180 | 7 | 57.1 | 2.05 | 0.373 | -1.040 | 2.60 | -1.9 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2181 | 2 | 50.0 | 0.77 | -0.018 | 0.159 | -0.13 | -0.8 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2181 | 2 | 0.0 | 0.00 | -1.028 | 0.381 | -1.96 | -2.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2180 | 0 |  |  |  | 0.148 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2181 | 3 | 66.7 | 1.27 | 0.105 | -0.405 | 0.27 | -2.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1202 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1033 | 0 |  |  |  | 0.254 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2180 | 5 | 40.0 | 0.85 | -0.087 | -0.701 | -0.48 | -3.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1303 | 3 | 100.0 |  | 0.933 | -0.193 | 2.80 | -0.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2181 | 4 | 75.0 | 4.31 | 1.101 | 0.590 | 3.30 | -1.7 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2180 | 1 | 0.0 | 0.00 | -1.029 | -0.225 | -0.93 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2180 | 1 | 0.0 | 0.00 | -1.072 | 0.044 | -1.07 | -1.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1785 | 1 | 100.0 |  | 0.579 |  | 0.30 | 0.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2180 | 1 | 0.0 | 0.00 | -0.445 | -0.084 | -0.43 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 457 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1190 | 2 | 0.0 | 0.00 | -1.085 |  | -2.15 | -2.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2181 | 2 | 0.0 | 0.00 | -1.054 | -0.454 | -1.99 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2181 | 3 | 33.3 | 0.55 | -0.311 | 0.578 | -0.94 | -2.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2181 | 4 | 100.0 |  | 1.272 | 0.068 | 4.95 | -0.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 820 | 1 | 100.0 |  | 0.484 | -1.025 | 0.48 | -0.1 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2180 | 0 |  |  |  | 0.155 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 2048 | 1 | 0.0 | 0.00 | -1.043 | -0.195 | -1.04 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.046 | -0.593 | -0.97 | -1.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2181 | 3 | 33.3 | 1.93 | 0.574 | -0.313 | 1.67 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2181 | 0 |  |  |  | 13.998 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2181 | 7 | 42.9 | 1.32 | -0.048 | 0.484 | 1.00 | -3.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2181 | 3 | 33.3 | 0.72 | -0.190 | -0.435 | -0.57 | -2.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2181 | 3 | 0.0 | 0.00 | -1.031 | -0.413 | -3.01 | -3.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 879 | 1 | 100.0 |  | 3.131 | -0.426 | 3.13 | -0.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2180 | 1 | 0.0 | 0.00 | -1.077 | -0.512 | -1.07 | -2.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2181 | 3 | 100.0 |  | 0.539 | 0.190 | 1.60 | -0.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2180 | 4 | 50.0 | 0.17 | -0.263 | -0.590 | -0.85 | -1.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2181 | 5 | 40.0 | 2.15 | 1.068 | 3.371 | 3.33 | -2.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2180 | 4 | 50.0 | 1.95 | 0.524 | 0.053 | 2.04 | -3.1 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2181 | 4 | 50.0 | 1.81 | 0.313 | -0.503 | 1.19 | -2.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2180 | 0 |  |  |  | -0.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2181 | 3 | 66.7 | 2.84 | 0.688 |  | 1.96 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1496 | 3 | 100.0 |  | 0.935 | -0.510 | 2.80 | -0.7 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2180 | 2 | 50.0 | 2.03 | 0.555 | -0.453 | 1.09 | -1.7 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2180 | 3 | 33.3 | 1.16 | 0.380 | 1.129 | 0.36 | -2.9 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1255 | 0 |  |  |  | -0.773 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1317 | 3 | 100.0 |  | 0.662 | 0.886 | 1.91 | -0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1254 | 1 | 0.0 | 0.00 | -1.072 | -1.045 | -1.07 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.079 | 0.482 | -1.07 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.098 | 0.193 | -1.92 | -4.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1611 | 4 | 75.0 | 2.78 | 0.470 | -0.407 | 1.87 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1697 | 4 | 100.0 |  | 0.971 | 0.788 | 3.65 | -0.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 223 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 901 | 0 |  |  |  | 0.801 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.768 | -0.034 | 0.76 | -0.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 662 | 0 |  |  |  | 0.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2181 | 3 | 66.7 | 3.77 | 1.109 | 1.018 | 3.32 | -1.1 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1128 | 3 | 0.0 | 0.00 | -1.044 | -0.746 | -3.07 | -3.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2180 | 3 | 100.0 |  | 1.441 | 0.591 | 4.35 | -1.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -1.030 | -0.027 | -0.99 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1497 | 1 | 0.0 | 0.00 | -0.189 | 1.835 | -0.19 | -0.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2180 | 4 | 75.0 | 1.52 | 0.170 | -0.141 | 0.52 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1275 | 1 | 0.0 | 0.00 | -1.075 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2180 | 3 | 100.0 |  | 1.748 | 0.298 | 5.24 | -0.7 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2181 | 0 |  |  |  | -0.604 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2180 | 5 | 60.0 | 1.67 | 0.286 | -0.517 | 1.40 | -1.8 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 966 | 1 | 0.0 | 0.00 | -1.021 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2181 | 0 |  |  |  | -0.587 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2181 | 4 | 25.0 | 0.96 | -0.024 | 0.409 | -0.12 | -3.5 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 396 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1979 | 1 | 0.0 | 0.00 | -1.147 | 0.387 | -1.14 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2181 | 4 | 75.0 | 3.71 | 0.693 | -0.109 | 2.78 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2180 | 2 | 0.0 | 0.00 | -1.056 | -0.209 | -2.09 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2181 | 1 | 0.0 | 0.00 | -1.070 | 0.982 | -1.02 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2181 | 6 | 66.7 | 1.93 | 0.322 | 0.460 | 1.92 | -1.7 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2181 | 3 | 0.0 | 0.00 | -1.130 | -0.490 | -3.04 | -3.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1514 | 3 | 66.7 | 1.30 | 0.107 | -0.018 | 0.31 | -1.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2180 | 1 | 0.0 | 0.00 | -1.045 | 0.333 | -1.04 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2180 | 6 | 83.3 | 5.89 | 0.553 |  | 3.34 | -0.9 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2180 | 2 | 50.0 | 2.20 | 0.672 | -1.049 | 1.31 | -2.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2180 | 6 | 33.3 | 0.66 | -0.227 | 0.320 | -1.39 | -3.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2180 | 4 | 0.0 | 0.00 | -0.845 | -0.064 | -3.31 | -4.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2181 | 1 | 100.0 |  | 1.596 | -0.435 | 1.59 | -0.5 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2181 | 2 | 50.0 | 1.03 | 0.019 | -1.026 | 0.03 | -1.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -0.832 | 0.235 | -1.66 | -1.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2181 | 0 |  |  |  | 2.063 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2181 | 5 | 60.0 | 0.97 | -0.003 | 0.216 | -0.06 | -1.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2181 | 5 | 20.0 | 0.19 | -0.678 | 0.306 | -3.25 | -4.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2181 | 5 | 60.0 | 1.13 | 0.084 | 0.144 | 0.27 | -2.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2088 | 1 | 100.0 |  | 0.130 | 0.517 | 0.13 | -1.1 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2181 | 1 | 0.0 | 0.00 | -1.058 | -1.032 | -1.06 | -1.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2181 | 4 | 25.0 | 0.32 | -0.541 | 0.406 | -2.12 | -2.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 2181 | 5 | 0.0 | 0.00 | -0.642 | -0.910 | -3.15 | -4.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2180 | 3 | 33.3 | 2.68 | 0.920 | 0.459 | 2.36 | -1.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2181 | 3 | 0.0 | 0.00 | -0.947 | 1.146 | -2.80 | -3.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2181 | 3 | 0.0 | 0.00 | -1.115 | -1.059 | -2.70 | -2.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1906 | 4 | 75.0 | 1.91 | 0.226 | -1.034 | 0.91 | -1.1 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2180 | 4 | 50.0 | 1.37 | 0.075 | -0.252 | 0.28 | -1.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1906 | 3 | 66.7 | 6.11 | 0.282 | -1.028 | 0.82 | -0.3 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2046 | 2 | 50.0 | 0.60 | -0.202 | -0.723 | -0.43 | -1.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2083 | 2 | 0.0 | 0.00 | -1.032 | 0.345 | -2.04 | -2.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2181 | 2 | 100.0 |  | 1.400 | 0.776 | 2.76 | -1.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2181 | 2 | 0.0 | 0.00 | -1.030 | 0.617 | -2.02 | -2.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 230 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 2181 | 2 | 0.0 | 0.00 | -1.109 | -0.569 | -1.77 | -2.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2180 | 4 | 75.0 | 5.10 | 0.764 | -0.996 | 3.03 | -1.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2180 | 1 | 100.0 |  | 0.756 | -0.362 | 0.74 | 0.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2180 | 3 | 66.7 | 1.76 | 0.156 | -0.449 | 0.55 | -0.8 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 2181 | 2 | 0.0 | 0.00 | -0.807 |  | -1.60 | -1.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1105 | 2 | 50.0 | 0.83 | -0.084 | 0.891 | -0.18 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 2046 | 0 |  |  |  | 0.320 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2180 | 4 | 0.0 | 0.00 | -1.103 | 1.592 | -3.70 | -3.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2181 | 1 | 100.0 |  | 1.369 | -1.309 | 1.36 | -0.7 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1191 | 1 | 0.0 | 0.00 | -1.050 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 2181 | 3 | 66.7 | 3.76 | 0.962 | 1.933 | 2.87 | -2.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2181 | 3 | 66.7 | 2.99 | 0.706 | 0.848 | 2.11 | -1.3 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1428 | 4 | 25.0 | 0.31 | -0.552 | -0.025 | -2.18 | -2.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1794 | 4 | 75.0 | 1.55 | 0.090 | -0.874 | 0.46 | -0.8 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.031 | 0.004 | -1.02 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2180 | 6 | 83.3 | 4.66 | 0.635 | 0.136 | 3.83 | -1.3 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2066 | 0 |  |  |  | 0.661 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 2180 | 6 | 16.7 | 0.31 | -0.768 | -1.211 | -2.70 | -4.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 792 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2181 | 4 | 100.0 |  | 0.615 | 0.693 | 2.47 | -0.9 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2180 | 3 | 0.0 | 0.00 | -0.833 | -0.273 | -2.47 | -2.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 2181 | 3 | 0.0 | 0.00 | -0.490 | -0.130 | -1.46 | -2.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2181 | 5 | 80.0 | 7.65 | 1.947 | 0.640 | 7.06 | -2.1 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2181 | 5 | 20.0 | 0.10 | -0.543 | 0.346 | -2.73 | -3.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2181 | 2 | 50.0 | 2.47 | 0.691 | 0.347 | 1.36 | -1.3 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2180 | 4 | 75.0 | 3.13 | 0.556 | 1.119 | 2.15 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2180 | 3 | 66.7 | 2.04 | 0.384 | -1.021 | 1.14 | -1.1 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1648 | 1 | 0.0 | 0.00 | -0.316 | -0.912 | -0.31 | -0.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 389 | 1 | 100.0 |  | 1.056 |  | 1.05 | -0.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2180 | 3 | 33.3 | 0.68 | -0.217 | 1.128 | -0.66 | -2.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1421 | 1 | 0.0 | 0.00 | -0.092 | 0.000 | -0.09 | -0.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2181 | 3 | 33.3 | 0.29 | -0.499 | 0.032 | -1.48 | -3.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 966 | 1 | 0.0 | 0.00 | -1.024 | -1.047 | -1.02 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2180 | 6 | 50.0 | 2.13 | 0.255 | 0.682 | 2.37 | -2.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2181 | 0 |  |  |  | -0.336 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2181 | 7 | 57.1 | 0.36 | -0.305 | -0.172 | -1.87 | -3.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2180 | 2 | 50.0 | 2.05 | 0.512 | -1.085 | 1.03 | -1.5 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2181 | 6 | 50.0 | 1.68 | 0.353 | 0.397 | 2.08 | -1.6 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2180 | 4 | 75.0 | 25.07 | 1.145 | -0.470 | 4.64 | -0.9 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 788 | 2 | 0.0 | 0.00 | -1.022 | 0.885 | -2.01 | -2.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2180 | 7 | 28.6 | 0.75 | -0.180 | 0.096 | -1.31 | -5.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2181 | 2 | 0.0 | 0.00 | -0.784 | -2.687 | -1.54 | -2.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1182 | 2 | 0.0 | 0.00 | -0.621 | -0.626 | -1.23 | -1.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2076 | 5 | 40.0 | 1.42 | 0.209 | -0.533 | 1.00 | -2.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2180 | 2 | 50.0 | 3.48 | 7.383 | 0.967 | 2.75 | -1.1 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2180 | 5 | 100.0 |  | 0.867 | 0.410 | 4.37 | -1.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 799 | 0 |  |  |  | 0.674 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 2181 | 1 | 0.0 | 0.00 | -0.714 | 0.563 | -0.71 | -0.8 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1982 | 4 | 0.0 | 0.00 | -0.917 | -0.968 | -3.50 | -3.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2180 | 3 | 33.3 | 1.05 | 0.027 | -0.325 | 0.06 | -2.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2181 | 2 | 50.0 | 1.28 | 0.150 | 0.224 | 0.29 | -1.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 2181 | 2 | 0.0 | 0.00 | -1.128 | 1.363 | -1.77 | -1.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2181 | 5 | 60.0 | 1.71 | 0.312 |  | 1.54 | -2.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2181 | 6 | 66.7 | 14.50 | 0.692 | 1.018 | 4.11 | -1.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1733 | 3 | 66.7 | 4.70 | 1.375 | 0.195 | 3.64 | -1.7 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1031 | 0 |  |  |  | -0.751 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1040 | 2 | 50.0 | 0.89 | -0.051 | -0.167 | -0.11 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2181 | 3 | 66.7 | 2.61 | 0.573 | -0.461 | 1.70 | -2.3 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1052 | 1 | 100.0 |  | 0.859 | 0.014 | 0.81 | 0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2181 | 1 | 100.0 |  | 0.064 | -0.278 | 0.06 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2180 | 6 | 50.0 | 0.97 | -0.020 | 0.451 | -0.09 | -2.9 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2180 | 2 | 0.0 | 0.00 | -0.820 | -0.543 | -1.62 | -1.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 661 | 1 | 100.0 |  | 0.707 | 2.516 | 0.42 | -2.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 843 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.053 | -0.023 | -1.05 | -1.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 724 | 1 | 0.0 | 0.00 | -1.055 | -1.064 | -1.05 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 2181 | 3 | 33.3 | 0.33 | -0.838 |  | -0.71 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1301 | 0 |  |  |  | -1.239 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2180 | 4 | 50.0 | 1.01 | 0.009 | -0.031 | 0.02 | -1.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2181 | 0 |  |  |  | -0.155 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1686 | 3 | 0.0 | 0.00 | -0.999 | 0.471 | -2.96 | -3.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1913 | 2 | 100.0 |  | 0.806 | -0.047 | 1.61 | -0.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2180 | 5 | 40.0 | 1.99 | 0.405 | 1.012 | 1.99 | -2.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2181 | 5 | 60.0 | 3.04 | 1.020 | 0.900 | 4.56 | -1.9 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1657 | 2 | 50.0 | 1.40 | 0.222 | -0.282 | 0.43 | -1.1 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 484 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 966 | 0 |  |  |  | 0.253 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2181 | 2 | 0.0 | 0.00 | -0.610 | 0.248 | -1.21 | -2.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 2181 | 3 | 66.7 | 2.69 | 0.480 | 0.197 | 1.44 | -0.8 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1686 | 2 | 0.0 | 0.00 | -0.492 | 0.024 | -0.97 | -1.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2180 | 3 | 66.7 | 1.38 | 0.134 |  | 0.39 | -1.5 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2180 | 3 | 66.7 | 20.65 | 0.727 | 0.838 | 2.18 | -1.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 2024 | 0 |  |  |  | 0.929 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.012 | -0.954 | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2181 | 1 | 100.0 |  | 1.624 |  | 1.55 | -0.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2181 | 1 | 0.0 | 0.00 | -1.047 | -0.889 | -1.05 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2181 | 1 | 0.0 | 0.00 | -1.036 | 0.271 | -1.03 | -1.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1746 | 3 | 33.3 | 0.43 | -0.403 | -0.088 | -1.19 | -1.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2180 | 2 | 50.0 | 3.80 | 1.372 | 0.855 | 2.79 | -2.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2181 | 1 | 100.0 |  | 0.374 | -0.603 | 0.34 | -0.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2180 | 4 | 25.0 | 0.51 | -0.377 | 0.020 | -1.50 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1494 | 1 | 0.0 | 0.00 | -1.007 | -1.066 | -0.95 | -0.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 2180 | 2 | 0.0 | 0.00 | -0.772 | -0.669 | -1.53 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2181 | 6 | 83.3 | 13.93 | 0.671 | 0.548 | 4.04 | -0.8 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2180 | 3 | 0.0 | 0.00 | -1.041 | 0.552 | -3.08 | -3.3 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.058 | -0.060 | -1.06 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2181 | 1 | 0.0 | 0.00 | -1.025 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2180 | 3 | 33.3 | 1.00 | 0.005 | -0.416 | 0.00 | -1.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1600 | 2 | 50.0 | 1.54 | 0.290 | 3.376 | 0.56 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1798 | 7 | 14.3 | 0.25 | -0.758 | 0.967 | -1.41 | -1.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1502 | 5 | 60.0 | 2.35 | 0.583 | 0.869 | 2.87 | -1.7 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2180 | 1 | 0.0 | 0.00 | -1.052 | 1.907 | -1.04 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2180 | 5 | 40.0 | 0.87 | -0.042 | -0.746 | -0.23 | -1.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2181 | 2 | 50.0 | 1.89 | 0.475 | -0.243 | 0.93 | -1.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2180 | 3 | 33.3 | 1.00 | 0.005 | -0.015 | -0.00 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2181 | 3 | 33.3 | 0.71 | -0.352 | -0.025 | -0.48 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1538 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2181 | 6 | 83.3 | 6.17 | 0.924 | -0.141 | 5.62 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2181 | 3 | 100.0 |  | 3.422 | 0.836 | 9.98 | -1.6 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2180 | 4 | 100.0 |  | 0.805 | -0.210 | 3.26 | -0.9 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2181 | 0 |  |  |  | 0.311 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2181 | 6 | 66.7 | 1.87 | 0.321 | -1.010 | 1.91 | -1.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 2180 | 0 |  |  |  | -0.260 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2180 | 0 |  |  |  | -0.510 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2180 | 1 | 0.0 | 0.00 | -0.453 | 1.099 | -0.45 | -0.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2180 | 1 | 100.0 |  | 0.225 | 0.411 | 0.22 | -1.3 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2181 | 5 | 60.0 | 1.56 | 0.235 | -0.369 | 1.15 | -1.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2180 | 4 | 50.0 | 0.93 | -0.030 | 1.367 | -0.14 | -1.8 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2181 | 0 |  |  |  | 0.253 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2042 | 3 | 33.3 | 0.30 | -0.263 | 1.590 | -0.79 | -1.5 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 573 | 0 |  |  |  | 0.534 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1400 | 2 | 50.0 | 2.44 | 1.616 |  | 2.25 | -3.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2180 | 1 | 100.0 |  | 0.279 | 1.480 | 0.28 | -0.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1615 | 4 | 75.0 | 1.95 | 0.242 | 0.835 | 0.96 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2181 | 2 | 50.0 | 2.02 | 0.175 | -0.903 | 0.35 | -1.5 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1294 | 2 | 50.0 | 1.65 | 0.346 | 0.308 | 0.66 | -1.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2181 | 3 | 33.3 | 1.03 | 0.027 | 0.844 | 0.05 | -2.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2181 | 4 | 25.0 | 0.28 | -0.559 | 0.040 | -2.23 | -2.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2180 | 5 | 100.0 |  | 0.756 | -0.196 | 3.72 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2181 | 0 |  |  |  | -1.122 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 2181 | 0 |  |  |  | 0.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1978 | 3 | 66.7 | 3.27 | 0.834 | -0.013 | 2.49 | -1.6 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -1.054 | -0.250 | -2.10 | -2.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2181 | 5 | 80.0 | 3.79 | 0.545 | -0.429 | 2.80 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2181 | 1 | 0.0 | 0.00 | -1.012 | -0.533 | -0.99 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2180 | 4 | 25.0 | 0.83 | -0.254 | 0.616 | -0.44 | -2.5 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2181 | 1 | 0.0 | 0.00 | -1.035 | -0.485 | -1.02 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2180 | 1 | 0.0 | 0.00 | -1.032 | -0.060 | -1.03 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2181 | 0 |  |  |  | -0.414 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2181 | 4 | 25.0 | 1.34 | 0.197 | -6.654 | 0.76 | -2.4 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2181 | 3 | 100.0 |  | 1.581 | 0.704 | 4.80 | -0.7 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 798 | 1 | 0.0 | 0.00 | -1.017 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 708 | 2 | 50.0 | 0.43 | -0.289 | 0.972 | -0.58 | -1.5 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2181 | 3 | 66.7 | 4.26 | 1.664 | 0.325 | 3.43 | -1.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 1031 | 2 | 100.0 |  | 0.683 | 1.047 | 1.36 | -0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2181 | 3 | 66.7 | 11.44 | 1.975 | -1.028 | 5.39 | -0.8 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 682 | 2 | 50.0 | 2.21 | 0.369 | 2.828 | 0.73 | -0.9 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2181 | 5 | 20.0 | 0.36 | -0.301 | 0.221 | -1.51 | -1.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2181 | 3 | 100.0 |  | 0.916 | 1.657 | 2.77 | -0.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2180 | 0 |  |  |  | -0.113 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2181 | 3 | 33.3 | 0.58 | -0.448 | 0.828 | -0.66 | -1.6 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2180 | 4 | 50.0 | 1.58 | 0.422 | -0.580 | 1.60 | -2.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2180 | 3 | 0.0 | 0.00 | -0.897 | 1.213 | -2.65 | -2.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2181 | 2 | 0.0 | 0.00 | -1.063 | -0.907 | -2.11 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2045 | 4 | 50.0 | 2.09 | 0.875 | 0.303 | 1.30 | -1.6 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2181 | 5 | 40.0 | 0.67 | -0.202 | 0.347 | -1.03 | -2.5 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2180 | 3 | 33.3 | 1.75 | 1.087 | 0.205 | 1.67 | -3.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 2181 | 2 | 0.0 | 0.00 | -1.161 | -0.437 | -1.82 | -1.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1675 | 2 | 100.0 |  | 1.457 | 0.034 | 2.93 | -0.3 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2180 | 3 | 33.3 | 0.09 | -0.645 | 1.186 | -1.90 | -2.4 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2180 | 1 | 100.0 |  | 0.604 | -0.007 | 0.60 | 0.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2181 | 2 | 100.0 |  | 1.017 | -0.394 | 2.04 | -0.7 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 444 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1691 | 1 | 100.0 |  | 1.363 | 0.604 | 1.35 | -0.1 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2181 | 4 | 75.0 | 2.37 | 0.363 | 0.729 | 1.43 | -1.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 2180 | 2 | 0.0 | 0.00 | -0.742 | 0.701 | -1.48 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 922 | 0 |  |  |  | 0.981 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2181 | 4 | 50.0 | 1.56 | 0.302 | 0.902 | 1.16 | -1.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2180 | 4 | 25.0 | 0.06 | -0.386 | 0.265 | -1.04 | -1.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1297 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2181 | 2 | 0.0 | 0.00 | -1.090 | 0.100 | -1.81 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 573 | 1 | 0.0 | 0.00 | -0.639 |  | -0.64 | -0.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 2181 | 0 |  |  |  | -0.706 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 651 | 3 | 66.7 | 1.60 | 0.198 | 0.714 | 0.60 | -1.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1100 | 1 | 0.0 | 0.00 | -1.022 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2181 | 3 | 66.7 | 1.53 | 0.252 | -0.192 | 0.66 | -1.4 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2085 | 4 | 50.0 | 0.90 | -0.051 | 0.325 | -0.23 | -2.4 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2181 | 1 | 100.0 |  | 0.947 | 0.925 | 0.93 | -0.6 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1669 | 0 |  |  |  | -1.047 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 2092 | 5 | 60.0 | 1.47 | 0.206 | 0.292 | 1.01 | -1.6 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1667 | 0 |  |  |  | -1.100 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 946 | 3 | 100.0 |  | 0.780 | 0.665 | 2.35 | -0.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1678 | 2 | 100.0 |  | 0.665 | 0.459 | 1.32 | 0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 2181 | 1 | 100.0 |  | 1.301 | -0.108 | 1.27 | -0.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2180 | 2 | 50.0 | 0.71 | -0.142 | -0.201 | -0.30 | -1.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2181 | 2 | 50.0 | 0.65 | -0.131 | 0.349 | -0.26 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 788 | 0 |  |  |  | 1.079 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 922 | 1 | 0.0 | 0.00 | -1.071 | 0.454 | -1.07 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2181 | 2 | 50.0 | 1.52 | 0.153 | 0.613 | 0.30 | -1.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.030 | 0.144 | -1.03 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 964 | 0 |  |  |  | 0.849 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 787 | 1 | 100.0 |  | 0.728 | 0.825 | 0.73 | -0.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 683 | 0 |  |  |  | -0.974 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2180 | 2 | 50.0 | 1.22 | 0.117 | -0.039 | 0.23 | -1.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2180 | 5 | 80.0 | 1.99 | 0.206 | 0.043 | 1.02 | -1.8 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 2181 | 1 | 0.0 | 0.00 | -1.010 | -0.867 | -1.00 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2181 | 1 | 100.0 |  | 2.615 | 0.181 | 2.61 | 0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2181 | 0 |  |  |  | -0.207 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2181 | 2 | 50.0 | 1.43 | 0.234 | -1.036 | 0.45 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2181 | 1 | 0.0 | 0.00 | -1.246 | -0.343 | -0.49 | -0.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2181 | 1 | 100.0 |  | 2.771 | -1.027 | 2.77 | -1.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 2181 | 2 | 0.0 | 0.00 | -0.642 | 0.179 | -1.28 | -1.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2181 | 2 | 0.0 | 0.00 | -0.864 | -0.581 | -1.72 | -1.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2180 | 3 | 66.7 | 1.63 | 0.222 | -0.418 | 0.66 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2180 | 0 |  |  |  | 0.247 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1681 | 3 | 33.3 | 0.17 | -0.563 | -0.406 | -1.69 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 966 | 2 | 50.0 | 1.24 | 0.133 |  | 0.25 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2181 | 2 | 100.0 |  | 1.120 | -0.670 | 2.24 | -0.8 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1657 | 3 | 33.3 | 0.49 | -0.347 | -0.047 | -1.05 | -1.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1199 | 1 | 0.0 | 0.00 | -1.016 |  | -1.01 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1593 | 3 | 66.7 | 1.47 | 0.195 | 0.501 | 0.48 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2180 | 2 | 50.0 | 4.85 | 0.446 | 0.696 | 0.89 | -0.7 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2180 | 3 | 33.3 | 0.38 | -0.502 | 0.248 | -1.09 | -1.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2181 | 3 | 100.0 |  | 1.757 | -0.152 | 5.35 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2181 | 2 | 50.0 | 1.96 | 0.265 | 1.172 | 0.52 | -0.8 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 550 | 1 | 100.0 |  | 1.134 |  | 1.13 | -0.7 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2181 | 4 | 25.0 | 1.17 | 0.013 | -0.207 | 0.35 | -2.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1912 | 2 | 100.0 |  | 3.734 | -1.026 | 5.71 | -0.6 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2180 | 1 | 100.0 |  | 0.509 | -0.237 | 0.51 | -0.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2180 | 2 | 50.0 | 1.51 | 0.292 | 0.301 | 0.55 | -2.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2181 | 3 | 66.7 | 1.71 | 0.264 | 0.712 | 0.77 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2180 | 0 |  |  |  | 0.414 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 2181 | 1 | 0.0 | 0.00 | -0.533 | -0.685 | -0.53 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2181 | 0 |  |  |  | 1.229 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 2181 | 3 | 100.0 |  | 2.359 | -0.206 | 7.22 | -2.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2180 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2181 | 2 | 50.0 | 0.69 | -0.162 | -0.352 | -0.33 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 685 | 0 |  |  |  | -1.010 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 902 | 0 |  |  |  | 0.328 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 611 | 0 |  |  |  | 0.492 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1052 | 0 |  |  |  | -0.338 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 2181 | 0 |  |  |  | -0.424 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1156 | 0 |  |  |  | -1.080 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2042 | 1 | 0.0 | 0.00 | -1.025 | 1.142 | -1.00 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2181 | 7 | 71.4 | 2.89 | 0.364 | -0.219 | 2.55 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2181 | 2 | 50.0 | 1.08 | 0.048 | 0.504 | 0.08 | -1.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2181 | 3 | 0.0 | 0.00 | -1.162 | 0.581 | -2.19 | -2.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2180 | 2 | 0.0 | 0.00 | -0.675 | 0.953 | -1.01 | -1.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2180 | 0 |  |  |  | -0.158 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1254 | 3 | 100.0 |  | 1.330 | -0.429 | 4.03 | -1.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2180 | 3 | 33.3 | 0.55 | -0.361 | 0.231 | -0.94 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2181 | 2 | 100.0 |  | 0.709 | 0.639 | 1.42 | -0.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2180 | 2 | 50.0 | 2.31 | 0.713 | 0.288 | 1.40 | -1.3 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2181 | 7 | 71.4 | 1.60 | 0.179 | -0.585 | 1.22 | -2.5 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1864 | 2 | 50.0 | 0.73 | -0.153 | -1.076 | -0.32 | -1.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 2180 | 4 | 0.0 | 0.00 | -1.142 | -0.210 | -3.14 | -3.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2181 | 1 | 0.0 | 0.00 | -1.047 | 1.119 | -1.05 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2180 | 2 | 100.0 |  | 1.490 | -0.264 | 2.98 | -0.6 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2181 | 1 | 100.0 |  | 2.040 | 0.756 | 2.04 | -0.6 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2180 | 5 | 0.0 | 0.00 | -1.048 | 0.394 | -5.12 | -5.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2180 | 2 | 50.0 | 2.26 | 0.672 | 0.102 | 1.32 | -1.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2181 | 0 |  |  |  | 0.626 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 2180 | 0 |  |  |  | -1.210 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -0.837 | 0.415 | -1.55 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2181 | 5 | 80.0 | 2.04 | 0.232 | 0.228 | 1.07 | -1.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2180 | 2 | 0.0 | 0.00 | -1.052 | -0.884 | -2.09 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2180 | 5 | 40.0 | 1.33 | 0.224 | 0.231 | 1.06 | -2.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 1254 | 0 |  |  |  | -0.341 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2180 | 2 | 50.0 | 0.88 | -0.057 | 0.424 | -0.12 | -2.6 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2181 | 1 | 0.0 | 0.00 | -1.058 | 0.636 | -1.06 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 407 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 965 | 0 |  |  |  | 0.161 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 745 | 0 |  |  |  | 0.640 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 2181 | 3 | 33.3 | 0.48 | -0.358 | 0.362 | -1.09 | -2.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2180 | 2 | 50.0 | 2.30 | 0.717 | -0.231 | 1.41 | -1.4 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1030 | 0 |  |  |  | 0.522 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2180 | 3 | 33.3 | 0.41 | -0.404 | 0.464 | -1.20 | -2.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1653 | 3 | 66.7 | 1.25 | 0.048 | -0.129 | 0.23 | -0.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 788 | 2 | 50.0 | 1.83 | 0.207 | -1.032 | 0.41 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1636 | 4 | 50.0 | 0.42 | -0.253 | 0.042 | -1.28 | -3.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1356 | 2 | 50.0 | 0.31 | -0.363 | 0.284 | -0.72 | -1.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1711 | 4 | 50.0 | 0.72 | -0.106 | 0.959 | -0.43 | -2.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 966 | 0 |  |  |  | -0.300 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2180 | 4 | 25.0 | 0.33 | -0.364 | -0.246 | -1.43 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2180 | 0 |  |  |  | -1.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2181 | 3 | 66.7 | 1.35 | 0.126 |  | 0.37 | -1.4 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2180 | 4 | 50.0 | 6.84 | 0.287 | 0.634 | 1.15 | -1.7 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2110 | 1 | 100.0 |  | 1.649 | -0.125 | 1.63 | -0.3 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2181 | 2 | 50.0 | 1.31 | 0.169 | 0.049 | 0.32 | -1.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2181 | 1 | 0.0 | 0.00 | -1.017 | 1.102 | -1.02 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1044 | 2 | 50.0 | 0.84 | -0.081 | -1.028 | -0.17 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2180 | 2 | 50.0 | 0.64 | -0.190 |  | -0.39 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2181 | 3 | 33.3 | 0.31 | -0.499 |  | -1.50 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1786 | 2 | 50.0 | 0.48 | -0.243 | 2.100 | -0.51 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2181 | 6 | 50.0 | 0.54 | -0.248 |  | -1.49 | -3.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1800 | 1 | 0.0 | 0.00 | -0.924 | 0.891 | -0.92 | -1.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2181 | 0 |  |  |  | -1.031 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2180 | 4 | 50.0 | 0.84 | -0.074 | 0.124 | -0.31 | -1.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2180 | 4 | 0.0 | 0.00 | -1.035 | 0.364 | -4.07 | -4.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1034 | 2 | 50.0 | 0.46 | -0.271 | 0.724 | -0.54 | -1.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2181 | 2 | 50.0 | 1.41 | 0.222 | 0.513 | 0.43 | -1.8 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2180 | 5 | 0.0 | 0.00 | -0.919 | 1.794 | -4.51 | -4.5 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 2181 | 2 | 0.0 | 0.00 | -1.048 | -0.430 | -2.08 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1650 | 5 | 60.0 | 2.02 | 0.419 | 0.295 | 2.07 | -2.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2180 | 1 | 0.0 | 0.00 | -0.497 | 0.374 | -0.48 | -0.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 2181 | 1 | 100.0 |  | 0.714 | -1.016 | 0.71 | -0.1 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 888 | 1 | 0.0 | 0.00 | -1.019 | 0.782 | -1.02 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 2181 | 0 |  |  |  | -0.765 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2181 | 1 | 0.0 | 0.00 | -1.026 |  | -1.03 | -1.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2181 | 0 |  |  |  | -6.429 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2007 | 2 | 50.0 | 0.89 | -0.054 | -0.773 | -0.12 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2181 | 4 | 75.0 | 3.02 | 0.533 | -0.555 | 2.13 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1430 | 0 |  |  |  | -0.515 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1786 | 3 | 66.7 | 4.20 | 1.197 |  | 3.59 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1611 | 5 | 40.0 | 0.53 | -0.260 | -0.199 | -1.30 | -1.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2181 | 3 | 33.3 | 0.46 | -0.330 | 0.914 | -1.10 | -2.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2181 | 3 | 33.3 | 0.35 | -0.439 | 0.850 | -1.31 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2181 | 3 | 33.3 | 0.72 | -0.150 | -0.048 | -0.46 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1935 | 6 | 66.7 | 2.96 | 0.665 |  | 4.00 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2181 | 6 | 83.3 | 3.41 | 0.469 |  | 2.83 | -1.7 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 2181 | 0 |  |  |  | 0.194 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2180 | 2 | 50.0 | 0.72 | -0.137 | 0.658 | -0.28 | -1.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2181 | 0 |  |  |  | 0.194 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2181 | 1 | 100.0 |  | 3.355 | -0.212 | 3.34 | 0.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1785 | 6 | 83.3 | 4.88 | 0.685 | -1.071 | 4.17 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 1192 | 1 | 0.0 | 0.00 | -1.177 |  | -1.18 | -1.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1934 | 2 | 100.0 |  | 0.664 | -0.027 | 1.31 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1985 | 2 | 100.0 |  | 0.459 | 0.129 | 0.92 | -0.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 775 | 0 |  |  |  | 1.430 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 846 | 0 |  |  |  | 0.666 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2181 | 0 |  |  |  | -0.221 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1959 | 2 | 0.0 | 0.00 | -0.820 | -0.516 | -1.57 | -1.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2181 | 0 |  |  |  | 1.370 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1655 | 6 | 83.3 | 4.87 | 0.716 | -0.006 | 4.35 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2181 | 2 | 50.0 | 1.29 | 0.163 | -0.028 | 0.31 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 895 | 2 | 100.0 |  | 0.860 | 0.297 | 1.72 | -0.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1157 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 337 | 1 | 0.0 | 0.00 | -1.053 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 923 | 4 | 25.0 | 0.17 | -0.633 | -0.120 | -2.50 | -3.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1097 | 0 |  |  |  | 0.707 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1932 | 0 |  |  |  | -0.538 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 912 | 1 | 0.0 | 0.00 | -1.027 | 1.436 | -1.02 | -1.4 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1715 | 1 | 100.0 |  | 0.423 | 1.486 | 0.42 | -0.8 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2181 | 3 | 33.3 | 0.36 | -0.359 | 1.415 | -1.08 | -1.9 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2180 | 2 | 0.0 | 0.00 | -0.743 | -0.375 | -1.48 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 508 | 1 | 0.0 | 0.00 | -1.022 | -1.038 | -1.02 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1432 | 2 | 50.0 | 0.66 | -0.175 | -0.064 | -0.35 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 2181 | 1 | 0.0 | 0.00 | -1.032 | -0.463 | -1.03 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2181 | 1 | 0.0 | 0.00 | -0.788 | -0.877 | -0.78 | -0.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 668 | 0 |  |  |  | -0.264 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1399 | 1 | 100.0 |  | 0.935 |  | 0.94 | -0.6 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2181 | 2 | 100.0 |  | 0.817 | 0.700 | 1.64 | -0.8 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 630 | 0 |  |  |  | 0.334 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2181 | 1 | 100.0 |  | 1.160 | -0.182 | 1.16 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2181 | 2 | 0.0 | 0.00 | -0.923 | 0.371 | -1.73 | -1.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 571 | 1 | 0.0 | 0.00 | -1.011 | 0.410 | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2181 | 2 | 50.0 | 0.75 | -0.118 |  | -0.25 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2181 | 3 | 66.7 | 3.15 | 0.750 | -0.050 | 2.24 | -1.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2180 | 1 | 100.0 |  | 0.946 | -1.013 | 0.95 | -0.7 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 884 | 2 | 50.0 | 2.22 | 0.640 | -0.216 | 1.26 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 1046 | 2 | 0.0 | 0.00 | -1.157 | 0.780 | -2.30 | -2.8 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1630 | 3 | 100.0 |  | 0.534 | 0.317 | 1.60 | -0.6 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 855 | 0 |  |  |  | 0.573 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2181 | 7 | 28.6 | 0.19 | -0.727 |  | -4.89 | -5.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2180 | 5 | 80.0 | 6.87 | 2.831 | 0.705 | 6.77 | -1.8 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1053 | 1 | 100.0 |  | 0.581 |  | 0.58 | -0.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2180 | 4 | 50.0 | 0.57 | -0.215 | -0.271 | -0.86 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 867 | 1 | 100.0 |  | 0.866 | 0.754 | 0.87 | -0.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1376 | 0 |  |  |  | 0.704 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2078 | 3 | 66.7 | 1.86 | 0.306 |  | 0.90 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 767 | 0 |  |  |  | 0.283 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2181 | 1 | 0.0 | 0.00 | -1.015 | 0.328 | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2180 | 4 | 25.0 | 0.24 | -0.582 | 0.227 | -2.31 | -3.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1111 | 0 |  |  |  | 0.979 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1783 | 1 | 0.0 | 0.00 | -1.080 | 1.057 | -1.08 | -2.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1168 | 2 | 50.0 | 1.30 | 0.159 | -0.017 | 0.31 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 661 | 0 |  |  |  | 1.140 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2180 | 4 | 50.0 | 1.38 | 0.211 | -0.843 | 0.81 | -1.1 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2180 | 7 | 42.9 | 0.52 | -0.319 | 0.234 | -2.24 | -4.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2181 | 2 | 100.0 |  | 1.071 | -0.814 | 2.15 | -0.9 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2180 | 3 | 100.0 |  | 1.216 |  | 3.69 | -0.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2082 | 2 | 50.0 | 1.87 | 0.468 | 0.139 | 0.92 | -1.3 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2180 | 5 | 100.0 |  | 1.248 |  | 6.39 | -0.9 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1666 | 1 | 100.0 |  | 2.095 | 0.580 | 2.09 | -0.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 789 | 0 |  |  |  | 0.795 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 2180 | 4 | 25.0 | 0.41 | -0.447 | 1.305 | -1.79 | -2.4 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 901 | 0 |  |  |  | -1.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.165 | -0.268 | -0.69 | -0.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1253 | 5 | 100.0 |  | 0.602 |  | 3.04 | -0.6 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2180 | 5 | 60.0 | 3.49 | 0.611 | -1.040 | 3.06 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2180 | 6 | 50.0 | 0.89 | -0.056 | 0.574 | -0.37 | -2.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 2181 | 2 | 50.0 | 58.79 | 0.578 |  | 1.16 | -0.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 2180 | 2 | 0.0 | 0.00 | -1.003 | -1.030 | -1.99 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1497 | 2 | 0.0 | 0.00 | -0.322 | -0.855 | -0.64 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 2180 | 4 | 25.0 | 0.23 | -0.640 | -0.994 | -2.23 | -3.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1259 | 1 | 0.0 | 0.00 | -1.025 | -0.692 | -1.02 | -1.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 660 | 0 |  |  |  | -0.830 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 662 | 0 |  |  |  | -0.875 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2180 | 3 | 66.7 | 2.24 | 0.447 | -1.105 | 1.32 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 1029 | 1 | 0.0 | 0.00 | -1.020 | 2.842 | -1.02 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2181 | 3 | 66.7 | 5.23 | 1.494 | 0.063 | 4.49 | -1.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2180 | 1 | 0.0 | 0.00 | -1.077 | 1.063 | -1.08 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1411 | 3 | 100.0 |  | 0.858 | 1.076 | 2.59 | -0.8 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2180 | 1 | 100.0 |  | 0.970 | 1.016 | 0.97 | -0.1 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 923 | 2 | 100.0 |  | 1.029 | 0.301 | 2.06 | 0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 703 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2181 | 3 | 100.0 |  | 0.431 | -1.118 | 1.22 | -0.8 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1578 | 4 | 75.0 | 1.76 | 0.195 |  | 0.78 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.761 | 0.105 | 0.76 | -0.8 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2180 | 2 | 0.0 | 0.00 | -0.897 | -0.381 | -1.78 | -1.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2180 | 2 | 0.0 | 0.00 | -1.050 | -0.342 | -2.09 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1497 | 0 |  |  |  | -1.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2181 | 5 | 40.0 | 0.73 | -0.147 |  | -0.76 | -2.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1785 | 2 | 50.0 | 0.32 | -0.432 | 0.377 | -0.56 | -1.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2181 | 3 | 0.0 | 0.00 | -1.025 |  | -3.04 | -3.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 2181 | 1 | 0.0 | 0.00 | -0.699 | 0.620 | -0.70 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1785 | 2 | 50.0 | 0.51 | -0.247 | -0.005 | -0.50 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2180 | 2 | 50.0 | 0.93 | -0.029 |  | -0.07 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1804 | 4 | 100.0 |  | 0.517 | 1.207 | 2.06 | -0.6 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 747 | 3 | 33.3 | 0.27 | -0.495 | 0.626 | -1.48 | -2.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1590 | 5 | 80.0 | 5.82 | 0.691 | 0.502 | 3.47 | -1.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -0.593 | 0.442 | -1.18 | -1.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 847 | 0 |  |  |  | 0.699 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2181 | 0 |  |  |  | 0.883 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 964 | 2 | 50.0 | 0.39 | -0.348 |  | -0.70 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1846 | 4 | 75.0 | 4.56 | 0.997 | -1.128 | 4.01 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 483 | 0 |  |  |  | 0.907 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 625 | 0 |  |  |  | 0.673 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 789 | 1 | 100.0 |  | 0.837 | 0.344 | 0.83 | -0.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2180 | 3 | 100.0 |  | 0.836 |  | 2.52 | -0.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 808 | 0 |  |  |  | 0.865 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2181 | 1 | 0.0 | 0.00 | -1.025 | -0.190 | -1.02 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 730 | 0 |  |  |  | 0.404 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1184 | 4 | 50.0 | 0.72 | -0.150 |  | -0.62 | -2.4 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1800 | 1 | 100.0 |  | 1.936 | 0.341 | 1.94 | -0.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1148 | 1 | 0.0 | 0.00 | -1.147 | -1.561 | -0.76 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2181 | 3 | 66.7 | 1.42 | 0.149 | -0.418 | 0.44 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1326 | 3 | 66.7 | 1.08 | 0.030 |  | 0.08 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1283 | 0 |  |  |  | 0.631 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 744 | 1 | 0.0 | 0.00 | -1.009 | 0.604 | -1.00 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2181 | 3 | 66.7 | 1.01 | 0.005 | 0.743 | 0.01 | -1.6 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2180 | 2 | 0.0 | 0.00 | -1.016 | 0.673 | -2.01 | -2.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1400 | 0 |  |  |  | 1.222 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1615 | 1 | 100.0 |  | 0.571 | -0.032 | 0.57 | -0.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1315 | 1 | 100.0 |  | 1.175 |  | 1.17 | -0.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2181 | 2 | 50.0 | 0.98 | -0.001 | -0.217 | -0.02 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2181 | 5 | 40.0 | 1.12 | 0.077 | 0.284 | 0.34 | -1.9 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1951 | 8 | 62.5 | 1.83 | 0.325 | 0.674 | 2.60 | -2.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2181 | 2 | 50.0 | 1.05 | 0.031 | -0.070 | 0.05 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 808 | 0 |  |  |  | 0.794 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2181 | 0 |  |  |  | -0.591 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2180 | 4 | 0.0 | 0.00 | -1.012 | -1.062 | -3.98 | -4.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2180 | 4 | 25.0 | 0.30 | -0.546 | -0.216 | -2.18 | -2.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 901 | 1 | 0.0 | 0.00 | -1.016 | 0.325 | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 682 | 0 |  |  |  | 0.553 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1784 | 4 | 75.0 | 2.62 | 0.422 | -0.127 | 1.68 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 944 | 1 | 100.0 |  | 0.785 | 1.804 | 0.78 | -0.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2180 | 1 | 0.0 | 0.00 | -1.031 | 0.203 | -1.03 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 861 | 0 |  |  |  | 0.533 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 591 | 0 |  |  |  | -0.142 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 794 | 2 | 50.0 | 0.64 | -0.178 | 0.340 | -0.37 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2180 | 1 | 100.0 |  | 3.336 | 0.500 | 3.33 | 0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 825 | 2 | 50.0 | 1.65 | 0.350 | 0.299 | 0.68 | -1.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1537 | 2 | 100.0 |  | 0.698 | 0.297 | 1.39 | -0.7 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 2016 | 4 | 50.0 | 0.90 | -0.046 | 0.565 | -0.21 | -1.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2181 | 2 | 50.0 | 1.18 | 0.101 | 0.014 | 0.19 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1961 | 4 | 50.0 | 0.76 | -0.101 | 0.221 | -0.52 | -2.3 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 965 | 0 |  |  |  | -0.487 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 746 | 2 | 0.0 | 0.00 | -1.050 | 1.318 | -2.09 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2181 | 1 | 0.0 | 0.00 | -1.065 | -0.356 | -1.06 | -1.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 662 | 2 | 50.0 | 0.85 | -0.070 | 2.211 | 0.60 | -0.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 903 | 1 | 100.0 |  | 1.635 | 0.924 | 1.63 | -0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2180 | 3 | 33.3 | 0.20 | -0.544 | -0.933 | -1.63 | -2.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2180 | 3 | 66.7 | 1.56 | 0.198 | -0.267 | 0.58 | -1.2 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2180 | 3 | 66.7 | 199.11 | 1.484 | -0.565 | 4.49 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1729 | 4 | 0.0 | 0.00 | -1.059 | 0.721 | -4.16 | -4.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 661 | 0 |  |  |  | 0.856 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1494 | 1 | 0.0 | 0.00 | -1.014 | -0.076 | -1.00 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2180 | 4 | 50.0 | 0.75 | -0.124 |  | -0.52 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2181 | 2 | 0.0 | 0.00 | -1.023 | -1.021 | -2.03 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2180 | 1 | 0.0 | 0.00 | -1.084 | 0.704 | -1.08 | -2.3 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2180 | 1 | 0.0 | 0.00 | -1.022 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2181 | 1 | 0.0 | 0.00 | -1.010 | -0.076 | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2181 | 4 | 50.0 | 1.58 | 0.255 | 0.714 | 1.00 | -1.9 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 551 | 0 |  |  |  | 1.602 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 847 | 4 | 50.0 | 0.77 | -0.117 |  | -0.48 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 1593 | 1 | 0.0 | 0.00 | -1.247 | 0.344 | -1.21 | -1.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 881 | 1 | 100.0 |  | 0.284 | -1.032 | 0.28 | -0.3 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2180 | 5 | 40.0 | 0.99 | -0.000 | 0.363 | -0.03 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 447 | 0 |  |  |  | -1.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1199 | 1 | 100.0 |  | 1.163 | -0.811 | 1.16 | -0.4 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1923 | 0 |  |  |  | 0.086 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 574 | 0 |  |  |  | -0.663 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 610 | 0 |  |  |  | -1.016 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 373 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 252 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 482 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 863 | 0 |  |  |  | 0.911 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1735 | 4 | 25.0 | 0.47 | -0.405 | -0.141 | -1.63 | -3.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 939 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 817 | 1 | 100.0 |  | 1.267 | 1.370 | 1.27 | -0.8 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 747 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 684 | 0 |  |  |  | 0.284 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2046 | 2 | 0.0 | 0.00 | -1.050 | 0.384 | -2.09 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1594 | 3 | 0.0 | 0.00 | -0.740 | 0.451 | -2.21 | -2.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 724 | 0 |  |  |  | -1.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2181 | 2 | 100.0 |  | 1.207 | -0.510 | 2.42 | -0.6 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1677 | 3 | 66.7 | 1.69 | 0.241 | -1.013 | 0.71 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 659 | 2 | 50.0 | 0.59 | -0.294 | 0.603 | -0.59 | -1.8 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1984 | 0 |  |  |  | -0.996 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2180 | 5 | 20.0 | 0.74 | -0.175 | 1.110 | -0.79 | -2.6 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2181 | 3 | 66.7 | 1.26 | 0.089 | -0.595 | 0.26 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 2181 | 1 | 0.0 | 0.00 | -1.074 | -1.017 | -1.07 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.494 | -0.291 | 0.49 | -0.9 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1217 | 2 | 0.0 | 0.00 | -1.035 | -0.015 | -2.05 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 923 | 3 | 66.7 | 1.27 | 0.092 |  | 0.27 | -1.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 681 | 0 |  |  |  | -0.774 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2180 | 3 | 100.0 |  | 1.676 | -1.035 | 5.11 | -1.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2181 | 2 | 50.0 | 0.93 | -0.038 | 0.239 | -0.07 | -0.9 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1192 | 4 | 50.0 | 1.12 | 0.045 | 1.504 | 0.15 | -1.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2181 | 3 | 33.3 | 0.21 | -0.529 | 0.279 | -1.58 | -1.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2181 | 3 | 33.3 | 0.58 | -0.293 | 0.172 | -1.00 | -2.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1963 | 0 |  |  |  | 0.005 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 2180 | 3 | 33.3 | 0.52 | -0.322 | 0.535 | -0.98 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1643 | 2 | 50.0 | 2.03 | 0.532 | -1.043 | 1.04 | -2.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2180 | 3 | 0.0 | 0.00 | -1.104 | -1.041 | -3.27 | -3.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1081 | 2 | 100.0 |  | 0.758 |  | 1.52 | -0.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 825 | 1 | 0.0 | 0.00 | -0.976 | -1.051 | -0.98 | -1.2 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2181 | 2 | 100.0 |  | 3.194 | 0.758 | 5.44 | -1.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1635 | 6 | 33.3 | 0.58 | -0.300 | -1.021 | -1.33 | -3.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1147 | 1 | 100.0 |  | 1.279 | 1.071 | 1.28 | -0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2180 | 0 |  |  |  | 0.047 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2180 | 4 | 75.0 | 4.45 | 0.880 | -0.443 | 3.54 | -1.7 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2118 | 0 |  |  |  | 0.235 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2181 | 6 | 50.0 | 1.21 | 0.004 | -0.569 | 0.49 | -3.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2181 | 4 | 100.0 |  | 1.285 | 0.381 | 5.23 | -0.7 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 681 | 2 | 0.0 | 0.00 | -1.018 | -1.035 | -2.05 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2180 | 2 | 50.0 | 1.02 | 0.014 |  | 0.02 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.013 | -2.155 | -1.01 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2181 | 1 | 0.0 | 0.00 | -0.013 | 0.619 | -0.01 | -0.7 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1361 | 1 | 0.0 | 0.00 | -0.558 |  | -0.56 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1788 | 1 | 0.0 | 0.00 | -1.011 | -1.060 | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 881 | 2 | 50.0 | 1.15 | 0.107 | 1.348 | 0.19 | -2.1 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1351 | 1 | 0.0 | 0.00 | -0.489 | -1.019 | -0.49 | -0.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1633 | 2 | 100.0 |  | 1.050 | 0.087 | 2.11 | -0.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 2180 | 4 | 50.0 | 1.37 | 0.198 | -0.726 | 0.77 | -1.1 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1504 | 1 | 0.0 | 0.00 | -1.022 | 0.210 | -1.02 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2181 | 2 | 50.0 | 0.46 | -0.276 | -0.755 | -0.56 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1541 | 2 | 100.0 |  | 1.052 | -1.023 | 2.11 | -0.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1721 | 3 | 66.7 | 6.15 | 0.618 | -1.105 | 1.86 | -0.6 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2181 | 5 | 40.0 | 1.00 | 0.005 | 0.457 | -0.00 | -2.9 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 906 | 1 | 0.0 | 0.00 | -1.044 | 0.854 | -1.04 | -1.3 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 808 | 3 | 66.7 | 1.59 | 0.215 | 1.645 | 0.63 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1631 | 1 | 0.0 | 0.00 | -1.014 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2181 | 3 | 33.3 | 0.33 | -0.458 | 0.001 | -1.37 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2181 | 3 | 33.3 | 0.65 | -0.235 | -0.545 | -0.71 | -1.9 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1945 | 1 | 0.0 | 0.00 | -1.008 | 0.876 | -1.00 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2180 | 7 | 71.4 | 2.61 | 0.477 | -0.056 | 3.35 | -1.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1256 | 1 | 0.0 | 0.00 | -1.015 | 0.146 | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 2181 | 4 | 25.0 | 0.48 | -0.309 | -0.312 | -1.24 | -2.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2181 | 3 | 33.3 | 0.34 | -0.489 | -0.303 | -1.47 | -1.6 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 625 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 2181 | 0 |  |  |  | 0.257 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2181 | 3 | 0.0 | 0.00 | -1.029 | -0.055 | -3.05 | -3.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 947 | 0 |  |  |  | 0.530 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2181 | 1 | 100.0 |  | 0.474 | 0.454 | 0.46 | -0.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1336 | 1 | 0.0 | 0.00 | -1.016 | -0.366 | -0.99 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2180 | 2 | 100.0 |  | 0.858 | 0.901 | 1.72 | -0.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1030 | 0 |  |  |  | -0.904 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1787 | 2 | 100.0 |  | 1.126 | -0.409 | 2.26 | -0.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2181 | 4 | 50.0 | 0.67 | -0.162 | -0.094 | -0.67 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 407 | 1 | 0.0 | 0.00 | -1.031 | 0.527 | -1.03 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2181 | 3 | 33.3 | 1.57 | 0.411 | 0.086 | 1.18 | -2.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 883 | 1 | 0.0 | 0.00 | -1.022 | 1.137 | -1.02 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2180 | 1 | 0.0 | 0.00 | -1.016 | 0.399 | -1.00 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1154 | 2 | 50.0 | 1.55 | 0.441 | 0.759 | 0.84 | -3.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1190 | 2 | 50.0 | 2.11 | 0.374 | -0.221 | 0.74 | -1.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2181 | 4 | 50.0 | 0.60 | -0.224 | -0.223 | -0.91 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1187 | 6 | 50.0 | 0.92 | -0.035 | -0.763 | -0.25 | -3.8 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2012 | 4 | 75.0 | 3.50 | 0.820 |  | 3.27 | -1.3 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1966 | 3 | 66.7 | 2.53 | 0.526 | 0.656 | 1.57 | -2.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2180 | 3 | 100.0 |  | 0.665 | 0.187 | 2.00 | -0.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2097 | 1 | 100.0 |  | 0.736 | 0.131 | 0.74 | -0.3 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2180 | 4 | 25.0 | 0.41 | -0.481 | 0.383 | -1.93 | -2.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1697 | 4 | 75.0 | 5.76 | 1.267 | -1.015 | 5.12 | -1.1 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 786 | 2 | 100.0 |  | 1.057 | 1.089 | 2.12 | -0.2 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 1295 | 2 | 50.0 | 0.75 | -0.126 | 0.856 | -0.26 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1256 | 3 | 66.7 | 2.65 | 0.571 |  | 1.70 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1496 | 0 |  |  |  | 0.345 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1033 | 3 | 33.3 | 0.23 | -0.589 | 0.040 | -1.77 | -2.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1128 | 1 | 0.0 | 0.00 | -1.008 | 0.763 | -1.01 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2181 | 1 | 0.0 | 0.00 | -1.022 | -0.401 | -1.02 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2180 | 4 | 25.0 | 0.26 | -0.561 | 0.510 | -2.23 | -2.6 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2180 | 3 | 66.7 | 1.67 | 0.230 |  | 0.68 | -1.9 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1315 | 0 |  |  |  | 0.374 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1693 | 4 | 50.0 | 1.24 | 0.129 | 1.002 | 0.49 | -2.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1492 | 5 | 80.0 | 2.74 | 0.362 | 1.119 | 1.81 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1883 | 7 | 71.4 | 1.99 | 0.312 | -0.490 | 2.17 | -1.5 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1254 | 1 | 0.0 | 0.00 | -1.057 | -1.034 | -1.06 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 573 | 0 |  |  |  | -0.571 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1029 | 2 | 50.0 | 0.59 | -0.207 |  | -0.42 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1736 | 1 | 100.0 |  | 0.802 |  | 0.80 | -0.8 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 909 | 2 | 50.0 | 1.45 | 0.240 | -0.504 | 0.46 | -1.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 724 | 1 | 0.0 | 0.00 | -1.099 | -1.049 | -1.10 | -1.1 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 676 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1129 | 2 | 100.0 |  | 0.789 | 0.214 | 1.58 | -0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2180 | 5 | 80.0 | 3.19 | 0.576 | 0.433 | 2.89 | -1.8 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1088 | 1 | 100.0 |  | 0.821 | 0.303 | 0.82 | -0.6 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 2180 | 5 | 80.0 | 3.64 | 0.552 | -0.792 | 2.77 | -1.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 788 | 0 |  |  |  | 0.705 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1107 | 2 | 50.0 | 2.27 | 0.398 | -1.038 | 0.79 | -0.7 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1030 | 5 | 80.0 | 3.96 | 0.611 | -1.029 | 3.07 | -1.4 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1097 | 4 | 50.0 | 1.37 | 0.199 | 0.184 | 0.77 | -1.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1052 | 3 | 33.3 | 0.64 | -0.237 |  | -0.73 | -1.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1031 | 5 | 80.0 | 4.30 | 0.676 |  | 3.40 | -1.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1823 | 4 | 50.0 | 1.92 | 0.347 |  | 1.36 | -1.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1222 | 4 | 25.0 | 0.11 | -0.679 |  | -2.69 | -2.7 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2180 | 0 |  |  |  | 1.096 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1362 | 0 |  |  |  | -0.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1731 | 3 | 100.0 |  | 0.910 | 0.919 | 2.75 | 0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 943 | 2 | 50.0 | 1.02 | 0.018 | 0.834 | 0.03 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2180 | 2 | 50.0 | 0.87 | -0.061 | 0.235 | -0.13 | -1.3 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2180 | 1 | 100.0 |  | 0.791 | 0.435 | 0.79 | -0.4 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2180 | 0 |  |  |  | -1.054 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.855 | 0.541 | 0.85 | 0.0 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1040 | 0 |  |  |  | 0.500 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2181 | 5 | 80.0 | 4.60 | 0.766 | 0.535 | 3.86 | -2.1 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2180 | 4 | 100.0 |  | 0.834 |  | 3.38 | -1.2 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1254 | 1 | 0.0 | 0.00 | -1.019 | 1.205 | -1.02 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2180 | 5 | 80.0 | 3.77 | 0.609 | 0.517 | 3.06 | -1.5 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1943 | 5 | 60.0 | 3.36 | 0.415 | 0.008 | 2.08 | -0.8 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1791 | 2 | 50.0 | 2.54 | 0.206 | -1.011 | 0.41 | -0.7 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 2053 | 2 | 50.0 | 0.61 | -0.195 | 0.441 | -0.39 | -1.2 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2180 | 4 | 50.0 | 0.77 | -0.116 | -0.109 | -0.48 | -1.5 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1633 | 2 | 100.0 |  | 0.724 |  | 1.45 | -0.5 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1035 | 2 | 0.0 | 0.00 | -1.024 | 0.714 | -2.03 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2181 | 4 | 75.0 | 1.77 | 0.196 | -0.007 | 0.78 | -1.0 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1782 | 2 | 0.0 | 0.00 | -1.020 |  | -2.03 | -2.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 576 | 1 | 0.0 | 0.00 | -1.015 |  | -1.01 | -1.3 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 787 | 3 | 33.3 | 0.94 | -0.033 | 0.946 | -0.12 | -2.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 446 | 0 |  |  |  | -1.011 | 0.00 | 0.0 | 1/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 744 | 0 |  |  |  | 0.807 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2181 | 3 | 100.0 |  | 0.996 |  | 3.02 | -0.6 | 4/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1491 | 6 | 66.7 | 1.86 | 0.304 | -0.434 | 1.80 | -2.0 | 3/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 765 | 0 |  |  |  | 1.205 | 0.00 | 0.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2180 | 4 | 50.0 | 1.05 | 0.031 | 0.338 | 0.11 | -1.5 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 808 | 1 | 100.0 |  | 1.646 | 0.638 | 1.65 | -0.3 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 920 | 1 | 0.0 | 0.00 | -1.027 | 0.403 | -1.03 | -1.0 | 2/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2181 | 3 | 66.7 | 2.41 | 0.495 | 0.352 | 1.48 | -1.1 | 5/6 | iterate | `batch.aefad6cf1033.idx-elliott-wave-3-swing__IDX-CLEO__1d` |

## Not tested

- IDX:WBSA: only 154 1d bars since 2018-01-01 (need at least 200)
- IDX:JECX: only 99 1d bars since 2018-01-01 (need at least 200)
- IDX:RANS: only 96 1d bars since 2018-01-01 (need at least 200)
- IDX:BACH: only 98 1d bars since 2018-01-01 (need at least 200)
- IDX:EMMI: only 98 1d bars since 2018-01-01 (need at least 200)
- IDX:JELI: only 99 1d bars since 2018-01-01 (need at least 200)
- IDX:PRDL: only 97 1d bars since 2018-01-01 (need at least 200)

## Caveats

- **Survivorship bias.** All IDX is today's list (Yahoo's Jakarta listing via the IDX Brief's cache). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 838 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
