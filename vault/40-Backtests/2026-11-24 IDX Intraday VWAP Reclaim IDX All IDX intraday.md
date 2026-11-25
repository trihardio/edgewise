---
type: backtest
strategy: "[[IDX Intraday VWAP Reclaim]]"
symbols: [IDX All IDX]
timeframe: 1h
period: 2024-12-05 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX Intraday VWAP Reclaim IDX All IDX intraday

**Pooled result: works on 49 of 832 stocks with trades (838 tested); pooled OOS expectancy -0.51R over 22236 trades: no edge**

Spec `strategies/idx-intraday-vwap-reclaim.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 3 trading days)) · universe All IDX, 838 stocks · data from 2024-12-05 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 838 / 832 / 49 |
| Positive share of stocks with trades | 5.9% |
| Median OOS expectancy (R) | -0.540 |
| Pooled OOS trades | 22236 |
| Pooled OOS expectancy (R) | -0.512 |
| Pooled OOS win rate | 26.0% |
| Pooled OOS profit factor (in R) | 0.46 |
| Average trade, % of the position (net) | -1.02 |
| Average winner, % of the position (net) | 3.42 |
| Trades reaching the 3% minimum | 22.4% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 133 / 3358 / -0.374 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 22236 | ✅ |
| min_profit_factor | 1.30 | 0.46 | ❌ |
| min_expectancy_r | 0.15 | -0.51 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:MPRO | 18 | 33.3 | 1.83 | 0.862 |
| IDX:BIRD | 4 | 50.0 | 12.34 | 0.801 |
| IDX:AGAR | 20 | 25.0 | 1.60 | 0.776 |
| IDX:AKKU | 11 | 54.5 | 2.24 | 0.670 |
| IDX:BAPI | 19 | 52.6 | 1.88 | 0.514 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:SOSS | 10 | 10.0 | 0.07 | -2.563 |
| IDX:DUTI | 8 | 0.0 | 0.00 | -1.848 |
| IDX:RDTX | 4 | 0.0 | 0.00 | -1.820 |
| IDX:ROCK | 8 | 0.0 | 0.00 | -1.623 |
| IDX:KREN | 21 | 19.0 | 0.32 | -1.477 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 3136 | 14 | 35.7 | 0.70 | -0.223 | -0.299 | -1.26 | -2.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBCA__1h` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 3134 | 15 | 20.0 | 0.37 | -0.585 | -0.358 | -3.48 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBRI__1h` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 3133 | 9 | 44.4 | 0.65 | -0.248 | -0.522 | -0.86 | -2.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BMRI__1h` |
| IDX:DCII | PT DCI Indonesia Tbk | 1793 | 0 |  |  |  | -0.589 | 0.00 | 0.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DCII__1h` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 3122 | 21 | 33.3 | 0.72 | -0.226 | -0.161 | -1.87 | -2.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BREN__1h` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2983 | 17 | 35.3 | 0.94 | -0.049 | -0.986 | -0.28 | -2.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BYAN__1h` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 3132 | 33 | 27.3 | 0.54 | -0.420 | -0.603 | -5.36 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AMMN__1h` |
| IDX:ASII | PT Astra International Tbk | 3130 | 26 | 26.9 | 0.53 | -0.409 | -0.444 | -4.12 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASII__1h` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 3130 | 18 | 27.8 | 0.41 | -0.555 | -0.440 | -3.92 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TLKM__1h` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2171 | 22 | 22.7 | 0.43 | -0.443 | -0.382 | -3.64 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DNET__1h` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1853 | 31 | 16.1 | 0.20 | -1.052 | -0.321 | -11.35 | -11.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMMA__1h` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 3133 | 22 | 27.3 | 0.59 | -0.335 | -0.719 | -2.91 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBNI__1h` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2318 | 15 | 26.7 | 0.32 | -1.004 | -0.335 | -5.64 | -6.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SRAJ__1h` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1546 | 18 | 33.3 | 1.83 | 0.862 | -0.322 | 6.00 | -2.7 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MPRO__1h` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 3131 | 19 | 31.6 | 0.72 | -0.218 | -0.382 | -1.65 | -2.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TPIA__1h` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 3128 | 47 | 36.2 | 0.77 | -0.186 | -0.247 | -3.52 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DSSA__1h` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2787 | 30 | 50.0 | 1.67 | 0.493 | -0.344 | 6.18 | -3.0 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CASA__1h` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 3131 | 16 | 56.2 | 1.20 | 0.107 | -0.419 | 0.68 | -2.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ICBP__1h` |
| IDX:UNTR | PT United Tractors Tbk | 3128 | 14 | 42.9 | 0.78 | -0.139 | -0.617 | -0.84 | -1.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UNTR__1h` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 3128 | 24 | 45.8 | 1.09 | 0.065 | -0.528 | 0.58 | -2.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AADI__1h` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 3130 | 26 | 46.2 | 0.67 | -0.252 | -0.329 | -2.63 | -4.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HMSP__1h` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 1887 | 20 | 30.0 | 0.43 | -0.602 | -0.313 | -4.65 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-EMAS__1h` |
| IDX:BRPT | PT Barito Pacific Tbk | 3131 | 18 | 22.2 | 0.42 | -0.561 | 0.212 | -3.96 | -4.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BRPT__1h` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 3132 | 16 | 37.5 | 0.42 | -0.440 | -0.523 | -2.79 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ADRO__1h` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 3128 | 14 | 28.6 | 0.36 | -0.861 | -0.202 | -4.73 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PANI__1h` |
| IDX:ANTM | PT Antam (Persero) Tbk | 3133 | 31 | 12.9 | 0.19 | -0.929 | -0.246 | -10.83 | -11.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ANTM__1h` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 3128 | 9 | 55.6 | 0.79 | -0.115 | -0.313 | -0.41 | -1.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INDF__1h` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 3128 | 15 | 40.0 | 0.72 | -0.223 | -0.261 | -1.37 | -3.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UNVR__1h` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 3128 | 20 | 25.0 | 0.43 | -0.554 | -0.334 | -4.37 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BRIS__1h` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 2807 | 22 | 9.1 | 0.15 | -0.974 | -0.246 | -8.06 | -8.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MORA__1h` |
| IDX:BNLI | PT Bank Permata Tbk | 3024 | 4 | 25.0 | 0.04 | -0.667 | -0.387 | -1.07 | -1.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BNLI__1h` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 2202 | 13 | 30.8 | 0.68 | -0.274 | -0.407 | -1.43 | -2.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CDIA__1h` |
| IDX:BUMI | PT Bumi Resources Tbk | 3133 | 27 | 48.1 | 1.29 | 0.193 | 0.177 | 2.06 | -1.9 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BUMI__1h` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 2434 | 36 | 25.0 | 0.41 | -0.539 | -0.650 | -7.19 | -8.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PGUN__1h` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 3132 | 24 | 29.2 | 0.49 | -0.460 | -0.509 | -4.33 | -4.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ADMR__1h` |
| IDX:MEGA | PT Bank Mega Tbk | 2624 | 23 | 21.7 | 0.42 | -0.552 | -0.497 | -4.89 | -5.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MEGA__1h` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 3128 | 21 | 19.0 | 0.27 | -0.898 | -0.193 | -7.24 | -7.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BDMN__1h` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 3130 | 35 | 22.9 | 0.38 | -0.586 | -0.368 | -7.89 | -8.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AMRT__1h` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 3130 | 23 | 30.4 | 0.53 | -0.400 | -0.004 | -3.63 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NCKL__1h` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 3131 | 30 | 33.3 | 0.70 | -0.250 | -0.366 | -2.99 | -3.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CUAN__1h` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 3129 | 26 | 19.2 | 0.31 | -0.754 | -0.224 | -7.48 | -7.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MDKA__1h` |
| IDX:ISAT | PT Indosat Tbk | 3128 | 25 | 28.0 | 0.44 | -0.509 | -0.168 | -4.94 | -6.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ISAT__1h` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 3131 | 26 | 26.9 | 0.55 | -0.412 | -0.377 | -4.25 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BRMS__1h` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 3048 | 26 | 34.6 | 0.73 | -0.212 | -0.138 | -2.20 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IMPC__1h` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 3107 | 22 | 31.8 | 0.60 | -0.334 | -0.727 | -2.89 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GEMS__1h` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 3128 | 4 | 25.0 | 0.66 | -0.221 | 0.829 | -0.35 | -1.0 | 2/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BNGA__1h` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 3130 | 27 | 25.9 | 0.45 | -0.503 | -0.285 | -5.31 | -6.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MBMA__1h` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 3129 | 18 | 16.7 | 0.30 | -0.688 | -0.183 | -4.81 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CPIN__1h` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 3125 | 28 | 28.6 | 0.34 | -0.625 | -0.025 | -6.80 | -7.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PGEO__1h` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 3128 | 11 | 36.4 | 0.73 | -0.210 | -0.123 | -0.93 | -1.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PGAS__1h` |
| IDX:INCO | PT Vale Indonesia Tbk | 3131 | 24 | 20.8 | 0.35 | -0.619 | -0.016 | -5.73 | -5.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INCO__1h` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 3131 | 23 | 30.4 | 0.65 | -0.268 | -0.174 | -2.41 | -2.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INKP__1h` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 3130 | 28 | 28.6 | 0.25 | -0.832 | -0.740 | -8.96 | -9.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KLBF__1h` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 3127 | 21 | 38.1 | 0.91 | -0.065 | -0.030 | -0.59 | -3.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PTBA__1h` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 3129 | 25 | 36.0 | 0.50 | -0.519 | -0.260 | -5.15 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TAPG__1h` |
| IDX:MYOR | PT Mayora Indah Tbk | 3130 | 13 | 30.8 | 0.38 | -0.660 | -0.603 | -3.37 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MYOR__1h` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 3127 | 19 | 15.8 | 0.29 | -0.666 | -0.489 | -4.91 | -5.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CMRY__1h` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 3130 | 15 | 26.7 | 0.55 | -0.376 | -0.836 | -2.25 | -3.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-EXCL__1h` |
| IDX:GGRM | PT Gudang Garam Tbk | 3128 | 26 | 46.2 | 1.10 | 0.057 | -0.153 | 0.58 | -2.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GGRM__1h` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 3132 | 26 | 34.6 | 0.54 | -0.498 | -0.315 | -5.11 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MEDC__1h` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 3133 | 13 | 30.8 | 0.62 | -0.344 | -0.514 | -1.69 | -2.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GOTO__1h` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 3112 | 37 | 18.9 | 0.37 | -0.631 | -0.301 | -8.91 | -10.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TBIG__1h` |
| IDX:BELI | PT Global Digital Niaga Tbk | 3024 | 27 | 22.2 | 0.40 | -0.611 | -0.631 | -6.44 | -6.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BELI__1h` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 3127 | 9 | 11.1 | 0.22 | -0.705 | -0.152 | -2.51 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NISP__1h` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 3128 | 3 | 33.3 | 0.08 | -0.764 | -0.159 | -0.84 | -1.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ITMG__1h` |
| IDX:AKRA | PT AKR Corporindo Tbk | 3128 | 26 | 26.9 | 0.45 | -0.480 | -0.238 | -4.88 | -5.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AKRA__1h` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2597 | 39 | 28.2 | 0.46 | -0.531 | -0.793 | -7.97 | -9.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BTPN__1h` |
| IDX:PTRO | PT Petrosea Tbk | 3126 | 27 | 44.4 | 1.11 | 0.082 | -0.103 | 0.82 | -2.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PTRO__1h` |
| IDX:FAPA | PT FAP Agri Tbk | 1764 | 1 | 0.0 | 0.00 | -0.132 |  | -0.05 | -0.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FAPA__1h` |
| IDX:TINS | PT TIMAH Tbk | 3055 | 36 | 27.8 | 0.52 | -0.404 | -0.252 | -5.13 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TINS__1h` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2168 | 22 | 22.7 | 0.40 | -0.573 | -0.612 | -5.01 | -6.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BINA__1h` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 3127 | 20 | 20.0 | 0.22 | -0.727 | -0.601 | -5.63 | -5.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SRTG__1h` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 3129 | 29 | 37.9 | 0.68 | -0.250 | -0.473 | -2.88 | -2.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TOWR__1h` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 3129 | 29 | 37.9 | 0.57 | -0.489 | -0.162 | -5.67 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ENRG__1h` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 3122 | 20 | 15.0 | 0.23 | -0.891 | -0.330 | -6.87 | -6.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MTEL__1h` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 3029 | 37 | 27.0 | 0.44 | -0.543 | -0.096 | -7.74 | -9.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JARR__1h` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 3124 | 20 | 30.0 | 0.44 | -0.391 | -0.716 | -3.09 | -3.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ULTJ__1h` |
| IDX:ARCI | PT Archi Indonesia Tbk | 3079 | 29 | 37.9 | 0.81 | -0.163 | -0.323 | -1.86 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ARCI__1h` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 3123 | 17 | 11.8 | 0.21 | -0.866 | -0.343 | -5.71 | -5.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SILO__1h` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 3127 | 24 | 37.5 | 0.46 | -0.634 | -0.500 | -5.91 | -7.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INTP__1h` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 3127 | 25 | 32.0 | 0.66 | -0.248 | -0.398 | -2.46 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MIKA__1h` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1830 | 12 | 16.7 | 0.47 | -0.762 | -0.428 | -3.66 | -5.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LIFE__1h` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 3127 | 14 | 35.7 | 0.63 | -0.299 | -0.225 | -1.68 | -3.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JSMR__1h` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 2995 | 16 | 25.0 | 0.50 | -0.444 | -0.616 | -2.79 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MDIY__1h` |
| IDX:AVIA | PT Avia Avian Tbk | 3127 | 25 | 36.0 | 0.37 | -0.617 | -0.512 | -6.04 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AVIA__1h` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 3129 | 15 | 40.0 | 0.96 | -0.026 | -0.207 | -0.15 | -2.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AALI__1h` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 3124 | 8 | 12.5 | 0.12 | -0.957 | -0.602 | -3.02 | -3.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PNBN__1h` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2996 | 30 | 26.7 | 0.38 | -0.558 | -0.348 | -6.39 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMAR__1h` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 3054 | 23 | 39.1 | 0.89 | -0.077 | -0.199 | -0.75 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VKTR__1h` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 3128 | 19 | 15.8 | 0.24 | -0.761 | -0.267 | -5.61 | -5.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MAPI__1h` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 3129 | 41 | 17.1 | 0.30 | -0.685 | -0.648 | -10.67 | -10.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MAPA__1h` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 3124 | 25 | 36.0 | 0.75 | -0.188 | -0.344 | -1.86 | -3.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TKIM__1h` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2459 | 21 | 23.8 | 0.45 | -0.453 | -0.063 | -3.74 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GIAA__1h` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1435 | 2 | 0.0 | 0.00 | -1.610 | -0.637 | -1.24 | -1.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MKPI__1h` |
| IDX:ADES | PT Akasha Wira International Tbk | 2900 | 46 | 21.7 | 0.34 | -0.709 | -0.386 | -11.12 | -11.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ADES__1h` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 3131 | 12 | 33.3 | 0.72 | -0.229 | -0.251 | -1.13 | -2.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-EMTK__1h` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 3127 | 26 | 34.6 | 0.74 | -0.190 | -0.315 | -1.96 | -2.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JPFA__1h` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 2957 | 43 | 37.2 | 0.92 | -0.058 | -0.196 | -1.08 | -5.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NSSS__1h` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 284 | 1 | 100.0 |  | 0.221 |  | 0.08 | -0.1 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BSWD__1h` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2639 | 21 | 4.8 | 0.07 | -1.033 | -0.817 | -8.31 | -8.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BSIM__1h` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2882 | 17 | 23.5 | 0.43 | -0.540 | -0.635 | -3.61 | -4.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MLPT__1h` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 3126 | 30 | 43.3 | 0.85 | -0.100 | -0.378 | -1.23 | -5.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-POWR__1h` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2830 | 7 | 28.6 | 0.06 | -0.646 | -0.568 | -1.74 | -2.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JRPT__1h` |
| IDX:AUTO | PT Astra Otoparts Tbk | 3125 | 11 | 36.4 | 0.47 | -0.415 | -0.356 | -1.82 | -2.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AUTO__1h` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 3134 | 15 | 40.0 | 0.59 | -0.289 | -0.457 | -1.73 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBTN__1h` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 2972 | 18 | 22.2 | 0.28 | -0.921 | -0.538 | -6.40 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CBDK__1h` |
| IDX:PWON | PT Pakuwon Jati Tbk | 3130 | 30 | 26.7 | 0.44 | -0.503 | -0.519 | -5.88 | -7.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PWON__1h` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2906 | 8 | 25.0 | 0.26 | -0.642 | -0.816 | -2.01 | -2.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MLBI__1h` |
| IDX:SOHO | PT Soho Global Health Tbk | 2622 | 23 | 21.7 | 0.42 | -0.546 | -0.501 | -4.90 | -6.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SOHO__1h` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 3130 | 22 | 36.4 | 0.73 | -0.205 | -0.208 | -1.80 | -3.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DSNG__1h` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 3125 | 6 | 0.0 | 0.00 | -1.472 |  | -3.42 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BSSR__1h` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 2691 | 12 | 16.7 | 0.23 | -0.957 | -0.663 | -4.50 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MCOL__1h` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 2552 | 32 | 25.0 | 0.40 | -0.651 | -0.458 | -7.71 | -7.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MGLV__1h` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 3098 | 26 | 23.1 | 0.30 | -0.617 | -0.324 | -6.23 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CMNT__1h` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 3092 | 21 | 14.3 | 0.28 | -0.670 | -0.429 | -5.47 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBHI__1h` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 3118 | 9 | 0.0 | 0.00 | -1.007 | -0.429 | -3.57 | -3.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BNII__1h` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 3035 | 23 | 30.4 | 0.49 | -0.487 | -0.203 | -4.43 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CARE__1h` |
| IDX:SINI | PT Singaraja Putra Tbk | 2095 | 19 | 42.1 | 0.87 | -0.111 | 0.589 | -0.81 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SINI__1h` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 1515 | 6 | 0.0 | 0.00 | -1.136 | -0.700 | -2.70 | -2.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SUPA__1h` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 2774 | 34 | 20.6 | 0.35 | -0.670 | -0.483 | -8.73 | -8.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PACK__1h` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 3132 | 39 | 17.9 | 0.29 | -0.729 | -0.579 | -10.76 | -10.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BFIN__1h` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 3020 | 36 | 16.7 | 0.28 | -0.749 | -0.204 | -9.81 | -10.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ALII__1h` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2525 | 13 | 15.4 | 0.30 | -0.640 | -0.170 | -3.29 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BNBR__1h` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2990 | 20 | 15.0 | 0.08 | -0.892 | -0.414 | -6.84 | -7.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CITA__1h` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 3119 | 19 | 31.6 | 0.42 | -0.491 | -0.370 | -3.68 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-STAA__1h` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 3128 | 22 | 50.0 | 1.06 | 0.041 | -0.272 | 0.32 | -2.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LSIP__1h` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 3128 | 29 | 31.0 | 0.53 | -0.464 | -0.713 | -5.27 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMGR__1h` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1509 | 11 | 18.2 | 0.22 | -0.612 | -0.672 | -2.62 | -2.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBSI__1h` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2947 | 35 | 31.4 | 1.00 | 0.001 | -0.629 | -0.03 | -4.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FORU__1h` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 3128 | 25 | 40.0 | 0.66 | -0.269 | -0.213 | -2.71 | -5.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BUKA__1h` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2909 | 34 | 14.7 | 0.25 | -0.772 | -0.578 | -9.93 | -9.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AGII__1h` |
| IDX:STTP | PT Siantar Top Tbk | 1263 | 4 | 50.0 | 0.62 | -0.266 | -0.735 | -0.47 | -1.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-STTP__1h` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 3129 | 24 | 25.0 | 0.36 | -0.653 | -0.276 | -6.13 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PSAB__1h` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 2337 | 30 | 26.7 | 0.38 | -0.710 | -0.560 | -8.09 | -8.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PRAY__1h` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 3128 | 7 | 28.6 | 0.48 | -0.298 | -0.554 | -0.84 | -1.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SIDO__1h` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 3123 | 10 | 20.0 | 0.32 | -0.509 | -0.345 | -2.00 | -2.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TSPC__1h` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 2484 | 14 | 0.0 | 0.00 | -1.313 | -0.362 | -7.09 | -7.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-YUPI__1h` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 3020 | 12 | 25.0 | 0.10 | -0.817 | -0.655 | -3.85 | -4.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GOOD__1h` |
| IDX:DEWA | PT Darma Henwa Tbk | 3127 | 25 | 28.0 | 0.56 | -0.372 | 0.054 | -3.69 | -4.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DEWA__1h` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 3127 | 22 | 27.3 | 0.47 | -0.515 | -0.387 | -4.42 | -5.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BSDE__1h` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 3019 | 1 | 0.0 | 0.00 | -1.004 | -0.511 | -0.39 | -0.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ADMF__1h` |
| IDX:RAJA | PT Rukun Raharja Tbk | 3123 | 25 | 36.0 | 0.78 | -0.170 | -0.001 | -1.73 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RAJA__1h` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 3125 | 1 | 0.0 | 0.00 | -1.247 | -0.719 | -0.50 | -0.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMSM__1h` |
| IDX:SGER | PT Sumber Global Energy Tbk | 3126 | 51 | 31.4 | 0.59 | -0.352 | -0.556 | -7.02 | -9.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SGER__1h` |
| IDX:CTRA | PT Ciputra Development Tbk | 3124 | 20 | 35.0 | 0.56 | -0.436 | -0.162 | -3.43 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CTRA__1h` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2963 | 28 | 32.1 | 0.69 | -0.265 | -0.247 | -2.92 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BUVA__1h` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 3126 | 30 | 26.7 | 0.41 | -0.545 | -0.224 | -6.33 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SIMP__1h` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 3121 | 34 | 32.4 | 0.71 | -0.229 | -0.206 | -3.09 | -5.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SSMS__1h` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 3128 | 26 | 23.1 | 0.39 | -0.635 | -0.600 | -6.41 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ESSA__1h` |
| IDX:HRUM | PT Harum Energy Tbk | 3130 | 23 | 21.7 | 0.40 | -0.556 | -0.411 | -5.00 | -6.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HRUM__1h` |
| IDX:SCMA | PT Surya Citra Media Tbk | 3130 | 19 | 21.1 | 0.40 | -0.543 | -0.287 | -4.04 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SCMA__1h` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 3124 | 25 | 24.0 | 0.42 | -0.581 | -0.291 | -5.67 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MIDI__1h` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2934 | 17 | 23.5 | 0.44 | -0.443 | -0.630 | -2.96 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CMNP__1h` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2649 | 41 | 31.7 | 0.86 | -0.113 | -0.446 | -1.94 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMMT__1h` |
| IDX:INDY | PT. Indika Energy Tbk | 3130 | 28 | 32.1 | 0.64 | -0.304 | -0.191 | -3.40 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INDY__1h` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2880 | 51 | 27.5 | 0.49 | -0.469 | -0.699 | -8.98 | -9.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PKPK__1h` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 3126 | 23 | 39.1 | 0.49 | -0.455 | -0.516 | -4.19 | -6.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BTPS__1h` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 3129 | 40 | 37.5 | 0.76 | -0.199 | -0.427 | -3.22 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ERAA__1h` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1312 | 8 | 0.0 | 0.00 | -1.848 | -1.536 | -5.73 | -6.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DUTI__1h` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 932 | 10 | 20.0 | 0.06 | -0.872 | -0.206 | -3.44 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBMD__1h` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 3129 | 33 | 42.4 | 0.96 | -0.027 | -0.688 | -0.45 | -3.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DMAS__1h` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 1827 | 27 | 29.6 | 0.75 | -0.242 | -0.654 | -2.67 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BMAS__1h` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 3128 | 10 | 20.0 | 0.12 | -0.795 | 0.096 | -3.16 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BJBR__1h` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 2495 | 48 | 39.6 | 0.95 | -0.035 | -0.281 | -0.62 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NATO__1h` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 3128 | 19 | 26.3 | 0.21 | -0.550 | -0.528 | -4.09 | -4.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BJTM__1h` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 2062 | 10 | 50.0 | 1.06 | 0.044 | -0.876 | 0.17 | -1.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CLAY__1h` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2848 | 15 | 26.7 | 1.23 | 0.246 | -0.066 | 1.32 | -3.4 | 2/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RISE__1h` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 3124 | 11 | 27.3 | 0.37 | -0.566 | -0.097 | -2.48 | -2.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HEAL__1h` |
| IDX:ABMM | PT ABM Investama Tbk | 3121 | 7 | 28.6 | 0.53 | -0.357 | -0.622 | -0.99 | -1.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ABMM__1h` |
| IDX:ARTO | PT Bank Jago Tbk | 3128 | 24 | 29.2 | 0.54 | -0.403 | -0.623 | -3.81 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ARTO__1h` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 1463 | 10 | 20.0 | 0.34 | -0.695 | -0.362 | -2.73 | -3.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RLCO__1h` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1977 | 31 | 9.7 | 0.09 | -1.223 | -1.025 | -14.11 | -14.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INPP__1h` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2921 | 23 | 26.1 | 0.35 | -0.630 | -0.196 | -5.52 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SGRO__1h` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2442 | 29 | 37.9 | 0.78 | -0.201 | -0.219 | -2.27 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BOGA__1h` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2677 | 46 | 23.9 | 0.40 | -0.638 | -0.339 | -11.05 | -13.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SHIP__1h` |
| IDX:BKSL | PT Sentul City Tbk | 3023 | 25 | 24.0 | 0.47 | -0.490 | -0.518 | -4.80 | -6.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BKSL__1h` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 3119 | 39 | 15.4 | 0.15 | -0.924 | -0.785 | -13.42 | -13.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TLDN__1h` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 3126 | 15 | 20.0 | 0.22 | -1.232 | 0.081 | -7.21 | -7.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TCPI__1h` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2500 | 18 | 22.2 | 0.34 | -0.590 | -0.957 | -4.15 | -4.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-EPMT__1h` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 476 | 4 | 50.0 | 1.42 | 0.253 | 1.623 | 0.43 | -1.0 | 4/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TFCO__1h` |
| IDX:RMKE | PT RMK Energy Tbk | 2898 | 19 | 21.1 | 0.40 | -0.534 | -0.099 | -4.00 | -4.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RMKE__1h` |
| IDX:TMAS | PT Temas Tbk. | 3123 | 34 | 35.3 | 0.68 | -0.247 | -0.434 | -3.31 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TMAS__1h` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 3130 | 25 | 20.0 | 0.26 | -0.726 | -0.441 | -7.07 | -7.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBKP__1h` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 2817 | 41 | 22.0 | 0.40 | -0.568 | -0.199 | -8.99 | -9.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VICI__1h` |
| IDX:POLU | PT Golden Flower Tbk | 2129 | 16 | 12.5 | 0.21 | -0.869 | 0.141 | -5.23 | -5.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-POLU__1h` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 3132 | 19 | 31.6 | 0.36 | -0.660 | -0.426 | -4.93 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ACES__1h` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 3129 | 20 | 25.0 | 0.53 | -0.463 | -0.089 | -3.64 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HRTA__1h` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 3087 | 13 | 7.7 | 0.12 | -0.943 | -0.355 | -4.81 | -4.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MSIN__1h` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 2948 | 19 | 36.8 | 0.70 | -0.231 | -0.120 | -1.73 | -1.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RATU__1h` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1176 | 17 | 41.2 | 0.78 | -0.216 | -0.997 | -1.39 | -2.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-YULE__1h` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 3127 | 28 | 25.0 | 0.41 | -0.531 | -0.505 | -5.80 | -5.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CNMA__1h` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 2162 | 19 | 52.6 | 1.73 | 0.448 | -0.486 | 3.40 | -2.5 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-COIN__1h` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 3063 | 17 | 35.3 | 0.63 | -0.302 | -0.313 | -2.03 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BIPI__1h` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2427 | 49 | 16.3 | 0.20 | -0.882 | -0.472 | -15.86 | -16.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MTLA__1h` |
| IDX:PNLF | PT Panin Financial Tbk | 3125 | 12 | 66.7 | 2.52 | 0.446 | -0.257 | 2.15 | -1.2 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PNLF__1h` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2130 | 11 | 18.2 | 0.21 | -0.686 | -0.238 | -2.90 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UNIC__1h` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 3117 | 21 | 19.0 | 0.04 | -1.053 | -0.362 | -8.48 | -8.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MTDL__1h` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 3125 | 25 | 36.0 | 0.77 | -0.173 | -0.133 | -1.74 | -4.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMDR__1h` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2987 | 39 | 15.4 | 0.26 | -0.771 | -0.426 | -11.24 | -12.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MBSS__1h` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2522 | 28 | 14.3 | 0.16 | -0.874 | -0.116 | -9.30 | -9.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GMFI__1h` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 2292 | 29 | 13.8 | 0.16 | -0.999 | -0.686 | -10.99 | -12.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DMND__1h` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 2597 | 25 | 32.0 | 0.65 | -0.296 | -0.375 | -2.93 | -3.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FORE__1h` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 3128 | 25 | 20.0 | 0.35 | -0.623 | 0.129 | -6.05 | -6.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SSIA__1h` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 3094 | 21 | 19.0 | 0.34 | -0.644 | -0.141 | -5.27 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WIFI__1h` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 3014 | 32 | 15.6 | 0.24 | -0.800 | -0.420 | -9.76 | -10.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-APIC__1h` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 3099 | 29 | 41.4 | 0.75 | -0.212 | -0.356 | -2.41 | -3.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-OMED__1h` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 3123 | 3 | 33.3 | 0.08 | -0.767 | -0.390 | -0.91 | -1.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MPMX__1h` |
| IDX:SMRA | PT Summarecon Agung Tbk | 3127 | 30 | 43.3 | 0.75 | -0.204 | -0.425 | -2.48 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMRA__1h` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 3104 | 31 | 35.5 | 0.34 | -0.593 | -0.435 | -7.13 | -8.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PBID__1h` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2454 | 40 | 20.0 | 0.34 | -0.708 | -0.662 | -10.69 | -10.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BALI__1h` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2610 | 52 | 26.9 | 0.50 | -0.494 | -0.475 | -9.72 | -10.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ALDO__1h` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2896 | 41 | 19.5 | 0.33 | -0.660 | -0.266 | -10.25 | -10.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TRIM__1h` |
| IDX:CYBR | PT ITSEC Asia Tbk | 3126 | 19 | 21.1 | 0.30 | -0.702 | -0.023 | -5.21 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CYBR__1h` |
| IDX:ELSA | PT Elnusa Tbk | 3126 | 33 | 33.3 | 0.60 | -0.369 | -0.089 | -4.81 | -5.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ELSA__1h` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1442 | 20 | 25.0 | 0.28 | -0.748 | -0.200 | -5.79 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TGKA__1h` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 3111 | 16 | 0.0 | 0.00 | -1.211 | -0.551 | -7.44 | -7.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DRMA__1h` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 3125 | 29 | 24.1 | 0.42 | -0.511 | -0.382 | -5.76 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TUGU__1h` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 3012 | 18 | 16.7 | 0.19 | -0.953 | 0.039 | -6.68 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ANJT__1h` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 3123 | 27 | 44.4 | 1.13 | 0.098 | -0.139 | 1.00 | -3.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TOTL__1h` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 2948 | 28 | 32.1 | 0.66 | -0.285 | -0.177 | -3.16 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INET__1h` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 3107 | 25 | 20.0 | 0.26 | -0.673 | -0.505 | -6.55 | -7.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MAYA__1h` |
| IDX:SURE | PT Super Energy Tbk | 1990 | 28 | 17.9 | 0.30 | -0.946 | -0.659 | -10.01 | -11.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SURE__1h` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 3125 | 11 | 36.4 | 0.73 | -0.142 | -0.539 | -0.58 | -2.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GJTL__1h` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 1766 | 7 | 14.3 | 0.23 | -0.820 | -0.031 | -2.27 | -2.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UNSP__1h` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 1606 | 13 | 7.7 | 0.10 | -1.160 | -1.062 | -5.89 | -5.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BPII__1h` |
| IDX:DKFT | PT Central Omega Resources Tbk | 3127 | 37 | 18.9 | 0.25 | -0.750 | 0.012 | -10.53 | -11.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DKFT__1h` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2831 | 28 | 42.9 | 1.12 | 0.074 | -0.588 | 0.89 | -3.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CASS__1h` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 2105 | 26 | 23.1 | 0.38 | -0.600 | -0.360 | -6.09 | -6.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GGRP__1h` |
| IDX:WBSA | PT BSA Logistics Indonesia Tbk | 986 | 5 | 20.0 | 0.12 | -0.877 | -0.430 | -1.73 | -2.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WBSA__1h` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 3066 | 9 | 0.0 | 0.00 | -1.298 | -0.240 | -4.60 | -4.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ELPI__1h` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 3114 | 52 | 36.5 | 0.79 | -0.167 | -0.491 | -3.38 | -4.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HATM__1h` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 3129 | 25 | 32.0 | 0.65 | -0.295 | -0.284 | -2.94 | -4.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BULL__1h` |
| IDX:ARKO | PT Arkora Hydro Tbk | 2866 | 23 | 30.4 | 0.60 | -0.355 | -0.488 | -3.18 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ARKO__1h` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 3073 | 20 | 35.0 | 0.65 | -0.290 | -0.415 | -2.28 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SAME__1h` |
| IDX:LPPF | PT MDS Retailing Tbk | 3126 | 3 | 66.7 | 1.80 | 0.332 | -0.699 | 0.39 | -0.6 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LPPF__1h` |
| IDX:BIRD | PT Blue Bird Tbk | 3125 | 4 | 50.0 | 12.34 | 0.801 | -0.420 | 1.28 | -0.2 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BIRD__1h` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 2605 | 4 | 25.0 | 0.20 | -0.743 | -0.364 | -1.18 | -1.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MKAP__1h` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 3120 | 40 | 27.5 | 0.48 | -0.459 | -0.150 | -7.08 | -7.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMIL__1h` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 3124 | 21 | 19.0 | 0.15 | -0.790 | -0.809 | -6.43 | -6.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ARNA__1h` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 3111 | 11 | 36.4 | 0.83 | -0.100 | -0.404 | -0.44 | -2.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MSTI__1h` |
| IDX:ARGO | PT Argo Pantes Tbk | 2357 | 31 | 29.0 | 0.48 | -0.540 | -0.478 | -6.47 | -7.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ARGO__1h` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1039 | 1 | 0.0 | 0.00 | -0.446 | -0.454 | -0.18 | -0.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MASB__1h` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 3125 | 25 | 36.0 | 0.73 | -0.220 | -0.429 | -2.22 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MARK__1h` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 3029 | 22 | 22.7 | 0.39 | -0.515 | -0.833 | -4.47 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PALM__1h` |
| IDX:PSGO | PT Palma Serasih Tbk | 3030 | 22 | 4.5 | 0.05 | -1.090 | -0.583 | -9.17 | -9.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PSGO__1h` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 3059 | 45 | 28.9 | 0.58 | -0.370 | -0.537 | -6.48 | -7.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BEEF__1h` |
| IDX:ASGR | PT Astra Graphia Tbk | 3111 | 28 | 32.1 | 0.72 | -0.230 | -0.360 | -2.57 | -5.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASGR__1h` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 3029 | 19 | 21.1 | 0.15 | -0.891 | -0.424 | -6.58 | -6.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JTPE__1h` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 3076 | 29 | 17.2 | 0.22 | -0.888 | -0.702 | -9.85 | -10.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AMAR__1h` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 3116 | 36 | 16.7 | 0.28 | -0.740 | -0.293 | -10.11 | -10.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DAAZ__1h` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 2537 | 38 | 21.1 | 0.35 | -0.734 | -1.053 | -10.58 | -12.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CBUT__1h` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 3121 | 18 | 22.2 | 0.23 | -0.798 | -0.138 | -5.60 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TBLA__1h` |
| IDX:LPLI | PT Star Pacific Tbk | 2660 | 20 | 10.0 | 0.24 | -0.883 | -0.690 | -6.85 | -7.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LPLI__1h` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 3002 | 35 | 42.9 | 0.64 | -0.320 | -0.506 | -4.41 | -6.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KEJU__1h` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 3059 | 27 | 25.9 | 0.42 | -0.545 | -0.328 | -5.75 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KRAS__1h` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 3129 | 23 | 21.7 | 0.27 | -0.696 | -0.010 | -6.20 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WIIM__1h` |
| IDX:FILM | PT.MD Entertainment Tbk | 2876 | 11 | 36.4 | 0.79 | -0.160 | -0.319 | -0.73 | -2.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FILM__1h` |
| IDX:JECX | PT Nitrasanata Dharma | 653 | 1 | 0.0 | 0.00 | -7.046 | -0.328 | -2.79 | -2.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JECX__1h` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 3107 | 19 | 15.8 | 0.29 | -0.747 | -0.375 | -5.57 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KPIG__1h` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 764 | 3 | 33.3 | 0.92 | -0.049 | -1.534 | -0.06 | -0.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ABDA__1h` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 3107 | 40 | 17.5 | 0.30 | -0.743 | -0.429 | -11.24 | -11.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LPKR__1h` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 3088 | 22 | 31.8 | 0.64 | -0.253 | -0.680 | -2.23 | -3.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NOBU__1h` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 3106 | 23 | 21.7 | 0.40 | -0.560 | -0.137 | -5.03 | -5.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KEEN__1h` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 3088 | 27 | 25.9 | 0.47 | -0.549 | -0.708 | -5.73 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PRDA__1h` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2507 | 28 | 10.7 | 0.17 | -1.086 | -0.711 | -11.50 | -11.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JSPT__1h` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 3095 | 25 | 36.0 | 0.78 | -0.170 | -0.297 | -1.72 | -2.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TOBA__1h` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 827 | 8 | 0.0 | 0.00 | -1.623 | -0.825 | -5.06 | -5.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ROCK__1h` |
| IDX:NIRO | PT City Retail Developments Tbk | 2318 | 35 | 25.7 | 0.54 | -0.430 | -0.435 | -5.85 | -6.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NIRO__1h` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2291 | 25 | 24.0 | 0.42 | -0.599 | -0.592 | -5.80 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DAYA__1h` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 3087 | 21 | 19.0 | 0.26 | -0.708 | -0.301 | -5.80 | -5.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ISSP__1h` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 3105 | 22 | 27.3 | 0.55 | -0.389 | -0.479 | -3.38 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AGRO__1h` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 3043 | 24 | 33.3 | 0.47 | -0.454 | -0.510 | -4.22 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IMAS__1h` |
| IDX:SOCI | PT Soechi Lines Tbk | 3037 | 35 | 40.0 | 0.95 | -0.030 | -0.193 | -0.50 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SOCI__1h` |
| IDX:MDLA | PT Medela Potentia Tbk | 2558 | 24 | 20.8 | 0.26 | -0.590 | -0.413 | -5.52 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MDLA__1h` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 2877 | 24 | 20.8 | 0.44 | -0.563 | -0.565 | -5.34 | -7.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SAMF__1h` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 2582 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SFAN__1h` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 2183 | 18 | 27.8 | 0.65 | -0.378 | -0.500 | -2.64 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PNGO__1h` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 3098 | 2 | 50.0 | 0.95 | -0.027 | -0.946 | -0.03 | -0.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HEXA__1h` |
| IDX:ARII | PT Atlas Resources Tbk | 2882 | 54 | 25.9 | 0.44 | -0.539 | -0.606 | -11.07 | -11.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ARII__1h` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 3088 | 32 | 18.8 | 0.29 | -0.701 | -0.735 | -8.65 | -8.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AGRS__1h` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 3014 | 37 | 21.6 | 0.38 | -0.609 | -0.266 | -8.63 | -8.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BWPT__1h` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 3079 | 14 | 28.6 | 0.28 | -0.397 | -0.579 | -2.19 | -2.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TOTO__1h` |
| IDX:UANG | PT Pakuan Tbk | 2753 | 37 | 27.0 | 0.52 | -0.438 | -0.625 | -6.26 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UANG__1h` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2494 | 28 | 17.9 | 0.29 | -0.848 | -0.612 | -9.04 | -9.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PORT__1h` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2653 | 28 | 28.6 | 0.57 | -0.381 | -0.116 | -4.23 | -5.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IATA__1h` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2274 | 20 | 45.0 | 1.14 | 0.099 | -0.894 | 0.77 | -2.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MDIA__1h` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2967 | 35 | 22.9 | 0.45 | -0.524 | -0.492 | -7.05 | -7.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BNBA__1h` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2557 | 37 | 32.4 | 0.66 | -0.286 | -0.632 | -4.17 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PSKT__1h` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1441 | 8 | 25.0 | 0.25 | -1.282 | -0.732 | -4.12 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MAPB__1h` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 3096 | 9 | 55.6 | 1.41 | 0.189 | -0.269 | 0.68 | -1.8 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ROTI__1h` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 3047 | 36 | 22.2 | 0.35 | -0.626 | -0.443 | -8.65 | -9.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INPC__1h` |
| IDX:PNIN | PT Paninvest Tbk | 3057 | 14 | 42.9 | 0.34 | -0.472 | -0.560 | -2.61 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PNIN__1h` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 3102 | 26 | 30.8 | 0.61 | -0.332 | -0.403 | -3.42 | -4.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBYB__1h` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2916 | 33 | 24.2 | 0.43 | -0.540 | -0.419 | -6.88 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CENT__1h` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2898 | 22 | 9.1 | 0.08 | -0.916 | -0.609 | -7.78 | -7.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SDRA__1h` |
| IDX:MGRO | PT Mahkota Group Tbk | 2869 | 36 | 25.0 | 0.31 | -0.596 | -0.786 | -8.26 | -8.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MGRO__1h` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 3082 | 32 | 25.0 | 0.42 | -0.543 | -0.567 | -6.76 | -7.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GOLF__1h` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 3099 | 24 | 16.7 | 0.21 | -0.950 | -0.425 | -8.74 | -9.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BANK__1h` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2996 | 33 | 15.2 | 0.22 | -0.799 | -0.549 | -10.04 | -10.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MBAP__1h` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 2754 | 41 | 22.0 | 0.39 | -0.639 | -0.626 | -9.93 | -10.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BESS__1h` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 3102 | 4 | 25.0 | 0.28 | -0.381 | -0.049 | -0.61 | -1.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RALS__1h` |
| IDX:NICL | PT PAM Mineral Tbk | 3044 | 12 | 25.0 | 0.46 | -0.499 | -0.087 | -2.39 | -3.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NICL__1h` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 3100 | 43 | 23.3 | 0.32 | -0.663 | -0.480 | -10.84 | -11.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WINS__1h` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 3112 | 21 | 23.8 | 0.44 | -0.543 | -0.620 | -4.52 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KIJA__1h` |
| IDX:LINK | PT Link Net Tbk | 2332 | 46 | 21.7 | 0.36 | -0.709 | -0.814 | -12.36 | -12.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LINK__1h` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1748 | 18 | 11.1 | 0.18 | -0.886 | -0.554 | -6.19 | -6.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FISH__1h` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 356 | 0 |  |  |  | -0.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BLTZ__1h` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 3000 | 27 | 25.9 | 0.49 | -0.472 | -0.272 | -4.97 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SKRN__1h` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 3095 | 29 | 27.6 | 0.26 | -0.580 | -0.560 | -6.54 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MCOR__1h` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2525 | 18 | 27.8 | 0.52 | -0.601 | -0.586 | -4.28 | -5.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ALKA__1h` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 940 | 19 | 15.8 | 0.27 | -0.832 | 0.032 | -6.09 | -6.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-OMRE__1h` |
| IDX:MYOH | PT Samindo Resources Tbk | 2552 | 30 | 26.7 | 0.41 | -0.559 | -0.167 | -6.45 | -6.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MYOH__1h` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1937 | 30 | 40.0 | 1.03 | 0.023 | -0.849 | 0.23 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BCIC__1h` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 3032 | 26 | 23.1 | 0.47 | -0.518 | -0.690 | -5.32 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LPCK__1h` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2971 | 26 | 34.6 | 0.72 | -0.227 | -0.698 | -2.40 | -3.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FPNI__1h` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2528 | 22 | 18.2 | 0.31 | -0.779 | -0.786 | -6.62 | -7.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BUKK__1h` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2674 | 29 | 20.7 | 0.23 | -0.751 | -0.344 | -8.36 | -9.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SCCO__1h` |
| IDX:VICO | PT Victoria Investama Tbk | 2870 | 45 | 26.7 | 0.47 | -0.549 | -0.436 | -9.49 | -10.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VICO__1h` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 3103 | 26 | 19.2 | 0.12 | -0.781 | -0.393 | -7.83 | -8.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MAHA__1h` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 3026 | 46 | 41.3 | 0.72 | -0.201 | -0.237 | -3.69 | -7.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AYAM__1h` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1449 | 12 | 16.7 | 0.18 | -0.779 | -0.812 | -3.64 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BRAM__1h` |
| IDX:EURO | PT Estee Gold Feet Tbk | 2808 | 32 | 34.4 | 0.74 | -0.216 | -0.643 | -2.72 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-EURO__1h` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 3072 | 19 | 21.1 | 0.29 | -0.628 | -0.282 | -4.68 | -5.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CPRO__1h` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 2891 | 34 | 29.4 | 0.55 | -0.377 | -0.488 | -5.03 | -5.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MSJA__1h` |
| IDX:BGTG | PT Bank Ganesha Tbk | 3096 | 18 | 22.2 | 0.31 | -0.666 | -0.419 | -4.72 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BGTG__1h` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 3104 | 14 | 7.1 | 0.11 | -1.033 | -0.372 | -5.61 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-APLN__1h` |
| IDX:KAEF | PT Kimia Farma Tbk | 3040 | 24 | 20.8 | 0.37 | -0.594 | -0.287 | -5.58 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KAEF__1h` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2809 | 40 | 27.5 | 0.51 | -0.504 | -0.766 | -7.31 | -10.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMDM__1h` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2655 | 16 | 12.5 | 0.08 | -0.972 | -0.704 | -6.03 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AMAG__1h` |
| IDX:KINO | PT Kino Indonesia Tbk | 2365 | 41 | 26.8 | 0.43 | -0.558 | -0.591 | -9.06 | -10.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KINO__1h` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 3104 | 25 | 32.0 | 0.54 | -0.401 | -0.573 | -3.96 | -5.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASRI__1h` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 3103 | 8 | 37.5 | 0.48 | -0.538 | -0.276 | -1.70 | -2.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IPCC__1h` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 3104 | 20 | 15.0 | 0.17 | -0.866 | -0.426 | -6.70 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASSA__1h` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2447 | 13 | 23.1 | 0.23 | -0.591 | -0.192 | -3.05 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BOLT__1h` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 3026 | 32 | 28.1 | 0.41 | -0.611 | -0.133 | -7.57 | -8.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PBSA__1h` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 2915 | 25 | 16.0 | 0.26 | -0.798 | -0.476 | -7.71 | -8.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IFII__1h` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2629 | 4 | 50.0 | 0.29 | -0.215 | -0.615 | -0.35 | -1.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DVLA__1h` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2683 | 24 | 29.2 | 0.38 | -0.591 | -0.503 | -5.32 | -6.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KMTR__1h` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 3041 | 22 | 22.7 | 0.47 | -0.445 | -0.591 | -3.84 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BACA__1h` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 2948 | 19 | 52.6 | 1.37 | 0.210 | -0.261 | 1.57 | -1.3 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DGWG__1h` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 3007 | 33 | 42.4 | 0.70 | -0.297 | -0.239 | -3.89 | -6.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TEBE__1h` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2270 | 27 | 14.8 | 0.22 | -0.929 | -0.592 | -9.61 | -10.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LPGI__1h` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 3082 | 40 | 37.5 | 1.10 | 0.085 | -0.546 | 1.27 | -5.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JAWA__1h` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 2633 | 27 | 14.8 | 0.34 | -0.701 | -0.648 | -7.32 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CBRE__1h` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 3089 | 36 | 33.3 | 0.71 | -0.231 | -0.042 | -3.32 | -4.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DNAR__1h` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 3009 | 35 | 8.6 | 0.07 | -1.067 | -0.655 | -13.93 | -13.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MMLP__1h` |
| IDX:BMHS | PT Bundamedik Tbk | 3057 | 29 | 20.7 | 0.30 | -0.655 | -0.697 | -7.37 | -8.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BMHS__1h` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2952 | 32 | 31.2 | 0.54 | -0.379 | -0.753 | -4.71 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PSSI__1h` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 2914 | 39 | 33.3 | 0.73 | -0.216 | -0.228 | -3.39 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DOOH__1h` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 3089 | 47 | 25.5 | 0.44 | -0.589 | -0.690 | -10.56 | -10.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BLES__1h` |
| IDX:BISI | PT BISI International Tbk | 3026 | 19 | 26.3 | 0.45 | -0.448 | -0.585 | -3.38 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BISI__1h` |
| IDX:VISI | PT Satu Visi Putra Tbk | 2986 | 44 | 20.5 | 0.34 | -0.668 | -0.215 | -11.09 | -12.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VISI__1h` |
| IDX:MTMH | PT Murni Sadar Tbk | 2443 | 34 | 23.5 | 0.39 | -0.726 | -0.658 | -9.44 | -10.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MTMH__1h` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1700 | 4 | 25.0 | 0.01 | -0.926 | -0.925 | -1.47 | -2.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CTBN__1h` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 3086 | 15 | 20.0 | 0.10 | -0.736 | -0.511 | -4.33 | -4.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SPTO__1h` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2600 | 43 | 23.3 | 0.37 | -0.713 | -0.510 | -11.46 | -11.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INDR__1h` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 2681 | 31 | 35.5 | 0.66 | -0.278 | -0.460 | -3.43 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PMJS__1h` |
| IDX:NICK | PT Charnic Capital Tbk | 1939 | 21 | 28.6 | 0.53 | -0.433 | -0.750 | -3.61 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NICK__1h` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 3053 | 18 | 16.7 | 0.30 | -0.653 | -0.829 | -4.65 | -5.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UCID__1h` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 2990 | 37 | 35.1 | 0.66 | -0.310 | -0.369 | -4.59 | -6.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MMIX__1h` |
| IDX:IFSH | PT Ifishdeco Tbk | 2282 | 6 | 16.7 | 0.18 | -1.352 | -0.566 | -3.17 | -3.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IFSH__1h` |
| IDX:MERK | PT Merck Tbk | 2573 | 12 | 8.3 | 0.09 | -1.047 | -0.692 | -4.88 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MERK__1h` |
| IDX:VOKS | PT Voksel Electric Tbk | 2855 | 32 | 18.8 | 0.44 | -0.561 | -0.420 | -7.02 | -10.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VOKS__1h` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 3090 | 38 | 23.7 | 0.67 | -0.301 | -0.379 | -4.59 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IMJS__1h` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 3102 | 32 | 25.0 | 0.33 | -0.717 | -0.327 | -8.84 | -9.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ERAL__1h` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 2965 | 25 | 36.0 | 0.63 | -0.274 | -0.673 | -2.75 | -5.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SUNI__1h` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 3107 | 35 | 28.6 | 0.36 | -0.594 | -0.196 | -8.02 | -8.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KKGI__1h` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 3066 | 39 | 15.4 | 0.20 | -0.816 | -0.485 | -12.01 | -12.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BKSW__1h` |
| IDX:KETR | PT Ketrosden Triasmitra | 3037 | 47 | 31.9 | 0.65 | -0.301 | -0.403 | -5.50 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KETR__1h` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 877 | 7 | 28.6 | 0.56 | -0.392 | -0.040 | -1.09 | -2.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HUMI__1h` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 3076 | 33 | 21.2 | 0.46 | -0.545 | -0.305 | -7.01 | -7.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NICE__1h` |
| IDX:PYFA | PT Pyridam Farma Tbk | 3024 | 34 | 20.6 | 0.36 | -0.654 | -0.367 | -8.54 | -9.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PYFA__1h` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2779 | 22 | 13.6 | 0.22 | -0.839 | -0.159 | -7.14 | -7.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MINA__1h` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2709 | 30 | 20.0 | 0.47 | -0.542 | -0.841 | -6.42 | -7.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SONA__1h` |
| IDX:INDS | PT Indospring Tbk | 2938 | 33 | 18.2 | 0.25 | -0.735 | -0.209 | -9.28 | -10.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INDS__1h` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2397 | 43 | 18.6 | 0.22 | -0.945 | -0.792 | -15.03 | -16.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FMII__1h` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2470 | 27 | 22.2 | 0.32 | -0.665 | -0.514 | -6.97 | -7.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CSAP__1h` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2275 | 16 | 37.5 | 0.96 | -0.058 | 0.927 | -0.20 | -1.6 | 2/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BHIT__1h` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2185 | 20 | 15.0 | 0.24 | -0.856 | -0.337 | -6.60 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AMFG__1h` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2276 | 17 | 5.9 | 0.08 | -1.221 | -1.486 | -8.07 | -8.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BEKS__1h` |
| IDX:TRST | PT Trias Sentosa Tbk | 1888 | 33 | 12.1 | 0.25 | -0.762 | -0.949 | -9.57 | -10.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TRST__1h` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2988 | 13 | 7.7 | 0.17 | -0.652 | -0.495 | -3.35 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PNBS__1h` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2929 | 13 | 61.5 | 1.57 | 0.330 | -0.628 | 1.70 | -1.4 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DWGL__1h` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2730 | 0 |  |  |  | -0.276 | 0.00 | 0.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DLTA__1h` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 2622 | 20 | 25.0 | 1.60 | 0.776 | -0.460 | 5.58 | -5.0 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AGAR__1h` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 2928 | 40 | 17.5 | 0.19 | -0.826 | -0.696 | -12.44 | -13.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MKTR__1h` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2953 | 41 | 14.6 | 0.23 | -0.919 | -0.768 | -14.06 | -14.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FAST__1h` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 2962 | 31 | 19.4 | 0.32 | -0.646 | -0.432 | -7.68 | -8.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CSRA__1h` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 2848 | 31 | 22.6 | 0.37 | -0.616 | -0.605 | -7.33 | -7.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DEPO__1h` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1796 | 25 | 36.0 | 1.20 | 0.200 | -0.534 | 1.88 | -4.4 | 2/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RONY__1h` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 3101 | 12 | 33.3 | 0.31 | -0.878 | -0.377 | -4.12 | -5.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CFIN__1h` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 3083 | 14 | 14.3 | 0.25 | -0.603 | -0.435 | -3.33 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IPCM__1h` |
| IDX:BVIC | PT Bank Victoria International Tbk | 3088 | 32 | 21.9 | 0.36 | -0.585 | -0.256 | -7.24 | -8.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BVIC__1h` |
| IDX:ACST | PT Acset Indonusa Tbk | 2635 | 1 | 0.0 | 0.00 | -0.300 | -0.684 | -0.12 | -0.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ACST__1h` |
| IDX:NEST | PT Esta Indonesia Tbk | 3087 | 39 | 33.3 | 0.61 | -0.378 | -0.366 | -5.76 | -7.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NEST__1h` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2900 | 23 | 30.4 | 0.56 | -0.370 | -0.951 | -3.34 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KBLI__1h` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1397 | 25 | 28.0 | 0.55 | -0.417 | -0.439 | -3.97 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-POLI__1h` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 3046 | 41 | 36.6 | 0.73 | -0.214 | -0.584 | -3.54 | -4.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CARS__1h` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2619 | 8 | 12.5 | 0.32 | -0.456 | -0.681 | -1.46 | -2.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CEKA__1h` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2193 | 16 | 18.8 | 0.28 | -0.842 | -0.207 | -5.30 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-STAR__1h` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2690 | 28 | 21.4 | 0.35 | -0.580 | -0.067 | -6.37 | -6.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HERO__1h` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 3102 | 29 | 24.1 | 0.35 | -0.574 | -0.499 | -6.54 | -7.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JKON__1h` |
| IDX:LTLS | PT Lautan Luas Tbk | 2644 | 32 | 28.1 | 0.37 | -0.599 | 0.034 | -7.40 | -8.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LTLS__1h` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 3105 | 17 | 23.5 | 0.34 | -0.601 | -0.448 | -4.02 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MAIN__1h` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 3102 | 23 | 39.1 | 1.02 | 0.019 | -0.484 | 0.14 | -2.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMBR__1h` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 3062 | 40 | 37.5 | 0.78 | -0.186 | -0.429 | -2.96 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PTSN__1h` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 2538 | 32 | 34.4 | 0.71 | -0.233 | -0.568 | -3.02 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASLI__1h` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 2458 | 31 | 22.6 | 0.39 | -0.606 | -0.329 | -7.26 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IRSX__1h` |
| IDX:DATA | PT Remala Abadi Tbk | 2971 | 18 | 27.8 | 0.54 | -0.416 | -0.140 | -2.94 | -4.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DATA__1h` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 2644 | 30 | 13.3 | 0.21 | -0.887 | -0.732 | -10.17 | -10.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TRGU__1h` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 1651 | 25 | 28.0 | 0.49 | -0.532 | -1.073 | -5.18 | -7.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SIPD__1h` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 2938 | 17 | 23.5 | 0.57 | -0.438 | -0.410 | -2.91 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NETV__1h` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2613 | 27 | 25.9 | 0.42 | -0.583 | -0.134 | -6.04 | -6.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NFCX__1h` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2853 | 37 | 21.6 | 0.40 | -0.574 | -0.493 | -8.17 | -9.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GSMF__1h` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2882 | 37 | 13.5 | 0.23 | -0.907 | -0.491 | -12.57 | -12.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ATIC__1h` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2776 | 4 | 0.0 | 0.00 | -1.126 | -0.034 | -1.79 | -1.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MLIA__1h` |
| IDX:PANS | PT Panin Sekuritas Tbk | 3036 | 5 | 20.0 | 0.57 | -0.261 | -0.486 | -0.53 | -1.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PANS__1h` |
| IDX:DILD | PT Intiland Development Tbk | 3103 | 24 | 41.7 | 0.65 | -0.255 | -0.575 | -2.43 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DILD__1h` |
| IDX:GTSI | PT GTS Internasional Tbk | 2704 | 21 | 23.8 | 0.45 | -0.521 | -0.680 | -4.33 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GTSI__1h` |
| IDX:RANS | PT Rans Entertainmen Indonesia Tbk | 632 | 0 |  |  |  | 1.743 | 0.00 | 0.0 | 2/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RANS__1h` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 1905 | 26 | 26.9 | 0.39 | -0.713 | -0.994 | -7.40 | -8.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BKDP__1h` |
| IDX:SKLT | PT Sekar Laut Tbk | 2865 | 22 | 27.3 | 0.36 | -0.563 | -0.699 | -4.85 | -5.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SKLT__1h` |
| IDX:BMTR | PT Global Mediacom Tbk | 3104 | 21 | 28.6 | 0.41 | -0.526 | -0.611 | -4.33 | -6.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BMTR__1h` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 2185 | 13 | 38.5 | 0.67 | -0.231 | -0.617 | -1.20 | -2.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BLOG__1h` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 3075 | 29 | 17.2 | 0.29 | -0.732 | -0.274 | -8.19 | -9.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-OASA__1h` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 2752 | 20 | 30.0 | 0.59 | -0.360 | -0.607 | -2.85 | -2.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-COCO__1h` |
| IDX:ARTA | PT Arthavest Tbk | 1863 | 16 | 12.5 | 0.63 | -0.479 | -1.456 | -3.17 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ARTA__1h` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 2164 | 28 | 25.0 | 0.59 | -0.360 | -0.874 | -3.96 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PSAT__1h` |
| IDX:EKAD | PT Ekadharma International Tbk | 2958 | 23 | 13.0 | 0.22 | -0.756 | -0.646 | -6.73 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-EKAD__1h` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2936 | 24 | 29.2 | 0.65 | -0.299 | 0.039 | -2.84 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NRCA__1h` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 3037 | 10 | 20.0 | 0.35 | -0.662 | -0.470 | -2.63 | -2.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BABP__1h` |
| IDX:TPMA | PT Trans Power Marine Tbk | 3104 | 5 | 20.0 | 0.41 | -0.506 | -0.527 | -1.01 | -1.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TPMA__1h` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2848 | 36 | 36.1 | 0.79 | -0.164 | -0.653 | -2.34 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GWSA__1h` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 1997 | 23 | 13.0 | 0.20 | -0.919 | -0.562 | -8.12 | -9.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TIFA__1h` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1640 | 12 | 25.0 | 0.47 | -0.492 | -0.410 | -2.37 | -3.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SQMI__1h` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1849 | 12 | 16.7 | 0.28 | -0.850 | -0.460 | -4.00 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TCID__1h` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2972 | 27 | 25.9 | 0.49 | -0.484 | -0.113 | -5.06 | -8.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ITMA__1h` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 3104 | 15 | 40.0 | 0.90 | -0.069 | -0.522 | -0.45 | -2.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MNCN__1h` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 3103 | 46 | 23.9 | 0.41 | -0.545 | -0.537 | -9.60 | -10.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BEST__1h` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 913 | 16 | 50.0 | 0.98 | -0.022 | -0.378 | -0.12 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RSGK__1h` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 3094 | 18 | 11.1 | 0.17 | -0.936 | -0.517 | -6.53 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WOOD__1h` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2825 | 45 | 11.1 | 0.19 | -0.887 | -0.966 | -14.75 | -14.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WOMF__1h` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 2685 | 33 | 36.4 | 0.76 | -0.187 | -0.410 | -2.48 | -3.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MINE__1h` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 3009 | 54 | 25.9 | 0.74 | -0.230 | -0.531 | -5.05 | -7.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PDPP__1h` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 2804 | 33 | 21.2 | 0.38 | -0.618 | -0.230 | -7.87 | -8.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-STRK__1h` |
| IDX:BBLD | PT Buana Finance Tbk | 1875 | 20 | 60.0 | 1.86 | 0.494 | -0.832 | 4.21 | -1.7 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBLD__1h` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2706 | 18 | 22.2 | 0.46 | -0.417 | -0.563 | -2.99 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BUDI__1h` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 2902 | 27 | 14.8 | 0.08 | -0.847 | -0.861 | -8.74 | -9.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BUAH__1h` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 3104 | 24 | 33.3 | 0.57 | -0.361 | -0.542 | -3.42 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DOID__1h` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 2941 | 22 | 22.7 | 0.40 | -0.567 | -0.505 | -4.89 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TRIN__1h` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 2985 | 27 | 44.4 | 1.11 | 0.083 | -0.570 | 0.85 | -2.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GRIA__1h` |
| IDX:PTPW | PT Pratama Widya Tbk | 1436 | 6 | 16.7 | 0.28 | -0.754 |  | -1.79 | -1.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PTPW__1h` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 2261 | 57 | 29.8 | 0.49 | -0.632 | -0.433 | -13.06 | -13.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LFLO__1h` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 3077 | 30 | 16.7 | 0.24 | -0.784 | -0.512 | -9.01 | -9.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DMMX__1h` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 3070 | 32 | 15.6 | 0.28 | -0.706 | -0.648 | -8.66 | -9.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BSBK__1h` |
| IDX:TALF | PT Tunas Alfin Tbk | 2556 | 14 | 7.1 | 0.10 | -1.097 | -0.725 | -6.02 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TALF__1h` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 939 | 20 | 35.0 | 0.79 | -0.203 | -0.282 | -1.49 | -4.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PPRO__1h` |
| IDX:MLPL | PT Multipolar Tbk | 3099 | 29 | 24.1 | 0.40 | -0.574 | -0.237 | -6.45 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MLPL__1h` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 3068 | 35 | 8.6 | 0.11 | -1.167 | -0.215 | -15.24 | -15.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RAAM__1h` |
| IDX:HGII | PT Hero Global Investment Tbk | 2937 | 43 | 18.6 | 0.33 | -0.702 | -0.516 | -11.48 | -11.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HGII__1h` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 3051 | 46 | 21.7 | 0.34 | -0.656 | -0.324 | -11.44 | -11.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DGIK__1h` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2419 | 13 | 23.1 | 0.33 | -0.652 | -0.469 | -3.36 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GHON__1h` |
| IDX:BACH | PT Bach Multi Global Tbk. | 646 | 2 | 50.0 | 1.41 | 0.249 |  | 0.20 | -0.6 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BACH__1h` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1857 | 25 | 40.0 | 0.87 | -0.121 | -0.825 | -1.11 | -2.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RELI__1h` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2777 | 5 | 20.0 | 0.15 | -0.892 | -0.657 | -1.76 | -1.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MPPA__1h` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 3090 | 41 | 26.8 | 0.43 | -0.553 | -0.424 | -8.73 | -10.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AXIO__1h` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2275 | 7 | 0.0 | 0.00 | -1.399 | -1.034 | -3.85 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ELTY__1h` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2268 | 23 | 21.7 | 0.37 | -0.705 | -0.270 | -6.22 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TAMU__1h` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 2819 | 41 | 39.0 | 0.87 | -0.099 | -0.398 | -1.66 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BLUE__1h` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2304 | 40 | 27.5 | 0.53 | -0.427 | -0.810 | -6.64 | -9.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MGNA__1h` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 2973 | 30 | 23.3 | 0.32 | -0.734 | -0.306 | -8.48 | -10.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BOLA__1h` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 3009 | 13 | 15.4 | 0.28 | -0.711 | -0.343 | -3.60 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BCAP__1h` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2818 | 22 | 13.6 | 0.20 | -0.927 | -0.419 | -7.84 | -8.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SKBM__1h` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2921 | 30 | 33.3 | 1.05 | 0.051 | -0.227 | 0.50 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GDST__1h` |
| IDX:GULA | PT Aman Agrindo Tbk | 3081 | 47 | 36.2 | 0.76 | -0.191 | -0.541 | -3.59 | -8.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GULA__1h` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2521 | 25 | 20.0 | 0.28 | -0.784 | -0.738 | -7.56 | -7.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TBMS__1h` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 3095 | 19 | 5.3 | 0.08 | -1.020 | -0.398 | -7.50 | -7.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CAMP__1h` |
| IDX:SPMA | PT Suparma Tbk | 2988 | 29 | 24.1 | 0.48 | -0.499 | -0.808 | -5.73 | -5.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SPMA__1h` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 2232 | 27 | 25.9 | 0.61 | -0.400 | -0.503 | -4.15 | -7.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PGJO__1h` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2431 | 41 | 26.8 | 0.49 | -0.511 | 0.750 | -8.02 | -8.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RANC__1h` |
| IDX:MITI | PT Mitra Investindo Tbk | 3054 | 35 | 14.3 | 0.31 | -0.743 | -0.352 | -9.97 | -10.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MITI__1h` |
| IDX:FUTR | PT Futura Energi Global Tbk | 2923 | 33 | 30.3 | 0.60 | -0.347 | 0.057 | -4.51 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FUTR__1h` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 2775 | 44 | 27.3 | 0.53 | -0.487 | -0.344 | -8.03 | -10.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KSIX__1h` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 3073 | 25 | 24.0 | 0.47 | -0.471 | -0.905 | -4.61 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JIHD__1h` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2219 | 19 | 10.5 | 0.11 | -1.296 | -0.510 | -9.32 | -10.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BLTA__1h` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2114 | 9 | 22.2 | 0.64 | -0.389 | -1.112 | -1.29 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GMTD__1h` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2966 | 39 | 33.3 | 0.68 | -0.270 | -0.577 | -4.19 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MOLI__1h` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2949 | 25 | 40.0 | 1.07 | 0.052 | -0.606 | 0.47 | -2.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ADMG__1h` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 2884 | 22 | 40.9 | 1.01 | 0.009 | -0.310 | 0.06 | -2.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AMOR__1h` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 2276 | 14 | 21.4 | 0.31 | -0.846 | -0.652 | -4.60 | -4.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IPTV__1h` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 2978 | 46 | 19.6 | 0.37 | -0.661 | -0.418 | -11.46 | -12.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AMAN__1h` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2073 | 26 | 11.5 | 0.12 | -1.059 | -0.782 | -10.40 | -10.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KDSI__1h` |
| IDX:EMMI | PT Esa Medika Mandiri Tbk | 646 | 6 | 16.7 | 0.41 | -0.431 | -0.998 | -1.02 | -1.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-EMMI__1h` |
| IDX:PPRE | PT PP Presisi Tbk | 3080 | 22 | 36.4 | 1.17 | 0.123 | -0.659 | 1.05 | -2.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PPRE__1h` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2420 | 25 | 24.0 | 0.39 | -0.759 | -0.762 | -7.25 | -7.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MTWI__1h` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 2571 | 33 | 33.3 | 1.01 | 0.024 | -0.664 | 0.08 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-URBN__1h` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2433 | 24 | 20.8 | 0.37 | -0.623 | -1.302 | -5.85 | -6.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JGLE__1h` |
| IDX:BRNA | PT Berlina Tbk | 1964 | 27 | 18.5 | 0.33 | -0.662 | -0.818 | -6.89 | -8.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BRNA__1h` |
| IDX:GZCO | PT Gozco Plantations Tbk | 3103 | 25 | 20.0 | 0.34 | -0.668 | -0.399 | -6.49 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GZCO__1h` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2654 | 33 | 33.3 | 0.60 | -0.315 | -0.615 | -4.13 | -6.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IPOL__1h` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2826 | 11 | 36.4 | 0.69 | -0.235 | -0.480 | -1.02 | -1.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PJAA__1h` |
| IDX:KOTA | PT DMS Propertindo Tbk | 2537 | 41 | 19.5 | 0.33 | -0.679 | -0.540 | -10.58 | -10.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KOTA__1h` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 903 | 11 | 18.2 | 0.36 | -0.601 | 0.003 | -2.60 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WMPP__1h` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 2455 | 31 | 19.4 | 0.28 | -0.874 | -0.525 | -10.39 | -10.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SOTS__1h` |
| IDX:CITY | PT Natura City Developments Tbk | 3016 | 30 | 33.3 | 0.66 | -0.281 | -0.369 | -3.36 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CITY__1h` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 3037 | 45 | 42.2 | 0.83 | -0.136 | -0.382 | -2.56 | -4.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RSCH__1h` |
| IDX:MPXL | PT MPX Logistics International Tbk | 3080 | 49 | 26.5 | 0.44 | -0.570 | -0.339 | -10.65 | -11.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MPXL__1h` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2419 | 15 | 0.0 | 0.00 | -1.444 | -0.824 | -8.31 | -8.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SHID__1h` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1802 | 10 | 10.0 | 0.07 | -2.563 | -0.818 | -9.70 | -10.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SOSS__1h` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2353 | 27 | 33.3 | 0.52 | -0.481 | -0.613 | -4.88 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BPFI__1h` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 3097 | 19 | 26.3 | 0.55 | -0.329 | -0.249 | -2.49 | -2.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INDO__1h` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2630 | 19 | 26.3 | 0.44 | -0.486 | -0.674 | -3.65 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IKBI__1h` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 2632 | 31 | 9.7 | 0.18 | -1.017 | -0.579 | -11.86 | -12.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KING__1h` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 3119 | 37 | 27.0 | 0.55 | -0.383 | -0.244 | -5.54 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASLC__1h` |
| IDX:ASPR | PT Asia Pramulia Tbk | 2170 | 28 | 28.6 | 0.53 | -0.414 | -0.056 | -4.55 | -5.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASPR__1h` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 2835 | 48 | 16.7 | 0.26 | -0.806 | -0.507 | -14.25 | -14.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CBPE__1h` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 3007 | 29 | 34.5 | 0.73 | -0.238 | -0.960 | -2.83 | -4.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IBOS__1h` |
| IDX:ZONE | PT Mega Perintis Tbk | 2378 | 34 | 26.5 | 0.85 | -0.148 | -0.870 | -2.17 | -7.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ZONE__1h` |
| IDX:PEVE | PT. Penta Valent Tbk | 2947 | 30 | 23.3 | 0.36 | -0.707 | -0.431 | -8.07 | -8.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PEVE__1h` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 3074 | 28 | 25.0 | 0.47 | -0.535 | -0.286 | -5.88 | -8.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IRRA__1h` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2918 | 29 | 17.2 | 0.32 | -0.674 | -0.489 | -7.56 | -8.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BELL__1h` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 3121 | 26 | 34.6 | 0.69 | -0.231 | -0.648 | -2.40 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WTON__1h` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 3099 | 43 | 34.9 | 0.62 | -0.369 | -0.517 | -6.22 | -6.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VERN__1h` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 2395 | 35 | 25.7 | 0.51 | -0.463 | -0.556 | -6.28 | -7.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ATAP__1h` |
| IDX:SAFE | PT Steady Safe Tbk | 2876 | 41 | 34.1 | 0.64 | -0.361 | -0.307 | -5.79 | -7.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SAFE__1h` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2660 | 32 | 18.8 | 0.33 | -0.689 | -0.578 | -8.44 | -9.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HDFA__1h` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 2990 | 35 | 34.3 | 0.59 | -0.305 | -0.401 | -4.02 | -4.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GUNA__1h` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 3123 | 34 | 29.4 | 0.52 | -0.427 | -0.353 | -5.66 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMGA__1h` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 2141 | 17 | 11.8 | 0.18 | -0.970 | -0.402 | -6.46 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WMUU__1h` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 3118 | 33 | 39.4 | 1.02 | 0.020 | -0.362 | 0.23 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-APEX__1h` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 3014 | 40 | 32.5 | 0.62 | -0.377 | -0.395 | -5.98 | -8.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AREA__1h` |
| IDX:PBRX | PT Pan Brothers Tbk | 1829 | 22 | 18.2 | 0.28 | -0.796 | -0.751 | -6.79 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PBRX__1h` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2435 | 16 | 25.0 | 0.43 | -0.585 | -0.852 | -3.70 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KONI__1h` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 3113 | 27 | 40.7 | 0.66 | -0.308 | -0.530 | -3.32 | -5.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LABS__1h` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2450 | 23 | 17.4 | 0.24 | -1.003 | -0.287 | -8.86 | -8.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PTSP__1h` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2810 | 43 | 41.9 | 0.98 | -0.013 | -0.421 | -0.28 | -3.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SRSN__1h` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2294 | 26 | 30.8 | 0.43 | -1.164 | 0.315 | -11.06 | -12.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BTEK__1h` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 3131 | 30 | 36.7 | 0.82 | -0.126 | -0.451 | -1.60 | -2.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BDKR__1h` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 3130 | 38 | 31.6 | 0.57 | -0.432 | -0.695 | -6.47 | -7.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DEWI__1h` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 2807 | 48 | 20.8 | 0.37 | -0.624 | -0.799 | -11.95 | -12.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASPI__1h` |
| IDX:AWAN | PT Era Digital Media Tbk | 3076 | 37 | 37.8 | 0.83 | -0.127 | -0.456 | -1.92 | -4.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AWAN__1h` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2717 | 26 | 23.1 | 0.22 | -0.873 | -0.630 | -8.72 | -9.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JECC__1h` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 3013 | 7 | 42.9 | 1.54 | 0.219 | -0.669 | 0.60 | -1.2 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CLPI__1h` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 2971 | 37 | 35.1 | 0.73 | -0.221 | -0.564 | -3.25 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SWID__1h` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 3031 | 29 | 34.5 | 0.95 | -0.041 | -0.244 | -0.54 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BAJA__1h` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 3049 | 45 | 28.9 | 0.63 | -0.334 | -0.468 | -5.85 | -7.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GTRA__1h` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 3124 | 55 | 36.4 | 0.66 | -0.270 | -0.351 | -5.83 | -7.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UNIQ__1h` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 3085 | 33 | 21.2 | 0.49 | -0.475 | -0.525 | -6.14 | -7.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PZZA__1h` |
| IDX:BABY | PT Multitrend Indo Tbk | 3038 | 29 | 27.6 | 0.44 | -0.482 | -0.298 | -5.49 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BABY__1h` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2557 | 14 | 21.4 | 0.34 | -0.729 | -0.914 | -4.03 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GTBO__1h` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1706 | 16 | 43.8 | 0.74 | -0.261 | -0.094 | -1.65 | -4.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-YPAS__1h` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 2219 | 38 | 34.2 | 0.74 | -0.199 | -0.465 | -3.03 | -5.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PMUI__1h` |
| IDX:WIRG | PT WIR ASIA Tbk | 3132 | 33 | 33.3 | 0.66 | -0.282 | -0.491 | -3.67 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WIRG__1h` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 2787 | 48 | 18.8 | 0.29 | -0.730 | -0.503 | -13.18 | -13.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMKL__1h` |
| IDX:SEMA | PT Semacom Integrated Tbk | 3024 | 45 | 28.9 | 0.51 | -0.424 | -0.541 | -7.39 | -7.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SEMA__1h` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 3066 | 28 | 28.6 | 0.53 | -0.451 | -0.529 | -4.80 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LIVE__1h` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2920 | 31 | 32.3 | 0.46 | -0.419 | -0.657 | -5.06 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MDKI__1h` |
| IDX:RODA | PT Pikko Land Development Tbk | 2313 | 26 | 34.6 | 0.75 | -0.210 | -0.315 | -2.14 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RODA__1h` |
| IDX:TRIS | PT Trisula International Tbk | 2872 | 29 | 24.1 | 0.38 | -0.533 | -0.648 | -6.03 | -6.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TRIS__1h` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2229 | 27 | 40.7 | 0.92 | -0.062 | -0.905 | -0.71 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BIPP__1h` |
| IDX:PRIM | PT Royal Prima Tbk | 3104 | 49 | 40.8 | 0.82 | -0.139 | -0.560 | -2.74 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PRIM__1h` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2159 | 16 | 18.8 | 0.62 | -0.543 | -2.023 | -3.66 | -5.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VIVA__1h` |
| IDX:GLVA | PT Galva Technologies Tbk | 2446 | 34 | 14.7 | 0.20 | -0.919 | -0.708 | -11.81 | -12.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GLVA__1h` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 2684 | 29 | 31.0 | 0.63 | -0.322 | -0.193 | -3.73 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FOLK__1h` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 3076 | 46 | 39.1 | 0.81 | -0.144 | -0.400 | -2.63 | -5.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PEGE__1h` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 3124 | 16 | 25.0 | 0.43 | -0.502 | -0.927 | -3.18 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CHIP__1h` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2068 | 14 | 50.0 | 0.90 | -0.060 | -0.491 | -0.33 | -1.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GDYR__1h` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 2214 | 15 | 40.0 | 0.73 | -0.182 | -0.412 | -1.11 | -3.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CHEK__1h` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 2919 | 28 | 25.0 | 0.44 | -0.538 | -0.567 | -5.88 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IDEA__1h` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2442 | 16 | 18.8 | 0.30 | -0.700 | -0.217 | -4.39 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IDPR__1h` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2575 | 16 | 18.8 | 0.34 | -0.674 | -0.535 | -4.23 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PADI__1h` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 1195 | 11 | 54.5 | 2.24 | 0.670 | -1.008 | 3.15 | -2.0 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AKKU__1h` |
| IDX:MDLN | PT Modernland Realty Tbk | 2992 | 18 | 5.6 | 0.10 | -0.870 | -0.546 | -6.09 | -6.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MDLN__1h` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 2832 | 28 | 14.3 | 0.15 | -0.953 | -0.723 | -10.16 | -10.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KMDS__1h` |
| IDX:BAYU | PT Bayu Buana Tbk | 2878 | 21 | 38.1 | 0.69 | -0.197 | -0.614 | -1.66 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BAYU__1h` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 3102 | 23 | 30.4 | 0.42 | -0.473 | -0.719 | -4.25 | -5.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HAIS__1h` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 3025 | 34 | 32.4 | 0.60 | -0.319 | -0.644 | -4.27 | -5.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HYGN__1h` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 3120 | 36 | 41.7 | 0.98 | -0.018 | -0.581 | -0.21 | -4.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UNTD__1h` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 3042 | 29 | 17.2 | 0.30 | -0.712 | -0.470 | -7.96 | -8.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LEAD__1h` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 2639 | 23 | 34.8 | 0.55 | -0.395 | -0.301 | -3.11 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CRAB__1h` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2979 | 18 | 27.8 | 0.43 | -0.515 | -0.589 | -3.67 | -3.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PANR__1h` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 3054 | 35 | 8.6 | 0.13 | -0.964 | -0.371 | -12.67 | -13.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NELY__1h` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 3033 | 48 | 27.1 | 0.50 | -0.495 | -0.605 | -9.09 | -9.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DGNS__1h` |
| IDX:SULI | PT SLJ Global Tbk | 3052 | 33 | 21.2 | 0.67 | -0.321 | -0.575 | -4.19 | -5.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SULI__1h` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 3127 | 34 | 17.6 | 0.38 | -0.603 | -0.279 | -7.92 | -10.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ELIT__1h` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 3052 | 33 | 36.4 | 0.76 | -0.183 | -0.557 | -2.38 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SURI__1h` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2739 | 26 | 15.4 | 0.28 | -0.769 | -0.784 | -7.72 | -7.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SSTM__1h` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 2903 | 44 | 27.3 | 0.63 | -0.343 | -0.515 | -5.90 | -7.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CASH__1h` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2657 | 41 | 29.3 | 0.47 | -0.554 | -0.694 | -8.65 | -9.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VRNA__1h` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2813 | 47 | 23.4 | 0.41 | -0.557 | -0.509 | -9.97 | -10.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KBLM__1h` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 3124 | 29 | 27.6 | 0.49 | -0.445 | -0.465 | -5.09 | -5.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GPRA__1h` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 2690 | 41 | 26.8 | 0.54 | -0.388 | -0.488 | -6.16 | -8.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SCNP__1h` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2215 | 28 | 21.4 | 0.43 | -0.671 | 0.250 | -7.30 | -7.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TARA__1h` |
| IDX:EAST | PT Eastparc Hotel Tbk | 3111 | 24 | 16.7 | 0.26 | -0.597 | -0.461 | -5.34 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-EAST__1h` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2738 | 24 | 25.0 | 0.54 | -0.431 | -0.382 | -4.09 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DART__1h` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 3102 | 36 | 16.7 | 0.27 | -0.723 | -0.436 | -9.93 | -9.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MUTU__1h` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 3127 | 31 | 22.6 | 0.43 | -0.530 | -0.582 | -6.41 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AISA__1h` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 2801 | 37 | 21.6 | 0.41 | -0.581 | -0.537 | -8.24 | -9.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FUJI__1h` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 3111 | 30 | 30.0 | 0.57 | -0.364 | -0.475 | -3.85 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NIKL__1h` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 2660 | 41 | 14.6 | 0.22 | -0.921 | -0.545 | -14.05 | -14.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FITT__1h` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 2766 | 36 | 47.2 | 1.24 | 0.159 | -0.301 | 2.28 | -2.3 | 2/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KOCI__1h` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 2869 | 28 | 21.4 | 0.38 | -0.606 | -0.830 | -6.59 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBSS__1h` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2586 | 35 | 11.4 | 0.12 | -1.041 | -0.443 | -13.56 | -13.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RIGS__1h` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 2798 | 29 | 31.0 | 0.49 | -0.425 | -0.557 | -4.79 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TYRE__1h` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2434 | 32 | 18.8 | 0.29 | -0.691 | -0.772 | -8.48 | -8.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AKPI__1h` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 2578 | 20 | 15.0 | 0.24 | -0.798 | -0.633 | -6.21 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ZATA__1h` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 2139 | 15 | 26.7 | 0.58 | -0.399 | 0.650 | -2.48 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HRME__1h` |
| IDX:BOAT | PT Newport Marine Services TBK | 3120 | 39 | 33.3 | 0.60 | -0.330 | -0.627 | -5.09 | -5.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BOAT__1h` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 3117 | 21 | 28.6 | 0.54 | -0.431 | -0.420 | -3.57 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MHKI__1h` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 2927 | 54 | 25.9 | 0.44 | -0.584 | -0.546 | -12.01 | -14.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HBAT__1h` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2642 | 22 | 22.7 | 0.48 | -0.503 | -0.307 | -4.36 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DPUM__1h` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 942 | 4 | 0.0 | 0.00 | -1.320 | 0.018 | -2.08 | -2.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TGUK__1h` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2239 | 27 | 25.9 | 0.71 | -0.278 | -0.620 | -3.04 | -5.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-APLI__1h` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 2662 | 17 | 17.6 | 0.29 | -0.743 | -0.442 | -4.92 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UDNG__1h` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 3115 | 36 | 19.4 | 0.24 | -0.735 | -0.001 | -10.06 | -10.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BSML__1h` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 2998 | 47 | 23.4 | 0.39 | -0.593 | -0.688 | -10.59 | -10.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CCSI__1h` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 2733 | 19 | 5.3 | 0.08 | -1.012 | -0.627 | -7.40 | -7.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ENAK__1h` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 3048 | 34 | 26.5 | 0.49 | -0.482 | -0.571 | -6.36 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AHAP__1h` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 2595 | 46 | 34.8 | 0.74 | -0.207 | 0.006 | -3.78 | -5.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HOPE__1h` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 3097 | 43 | 37.2 | 0.83 | -0.126 | -0.422 | -2.25 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UVCR__1h` |
| IDX:KOKA | PT Koka Indonesia Tbk | 2918 | 27 | 18.5 | 0.33 | -0.661 | -0.593 | -6.91 | -7.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KOKA__1h` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 3022 | 29 | 24.1 | 0.45 | -0.525 | -0.497 | -5.93 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BBRM__1h` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 3090 | 29 | 27.6 | 0.43 | -0.499 | -0.803 | -5.64 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KOBX__1h` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 2941 | 35 | 17.1 | 0.24 | -0.787 | -0.266 | -10.50 | -10.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-UFOE__1h` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 2865 | 37 | 16.2 | 0.31 | -0.728 | -0.477 | -10.32 | -10.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ESTA__1h` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 2033 | 10 | 20.0 | 0.73 | -0.258 | 0.093 | -1.06 | -2.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TRUE__1h` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2710 | 38 | 26.3 | 0.40 | -0.560 | -0.493 | -8.15 | -8.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GOLD__1h` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2218 | 16 | 12.5 | 0.29 | -0.809 | -0.581 | -5.09 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NASA__1h` |
| IDX:HALO | PT Haloni Jane Tbk | 3027 | 35 | 31.4 | 0.59 | -0.393 | -0.462 | -5.42 | -8.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HALO__1h` |
| IDX:POLA | PT Pool Advista Finance Tbk | 2402 | 42 | 31.0 | 0.67 | -0.282 | -0.150 | -4.62 | -6.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-POLA__1h` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2572 | 32 | 18.8 | 0.34 | -0.714 | -0.420 | -8.69 | -9.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BMSR__1h` |
| IDX:CRSN | PT Carsurin Tbk | 2996 | 42 | 23.8 | 0.39 | -0.575 | -0.406 | -9.26 | -9.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CRSN__1h` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 3127 | 33 | 27.3 | 0.50 | -0.410 | -0.677 | -5.35 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HOKI__1h` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 3116 | 31 | 22.6 | 0.39 | -0.657 | -0.360 | -7.82 | -7.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MSKY__1h` |
| IDX:DYAN | PT Dyandra Media International Tbk | 3095 | 34 | 29.4 | 0.62 | -0.333 | -0.602 | -3.99 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DYAN__1h` |
| IDX:VAST | PT Vastland Indonesia Tbk | 3045 | 34 | 17.6 | 0.17 | -0.884 | -0.323 | -11.34 | -12.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VAST__1h` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 3008 | 63 | 31.7 | 0.65 | -0.293 | -0.563 | -7.13 | -7.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMLE__1h` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 2991 | 48 | 27.1 | 0.52 | -0.420 | -0.519 | -7.78 | -8.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INOV__1h` |
| IDX:WINE | PT HATTEN BALI Tbk | 2998 | 33 | 21.2 | 0.42 | -0.604 | -0.744 | -7.67 | -7.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WINE__1h` |
| IDX:PADA | PT Personel Alih Daya Tbk | 2598 | 33 | 39.4 | 0.94 | -0.040 | -0.499 | -0.57 | -2.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PADA__1h` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 3096 | 19 | 21.1 | 0.63 | -0.334 | -0.189 | -2.60 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WEGE__1h` |
| IDX:PIPA | PT Oxala Energy International Tbk | 2691 | 35 | 20.0 | 0.34 | -0.683 | -0.085 | -9.15 | -9.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PIPA__1h` |
| IDX:BATR | PT Benteng Api Technic Tbk | 3077 | 44 | 20.5 | 0.35 | -0.655 | -0.755 | -11.00 | -11.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BATR__1h` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 2968 | 24 | 20.8 | 0.37 | -0.623 | -0.596 | -5.86 | -5.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RMKO__1h` |
| IDX:MICE | PT Multi Indocitra Tbk | 2104 | 20 | 15.0 | 0.23 | -0.848 | -0.593 | -6.57 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MICE__1h` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 3117 | 44 | 31.8 | 0.56 | -0.377 | -0.375 | -6.47 | -7.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KLAS__1h` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 3002 | 41 | 43.9 | 1.09 | 0.062 | -0.574 | 1.01 | -5.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TOSK__1h` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 3002 | 31 | 22.6 | 0.41 | -0.572 | -0.600 | -6.87 | -7.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SOFA__1h` |
| IDX:ANDI | PT Andira Agro, Tbk | 2293 | 23 | 21.7 | 0.29 | -0.976 | 1.782 | -8.71 | -8.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ANDI__1h` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2611 | 24 | 12.5 | 0.16 | -1.184 | -0.687 | -10.84 | -10.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TRUS__1h` |
| IDX:SATU | PT Kota Satu Properti Tbk | 2907 | 7 | 28.6 | 0.04 | -0.766 | -0.572 | -2.12 | -2.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SATU__1h` |
| IDX:JELI | PT Niramas Utama Tbk. | 673 | 0 |  |  |  | -1.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JELI__1h` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 2557 | 15 | 53.3 | 1.77 | 0.411 | -0.352 | 2.45 | -1.6 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KDTN__1h` |
| IDX:PTPS | PT Pulau Subur Tbk | 3122 | 29 | 37.9 | 0.72 | -0.218 | -0.321 | -2.52 | -3.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PTPS__1h` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2306 | 13 | 30.8 | 0.34 | -0.528 | 0.268 | -2.75 | -3.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASRM__1h` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 3118 | 61 | 27.9 | 0.51 | -0.437 | -0.397 | -10.20 | -11.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MPIX__1h` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 2973 | 31 | 25.8 | 0.59 | -0.390 | -0.494 | -4.73 | -5.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NAYZ__1h` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 3028 | 32 | 40.6 | 1.22 | 0.166 | 0.210 | 2.07 | -3.2 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TMPO__1h` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2954 | 35 | 31.4 | 0.66 | -0.274 | -0.264 | -3.84 | -4.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CSIS__1h` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2679 | 47 | 25.5 | 0.55 | -0.380 | -0.670 | -6.91 | -7.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SDPC__1h` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 2989 | 20 | 35.0 | 0.79 | -0.178 | -0.308 | -1.42 | -2.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NZIA__1h` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 2567 | 34 | 20.6 | 0.32 | -0.776 | -0.356 | -10.11 | -10.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MEJA__1h` |
| IDX:HOMI | PT Grand House Mulia Tbk | 2829 | 42 | 21.4 | 0.38 | -0.605 | -0.614 | -9.73 | -9.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HOMI__1h` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 3121 | 35 | 28.6 | 0.42 | -0.511 | -0.474 | -6.95 | -8.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-OKAS__1h` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2393 | 17 | 17.6 | 0.22 | -1.099 | -0.631 | -7.23 | -7.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PNSE__1h` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 1890 | 41 | 26.8 | 0.41 | -0.632 | -0.739 | -9.82 | -11.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BTON__1h` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2283 | 28 | 42.9 | 1.00 | -0.025 | -0.230 | -0.04 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IKAI__1h` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2420 | 28 | 25.0 | 0.84 | -0.155 | 0.089 | -1.72 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ESTI__1h` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2293 | 21 | 19.0 | 0.32 | -1.477 | -2.408 | -11.41 | -14.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KREN__1h` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 3087 | 42 | 23.8 | 0.40 | -0.588 | -0.552 | -9.46 | -9.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DOSS__1h` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 2896 | 27 | 29.6 | 0.66 | -0.305 | -0.819 | -3.19 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JATI__1h` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 2302 | 25 | 36.0 | 0.82 | -0.138 | -0.541 | -1.44 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CSMI__1h` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 3061 | 32 | 18.8 | 0.39 | -0.615 | -0.418 | -7.59 | -9.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TRON__1h` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2618 | 32 | 15.6 | 0.19 | -0.994 | -0.690 | -12.01 | -12.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AMIN__1h` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 2956 | 34 | 5.9 | 0.09 | -1.062 | -0.800 | -13.50 | -13.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-YOII__1h` |
| IDX:BINO | PT Perma Plasindo Tbk | 2987 | 38 | 23.7 | 0.36 | -0.563 | -0.367 | -8.37 | -8.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BINO__1h` |
| IDX:PEHA | PT Phapros Tbk | 2839 | 50 | 28.0 | 0.63 | -0.330 | -0.798 | -6.47 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PEHA__1h` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 3123 | 38 | 34.2 | 0.73 | -0.215 | -0.593 | -3.28 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PART__1h` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 2950 | 27 | 33.3 | 0.73 | -0.210 | -0.182 | -2.27 | -2.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SOLA__1h` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 2392 | 35 | 31.4 | 0.77 | -0.186 | -0.512 | -2.53 | -4.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DKHH__1h` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 1712 | 12 | 33.3 | 0.81 | -0.151 | -0.350 | -0.75 | -2.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PJHB__1h` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 3115 | 40 | 17.5 | 0.27 | -0.746 | -0.483 | -11.28 | -12.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NAIK__1h` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 3106 | 33 | 21.2 | 0.41 | -0.569 | -0.400 | -7.27 | -7.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HAJJ__1h` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 2995 | 30 | 16.7 | 0.28 | -0.771 | -0.520 | -8.86 | -8.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TFAS__1h` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 3121 | 26 | 30.8 | 0.69 | -0.253 | -0.251 | -2.55 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VTNY__1h` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 3094 | 55 | 3.6 | 0.06 | -1.235 | -0.542 | -23.97 | -24.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RELF__1h` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 3125 | 31 | 29.0 | 0.64 | -0.285 | -0.405 | -3.53 | -4.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IOTF__1h` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 3123 | 25 | 24.0 | 0.42 | -0.520 | -0.387 | -5.11 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CGAS__1h` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2917 | 28 | 35.7 | 0.74 | -0.202 | -0.550 | -2.28 | -3.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BPTR__1h` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 2291 | 17 | 17.6 | 0.34 | -0.781 | -1.337 | -5.22 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KBAG__1h` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 2517 | 26 | 19.2 | 0.33 | -0.749 | -0.690 | -7.57 | -7.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IKPM__1h` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2441 | 17 | 35.3 | 0.48 | -0.438 | -0.516 | -2.93 | -4.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASJT__1h` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 2758 | 25 | 8.0 | 0.13 | -0.992 | -0.631 | -9.49 | -9.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-REAL__1h` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 2974 | 14 | 28.6 | 0.56 | -0.392 | -0.142 | -2.18 | -3.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BAIK__1h` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 3047 | 35 | 17.1 | 0.25 | -0.811 | -0.764 | -10.74 | -10.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SAPX__1h` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2939 | 10 | 30.0 | 0.71 | -0.186 | -0.627 | -0.75 | -2.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LPIN__1h` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 3045 | 43 | 37.2 | 0.83 | -0.135 | -0.272 | -2.33 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WAPO__1h` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1916 | 15 | 13.3 | 0.11 | -1.238 | -0.596 | -7.16 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PDES__1h` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2204 | 35 | 20.0 | 0.34 | -0.637 | -0.643 | -8.54 | -8.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-APII__1h` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 2961 | 21 | 19.0 | 0.37 | -0.662 | -0.372 | -5.44 | -5.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BOBA__1h` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 3038 | 23 | 21.7 | 0.35 | -0.641 | -0.466 | -5.77 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BEER__1h` |
| IDX:MANG | PT Manggung Polahraya Tbk | 3114 | 33 | 15.2 | 0.27 | -0.826 | -0.916 | -10.35 | -11.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MANG__1h` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2161 | 18 | 16.7 | 0.25 | -0.861 | -0.976 | -6.15 | -6.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASMI__1h` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2703 | 42 | 28.6 | 0.57 | -0.406 | -0.402 | -6.60 | -9.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AIMS__1h` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 2952 | 49 | 22.4 | 0.41 | -0.676 | -0.721 | -12.49 | -14.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WGSH__1h` |
| IDX:PRDL | PT Prodia Diagnostic Line Tbk | 659 | 1 | 100.0 |  | 1.743 | -1.247 | 0.70 | -0.2 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PRDL__1h` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 3052 | 37 | 32.4 | 0.64 | -0.308 | -0.685 | -4.41 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AKSI__1h` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2324 | 18 | 16.7 | 0.33 | -0.626 | -0.409 | -4.45 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASDM__1h` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 2727 | 35 | 34.3 | 0.57 | -0.361 | -0.429 | -4.93 | -5.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CAKK__1h` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 3083 | 29 | 31.0 | 0.62 | -0.327 | -0.806 | -3.73 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-EMDE__1h` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 2286 | 16 | 25.0 | 0.79 | -0.206 | -1.476 | -1.30 | -3.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PURA__1h` |
| IDX:CINT | PT Chitose Internasional Tbk | 2976 | 32 | 28.1 | 0.45 | -0.478 | -0.408 | -5.95 | -5.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CINT__1h` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 2674 | 37 | 18.9 | 0.33 | -0.709 | -0.463 | -9.96 | -11.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASHA__1h` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 2837 | 10 | 30.0 | 0.40 | -0.822 | -0.489 | -3.16 | -4.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MAXI__1h` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1159 | 4 | 0.0 | 0.00 | -1.820 | -0.337 | -2.88 | -2.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RDTX__1h` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 2165 | 28 | 25.0 | 0.44 | -0.543 | -0.294 | -5.91 | -6.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TAMA__1h` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 2373 | 20 | 20.0 | 0.35 | -0.654 | -0.295 | -5.09 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NTBK__1h` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 3049 | 25 | 24.0 | 0.60 | -0.409 | -0.560 | -4.10 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MCAS__1h` |
| IDX:VINS | PT Victoria Insurance Tbk | 2713 | 36 | 27.8 | 0.49 | -0.474 | -0.413 | -6.60 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-VINS__1h` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 2933 | 42 | 21.4 | 0.35 | -0.629 | -0.729 | -10.12 | -11.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-OBAT__1h` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2972 | 48 | 14.6 | 0.22 | -0.838 | -0.609 | -14.82 | -15.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HELI__1h` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2618 | 38 | 26.3 | 0.40 | -0.579 | -0.591 | -8.37 | -8.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INCI__1h` |
| IDX:ERTX | PT Eratex Djaja Tbk | 3095 | 32 | 40.6 | 1.08 | 0.062 | -0.412 | 0.74 | -5.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ERTX__1h` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 3124 | 31 | 35.5 | 0.71 | -0.241 | -0.448 | -2.95 | -4.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ACRO__1h` |
| IDX:LAPD | PT Leyand International Tbk | 2572 | 33 | 24.2 | 0.45 | -0.521 | -0.842 | -6.67 | -6.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LAPD__1h` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 3068 | 29 | 10.3 | 0.17 | -0.903 | -0.712 | -10.02 | -10.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ECII__1h` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2925 | 20 | 30.0 | 0.51 | -0.439 | -0.755 | -3.49 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MRAT__1h` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 3050 | 26 | 19.2 | 0.28 | -0.707 | -0.515 | -7.12 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ZYRX__1h` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 3008 | 28 | 21.4 | 0.30 | -0.633 | -0.647 | -6.93 | -7.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ITIC__1h` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 2285 | 14 | 21.4 | 0.44 | -0.722 | 0.036 | -3.97 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SAGE__1h` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 2721 | 39 | 23.1 | 0.38 | -0.614 | -0.408 | -9.11 | -9.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NPGF__1h` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 2789 | 34 | 17.6 | 0.30 | -0.748 | -0.141 | -9.65 | -10.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AYLS__1h` |
| IDX:KBLV | PT First Media Tbk | 2691 | 33 | 21.2 | 0.35 | -0.721 | -0.495 | -9.12 | -9.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KBLV__1h` |
| IDX:TRJA | PT Transkon Jaya Tbk | 2954 | 33 | 24.2 | 0.33 | -0.650 | -0.523 | -8.31 | -8.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TRJA__1h` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 3030 | 37 | 24.3 | 0.43 | -0.512 | -0.764 | -7.40 | -9.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LPPS__1h` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 2435 | 23 | 26.1 | 0.43 | -0.505 | -1.583 | -4.56 | -5.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-EPAC__1h` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 2952 | 39 | 25.6 | 0.44 | -0.534 | -0.437 | -8.07 | -8.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SLIS__1h` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2139 | 39 | 10.3 | 0.17 | -1.115 | -0.521 | -16.04 | -16.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ASBI__1h` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 3118 | 32 | 15.6 | 0.24 | -0.763 | -0.550 | -9.35 | -9.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FWCT__1h` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 2987 | 18 | 11.1 | 0.17 | -0.930 | -0.489 | -6.57 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GRPM__1h` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 2690 | 8 | 12.5 | 0.30 | -0.779 | 0.921 | -2.44 | -2.5 | 2/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DADA__1h` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 3036 | 41 | 24.4 | 0.45 | -0.512 | -0.287 | -8.11 | -9.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PSDN__1h` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 3017 | 37 | 18.9 | 0.34 | -0.725 | -0.493 | -10.24 | -11.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RUIS__1h` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 3124 | 35 | 42.9 | 0.97 | -0.017 | -0.440 | -0.27 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DIVA__1h` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 3063 | 32 | 37.5 | 0.82 | -0.135 | -0.498 | -1.71 | -5.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DSFI__1h` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 3007 | 25 | 24.0 | 0.34 | -0.726 | -0.774 | -7.07 | -8.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GPSO__1h` |
| IDX:INTD | PT Inter Delta Tbk | 2711 | 40 | 37.5 | 1.37 | 0.316 | -0.633 | 5.11 | -2.9 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INTD__1h` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 3106 | 31 | 38.7 | 0.68 | -0.231 | -0.577 | -2.86 | -4.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WEHA__1h` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 3051 | 8 | 25.0 | 0.55 | -0.375 | -0.316 | -1.17 | -2.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ATLA__1h` |
| IDX:LION | PT Lion Metal Works Tbk | 2798 | 32 | 21.9 | 0.31 | -0.733 | -0.548 | -8.90 | -10.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LION__1h` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2893 | 42 | 28.6 | 0.51 | -0.441 | -0.111 | -7.08 | -7.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LMPI__1h` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 2369 | 23 | 39.1 | 1.01 | -0.000 | 0.112 | 0.04 | -2.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NINE__1h` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2553 | 36 | 5.6 | 0.08 | -1.088 | -0.394 | -14.56 | -14.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PUDP__1h` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 2678 | 15 | 6.7 | 0.15 | -1.016 | -0.586 | -5.92 | -5.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LUCY__1h` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 3050 | 30 | 36.7 | 0.74 | -0.203 | -0.532 | -2.43 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FIRE__1h` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 2837 | 25 | 32.0 | 0.83 | -0.148 | -0.733 | -1.49 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KLIN__1h` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 3082 | 30 | 20.0 | 0.38 | -0.587 | -0.365 | -6.86 | -7.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PAMG__1h` |
| IDX:TIRA | PT Tira Austenite Tbk | 2688 | 18 | 16.7 | 0.27 | -0.926 | -0.470 | -6.48 | -8.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TIRA__1h` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 2685 | 32 | 34.4 | 0.74 | -0.210 | -0.484 | -2.67 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KAQI__1h` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2504 | 37 | 16.2 | 0.26 | -0.789 | -0.246 | -11.04 | -12.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SDMU__1h` |
| IDX:PTMP | PT Mitra Pack Tbk | 3125 | 28 | 25.0 | 0.47 | -0.485 | -0.470 | -5.32 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PTMP__1h` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2938 | 31 | 6.5 | 0.09 | -1.114 | -0.516 | -12.93 | -13.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KOPI__1h` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 2288 | 19 | 10.5 | 0.17 | -1.237 | -0.380 | -8.95 | -9.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BAUT__1h` |
| IDX:OBMD | PT OBM Drilchem Tbk | 3015 | 31 | 29.0 | 0.54 | -0.431 | -0.588 | -5.24 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-OBMD__1h` |
| IDX:PTIS | PT Indo Straits Tbk | 2756 | 30 | 20.0 | 0.36 | -0.616 | -0.790 | -7.17 | -8.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PTIS__1h` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 3114 | 39 | 30.8 | 0.61 | -0.345 | -0.417 | -5.26 | -6.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NASI__1h` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2536 | 24 | 16.7 | 0.28 | -0.760 | -0.576 | -7.06 | -7.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LAND__1h` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 2536 | 38 | 28.9 | 0.53 | -0.418 | -0.243 | -5.71 | -7.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-YELO__1h` |
| IDX:MBTO | PT Martina Berto Tbk | 2960 | 44 | 27.3 | 0.51 | -0.427 | -0.429 | -7.32 | -7.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MBTO__1h` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2472 | 25 | 24.0 | 0.44 | -0.530 | -0.383 | -5.15 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DFAM__1h` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2210 | 29 | 17.2 | 0.31 | -0.680 | -0.909 | -7.58 | -9.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RBMS__1h` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 2766 | 37 | 24.3 | 0.42 | -0.560 | -0.720 | -8.01 | -9.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WOWS__1h` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 2969 | 21 | 33.3 | 0.71 | -0.239 | -0.362 | -1.98 | -4.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MSIE__1h` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 2704 | 36 | 13.9 | 0.28 | -0.757 | -0.226 | -10.38 | -11.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-FLMC__1h` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 3084 | 38 | 34.2 | 1.25 | 0.204 | -0.735 | 3.11 | -4.1 | 2/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-OILS__1h` |
| IDX:PURI | PT Puri Global Sukses Tbk | 2977 | 43 | 16.3 | 0.23 | -0.803 | -0.200 | -12.96 | -13.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PURI__1h` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 2809 | 21 | 19.0 | 0.26 | -1.064 | -0.472 | -8.55 | -8.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AMMS__1h` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 3121 | 46 | 8.7 | 0.13 | -1.040 | -0.618 | -17.55 | -17.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-NANO__1h` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2960 | 34 | 29.4 | 0.57 | -0.377 | -0.680 | -5.02 | -6.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GEMA__1h` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2804 | 38 | 26.3 | 0.40 | -0.658 | -0.553 | -9.63 | -9.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PGLI__1h` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2293 | 20 | 35.0 | 0.76 | -0.348 | -1.141 | -2.41 | -6.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TAXI__1h` |
| IDX:LABA | PT Green Power Group Tbk | 2687 | 37 | 29.7 | 0.60 | -0.347 | -0.874 | -5.03 | -5.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LABA__1h` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 2574 | 20 | 30.0 | 0.54 | -0.374 | -0.377 | -2.99 | -5.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ESIP__1h` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 2331 | 31 | 25.8 | 0.50 | -0.475 | -0.096 | -5.73 | -7.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ENZO__1h` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 3082 | 34 | 41.2 | 0.84 | -0.106 | -0.551 | -1.50 | -5.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JAYA__1h` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 3058 | 30 | 26.7 | 0.48 | -0.453 | -0.462 | -5.30 | -6.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SBMA__1h` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 3102 | 40 | 22.5 | 0.40 | -0.573 | -0.321 | -8.79 | -10.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ISEA__1h` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 2559 | 19 | 36.8 | 0.77 | -0.193 | -0.714 | -1.48 | -3.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MEDS__1h` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 2293 | 19 | 52.6 | 1.88 | 0.514 | -1.506 | 4.19 | -3.0 | 3/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BAPI__1h` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 2860 | 39 | 17.9 | 0.30 | -0.710 | -0.577 | -10.49 | -10.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LAJU__1h` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 3042 | 41 | 39.0 | 0.92 | -0.057 | -0.544 | -0.98 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RGAS__1h` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 2573 | 33 | 33.3 | 0.59 | -0.360 | -0.630 | -4.65 | -5.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-GRPH__1h` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 2995 | 44 | 18.2 | 0.44 | -0.600 | -0.672 | -10.13 | -11.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SMKM__1h` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2517 | 32 | 34.4 | 0.76 | -0.189 | -0.436 | -2.40 | -4.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ICON__1h` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 3018 | 42 | 2.4 | 0.03 | -1.155 | -0.442 | -17.73 | -17.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-OLIV__1h` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 2215 | 18 | 33.3 | 0.50 | -0.401 | -0.835 | -2.85 | -3.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MERI__1h` |
| IDX:CTTH | PT Citatah Tbk | 2170 | 19 | 26.3 | 0.54 | -0.418 | -0.237 | -3.13 | -3.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CTTH__1h` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 3111 | 23 | 21.7 | 0.38 | -0.596 | -0.489 | -5.38 | -6.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PPRI__1h` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 3112 | 33 | 15.2 | 0.20 | -0.903 | -0.520 | -11.29 | -11.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SICO__1h` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 3008 | 34 | 32.4 | 0.70 | -0.250 | -0.531 | -3.37 | -5.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TOOL__1h` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 2292 | 12 | 25.0 | 0.37 | -0.832 | -1.213 | -3.86 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WINR__1h` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 3106 | 31 | 35.5 | 0.69 | -0.263 | -0.313 | -3.28 | -6.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CHEM__1h` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 2258 | 25 | 32.0 | 1.06 | 0.058 | -0.227 | 0.51 | -5.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KKES__1h` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 3121 | 29 | 34.5 | 0.64 | -0.283 | -0.736 | -3.19 | -4.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-JAST__1h` |
| IDX:KUAS | PT Ace Oldfields Tbk | 3043 | 19 | 36.8 | 0.71 | -0.209 | -0.426 | -1.60 | -3.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KUAS__1h` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 1961 | 20 | 25.0 | 0.44 | -0.596 | -1.288 | -4.50 | -5.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PCAR__1h` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 3034 | 35 | 25.7 | 0.54 | -0.376 | -0.603 | -5.16 | -5.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SNLK__1h` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 2844 | 29 | 20.7 | 0.30 | -0.714 | -0.230 | -7.99 | -8.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-OPMS__1h` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 3126 | 47 | 21.3 | 0.38 | -0.624 | -0.572 | -10.90 | -13.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-ISAP__1h` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 3040 | 32 | 15.6 | 0.24 | -0.756 | -0.393 | -9.31 | -9.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BCIP__1h` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2773 | 44 | 25.0 | 0.39 | -0.557 | -0.636 | -9.38 | -9.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LRNA__1h` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2969 | 29 | 17.2 | 0.30 | -0.697 | -0.463 | -7.81 | -7.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-INAI__1h` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2646 | 42 | 33.3 | 0.77 | -0.202 | -0.221 | -3.36 | -4.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KIOS__1h` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 3015 | 37 | 35.1 | 0.78 | -0.171 | -0.436 | -2.54 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KRYA__1h` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 3057 | 34 | 35.3 | 0.97 | -0.009 | -0.426 | -0.33 | -4.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PICO__1h` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2281 | 8 | 25.0 | 0.32 | -0.990 | -2.141 | -3.07 | -3.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MIRA__1h` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 2944 | 34 | 5.9 | 0.08 | -1.173 | -0.699 | -14.80 | -14.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RUNS__1h` |
| IDX:MPOW | PT Megapower Makmur Tbk | 3120 | 39 | 25.6 | 0.45 | -0.492 | -0.432 | -7.42 | -8.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-MPOW__1h` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 3094 | 36 | 19.4 | 0.24 | -0.737 | -0.038 | -10.14 | -10.3 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LUCK__1h` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 2969 | 42 | 33.3 | 0.71 | -0.234 | -0.420 | -3.91 | -5.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KJEN__1h` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 3065 | 35 | 20.0 | 0.35 | -0.641 | -0.745 | -8.65 | -8.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-TNCA__1h` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2601 | 20 | 25.0 | 0.49 | -0.507 | -0.610 | -3.51 | -4.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BAPA__1h` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 2841 | 38 | 18.4 | 0.33 | -0.648 | -0.430 | -9.39 | -9.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-IKAN__1h` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 3041 | 29 | 24.1 | 0.41 | -0.610 | -0.673 | -6.86 | -6.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RCCC__1h` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 3009 | 46 | 32.6 | 0.66 | -0.284 | -0.570 | -5.20 | -5.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-KICI__1h` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1621 | 10 | 30.0 | 0.40 | -0.545 | -0.565 | -2.17 | -2.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-DEFI__1h` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 2629 | 22 | 9.1 | 0.15 | -0.874 | -0.861 | -7.47 | -8.4 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HDIT__1h` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 3019 | 41 | 24.4 | 0.29 | -1.281 | -1.097 | -19.01 | -19.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-SPRE__1h` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 3002 | 32 | 6.2 | 0.08 | -1.307 | -0.601 | -15.48 | -16.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LMAX__1h` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 2947 | 32 | 25.0 | 0.43 | -0.540 | -0.328 | -6.85 | -7.9 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BRRC__1h` |
| IDX:LOPI | PT Logisticsplus International Tbk | 3074 | 25 | 32.0 | 0.66 | -0.316 | -0.318 | -3.14 | -3.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-LOPI__1h` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2290 | 23 | 17.4 | 0.23 | -1.198 | -0.452 | -10.46 | -10.5 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-HADE__1h` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 2983 | 55 | 23.6 | 0.41 | -0.575 | -0.650 | -11.96 | -12.0 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-PLAN__1h` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 3070 | 40 | 12.5 | 0.22 | -0.887 | -0.936 | -13.27 | -13.6 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-AEGS__1h` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2433 | 37 | 27.0 | 0.50 | -0.435 | -0.192 | -6.24 | -6.2 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-RICY__1h` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 3114 | 52 | 15.4 | 0.24 | -0.863 | -0.449 | -16.45 | -16.7 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-WIDI__1h` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 3078 | 55 | 14.5 | 0.26 | -0.850 | -0.335 | -17.14 | -17.1 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-BMBL__1h` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 3128 | 20 | 30.0 | 0.30 | -0.611 | -0.717 | -4.78 | -4.8 | 1/6 | iterate | `batch.ca9b67365525.idx-intraday-vwap-reclaim__IDX-CLEO__1h` |

## Caveats

- **Survivorship bias.** All IDX is today's list (Yahoo's Jakarta listing via the IDX Brief's cache). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 838 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1h bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- No edge: -0.51R over 22,236 trades, liquid stocks -0.37R. Rejected. Note: [[IDX Intraday VWAP Reclaim]].
