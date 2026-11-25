---
type: backtest
strategy: "[[IDX Elliott ABC Pullback]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX Elliott ABC Pullback IDX All IDX swing

**Pooled result: works on 192 of 390 stocks with trades (829 tested); pooled OOS expectancy -0.01R over 609 trades: no edge**

Spec `strategies/idx-elliott-abc-pullback.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe All IDX, 838 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 829 / 390 / 192 |
| Positive share of stocks with trades | 49.2% |
| Median OOS expectancy (R) | -0.044 |
| Pooled OOS trades | 609 |
| Pooled OOS expectancy (R) | -0.015 |
| Pooled OOS win rate | 47.9% |
| Pooled OOS profit factor (in R) | 0.97 |
| Average trade, % of the position (net) | 0.17 |
| Average winner, % of the position (net) | 14.15 |
| Trades reaching the 10% minimum | 42.5% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 163 / 180 / -0.166 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 609 | ✅ |
| min_profit_factor | 1.30 | 0.97 | ❌ |
| min_expectancy_r | 0.15 | -0.01 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ASGR | 3 | 100.0 |  | 1.518 |
| IDX:BIPI | 3 | 100.0 |  | 1.101 |
| IDX:MEDC | 3 | 66.7 | 3.35 | 0.838 |
| IDX:MPMX | 4 | 75.0 | 5.27 | 0.832 |
| IDX:GJTL | 3 | 66.7 | 3.15 | 0.778 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:KLBF | 3 | 0.0 | 0.00 | -1.208 |
| IDX:DLTA | 3 | 0.0 | 0.00 | -1.141 |
| IDX:AALI | 3 | 0.0 | 0.00 | -1.097 |
| IDX:BINA | 3 | 0.0 | 0.00 | -1.089 |
| IDX:MTDL | 3 | 0.0 | 0.00 | -1.064 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2180 | 0 |  |  |  | 0.138 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2180 | 0 |  |  |  | 1.186 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2180 | 3 | 33.3 | 0.59 | -0.284 | -0.554 | -0.87 | -2.5 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 745 | 1 | 0.0 | 0.00 | -1.063 |  | -1.00 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2180 | 2 | 0.0 | 0.00 | -1.173 | 2.760 | -1.24 | -1.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 808 | 0 |  |  |  | 0.092 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 2179 | 0 |  |  |  | -0.345 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2179 | 1 | 0.0 | 0.00 | -1.079 | -1.098 | -1.07 | -1.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2180 | 0 |  |  |  | -1.643 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2180 | 2 | 50.0 | 1.42 | 0.215 | 1.525 | 0.44 | -1.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2180 | 1 | 100.0 |  | 0.661 | 0.847 | 0.63 | -0.3 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1977 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2180 | 3 | 0.0 | 0.00 | -1.056 | 0.695 | -3.08 | -3.5 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2180 | 3 | 66.7 | 1.41 | 0.185 | -1.418 | 0.55 | -2.5 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2179 | 2 | 100.0 |  | 1.526 | -0.306 | 3.04 | -0.6 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2179 | 0 |  |  |  | -1.074 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2179 | 1 | 0.0 | 0.00 | -1.054 | -1.046 | -0.91 | -2.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 466 | 1 | 100.0 |  | 1.063 |  | 1.03 | 0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2180 | 0 |  |  |  | 0.046 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 283 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2180 | 0 |  |  |  | 0.071 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2179 | 5 | 20.0 | 0.55 | -0.373 | -0.428 | -1.86 | -4.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1994 | 2 | 50.0 | 0.70 | -0.241 | 1.104 | -0.21 | -0.7 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2180 | 1 | 100.0 |  | 0.967 | 0.139 | 0.95 | -0.8 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2180 | 0 |  |  |  | -0.796 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2087 | 0 |  |  |  | -1.034 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1030 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2180 | 0 |  |  |  | 1.273 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2180 | 1 | 0.0 | 0.00 | -1.019 | 1.053 | -1.02 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1536 | 1 | 100.0 |  | 0.640 |  | 0.58 | 0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1172 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 2180 | 0 |  |  |  | -1.063 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2180 | 0 |  |  |  | -0.783 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2180 | 0 |  |  |  | -1.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 858 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 880 | 2 | 50.0 | 0.53 | -0.257 | 0.472 | -0.50 | -1.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2180 | 2 | 0.0 | 0.00 | -1.020 | -1.152 | -1.96 | -2.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2180 | 2 | 50.0 | 1.26 | 0.145 | 0.001 | 0.27 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2180 | 0 |  |  |  | 1.293 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2180 | 1 | 0.0 | 0.00 | -1.042 | 0.956 | -0.97 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2179 | 1 | 100.0 |  | 1.229 | -0.020 | 1.22 | -0.9 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 854 | 1 | 100.0 |  | 0.514 | -1.042 | 0.51 | -0.5 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2179 | 0 |  |  |  | -0.596 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 888 | 3 | 33.3 | 0.46 | -0.496 | 2.249 | -1.50 | -2.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2179 | 0 |  |  |  | 0.220 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2179 | 0 |  |  |  | 0.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2179 | 0 |  |  |  | -0.953 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2180 | 3 | 0.0 | 0.00 | -1.208 | -1.107 | -3.57 | -3.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2179 | 4 | 0.0 | 0.00 | -1.063 | -0.932 | -4.13 | -4.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1352 | 1 | 100.0 |  | 1.258 | -0.422 | 1.25 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2180 | 0 |  |  |  | 1.617 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1191 | 3 | 33.3 | 0.92 | -0.057 | -0.022 | -0.17 | -2.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2180 | 1 | 0.0 | 0.00 | -1.033 | -0.611 | -1.03 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2179 | 1 | 0.0 | 0.00 | -1.887 |  | -1.84 | -1.9 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2180 | 3 | 66.7 | 3.35 | 0.838 | 0.175 | 2.49 | -1.0 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1105 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2180 | 0 |  |  |  | 0.374 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2180 | 4 | 25.0 | 0.47 | -0.429 | 0.429 | -1.72 | -3.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2180 | 3 | 33.3 | 0.29 | -0.226 | 0.010 | -0.74 | -3.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2180 | 1 | 0.0 | 0.00 | -1.006 | 0.853 | -0.99 | -1.2 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2179 | 0 |  |  |  | -1.095 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2180 | 1 | 100.0 |  | 0.470 | -0.354 | 0.46 | -1.0 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1419 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 2179 | 0 |  |  |  | 0.096 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2180 | 3 | 0.0 | 0.00 | -1.089 | 1.828 | -2.98 | -3.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2180 | 2 | 0.0 | 0.00 | -1.727 | 1.394 | -3.39 | -3.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2179 | 0 |  |  |  | -0.020 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2180 | 1 | 0.0 | 0.00 | -1.015 | -0.591 | -1.00 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1201 | 0 |  |  |  | -1.070 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2179 | 1 | 100.0 |  | 2.178 | -1.060 | 2.16 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1302 | 1 | 100.0 |  | 0.585 | -1.245 | 0.58 | -0.4 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2180 | 0 |  |  |  | -1.054 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2179 | 2 | 50.0 | 1.63 | 0.353 | -0.121 | 0.67 | -1.0 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2179 | 0 |  |  |  | -1.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1784 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2179 | 0 |  |  |  | 0.584 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 456 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1189 | 1 | 0.0 | 0.00 | -1.041 | -1.052 | -1.04 | -1.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2180 | 3 | 0.0 | 0.00 | -1.097 | -1.069 | -3.17 | -3.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2180 | 0 |  |  |  | 0.905 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2180 | 1 | 100.0 |  | 0.746 | 1.748 | 0.71 | -0.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 819 | 1 | 0.0 | 0.00 | -1.015 |  | -1.00 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2179 | 2 | 0.0 | 0.00 | -1.043 | 0.436 | -2.05 | -2.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 2047 | 7 | 28.6 | 0.20 | -0.677 |  | -4.65 | -6.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2179 | 1 | 0.0 | 0.00 | -0.663 | -0.590 | -0.66 | -1.4 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2180 | 1 | 0.0 | 0.00 | -1.239 | -0.006 | -1.24 | -1.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2180 | 0 |  |  |  | -1.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2180 | 0 |  |  |  | 1.086 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2180 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.047 | -1.058 | -1.04 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 878 | 0 |  |  |  | 0.868 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2179 | 0 |  |  |  | -0.404 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2180 | 0 |  |  |  | 0.932 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2179 | 1 | 100.0 |  | 1.205 | -1.104 | 1.20 | 0.0 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2180 | 1 | 100.0 |  | 0.763 | -0.456 | 0.76 | -0.9 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2179 | 3 | 33.3 | 0.37 | -0.473 | -0.103 | -1.42 | -2.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2180 | 0 |  |  |  | 1.024 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 443 | 0 |  |  |  | -1.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2179 | 0 |  |  |  | -0.412 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2180 | 3 | 33.3 | 0.40 | -0.431 | -0.718 | -1.27 | -2.7 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1495 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2179 | 6 | 50.0 | 0.93 | -0.031 | -1.072 | -0.23 | -2.4 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2179 | 2 | 0.0 | 0.00 | -1.134 | -0.560 | -1.73 | -1.9 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1254 | 0 |  |  |  | -1.110 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MGLV__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.042 | 0.209 | -1.04 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2179 | 0 |  |  |  | 0.129 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1610 | 0 |  |  |  | 2.500 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1696 | 0 |  |  |  | -1.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 222 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2180 | 2 | 50.0 | 1.37 | 0.195 | 0.017 | 0.38 | -1.0 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 661 | 0 |  |  |  | 0.179 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2180 | 1 | 0.0 | 0.00 | -1.049 |  | -1.05 | -1.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2180 | 2 | 50.0 | 2.75 | 4.803 | -0.115 | 1.81 | -1.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1127 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2179 | 0 |  |  |  | 0.355 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2180 | 0 |  |  |  | -1.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1496 | 1 | 0.0 | 0.00 | -1.067 |  | -1.04 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2179 | 1 | 100.0 |  | 0.416 |  | 0.41 | -0.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1274 | 1 | 100.0 |  | 1.254 |  | 1.25 | 0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2179 | 2 | 50.0 | 0.80 | -0.089 | 1.094 | -0.22 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2180 | 1 | 0.0 | 0.00 | -1.081 | -1.238 | -1.00 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2179 | 1 | 100.0 |  | 0.878 | 0.789 | 0.88 | 0.0 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 965 | 0 |  |  |  | -1.066 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2180 | 2 | 0.0 | 0.00 | -1.067 | 0.553 | -2.12 | -2.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2180 | 5 | 40.0 | 1.39 | 0.216 | 0.976 | 1.03 | -1.6 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 395 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1978 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2180 | 2 | 50.0 | 1.51 | 0.270 | -0.082 | 0.53 | -1.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2179 | 0 |  |  |  | -1.059 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2180 | 1 | 0.0 | 0.00 | -1.145 | 4.759 | -0.76 | -1.3 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2180 | 1 | 0.0 | 0.00 | -1.014 | 0.842 | -1.01 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2180 | 1 | 0.0 | 0.00 | -1.063 | 0.583 | -1.06 | -1.6 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1513 | 0 |  |  |  | 0.930 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2179 | 0 |  |  |  | -0.594 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2179 | 1 | 100.0 |  | 0.337 | -0.690 | 0.33 | -0.1 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2179 | 3 | 33.3 | 0.47 | -0.423 | -1.071 | -1.28 | -2.5 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2179 | 2 | 50.0 | 1.07 | 0.037 | 1.337 | 0.07 | -1.2 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2179 | 0 |  |  |  | -0.302 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2180 | 0 |  |  |  | -0.432 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2180 | 1 | 100.0 |  | 0.756 | -0.092 | 0.75 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -0.914 | -1.242 | -1.82 | -2.9 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2180 | 0 |  |  |  | 0.341 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2180 | 3 | 0.0 | 0.00 | -1.038 | -1.071 | -3.06 | -3.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2180 | 3 | 0.0 | 0.00 | -1.050 | 0.318 | -3.11 | -3.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2087 | 0 |  |  |  | -0.289 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2180 | 2 | 0.0 | 0.00 | -0.731 | -0.427 | -1.45 | -2.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2180 | 0 |  |  |  | -1.623 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 2180 | 1 | 100.0 |  | 1.382 |  | 0.87 | -1.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2179 | 3 | 66.7 | 2.36 | 0.335 | -0.332 | 1.22 | -2.4 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.137 | 1.592 | -2.25 | -2.3 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2180 | 2 | 50.0 | 15.67 | 0.595 | -1.179 | 1.18 | -1.3 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1905 | 2 | 100.0 |  | 0.466 | -1.054 | 0.92 | -0.2 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2179 | 2 | 100.0 |  | 0.481 | -0.917 | 0.96 | -0.7 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1905 | 1 | 0.0 | 0.00 | -1.040 | -1.032 | -1.04 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2045 | 2 | 0.0 | 0.00 | -1.072 | 0.337 | -1.74 | -1.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2082 | 0 |  |  |  | 0.347 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2180 | 0 |  |  |  | 0.603 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2180 | 1 | 0.0 | 0.00 | -1.046 |  | -1.03 | -1.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 229 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 2180 | 0 |  |  |  | -1.045 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2179 | 1 | 100.0 |  | 1.959 | 1.121 | 1.72 | -0.7 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2179 | 0 |  |  |  | 1.543 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2179 | 2 | 0.0 | 0.00 | -1.029 |  | -2.00 | -2.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 2180 | 2 | 100.0 |  | 0.821 |  | 1.65 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1104 | 1 | 100.0 |  | 0.395 |  | 0.39 | -0.9 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 2045 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2179 | 1 | 0.0 | 0.00 | -1.166 | 0.658 | -0.68 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2180 | 0 |  |  |  | 0.439 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1190 | 0 |  |  |  | -0.315 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 2180 | 0 |  |  |  | 0.856 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2180 | 1 | 100.0 |  | 1.109 |  | 1.11 | -0.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1427 | 0 |  |  |  | -0.820 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1793 | 3 | 66.7 | 0.92 | 0.044 |  | -0.08 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2179 | 2 | 50.0 | 1.50 | 0.284 | 0.216 | 0.55 | -1.1 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2179 | 2 | 50.0 | 1.21 | 0.113 | 0.587 | 0.22 | -1.3 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2065 | 1 | 0.0 | 0.00 | -1.022 | 0.695 | -1.01 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 446 | 0 |  |  |  | -1.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 2179 | 0 |  |  |  | 0.736 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 791 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2180 | 3 | 100.0 |  | 1.101 | -1.040 | 3.34 | -0.9 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2179 | 2 | 100.0 |  | 2.018 | -0.171 | 3.86 | 0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 2180 | 1 | 100.0 |  | 0.353 | 0.986 | 0.35 | -1.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2180 | 2 | 0.0 | 0.00 | -1.140 | 1.205 | -1.51 | -2.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2180 | 3 | 0.0 | 0.00 | -1.064 | 1.397 | -3.15 | -3.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2180 | 1 | 100.0 |  | 1.864 | 0.883 | 1.86 | -0.7 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2179 | 1 | 100.0 |  | 0.612 | 0.130 | 0.61 | -0.0 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2179 | 1 | 100.0 |  | 1.697 | -0.855 | 1.70 | -0.5 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1647 | 0 |  |  |  | 0.087 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2179 | 1 | 0.0 | 0.00 | -1.025 | 0.334 | -1.02 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1420 | 2 | 50.0 | 0.86 | -0.070 | -0.679 | -0.14 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2180 | 2 | 0.0 | 0.00 | -1.073 | 0.001 | -2.11 | -3.5 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 965 | 1 | 100.0 |  | 1.745 | -0.507 | 1.74 | -0.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2179 | 4 | 75.0 | 5.27 | 0.832 | 1.698 | 3.23 | -1.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2180 | 0 |  |  |  | -0.345 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2180 | 1 | 0.0 | 0.00 | -1.165 | -0.879 | -0.69 | -1.4 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2179 | 1 | 100.0 |  | 0.869 |  | 0.86 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2180 | 0 |  |  |  | -1.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2179 | 5 | 60.0 | 1.19 | 0.056 | -0.569 | 0.27 | -1.7 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2179 | 2 | 100.0 |  | 2.053 | -1.062 | 4.15 | -0.7 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2180 | 1 | 0.0 | 0.00 | -1.093 | 2.664 | -1.08 | -2.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1181 | 1 | 100.0 |  | 1.366 |  | 1.36 | -0.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2075 | 2 | 50.0 | 3.84 | 0.523 | -1.573 | 1.04 | -1.0 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2179 | 2 | 50.0 | 2.78 | 0.995 | -0.000 | 1.83 | -1.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2179 | 2 | 50.0 | 1.12 | 0.073 | -0.959 | 0.13 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 798 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 2180 | 1 | 0.0 | 0.00 | -0.109 |  | -0.11 | -0.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MAYA__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2179 | 3 | 66.7 | 3.15 | 0.778 | -1.050 | 2.31 | -2.6 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2180 | 0 |  |  |  | -0.431 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 2180 | 3 | 33.3 | 0.57 | -0.282 |  | -0.61 | -0.9 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2180 | 2 | 100.0 |  | 0.646 | 1.386 | 1.29 | -0.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2180 | 1 | 0.0 | 0.00 | -1.035 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1732 | 0 |  |  |  | -0.224 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1030 | 1 | 100.0 |  | 0.325 |  | 0.32 | -0.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1039 | 1 | 0.0 | 0.00 | -1.071 | -0.219 | -1.07 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2180 | 0 |  |  |  | -0.005 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1051 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2180 | 1 | 100.0 |  | 1.182 | -1.070 | 1.18 | -0.5 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2179 | 1 | 100.0 |  | 0.825 |  | 0.82 | -1.2 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2179 | 1 | 0.0 | 0.00 | -0.109 | 0.198 | -0.11 | -1.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 660 | 0 |  |  |  | 3.188 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 842 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2179 | 1 | 100.0 |  | 0.375 | 0.695 | 0.37 | -0.4 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 723 | 0 |  |  |  | -1.112 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1300 | 0 |  |  |  | -1.139 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2179 | 2 | 50.0 | 1.57 | 0.313 | 1.368 | 0.60 | -1.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2180 | 1 | 0.0 | 0.00 | -0.110 | 1.562 | -0.11 | -0.7 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1685 | 1 | 0.0 | 0.00 | -1.025 | 1.216 | -1.02 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1912 | 2 | 50.0 | 0.53 | -0.297 | -1.023 | -0.60 | -1.9 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2179 | 3 | 100.0 |  | 1.518 | 2.951 | 4.59 | -1.3 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2180 | 1 | 0.0 | 0.00 | -1.072 | 1.360 | -1.07 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1656 | 1 | 0.0 | 0.00 | -1.037 |  | -1.03 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 483 | 0 |  |  |  | -1.011 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2180 | 3 | 33.3 | 0.72 | -0.213 | -0.839 | -0.67 | -1.5 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 2180 | 1 | 100.0 |  | 0.877 | -0.196 | 0.87 | -0.1 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1685 | 1 | 0.0 | 0.00 | -0.605 | -1.086 | -0.60 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2179 | 2 | 50.0 | 0.84 | -0.077 | -1.068 | -0.16 | -1.7 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2179 | 1 | 100.0 |  | 0.799 | 0.323 | 0.79 | -0.6 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 2023 | 0 |  |  |  | 0.186 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2179 | 1 | 0.0 | 0.00 | -1.037 | -0.296 | -1.04 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2180 | 1 | 0.0 | 0.00 | -1.032 | 0.581 | -1.03 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1745 | 0 |  |  |  | 1.260 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2179 | 1 | 0.0 | 0.00 | -1.071 | -1.052 | -1.06 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2180 | 2 | 50.0 | 1.95 | 0.523 | -2.137 | 1.01 | -1.1 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2179 | 1 | 100.0 |  | 1.117 | 2.170 | 1.11 | -0.2 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1493 | 1 | 100.0 |  | 0.379 |  | 0.38 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 2179 | 0 |  |  |  | -1.392 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2180 | 1 | 100.0 |  | 0.507 |  | 0.50 | -0.6 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2179 | 0 |  |  |  | -0.353 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2180 | 0 |  |  |  | -0.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2179 | 3 | 0.0 | 0.00 | -1.039 | -0.583 | -3.06 | -3.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 387 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1599 | 1 | 100.0 |  | 3.021 | 0.732 | 2.94 | -0.7 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1797 | 1 | 100.0 |  | 2.679 | 3.273 | 0.74 | -0.2 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2179 | 0 |  |  |  | 1.476 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2179 | 1 | 100.0 |  | 1.406 | -0.240 | 1.41 | -1.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.080 |  | -2.09 | -2.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1537 | 0 |  |  |  | -0.299 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2180 | 1 | 100.0 |  | 1.366 |  | 1.36 | 0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2180 | 2 | 100.0 |  | 4.015 |  | 6.04 | -0.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2179 | 3 | 33.3 | 0.70 | -0.197 |  | -0.61 | -2.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2180 | 1 | 100.0 |  | 0.774 |  | 0.77 | -0.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2180 | 1 | 100.0 |  | 0.477 | -1.040 | 0.48 | -0.0 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 2179 | 0 |  |  |  | -1.091 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2179 | 0 |  |  |  | -1.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2179 | 0 |  |  |  | -0.598 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2179 | 0 |  |  |  | -0.288 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2180 | 0 |  |  |  | -0.217 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2179 | 1 | 100.0 |  | 2.233 | -1.036 | 2.23 | 0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2180 | 0 |  |  |  | 0.456 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2041 | 2 | 50.0 | 0.28 | -0.382 | -1.083 | -0.77 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1399 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2179 | 1 | 100.0 |  | 1.051 | -1.098 | 1.04 | -0.6 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1614 | 1 | 100.0 |  | 0.383 | 0.631 | 0.38 | 0.0 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2180 | 0 |  |  |  | -0.132 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1293 | 1 | 100.0 |  | 0.443 | 0.616 | 0.44 | 0.0 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2180 | 0 |  |  |  | 0.572 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2180 | 2 | 100.0 |  | 1.602 | 0.732 | 3.22 | -1.2 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2179 | 5 | 60.0 | 1.28 | 0.110 | 0.363 | 0.59 | -1.6 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 2180 | 0 |  |  |  | 0.566 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1977 | 0 |  |  |  | 0.859 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2180 | 0 |  |  |  | -0.717 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2180 | 0 |  |  |  | -0.361 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2180 | 1 | 0.0 | 0.00 | -1.044 | 0.793 | -1.04 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2179 | 0 |  |  |  | 0.163 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 2180 | 0 |  |  |  | -0.906 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2180 | 0 |  |  |  | 0.730 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2179 | 2 | 0.0 | 0.00 | -0.797 | -1.213 | -1.59 | -2.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.018 | -1.066 | -1.01 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2180 | 0 |  |  |  | -1.140 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2180 | 2 | 50.0 | 0.70 | -0.152 | 0.969 | -0.31 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 797 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 707 | 1 | 100.0 |  | 0.964 |  | 0.96 | -0.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2180 | 1 | 100.0 |  | 0.284 | -0.551 | 0.28 | -0.2 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 1030 | 3 | 100.0 |  | 0.559 |  | 1.67 | -0.2 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2180 | 0 |  |  |  | 0.682 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 681 | 1 | 0.0 | 0.00 | -1.021 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2180 | 2 | 0.0 | 0.00 | -1.052 |  | -2.09 | -2.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2180 | 2 | 50.0 | 2.01 | 0.534 | -1.039 | 1.05 | -1.2 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2179 | 1 | 100.0 |  | 2.192 | -0.292 | 2.19 | -0.7 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2179 | 0 |  |  |  | 0.855 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2180 | 1 | 0.0 | 0.00 | -1.025 | 0.086 | -1.02 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2044 | 0 |  |  |  | -0.248 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2180 | 0 |  |  |  | -0.711 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2179 | 0 |  |  |  | -1.153 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 2180 | 1 | 0.0 | 0.00 | -0.110 | -1.059 | -0.11 | -0.5 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1674 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2179 | 0 |  |  |  | -1.122 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2179 | 0 |  |  |  | 0.630 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1690 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 2179 | 0 |  |  |  | -0.428 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 921 | 2 | 50.0 | 0.51 | -0.252 | 1.228 | -0.49 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2180 | 0 |  |  |  | -0.624 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2179 | 1 | 100.0 |  | 1.768 | 1.111 | 1.77 | -0.5 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1296 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2180 | 1 | 100.0 |  | 0.833 | 0.834 | 0.83 | 0.0 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 846 | 2 | 0.0 | 0.00 | -1.015 | -0.175 | -2.01 | -2.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 2180 | 1 | 0.0 | 0.00 | -1.071 | -1.129 | -1.06 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2180 | 2 | 50.0 | 0.93 | -0.063 |  | -0.12 | -2.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2084 | 3 | 33.3 | 0.51 | -0.396 | 2.796 | -0.98 | -2.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2180 | 1 | 0.0 | 0.00 | -1.053 | -1.048 | -1.05 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1668 | 1 | 0.0 | 0.00 | -1.042 | 1.300 | -1.04 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 2091 | 1 | 100.0 |  | 0.985 | -0.482 | 0.98 | -0.5 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1666 | 1 | 0.0 | 0.00 | -1.078 | -1.080 | -1.08 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 945 | 1 | 0.0 | 0.00 | -0.382 | 0.331 | -0.38 | -0.4 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1677 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 2180 | 3 | 0.0 | 0.00 | -0.853 | 0.003 | -2.12 | -2.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2179 | 1 | 100.0 |  | 0.868 |  | 0.87 | -0.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2180 | 0 |  |  |  | 0.092 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 787 | 1 | 100.0 |  | 0.241 | 0.833 | 0.24 | -0.7 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 921 | 1 | 100.0 |  | 1.860 |  | 1.85 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.029 |  | -1.02 | -1.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2180 | 0 |  |  |  | -1.498 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 963 | 2 | 50.0 | 0.46 | -0.273 | -0.215 | -0.54 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 786 | 1 | 0.0 | 0.00 | -1.014 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 682 | 1 | 100.0 |  | 0.766 | 3.241 | 0.76 | -0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2179 | 2 | 0.0 | 0.00 | -1.024 |  | -2.03 | -2.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2179 | 0 |  |  |  | 0.113 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 2180 | 1 | 100.0 |  | 0.962 | -1.087 | 0.96 | -0.2 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2180 | 0 |  |  |  | -1.034 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2180 | 0 |  |  |  | 0.541 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2180 | 0 |  |  |  | 0.818 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2180 | 1 | 0.0 | 0.00 | -1.109 | 0.603 | -0.97 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2180 | 0 |  |  |  | -1.034 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 2180 | 2 | 0.0 | 0.00 | -1.229 | -1.166 | -1.61 | -1.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2180 | 1 | 0.0 | 0.00 | -0.679 | -1.125 | -0.68 | -0.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2179 | 1 | 100.0 |  | 0.616 | -1.065 | 0.61 | -0.2 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2179 | 3 | 0.0 | 0.00 | -1.141 | -0.294 | -2.59 | -2.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1680 | 0 |  |  |  | -1.061 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2180 | 0 |  |  |  | -1.140 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1656 | 2 | 0.0 | 0.00 | -1.058 |  | -2.10 | -2.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1198 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2179 | 2 | 0.0 | 0.00 | -0.693 | -1.033 | -1.38 | -3.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2179 | 2 | 0.0 | 0.00 | -0.975 | 0.253 | -1.79 | -1.9 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2180 | 0 |  |  |  | -1.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2180 | 0 |  |  |  | -1.033 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 549 | 0 |  |  |  | 0.937 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2180 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1911 | 0 |  |  |  | -1.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2179 | 1 | 100.0 |  | 2.335 | 2.181 | 2.33 | -0.4 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2179 | 1 | 0.0 | 0.00 | -0.491 | -1.103 | -0.48 | -0.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2180 | 0 |  |  |  | -0.190 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2179 | 1 | 0.0 | 0.00 | -1.027 | -0.868 | -1.02 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 2180 | 1 | 100.0 |  | 0.157 | 0.341 | 0.16 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2180 | 0 |  |  |  | -0.154 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 2180 | 1 | 100.0 |  | 1.563 |  | 1.56 | -0.2 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2179 | 1 | 0.0 | 0.00 | -1.093 | -0.218 | -1.09 | -1.9 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2180 | 2 | 100.0 |  | 0.525 | 0.218 | 1.05 | -0.1 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 684 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 901 | 2 | 100.0 |  | 0.700 | 0.598 | 1.40 | -0.6 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 610 | 0 |  |  |  | 0.786 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1051 | 0 |  |  |  | -0.583 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 2180 | 3 | 66.7 | 1.11 | 0.041 | -0.142 | 0.11 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1155 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2041 | 0 |  |  |  | -0.286 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2180 | 0 |  |  |  | 0.845 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2179 | 2 | 50.0 | 2.67 | 0.493 | 3.638 | 1.32 | -1.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2179 | 1 | 0.0 | 0.00 | -1.046 | 3.195 | -1.05 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1253 | 2 | 100.0 |  | 0.329 | -0.485 | 0.66 | -0.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2179 | 0 |  |  |  | 0.620 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2180 | 1 | 0.0 | 0.00 | -1.030 | 1.113 | -1.03 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2179 | 0 |  |  |  | -0.492 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 334 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1863 | 1 | 100.0 |  | 0.678 |  | 0.67 | -0.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 2179 | 0 |  |  |  | -1.117 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2180 | 2 | 50.0 | 9.24 | 1.078 | -0.389 | 2.15 | -0.5 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2179 | 0 |  |  |  | 1.443 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2180 | 1 | 0.0 | 0.00 | -1.025 | 0.765 | -1.02 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2179 | 0 |  |  |  | 1.285 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2179 | 2 | 50.0 | 57.10 | 0.820 | -0.565 | 1.64 | -0.7 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2180 | 1 | 0.0 | 0.00 | -1.054 | -0.032 | -1.05 | -1.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 2179 | 2 | 0.0 | 0.00 | -0.675 | 0.741 | -1.35 | -1.9 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 2180 | 1 | 100.0 |  | 0.133 |  | 0.13 | -0.6 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2179 | 0 |  |  |  | -0.746 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2179 | 3 | 33.3 | 0.59 | -0.281 | 0.237 | -0.86 | -1.7 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 1253 | 2 | 50.0 | 0.37 | -0.320 | 0.596 | -0.64 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2179 | 1 | 100.0 |  | 0.684 | 1.193 | 0.68 | -0.2 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2180 | 1 | 100.0 |  | 0.549 | -1.082 | 0.55 | -0.6 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 406 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 964 | 0 |  |  |  | -1.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 744 | 1 | 0.0 | 0.00 | -1.017 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 2180 | 0 |  |  |  | -0.856 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2179 | 1 | 0.0 | 0.00 | -0.185 | -0.083 | -0.19 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2179 | 1 | 100.0 |  | 1.216 | -0.177 | 1.21 | -0.6 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1652 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1635 | 2 | 0.0 | 0.00 | -1.152 | -1.074 | -1.49 | -1.5 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1355 | 2 | 50.0 | 0.50 | -0.257 |  | -0.52 | -1.7 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1710 | 2 | 50.0 | 0.97 | -0.013 | -1.033 | -0.04 | -1.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2179 | 1 | 100.0 |  | 1.183 | 0.745 | 1.17 | -0.8 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2179 | 0 |  |  |  | 0.150 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2180 | 1 | 0.0 | 0.00 | -0.464 | 0.682 | -0.46 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2179 | 0 |  |  |  | 1.312 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2109 | 0 |  |  |  | -1.178 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2180 | 0 |  |  |  | 0.756 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2180 | 0 |  |  |  | 0.752 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2179 | 1 | 100.0 |  | 1.076 |  | 1.08 | -0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2180 | 1 | 100.0 |  | 1.306 |  | 1.31 | -0.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1785 | 0 |  |  |  | -1.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1799 | 1 | 100.0 |  | 0.979 |  | 0.98 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2180 | 1 | 100.0 |  | 0.808 | -1.034 | 0.81 | -0.3 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2179 | 0 |  |  |  | 1.236 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2179 | 2 | 50.0 | 0.62 | -0.199 | 0.683 | -0.41 | -1.5 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1033 | 2 | 0.0 | 0.00 | -1.033 | 0.821 | -2.05 | -2.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2180 | 2 | 0.0 | 0.00 | -0.288 | 2.654 | -0.57 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2179 | 2 | 100.0 |  | 0.510 | -0.369 | 1.02 | -0.3 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 2180 | 1 | 0.0 | 0.00 | -1.036 | 1.514 | -1.03 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1649 | 1 | 0.0 | 0.00 | -1.019 | 0.424 | -1.02 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2179 | 2 | 50.0 | 0.48 | -0.260 | -1.590 | -0.53 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 2180 | 1 | 0.0 | 0.00 | -1.023 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 887 | 2 | 50.0 | 0.43 | -0.361 |  | -0.72 | -1.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 446 | 1 | 0.0 | 0.00 | -1.042 |  | -1.04 | -1.5 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 2180 | 0 |  |  |  | 0.484 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2180 | 2 | 50.0 | 1.21 | 0.115 |  | 0.22 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2180 | 0 |  |  |  | -4.033 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2006 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2180 | 0 |  |  |  | -1.047 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1429 | 1 | 0.0 | 0.00 | -1.080 |  | -1.08 | -1.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1785 | 1 | 100.0 |  | 1.036 |  | 1.04 | -0.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1610 | 0 |  |  |  | 0.278 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2180 | 1 | 100.0 |  | 1.547 | 2.494 | 1.54 | -0.3 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2180 | 0 |  |  |  | -1.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2180 | 0 |  |  |  | 0.632 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1934 | 1 | 100.0 |  | 1.312 | -1.037 | 1.31 | 0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 2180 | 2 | 0.0 | 0.00 | -0.549 | -1.058 | -1.09 | -1.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2179 | 1 | 0.0 | 0.00 | -1.030 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2180 | 0 |  |  |  | -1.067 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1784 | 2 | 50.0 | 1.28 | 0.151 |  | 0.29 | -1.1 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 1191 | 1 | 100.0 |  | 1.037 |  | 1.04 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1933 | 1 | 0.0 | 0.00 | -1.410 | -1.053 | -1.41 | -1.4 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1984 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 774 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 845 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1958 | 1 | 100.0 |  | 0.911 | -0.647 | 0.90 | -0.2 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2180 | 2 | 100.0 |  | 0.523 |  | 1.04 | -0.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1654 | 0 |  |  |  | -0.556 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2180 | 0 |  |  |  | 1.181 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 894 | 1 | 100.0 |  | 0.566 | 0.278 | 0.56 | 0.0 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1156 | 0 |  |  |  | -1.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1096 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1931 | 0 |  |  |  | -0.359 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 911 | 1 | 0.0 | 0.00 | -1.021 | 1.389 | -1.02 | -1.1 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1714 | 2 | 50.0 | 1.16 | 0.087 | -1.041 | 0.16 | -2.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2180 | 0 |  |  |  | -1.132 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2179 | 1 | 0.0 | 0.00 | -1.041 | -1.047 | -1.04 | -1.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 507 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1431 | 3 | 33.3 | 0.18 | -0.555 | 0.750 | -1.64 | -2.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 2180 | 0 |  |  |  | 0.903 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2180 | 0 |  |  |  | 0.610 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 667 | 2 | 50.0 | 0.68 | -0.162 |  | -0.33 | -1.5 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1398 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 629 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2180 | 0 |  |  |  | 0.126 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2180 | 2 | 100.0 |  | 1.025 | 0.456 | 2.04 | -0.3 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 570 | 1 | 100.0 |  | 0.306 | 1.839 | 0.31 | -0.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2180 | 1 | 100.0 |  | 1.036 | 0.631 | 1.04 | -0.6 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2179 | 1 | 0.0 | 0.00 | -1.032 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 883 | 2 | 0.0 | 0.00 | -0.599 |  | -1.19 | -1.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 1045 | 0 |  |  |  | 0.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1629 | 2 | 100.0 |  | 0.400 | -0.021 | 0.79 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 854 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2180 | 3 | 33.3 | 0.66 | -0.328 |  | -1.02 | -2.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2179 | 1 | 100.0 |  | 1.774 | 0.605 | 1.77 | -1.4 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1052 | 2 | 50.0 | 0.52 | -0.243 |  | -0.49 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 866 | 1 | 100.0 |  | 0.447 | 1.345 | 0.44 | -0.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1375 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2077 | 0 |  |  |  | 0.081 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 766 | 0 |  |  |  | -1.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2180 | 0 |  |  |  | -1.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2179 | 1 | 0.0 | 0.00 | -0.271 | -0.490 | -0.27 | -0.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 334 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1110 | 0 |  |  |  | 0.689 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1782 | 0 |  |  |  | 0.735 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1167 | 0 |  |  |  | -0.167 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2179 | 0 |  |  |  | 2.380 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2180 | 0 |  |  |  | -1.350 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2179 | 1 | 100.0 |  | 0.373 |  | 0.37 | -0.6 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2081 | 1 | 100.0 |  | 1.209 |  | 1.21 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2179 | 1 | 0.0 | 0.00 | -0.574 | -1.035 | -0.57 | -0.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1665 | 1 | 0.0 | 0.00 | -1.029 | 1.637 | -1.02 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 2179 | 0 |  |  |  | -1.176 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2179 | 1 | 0.0 | 0.00 | -1.068 | 4.292 | -1.06 | -1.5 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 334 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1252 | 0 |  |  |  | -1.010 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2179 | 0 |  |  |  | -0.089 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2179 | 1 | 0.0 | 0.00 | -1.010 |  | -1.01 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 2180 | 1 | 100.0 |  | 1.186 |  | 1.19 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 2179 | 0 |  |  |  | -1.046 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1496 | 0 |  |  |  | 0.089 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 2179 | 1 | 0.0 | 0.00 | -1.074 | 0.135 | -1.07 | -1.7 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1258 | 0 |  |  |  | -1.052 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2179 | 1 | 0.0 | 0.00 | -1.016 | 0.608 | -1.02 | -1.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 1028 | 1 | 100.0 |  | 2.077 |  | 2.08 | -0.9 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2180 | 0 |  |  |  | 0.143 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2179 | 0 |  |  |  | -0.662 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1410 | 0 |  |  |  | -1.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2179 | 1 | 100.0 |  | 0.995 | 0.670 | 0.99 | -0.4 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 922 | 1 | 0.0 | 0.00 | -0.302 | -0.012 | -0.30 | -0.9 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 702 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2180 | 0 |  |  |  | -0.324 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1577 | 0 |  |  |  | -1.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2180 | 2 | 50.0 | 3.69 | 0.418 | -0.432 | 0.83 | -1.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2179 | 2 | 0.0 | 0.00 | -1.111 | 0.339 | -2.21 | -2.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2179 | 1 | 100.0 |  | 1.616 | 1.809 | 1.62 | 0.0 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1496 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1784 | 0 |  |  |  | 0.375 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2180 | 3 | 66.7 | 1.25 | 0.090 |  | 0.26 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 786 | 1 | 100.0 |  | 0.176 |  | 0.18 | -0.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 2180 | 2 | 0.0 | 0.00 | -1.065 |  | -2.12 | -2.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1784 | 1 | 0.0 | 0.00 | -1.018 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1803 | 0 |  |  |  | 0.748 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1589 | 0 |  |  |  | 0.028 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2179 | 1 | 0.0 | 0.00 | -0.284 | -0.914 | -0.28 | -0.9 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2180 | 1 | 0.0 | 0.00 | -1.045 | 1.305 | -1.04 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 963 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1845 | 2 | 50.0 | 1.79 | 0.425 |  | 0.83 | -1.7 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 482 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 624 | 1 | 100.0 |  | 0.509 |  | 0.51 | -0.2 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 788 | 0 |  |  |  | 0.827 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2180 | 0 |  |  |  | 0.738 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 729 | 1 | 100.0 |  | 0.256 |  | 0.24 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1799 | 1 | 100.0 |  | 0.963 |  | 0.96 | -0.7 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1147 | 1 | 0.0 | 0.00 | -1.064 |  | -1.06 | -1.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2180 | 0 |  |  |  | -0.064 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1325 | 2 | 100.0 |  | 0.955 |  | 1.92 | -0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1282 | 1 | 100.0 |  | 0.518 |  | 0.52 | 0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 743 | 0 |  |  |  | 0.905 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2180 | 1 | 0.0 | 0.00 | -1.030 | 0.881 | -1.03 | -1.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2179 | 1 | 0.0 | 0.00 | -0.167 |  | -0.17 | -0.8 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1399 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1614 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1314 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2180 | 2 | 100.0 |  | 0.792 |  | 1.58 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2180 | 1 | 100.0 |  | 0.384 | -1.117 | 0.38 | -0.8 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1950 | 0 |  |  |  | -1.016 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2180 | 1 | 100.0 |  | 0.599 | 0.692 | 0.60 | -0.1 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2180 | 0 |  |  |  | 0.951 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2179 | 0 |  |  |  | 0.305 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 681 | 0 |  |  |  | 0.452 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1783 | 1 | 100.0 |  | 1.162 |  | 1.16 | -0.6 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 943 | 1 | 0.0 | 0.00 | -1.008 |  | -1.00 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2179 | 0 |  |  |  | -1.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 860 | 0 |  |  |  | 0.991 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 590 | 1 | 100.0 |  | 0.602 |  | 0.60 | -0.2 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2179 | 0 |  |  |  | -1.065 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 824 | 0 |  |  |  | 1.223 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1536 | 3 | 100.0 |  | 0.515 | 1.418 | 1.54 | -0.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 2015 | 1 | 0.0 | 0.00 | -1.037 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2180 | 0 |  |  |  | -1.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1960 | 0 |  |  |  | 1.901 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 964 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 745 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 902 | 1 | 100.0 |  | 1.161 | 0.551 | 1.16 | -0.2 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2179 | 0 |  |  |  | -1.074 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2179 | 0 |  |  |  | -0.360 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1728 | 2 | 50.0 | 0.82 | -0.090 | -0.486 | -0.19 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1493 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2179 | 0 |  |  |  | 0.574 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2179 | 0 |  |  |  | 1.254 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2179 | 1 | 100.0 |  | 1.227 | -1.033 | 1.23 | -0.8 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2180 | 0 |  |  |  | -0.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2180 | 1 | 100.0 |  | 1.056 | -1.066 | 1.06 | -1.2 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 550 | 0 |  |  |  | -0.316 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 846 | 1 | 0.0 | 0.00 | -1.023 |  | -1.02 | -1.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 1592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 880 | 1 | 0.0 | 0.00 | -1.009 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2179 | 1 | 0.0 | 0.00 | -1.057 | 0.582 | -1.06 | -1.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1198 | 1 | 0.0 | 0.00 | -0.079 |  | -0.08 | -0.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 573 | 0 |  |  |  | 0.963 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 609 | 0 |  |  |  | 1.273 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 372 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 251 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 481 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 862 | 1 | 0.0 | 0.00 | -1.025 |  | -1.02 | -1.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1734 | 1 | 100.0 |  | 0.482 | 0.020 | 0.48 | -0.7 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 816 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 746 | 0 |  |  |  | -0.132 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 683 | 0 |  |  |  | 0.923 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2045 | 1 | 0.0 | 0.00 | -1.051 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1593 | 1 | 100.0 |  | 1.901 |  | 1.90 | -0.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 723 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2180 | 0 |  |  |  | -1.482 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1676 | 0 |  |  |  | -1.029 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 658 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1983 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2179 | 1 | 100.0 |  | 1.286 | 0.126 | 1.28 | -0.5 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2180 | 0 |  |  |  | -0.184 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 2180 | 1 | 0.0 | 0.00 | -1.039 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2180 | 0 |  |  |  | -0.364 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 680 | 1 | 100.0 |  | 0.582 |  | 0.58 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2179 | 0 |  |  |  | -1.097 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2180 | 0 |  |  |  | 0.572 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1191 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2180 | 0 |  |  |  | -0.117 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1962 | 0 |  |  |  | 0.873 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 2179 | 2 | 50.0 | 0.50 | -0.259 | -1.101 | -0.52 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1642 | 1 | 0.0 | 0.00 | -1.042 | 0.928 | -1.04 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2179 | 1 | 100.0 |  | 0.644 | 2.359 | 0.64 | -0.2 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1080 | 1 | 0.0 | 0.00 | -0.453 |  | -0.45 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 824 | 0 |  |  |  | -1.068 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2180 | 1 | 0.0 | 0.00 | -1.070 |  | -1.07 | -2.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1634 | 2 | 100.0 |  | 0.851 |  | 1.71 | -0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1146 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2179 | 0 |  |  |  | -1.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2179 | 0 |  |  |  | 0.265 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2117 | 0 |  |  |  | 0.486 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2180 | 1 | 100.0 |  | 2.000 | -0.350 | 2.00 | -0.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 680 | 0 |  |  |  | 0.825 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2179 | 2 | 50.0 | 0.41 | -0.296 |  | -0.60 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2179 | 0 |  |  |  | -1.237 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1360 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1787 | 1 | 0.0 | 0.00 | -1.022 |  | -1.02 | -1.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 880 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1350 | 3 | 33.3 | 0.32 | -0.399 | 0.842 | -1.20 | -1.7 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1632 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 2179 | 1 | 0.0 | 0.00 | -1.017 | -0.192 | -1.02 | -1.3 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1503 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2180 | 0 |  |  |  | 1.077 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1540 | 1 | 100.0 |  | 0.837 |  | 0.84 | 0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1720 | 1 | 100.0 |  | 0.629 | -0.479 | 0.63 | -0.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2180 | 0 |  |  |  | -0.346 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 905 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 807 | 2 | 50.0 | 0.47 | -0.265 | -1.042 | -0.53 | -1.6 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1630 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2180 | 2 | 50.0 | 0.43 | -0.348 | 0.090 | -0.70 | -1.2 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2180 | 0 |  |  |  | -0.549 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1944 | 1 | 100.0 |  | 0.945 | -1.043 | 0.94 | -0.6 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2179 | 0 |  |  |  | 0.063 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2180 | 0 |  |  |  | 0.145 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2180 | 0 |  |  |  | -1.576 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 946 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2180 | 0 |  |  |  | -0.007 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1335 | 1 | 0.0 | 0.00 | -1.006 | -0.124 | -1.00 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2179 | 3 | 66.7 | 4.79 | 0.550 | 0.555 | 1.64 | -1.0 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1786 | 1 | 100.0 |  | 1.011 | -0.162 | 1.01 | -0.6 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2180 | 1 | 100.0 |  | 1.216 |  | 1.21 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 406 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 882 | 0 |  |  |  | -0.510 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1153 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1189 | 0 |  |  |  | -0.617 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1186 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2011 | 2 | 50.0 | 0.25 | -0.498 | -0.015 | -1.00 | -2.4 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2179 | 2 | 50.0 | 0.53 | -0.255 | 0.131 | -0.52 | -1.5 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2096 | 0 |  |  |  | 0.584 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1696 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 1294 | 1 | 100.0 |  | 0.343 | 0.743 | 0.34 | -0.2 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1255 | 1 | 100.0 |  | 0.793 |  | 0.79 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1495 | 2 | 50.0 | 0.36 | -0.325 | 0.225 | -0.65 | -1.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1127 | 1 | 100.0 |  | 0.833 |  | 0.83 | 0.0 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2180 | 0 |  |  |  | -1.175 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2179 | 0 |  |  |  | -0.449 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1314 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1692 | 1 | 100.0 |  | 0.528 |  | 0.53 | -0.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1491 | 1 | 0.0 | 0.00 | -1.053 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1882 | 0 |  |  |  | 1.310 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1253 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 572 | 0 |  |  |  | 0.855 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1028 | 1 | 0.0 | 0.00 | -1.018 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1735 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 908 | 1 | 0.0 | 0.00 | -1.017 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 723 | 0 |  |  |  | 0.690 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 675 | 0 |  |  |  | -1.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1128 | 1 | 100.0 |  | 0.566 | -1.029 | 0.57 | -0.7 | 3/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2179 | 1 | 100.0 |  | 1.149 |  | 1.15 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1087 | 1 | 100.0 |  | 0.518 |  | 0.52 | -0.5 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 334 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 787 | 1 | 100.0 |  | 0.424 | -0.099 | 0.42 | -0.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1029 | 1 | 100.0 |  | 0.627 |  | 0.63 | -0.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1096 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1051 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1030 | 2 | 100.0 |  | 0.828 |  | 1.66 | -0.4 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1822 | 2 | 100.0 |  | 1.982 | -1.027 | 3.66 | -1.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1221 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2179 | 1 | 100.0 |  | 0.377 | 0.459 | 0.38 | -0.1 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1361 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1730 | 0 |  |  |  | -1.032 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 942 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2179 | 1 | 0.0 | 0.00 | -1.031 | -0.481 | -1.03 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2179 | 0 |  |  |  | -0.289 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2180 | 0 |  |  |  | -1.226 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1039 | 2 | 50.0 | 0.55 | -0.228 | -0.088 | -0.46 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2180 | 1 | 100.0 |  | 0.875 |  | 0.87 | -0.1 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2179 | 1 | 100.0 |  | 0.820 |  | 0.82 | -0.9 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1253 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2179 | 1 | 100.0 |  | 0.868 | 0.799 | 0.87 | -0.4 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1942 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1790 | 3 | 100.0 |  | 0.565 |  | 1.70 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 2052 | 0 |  |  |  | -1.011 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2179 | 2 | 50.0 | 0.96 | -0.014 | -0.193 | -0.04 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1632 | 1 | 100.0 |  | 0.608 |  | 0.61 | -0.6 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1034 | 0 |  |  |  | -1.037 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2180 | 3 | 100.0 |  | 0.444 | 0.337 | 1.33 | -0.1 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1781 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 786 | 0 |  |  |  | 0.681 | 0.00 | 0.0 | 2/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 743 | 1 | 100.0 |  | 0.757 | 0.856 | 0.75 | -0.4 | 5/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1490 | 2 | 100.0 |  | 0.577 |  | 1.16 | -0.3 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 764 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2179 | 1 | 100.0 |  | 1.332 | -0.168 | 1.33 | -0.8 | 4/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 919 | 1 | 0.0 | 0.00 | -1.015 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2180 | 0 |  |  |  | -0.298 | 0.00 | 0.0 | 1/6 | iterate | `batch.384700d4b059.idx-elliott-abc-pullback__IDX-CLEO__1d` |

## Not tested

- IDX:CMNT: no data from yfinance for CMNT.JK 1d. Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SURE: no data from yfinance for SURE.JK 1d. Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WBSA: only 153 1d bars since 2018-01-01 (need at least 200)
- IDX:JECX: only 98 1d bars since 2018-01-01 (need at least 200)
- IDX:RANS: only 95 1d bars since 2018-01-01 (need at least 200)
- IDX:BACH: only 97 1d bars since 2018-01-01 (need at least 200)
- IDX:EMMI: only 97 1d bars since 2018-01-01 (need at least 200)
- IDX:JELI: only 98 1d bars since 2018-01-01 (need at least 200)
- IDX:PRDL: only 96 1d bars since 2018-01-01 (need at least 200)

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
