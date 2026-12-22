---
type: backtest
strategy: "[[IDX Foreign Accumulation]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-12-22
---
# 2026-12-22 IDX Foreign Accumulation IDX All IDX swing

**Pooled result: works on 71 of 237 stocks with trades (831 tested); pooled OOS expectancy +0.13R over 613 trades: positive but below the gates (needs 0.15R and profit factor 1.3)**

Spec `strategies/idx-foreign-accumulation.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 1 tick · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 831 / 237 / 71 |
| Positive share of stocks with trades | 30.0% |
| Median OOS expectancy (R) | -0.340 |
| Pooled OOS trades | 613 |
| Pooled OOS expectancy (R) | 0.132 |
| Pooled OOS win rate | 20.9% |
| Pooled OOS profit factor (in R) | 1.30 |
| Average trade, % of the position (net) | 2.79 |
| Average winner, % of the position (net) | 35.92 |
| Trades reaching the 10% minimum | 11.9% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 159 / 369 / 0.201 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 613 | ✅ |
| min_profit_factor | 1.30 | 1.30 | ❌ |
| max_drawdown_pct | 25 | 51.00 | ❌ |
| min_expectancy_r | 0.15 | 0.13 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.03 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **144,432,647** (44.43%), max drawdown -10.3%, 148 trades taken, 465 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BRMS | 3 | 66.7 | 39.51 | 5.710 |
| IDX:PTRO | 3 | 66.7 | 11.31 | 4.060 |
| IDX:TINS | 4 | 50.0 | 15.41 | 3.766 |
| IDX:HRTA | 3 | 100.0 |  | 2.518 |
| IDX:NSSS | 3 | 33.3 | 10.42 | 1.732 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BBRI | 3 | 0.0 | 0.00 | -0.927 |
| IDX:BIPI | 3 | 0.0 | 0.00 | -0.916 |
| IDX:NISP | 3 | 0.0 | 0.00 | -0.878 |
| IDX:SIDO | 7 | 0.0 | 0.00 | -0.797 |
| IDX:WIFI | 3 | 0.0 | 0.00 | -0.793 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2140 | 2 | 0.0 | 0.00 | -0.639 | -0.185 | -1.25 | -1.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2142 | 3 | 0.0 | 0.00 | -0.927 | -0.403 | -2.73 | -3.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2141 | 1 | 100.0 |  | 0.081 | 1.624 | 0.08 | -1.0 | 2/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1201 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 741 | 8 | 12.5 | 0.04 | -0.301 | -1.040 | -2.23 | -2.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 1884 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 808 | 2 | 0.0 | 0.00 | -0.829 | 2.139 | -1.53 | -1.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 2140 | 3 | 0.0 | 0.00 | -0.793 | -0.378 | -2.32 | -2.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2140 | 9 | 11.1 | 0.18 | -0.260 | 0.394 | -2.30 | -3.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2094 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1008 | 1 | 0.0 | 0.00 | -0.403 |  | -0.34 | -0.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2141 | 5 | 20.0 | 0.00 | -0.526 | -0.148 | -2.58 | -3.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 1955 | 1 | 100.0 |  | 11.941 |  | 11.21 | -3.6 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1567 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2139 | 1 | 0.0 | 0.00 | -0.737 | -0.844 | -0.68 | -0.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 1281 | 2 | 50.0 | 107.70 | 1.768 |  | 3.47 | -1.7 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2050 | 0 |  |  |  | 0.125 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2141 | 3 | 33.3 | 0.86 | -0.028 | -0.390 | -0.11 | -1.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2140 | 2 | 100.0 |  | 1.032 | -0.524 | 1.67 | -1.0 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 469 | 6 | 16.7 | 0.18 | -0.470 |  | -2.70 | -3.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2149 | 0 |  |  |  | -0.939 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 286 | 1 | 100.0 |  | 7.834 |  | 7.73 | -2.9 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2141 | 1 | 100.0 |  | 1.317 | -0.586 | 1.26 | -1.9 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2140 | 2 | 0.0 | 0.00 | -1.088 | 0.413 | -1.95 | -2.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1939 | 1 | 100.0 |  | 5.352 |  | 4.98 | -2.5 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2149 | 3 | 33.3 | 1.02 | 0.025 | -0.693 | 0.04 | -3.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2149 | 2 | 0.0 | 0.00 | -0.428 | 0.814 | -0.84 | -0.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2140 | 3 | 33.3 | 0.45 | -0.314 | -0.073 | -0.95 | -2.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2059 | 4 | 25.0 | 0.02 | -0.439 | 1.277 | -1.72 | -2.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1011 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2149 | 1 | 100.0 |  | 10.569 |  | 10.56 | -2.7 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1400 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1167 | 2 | 100.0 |  | 0.575 | 0.336 | 1.14 | -2.1 | 5/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 1864 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2139 | 4 | 0.0 | 0.00 | -0.788 | -0.449 | -3.09 | -3.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2142 | 3 | 33.3 | 0.80 | -0.094 | 0.758 | -0.29 | -3.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 858 | 2 | 100.0 |  | 1.028 |  | 2.05 | -2.2 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 855 | 3 | 33.3 | 2.30 | 0.791 |  | 2.30 | -3.3 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2141 | 9 | 22.2 | 0.71 | -0.097 |  | -0.90 | -4.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2137 | 5 | 20.0 | 0.47 | -0.259 | 0.009 | -1.28 | -2.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2135 | 3 | 66.7 | 39.51 | 5.710 | 1.063 | 17.62 | -4.5 | 5/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2111 | 2 | 50.0 | 19.17 | 20.089 | -0.260 | 39.55 | -7.9 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 1358 | 1 | 100.0 |  | 0.689 |  | 0.67 | -2.6 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2140 | 7 | 0.0 | 0.00 | -0.470 | 1.743 | -2.59 | -2.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 854 | 1 | 0.0 | 0.00 | -0.343 |  | -0.34 | -2.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2139 | 3 | 0.0 | 0.00 | -0.510 | -0.404 | -1.50 | -2.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 888 | 1 | 0.0 | 0.00 | -0.982 |  | -0.97 | -1.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2141 | 4 | 75.0 | 5.39 | 1.230 | 1.206 | 4.90 | -1.7 | 5/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2140 | 3 | 66.7 | 6.05 | 1.133 | -0.740 | 3.33 | -3.7 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2140 | 5 | 0.0 | 0.00 | -0.556 | 0.021 | -2.68 | -2.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2141 | 8 | 0.0 | 0.00 | -0.363 | 0.117 | -2.85 | -3.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2139 | 2 | 50.0 | 0.64 | -0.281 | 0.171 | -0.35 | -2.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1351 | 0 |  |  |  | -0.706 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2140 | 8 | 0.0 | 0.00 | -0.503 |  | -3.93 | -3.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1191 | 6 | 16.7 | 0.05 | -0.418 | -0.156 | -2.43 | -2.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2142 | 4 | 0.0 | 0.00 | -0.415 | -0.859 | -1.61 | -2.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2140 | 5 | 20.0 | 1.61 | 0.415 | -0.609 | 1.55 | -2.7 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2141 | 4 | 0.0 | 0.00 | -0.579 | 7.541 | -2.28 | -2.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1105 | 4 | 25.0 | 0.97 | -0.007 |  | -0.04 | -3.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2141 | 0 |  |  |  | -0.337 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2122 | 3 | 0.0 | 0.00 | -0.878 |  | -2.16 | -2.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2149 | 5 | 20.0 | 0.02 | -0.340 | -0.572 | -1.31 | -1.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2141 | 8 | 12.5 | 0.02 | -0.554 | 1.382 | -4.34 | -4.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2136 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2140 | 3 | 66.7 | 11.31 | 4.060 | 0.405 | 12.01 | -2.0 | 5/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1391 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 2131 | 4 | 50.0 | 15.41 | 3.766 | -0.741 | 14.91 | -3.3 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2128 | 0 |  |  |  | -0.364 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2101 | 2 | 50.0 | 0.06 | -0.495 | -0.307 | -0.98 | -1.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2141 | 4 | 25.0 | 0.04 | -0.416 | -0.561 | -1.65 | -1.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2140 | 2 | 100.0 |  | 1.747 | -0.395 | 3.48 | -2.3 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1201 | 3 | 33.3 | 0.51 | -0.094 | -0.230 | -0.28 | -2.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1017 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2139 | 5 | 0.0 | 0.00 | -0.591 | -0.287 | -2.97 | -3.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1297 | 1 | 0.0 | 0.00 | -0.313 |  | -0.30 | -1.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2141 | 3 | 33.3 | 4.24 | 0.482 | 0.030 | 1.43 | -2.2 | 5/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2139 | 4 | 0.0 | 0.00 | -0.515 | -0.673 | -1.98 | -3.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2141 | 8 | 0.0 | 0.00 | -0.343 | 0.823 | -2.69 | -2.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2140 | 6 | 0.0 | 0.00 | -0.534 | -0.388 | -3.12 | -3.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 459 | 3 | 0.0 | 0.00 | -0.365 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1188 | 0 |  |  |  | -0.727 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2141 | 7 | 28.6 | 0.65 | -0.132 | -0.260 | -0.94 | -3.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2149 | 2 | 50.0 | 3.78 | 1.710 | -0.451 | 3.34 | -2.6 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 1914 | 1 | 0.0 | 0.00 | -0.365 |  | -0.34 | -0.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 811 | 1 | 100.0 |  | 0.899 |  | 0.89 | -7.0 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2140 | 4 | 0.0 | 0.00 | -0.743 | 0.446 | -2.93 | -3.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 1976 | 4 | 50.0 | 1.31 | 0.071 | 0.859 | 0.39 | -1.2 | 2/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2140 | 7 | 14.3 | 0.29 | -0.273 | 5.309 | -1.82 | -3.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 1759 | 2 | 0.0 | 0.00 | -0.720 |  | -1.43 | -1.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2005 | 1 | 100.0 |  | 1.352 | -1.051 | 1.34 | -2.0 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2140 | 4 | 50.0 | 5.88 | 0.863 |  | 3.41 | -1.6 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 830 | 3 | 33.3 | 10.42 | 1.732 | -0.072 | 5.16 | -1.6 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 201 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2054 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 1901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2134 | 3 | 0.0 | 0.00 | -0.352 | 0.017 | -1.05 | -1.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2140 | 3 | 0.0 | 0.00 | -0.391 | -0.640 | -1.16 | -1.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2142 | 4 | 25.0 | 0.07 | -0.638 | -0.593 | -2.52 | -3.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 446 | 4 | 25.0 | 0.23 | -0.451 |  | -1.79 | -2.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2139 | 3 | 0.0 | 0.00 | -0.613 | -0.186 | -1.83 | -2.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2115 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1392 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2138 | 1 | 100.0 |  | 0.698 | -0.431 | 0.69 | -1.6 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2056 | 1 | 100.0 |  | 3.117 | 3.246 | 1.52 | -0.7 | 5/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1253 | 0 |  |  |  | 5.701 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1264 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1253 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2129 | 0 |  |  |  | -0.814 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1556 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1576 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 225 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 850 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2141 | 3 | 0.0 | 0.00 | -0.544 | -0.276 | -1.62 | -2.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 655 | 2 | 0.0 | 0.00 | -0.466 |  | -0.93 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 888 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 1920 | 2 | 50.0 | 0.30 | -0.091 |  | -0.17 | -0.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1127 | 4 | 50.0 | 1.74 | 0.271 | 1.360 | 1.05 | -5.9 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2141 | 3 | 66.7 | 8.68 | 1.133 |  | 3.39 | -2.6 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2141 | 6 | 0.0 | 0.00 | -0.365 | -0.471 | -2.15 | -3.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1402 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 1746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1273 | 2 | 50.0 | 0.10 | -0.484 | -0.291 | -0.97 | -1.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2127 | 1 | 100.0 |  | 4.913 | 0.376 | 4.83 | -0.7 | 5/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 1408 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2140 | 1 | 0.0 | 0.00 | -1.045 | -1.066 | -1.04 | -1.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2142 | 7 | 0.0 | 0.00 | -0.797 | -1.141 | -5.45 | -5.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2141 | 1 | 0.0 | 0.00 | -1.093 |  | -1.09 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 398 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1964 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2075 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2141 | 4 | 0.0 | 0.00 | -0.691 | -0.366 | -2.73 | -2.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 1375 | 0 |  |  |  | 0.674 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2139 | 4 | 25.0 | 3.27 | 1.213 |  | 4.71 | -1.7 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2141 | 4 | 0.0 | 0.00 | -0.570 | -1.119 | -2.26 | -2.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1515 | 1 | 0.0 | 0.00 | -1.050 |  | -1.05 | -2.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2139 | 4 | 0.0 | 0.00 | -0.360 | -0.374 | -1.43 | -1.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 1600 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2141 | 5 | 20.0 | 0.06 | -0.294 |  | -1.46 | -1.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2139 | 1 | 0.0 | 0.00 | -0.593 | -0.541 | -0.59 | -0.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2141 | 4 | 25.0 | 0.06 | -0.343 |  | -1.36 | -2.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2142 | 2 | 0.0 | 0.00 | -0.808 | -0.826 | -1.59 | -1.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2149 | 1 | 0.0 | 0.00 | -0.688 |  | -0.69 | -0.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 1680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2142 | 2 | 50.0 | 2.66 | 0.532 | 0.028 | 1.06 | -2.0 | 5/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2063 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2059 | 1 | 0.0 | 0.00 | -0.425 |  | -0.42 | -0.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2142 | 1 | 0.0 | 0.00 | -0.223 | -0.558 | -0.22 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1454 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 1286 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2141 | 0 |  |  |  | -1.257 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 1919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2142 | 2 | 0.0 | 0.00 | -0.828 | -0.847 | -1.35 | -1.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1839 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2141 | 3 | 0.0 | 0.00 | -0.772 | -0.370 | -2.22 | -2.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1474 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2055 | 1 | 0.0 | 0.00 | -1.095 | -0.498 | -1.09 | -1.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 1856 | 0 |  |  |  | 0.277 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2032 | 2 | 50.0 | 0.40 | -0.110 | -0.728 | -0.21 | -1.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 222 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1692 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2092 | 2 | 50.0 | 2.48 | 0.913 |  | 1.69 | -1.6 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2079 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2110 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 1080 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1104 | 2 | 50.0 | 0.39 | -0.053 |  | -0.11 | -1.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 1921 | 1 | 0.0 | 0.00 | -1.067 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 1871 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 987 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1177 | 2 | 50.0 | 1.07 | 0.016 | -0.897 | 0.03 | -5.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 2072 | 0 |  |  |  | -1.054 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2140 | 1 | 0.0 | 0.00 | -0.960 |  | -0.96 | -1.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1488 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2140 | 1 | 0.0 | 0.00 | -1.094 | -0.319 | -1.09 | -1.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2139 | 3 | 100.0 |  | 2.518 |  | 7.60 | -4.5 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2024 | 3 | 0.0 | 0.00 | -0.360 | -0.426 | -1.07 | -2.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 444 | 2 | 0.0 | 0.00 | -0.630 |  | -1.10 | -1.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 791 | 2 | 0.0 | 0.00 | -0.198 |  | -0.40 | -0.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 331 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2079 | 3 | 0.0 | 0.00 | -0.916 | -1.054 | -2.72 | -5.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2007 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 1865 | 0 |  |  |  | 12.317 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 1901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2141 | 12 | 0.0 | 0.00 | -0.414 | -0.625 | -4.85 | -5.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2140 | 0 |  |  |  | 0.825 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2141 | 0 |  |  |  | -0.558 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1609 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 391 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1416 | 3 | 0.0 | 0.00 | -0.793 |  | -2.32 | -2.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2013 | 1 | 100.0 |  | 1.719 | -1.119 | 1.72 | -1.9 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2066 | 2 | 0.0 | 0.00 | -1.180 | -0.296 | -1.54 | -1.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2141 | 1 | 0.0 | 0.00 | -1.015 | -0.444 | -1.01 | -1.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2147 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2052 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 1877 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2050 | 1 | 0.0 | 0.00 | -0.203 | -0.630 | -0.20 | -0.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 787 | 4 | 25.0 | 1.09 | 0.073 |  | 0.23 | -2.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2141 | 5 | 20.0 | 1.77 | 0.263 | -0.394 | 1.28 | -6.3 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1608 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1180 | 5 | 0.0 | 0.00 | -0.305 | -0.713 | -1.51 | -2.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2017 | 4 | 25.0 | 0.31 | -0.160 |  | -0.64 | -2.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2033 | 1 | 100.0 |  | 4.086 | -0.610 | 1.52 | -7.2 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2141 | 4 | 25.0 | 6.19 | 0.901 |  | 3.56 | -1.3 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 777 | 1 | 100.0 |  | 0.668 |  | 0.66 | -6.5 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 1695 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1380 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2140 | 3 | 0.0 | 0.00 | -0.646 | -1.053 | -1.92 | -2.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2066 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 861 | 0 |  |  |  | 7.543 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2141 | 2 | 0.0 | 0.00 | -0.846 | -1.066 | -1.67 | -2.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 1912 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1584 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1025 | 2 | 50.0 | 2.28 | 0.600 |  | 1.18 | -7.5 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1039 | 1 | 0.0 | 0.00 | -1.099 |  | -1.10 | -1.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2058 | 6 | 16.7 | 4.28 | 1.204 | -1.091 | 7.03 | -2.9 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1023 | 2 | 50.0 | 22.52 | 7.362 | -0.327 | 14.30 | -12.1 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2135 | 1 | 0.0 | 0.00 | -0.543 |  | -0.54 | -1.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2141 | 2 | 100.0 |  | 0.465 |  | 0.93 | -1.3 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2141 | 5 | 20.0 | 1.18 | 0.075 | -0.291 | 0.46 | -2.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 653 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 841 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2140 | 1 | 0.0 | 0.00 | -1.129 | 0.992 | -1.13 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 723 | 6 | 0.0 | 0.00 | -0.308 |  | -1.83 | -2.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 771 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1084 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2141 | 1 | 100.0 |  | 0.131 |  | 0.13 | -1.4 | 2/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2083 | 0 |  |  |  | -0.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1682 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1895 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2137 | 1 | 0.0 | 0.00 | -0.359 |  | -0.36 | -1.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2134 | 1 | 100.0 |  | 6.576 |  | 6.57 | -0.3 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1659 | 0 |  |  |  | -1.648 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 944 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2140 | 3 | 0.0 | 0.00 | -0.370 | -0.766 | -1.10 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 1960 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1683 | 1 | 0.0 | 0.00 | -0.788 |  | -0.78 | -0.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2132 | 2 | 50.0 | 2.07 | 0.184 | -0.583 | 0.36 | -1.8 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2140 | 5 | 20.0 | 3.50 | 1.168 | 2.349 | 5.63 | -4.4 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 1955 | 3 | 33.3 | 5.62 | 1.626 | -0.571 | 4.68 | -7.2 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2079 | 2 | 0.0 | 0.00 | -0.289 | -0.285 | -0.58 | -0.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 596 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2141 | 0 |  |  |  | -0.492 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 1837 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1748 | 1 | 100.0 |  | 5.370 | -0.324 | 5.35 | -2.5 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2100 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 1209 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2080 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1022 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 1973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 1793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2141 | 1 | 0.0 | 0.00 | -0.243 |  | -0.24 | -1.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2134 | 1 | 0.0 | 0.00 | -0.424 |  | -0.42 | -0.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2134 | 1 | 100.0 |  | 9.474 | -0.842 | 9.45 | -3.5 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 390 | 4 | 25.0 | 2.49 | 0.198 |  | 0.79 | -3.8 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1472 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2137 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2016 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2116 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2129 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2139 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1434 | 1 | 0.0 | 0.00 | -0.304 |  | -0.28 | -2.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 1742 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 1851 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 1755 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2122 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1844 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2107 | 1 | 0.0 | 0.00 | -0.424 |  | -0.42 | -0.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2140 | 2 | 0.0 | 0.00 | -0.298 |  | -0.59 | -1.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2109 | 2 | 50.0 | 1.14 | 0.029 | -0.415 | 0.05 | -2.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2139 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 1842 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2024 | 0 |  |  |  | -0.215 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 565 | 3 | 0.0 | 0.00 | -0.423 |  | -1.26 | -1.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1382 | 5 | 20.0 | 0.29 | -0.384 |  | -1.91 | -2.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2140 | 0 |  |  |  | 2.156 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1609 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2141 | 1 | 0.0 | 0.00 | -1.156 | -1.124 | -1.15 | -2.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1284 | 3 | 0.0 | 0.00 | -0.314 |  | -0.93 | -3.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2119 | 3 | 0.0 | 0.00 | -0.457 | -0.401 | -1.36 | -2.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2132 | 2 | 50.0 | 3.52 | 0.789 |  | 1.57 | -2.3 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2135 | 0 |  |  |  | -0.553 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1190 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 1123 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1962 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2142 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 1989 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 1101 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2139 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1121 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2142 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2123 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2094 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 1947 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 1655 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 797 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 698 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1586 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 986 | 1 | 0.0 | 0.00 | -0.455 |  | -0.45 | -1.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 681 | 1 | 0.0 | 0.00 | -1.085 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2135 | 1 | 0.0 | 0.00 | -0.522 | -0.706 | -0.52 | -0.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2142 | 3 | 0.0 | 0.00 | -0.542 | -0.610 | -1.62 | -1.8 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2131 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2048 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 1851 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2134 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2142 | 0 |  |  |  | -0.280 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2026 | 2 | 50.0 | 4.33 | 0.956 |  | 1.90 | -1.6 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2142 | 8 | 25.0 | 0.82 | -0.057 | -0.257 | -0.48 | -2.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2003 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 1838 | 1 | 100.0 |  | 8.256 |  | 8.23 | -2.5 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1675 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2038 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2112 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2024 | 0 |  |  |  | -0.310 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1581 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 1525 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 1979 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 1934 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2085 | 1 | 0.0 | 0.00 | -0.548 | -0.135 | -0.55 | -0.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1295 | 1 | 100.0 |  | 1.004 | -0.256 | 1.00 | -2.1 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2142 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 813 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 565 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 2149 | 0 |  |  |  | 6.804 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 639 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1098 | 0 |  |  |  | -1.086 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1169 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2050 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 1849 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1669 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 932 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 2103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2141 | 2 | 50.0 | 0.53 | -0.249 |  | -0.50 | -2.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 787 | 2 | 50.0 | 0.54 | -0.035 |  | -0.07 | -1.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2122 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 1997 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 962 | 1 | 0.0 | 0.00 | -0.472 |  | -0.47 | -3.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 774 | 0 |  |  |  | -1.075 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 682 | 1 | 0.0 | 0.00 | -0.319 |  | -0.32 | -0.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 1962 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 1863 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 1018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 2101 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 1699 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2041 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2140 | 0 |  |  |  | -0.140 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 1920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2138 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 1692 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2091 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2084 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1511 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 964 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1659 | 2 | 0.0 | 0.00 | -0.252 | -0.421 | -0.50 | -2.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1198 | 0 |  |  |  | -0.428 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2134 | 4 | 0.0 | 0.00 | -0.485 | -0.345 | -1.92 | -1.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2134 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2120 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2148 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 552 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1600 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2121 | 1 | 0.0 | 0.00 | -0.675 |  | -0.67 | -0.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2109 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2048 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 1969 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 1829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2093 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 1072 | 3 | 0.0 | 0.00 | -0.530 |  | -1.58 | -2.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2140 | 1 | 0.0 | 0.00 | -0.318 | -0.627 | -0.32 | -0.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 616 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 598 | 3 | 66.7 | 3.57 | 0.909 |  | 2.72 | -4.4 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1051 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 1830 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1153 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 1993 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 1937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 1903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2119 | 1 | 0.0 | 0.00 | -0.509 |  | -0.43 | -0.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2131 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2139 | 4 | 25.0 | 0.09 | -0.449 |  | -1.78 | -3.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1246 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2010 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 1391 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2139 | 1 | 0.0 | 0.00 | -1.169 | -0.309 | -1.17 | -4.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 1856 | 1 | 0.0 | 0.00 | -1.050 | -0.257 | -1.05 | -1.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1781 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 1815 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2138 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2123 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2114 | 1 | 0.0 | 0.00 | -0.902 | -0.220 | -0.90 | -1.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 1970 | 2 | 0.0 | 0.00 | -0.609 |  | -1.21 | -1.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 1717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1871 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1741 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 1965 | 3 | 33.3 | 4.66 | 0.724 |  | 2.15 | -4.1 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2140 | 6 | 0.0 | 0.00 | -0.409 | -0.398 | -2.43 | -3.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2141 | 2 | 0.0 | 0.00 | -0.242 | -0.243 | -0.48 | -1.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 960 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2141 | 0 |  |  |  | -0.532 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 409 | 1 | 0.0 | 0.00 | -0.061 |  | -0.06 | -0.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 964 | 0 |  |  |  | 0.757 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 734 | 1 | 0.0 | 0.00 | -0.515 |  | -0.51 | -3.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 1713 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2140 | 0 |  |  |  | -0.780 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1641 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 786 | 1 | 0.0 | 0.00 | -1.069 |  | -1.07 | -1.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1623 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1327 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1702 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 1640 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 1819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2132 | 0 |  |  |  | -0.663 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 846 | 1 | 0.0 | 0.00 | -1.071 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 1961 | 2 | 50.0 | 0.05 | -0.179 | -1.065 | -0.36 | -2.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 1889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1601 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2134 | 0 |  |  |  | -0.508 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 1562 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 1939 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1770 | 1 | 100.0 |  | 1.546 |  | 1.44 | -2.4 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 1122 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1795 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2000 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 1879 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2137 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 1948 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 2099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1570 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2008 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 1559 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 862 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 1813 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 1707 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 1022 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 1889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1415 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1788 | 0 |  |  |  | -0.633 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1612 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2047 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2136 | 1 | 0.0 | 0.00 | -0.218 |  | -0.22 | -0.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1872 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 1239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 1346 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2136 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1783 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 755 | 0 |  |  |  | -0.622 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1732 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1899 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 774 | 2 | 0.0 | 0.00 | -0.909 |  | -1.80 | -2.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 843 | 1 | 0.0 | 0.00 | -0.093 |  | -0.09 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 1660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1832 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 1482 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1657 | 1 | 0.0 | 0.00 | -2.786 |  | -2.78 | -5.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2068 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1154 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 331 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1076 | 1 | 0.0 | 0.00 | -1.048 |  | -1.05 | -1.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1915 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 911 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1715 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2141 | 0 |  |  |  | -1.107 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 510 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1399 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 1945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 1841 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 574 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 668 | 1 | 100.0 |  | 0.920 |  | 0.92 | -1.8 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1312 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 1950 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 623 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2006 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 1714 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 1253 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2131 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 1802 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 882 | 1 | 0.0 | 0.00 | -1.083 |  | -1.08 | -1.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 990 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1595 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 854 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 1266 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2120 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1052 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2129 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 864 | 0 |  |  |  | -1.094 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1359 | 2 | 0.0 | 0.00 | -1.075 |  | -2.13 | -2.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2050 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 766 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 1476 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1530 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 337 | 1 | 0.0 | 0.00 | -0.218 |  | -0.22 | -1.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1109 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1768 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1160 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 660 | 2 | 0.0 | 0.00 | -0.417 |  | -0.83 | -2.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2127 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2061 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2055 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 1944 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2006 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 1915 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 766 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 1931 | 1 | 0.0 | 0.00 | -0.828 |  | -0.82 | -0.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 893 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 1653 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1240 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 1937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 1998 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 1685 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 1833 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1496 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 1820 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1258 | 1 | 0.0 | 0.00 | -0.737 | -0.493 | -0.73 | -1.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2086 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 984 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2141 | 0 |  |  |  | -0.586 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2070 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1409 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2007 | 0 |  |  |  | -0.486 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 1356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1580 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 1921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2119 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2139 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1470 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 1875 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 1296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 1616 | 2 | 0.0 | 0.00 | -0.300 |  | -0.60 | -0.6 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2134 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1747 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 738 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1590 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2130 | 0 |  |  |  | -0.789 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 1868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 936 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1801 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 627 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 779 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 1551 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 520 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 682 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1181 | 2 | 50.0 | 6.06 | 2.818 |  | 5.55 | -1.1 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1801 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1144 | 0 |  |  |  | -0.831 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2082 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1295 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1281 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 712 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 1779 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1379 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1597 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1209 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 1989 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 1835 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 900 | 2 | 0.0 | 0.00 | -0.352 |  | -0.70 | -0.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1813 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2042 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2142 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2133 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 666 | 2 | 100.0 |  | 1.631 |  | 3.27 | -5.4 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1783 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2141 | 1 | 0.0 | 0.00 | -0.531 | -0.624 | -0.53 | -0.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 834 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2093 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 824 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 662 | 1 | 0.0 | 0.00 | -1.078 |  | -1.08 | -2.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1525 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 1953 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 1871 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1818 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 738 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 1313 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 656 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 884 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 1976 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2082 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2066 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1696 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 583 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1451 | 1 | 0.0 | 0.00 | -0.015 | -0.499 | -0.02 | -1.7 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 1125 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2065 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 1950 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2093 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2087 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 553 | 1 | 0.0 | 0.00 | -0.254 |  | -0.25 | -0.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 835 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2001 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1198 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1911 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 576 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 598 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 363 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 862 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1677 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 816 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 745 | 1 | 100.0 |  | 1.339 |  | 1.34 | -2.0 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 676 | 1 | 100.0 |  | 1.305 |  | 1.30 | -2.3 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2009 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1594 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 723 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2110 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1656 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 642 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1616 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 1943 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2059 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1693 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 1936 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1215 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2100 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 1635 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1190 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2040 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 1754 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 1921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1622 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2075 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1079 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 823 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1546 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1554 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1113 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2120 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 446 | 1 | 0.0 | 0.00 | -0.294 |  | -0.29 | -1.3 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2002 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2063 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2006 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 930 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 1805 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 1978 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1360 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1783 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 879 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1345 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1555 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 1896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1506 | 0 |  |  |  | -1.036 | 0.00 | 0.0 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2120 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1514 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1708 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 1755 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 905 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 796 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1548 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 1983 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 1964 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1922 | 1 | 0.0 | 0.00 | -0.263 |  | -0.26 | -0.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1221 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 1950 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2140 | 1 | 0.0 | 0.00 | -1.133 |  | -1.13 | -1.1 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 626 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 1844 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 1935 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 832 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 1662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2074 | 1 | 100.0 |  | 0.549 |  | 0.55 | -0.6 | 4/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1015 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 1494 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 408 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2064 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2052 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1153 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1187 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 1728 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1176 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 1975 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1929 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2087 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 1992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1599 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 770 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 916 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1461 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1005 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1126 | 1 | 0.0 | 0.00 | -0.178 |  | -0.18 | -0.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 1899 | 1 | 0.0 | 0.00 | -0.376 |  | -0.38 | -0.5 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 1885 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 1547 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1679 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1456 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1874 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1253 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 570 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1427 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 714 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 666 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1096 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2057 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1072 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 1940 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1096 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1050 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1795 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1220 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1361 | 1 | 0.0 | 0.00 | -0.858 |  | -0.85 | -0.9 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1732 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 942 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2135 | 1 | 0.0 | 0.00 | -1.073 |  | -1.07 | -1.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2061 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2080 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 1992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2002 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 1528 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1253 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2092 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1912 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1609 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 1971 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2008 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1616 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1033 | 1 | 0.0 | 0.00 | -0.271 |  | -0.27 | -5.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 1958 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1037 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1756 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 567 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 738 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 1446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 764 | 1 | 0.0 | 0.00 | -1.065 |  | -1.06 | -1.4 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2051 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 797 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2142 | 1 | 0.0 | 0.00 | -0.350 | -0.720 | -0.35 | -1.2 | 1/6 | iterate | `batch.08af1eafe707.idx-foreign-accumulation__IDX-CLEO__1d` |

## Not tested

- IDX:WBSA: only 149 1d bars since 2018-01-01 (need at least 200)
- IDX:JECX: only 101 1d bars since 2018-01-01 (need at least 200)
- IDX:RANS: only 98 1d bars since 2018-01-01 (need at least 200)
- IDX:BACH: only 100 1d bars since 2018-01-01 (need at least 200)
- IDX:EMMI: only 100 1d bars since 2018-01-01 (need at least 200)
- IDX:JELI: only 101 1d bars since 2018-01-01 (need at least 200)
- IDX:PRDL: only 99 1d bars since 2018-01-01 (need at least 200)

## Caveats

- **Survivorship bias.** All IDX is today's list (Yahoo's Jakarta listing via the IDX Brief's cache). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 838 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Slippage is 1 tick (fraksi harga) a fill**, the tick of the price's band (a median 48-61 bps of price on 2018-2026 entries). Yahoo's dividend-adjusted prices are not tick-aligned, so fills are not rounded to the tick.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
