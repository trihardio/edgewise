---
type: backtest
strategy: "[[IDX 52-Week High Hold v2]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX 52-Week High Hold v2 IDX All IDX swing

**Pooled result: works on 275 of 541 stocks with trades (831 tested); pooled OOS expectancy +0.21R over 2086 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/idx-52w-high-hold-v2.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe All IDX, 838 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 831 / 541 / 275 |
| Positive share of stocks with trades | 50.8% |
| Median OOS expectancy (R) | 0.036 |
| Pooled OOS trades | 2086 |
| Pooled OOS expectancy (R) | 0.207 |
| Pooled OOS win rate | 54.5% |
| Pooled OOS profit factor (in R) | 1.41 |
| Average trade, % of the position (net) | 2.17 |
| Average winner, % of the position (net) | 15.87 |
| Trades reaching the 10% minimum | 53.5% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 164 / 582 / 0.215 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 2086 | ✅ |
| min_profit_factor | 1.30 | 1.41 | ✅ |
| min_expectancy_r | 0.15 | 0.21 | ✅ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:PGJO | 5 | 80.0 | 9.25 | 3.356 |
| IDX:RONY | 7 | 85.7 | 16.03 | 2.617 |
| IDX:JTPE | 4 | 100.0 |  | 2.458 |
| IDX:SMDM | 3 | 100.0 |  | 2.376 |
| IDX:KDTN | 4 | 100.0 |  | 2.244 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:DUTI | 3 | 0.0 | 0.00 | -1.955 |
| IDX:KBLV | 3 | 0.0 | 0.00 | -1.422 |
| IDX:BDMN | 3 | 0.0 | 0.00 | -1.421 |
| IDX:JSPT | 3 | 0.0 | 0.00 | -1.274 |
| IDX:BKSL | 3 | 0.0 | 0.00 | -1.196 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2180 | 1 | 100.0 |  | 0.778 | -0.033 | 0.70 | -1.2 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2180 | 1 | 0.0 | 0.00 | -1.089 | 0.286 | -1.07 | -1.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2180 | 2 | 0.0 | 0.00 | -1.336 | 0.499 | -2.63 | -3.5 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 745 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.071 | 1.743 | -1.04 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 2179 | 2 | 50.0 | 2.42 | 0.736 | 0.558 | 1.48 | -2.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2179 | 2 | 0.0 | 0.00 | -1.062 | 0.269 | -2.09 | -3.9 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2180 | 4 | 25.0 | 0.72 | -0.210 | 0.387 | -0.82 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2180 | 2 | 50.0 | 42.19 | 2.534 | 0.434 | 4.29 | -0.9 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2180 | 2 | 0.0 | 0.00 | -0.931 | -0.291 | -1.81 | -1.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2180 | 15 | 80.0 | 5.61 | 1.023 | -0.305 | 15.81 | -2.2 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1977 | 6 | 100.0 |  | 1.817 | -0.411 | 11.10 | -0.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2180 | 5 | 60.0 | 1.86 | 0.405 | -0.256 | 1.79 | -1.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2180 | 11 | 54.5 | 1.57 | 0.287 | 0.397 | 3.11 | -4.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2179 | 5 | 60.0 | 2.03 | 0.446 | 0.077 | 2.19 | -1.4 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2179 | 1 | 0.0 | 0.00 | -0.199 | -0.099 | -0.19 | -1.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2179 | 5 | 40.0 | 0.65 | -0.307 | -0.147 | -1.27 | -2.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 466 | 1 | 100.0 |  | 1.519 | 1.183 | 1.44 | 0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2180 | 1 | 0.0 | 0.00 | -1.037 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 283 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2180 | 4 | 100.0 |  | 0.929 | 0.720 | 3.70 | -0.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2179 | 7 | 42.9 | 1.35 | 0.229 | 0.739 | 1.52 | -3.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1994 | 9 | 88.9 | 7.26 | 0.781 | 0.246 | 7.02 | -1.4 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2180 | 3 | 33.3 | 0.63 | -0.268 | 1.123 | -0.75 | -2.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2180 | 2 | 50.0 | 2.45 | 0.815 | -0.773 | 1.54 | -1.5 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.041 | -1.074 | -1.03 | -1.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2087 | 1 | 100.0 |  | 1.655 | 0.056 | 1.65 | -0.1 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1030 | 11 | 90.9 | 17.70 | 1.753 |  | 20.44 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2180 | 6 | 83.3 | 6.17 | 0.882 | -1.055 | 5.24 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2180 | 6 | 83.3 | 4.02 | 0.532 | 0.861 | 3.22 | -1.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1536 | 12 | 83.3 | 7.30 | 2.064 | 0.301 | 18.82 | -1.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1172 | 1 | 100.0 |  | 0.947 | -1.038 | 0.93 | -0.1 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 2180 | 1 | 0.0 | 0.00 | -1.083 | 0.998 | -1.08 | -1.6 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2180 | 3 | 0.0 | 0.00 | -1.421 | 0.252 | -4.10 | -4.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2180 | 2 | 50.0 | 1.75 | 0.414 | 0.146 | 0.79 | -1.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 858 | 1 | 100.0 |  | 1.100 | 1.034 | 1.08 | -1.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 880 | 0 |  |  |  | -0.381 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2180 | 3 | 33.3 | 0.58 | -0.297 | 0.726 | -0.86 | -2.7 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2180 | 2 | 0.0 | 0.00 | -0.903 | -0.009 | -1.78 | -2.9 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2180 | 7 | 71.4 | 2.07 | 0.329 | -0.030 | 2.27 | -2.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2180 | 2 | 50.0 | 2.03 | 0.518 | 0.022 | 1.04 | -1.1 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2180 | 2 | 100.0 |  | 2.716 | 1.796 | 5.18 | -0.8 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2179 | 3 | 0.0 | 0.00 | -1.124 | 0.061 | -2.61 | -3.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 854 | 2 | 0.0 | 0.00 | -0.983 | -1.025 | -1.94 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2179 | 0 |  |  |  | -0.922 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 888 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2179 | 5 | 40.0 | 0.88 | -0.071 | -0.782 | -0.40 | -2.6 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2179 | 2 | 50.0 | 1.24 | 0.114 | 0.208 | 0.23 | -1.5 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2179 | 3 | 33.3 | 0.71 | -0.211 | 0.029 | -0.58 | -1.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2180 | 0 |  |  |  | -0.450 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2179 | 3 | 33.3 | 1.01 | 0.015 | 0.499 | 0.03 | -2.7 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1352 | 7 | 71.4 | 3.36 | 0.729 | 1.116 | 5.16 | -1.8 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2180 | 0 |  |  |  | -0.223 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1191 | 0 |  |  |  | -0.589 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2180 | 2 | 100.0 |  | 1.804 | 0.072 | 3.62 | -0.4 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2179 | 2 | 50.0 | 1.42 | 0.146 | 0.712 | 0.36 | -1.6 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2180 | 1 | 0.0 | 0.00 | -1.043 | 0.023 | -1.04 | -1.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2180 | 1 | 0.0 | 0.00 | -1.059 | 0.056 | -1.05 | -1.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2180 | 4 | 25.0 | 0.09 | -0.655 | 0.207 | -2.32 | -2.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2180 | 3 | 33.3 | 1.29 | 0.388 | 0.079 | 0.58 | -2.2 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2180 | 5 | 0.0 | 0.00 | -1.151 | -0.296 | -5.58 | -6.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2179 | 2 | 0.0 | 0.00 | -1.047 | -0.621 | -2.05 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2180 | 24 | 75.0 | 2.41 | 0.406 | -0.121 | 10.11 | -2.8 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1419 | 4 | 25.0 | 1.38 | 0.187 | 2.598 | 0.70 | -1.7 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 2179 | 5 | 60.0 | 1.26 | 0.168 | 0.572 | 0.82 | -2.6 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2180 | 3 | 0.0 | 0.00 | -0.651 | 0.143 | -1.65 | -1.7 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2180 | 1 | 0.0 | 0.00 | -1.064 | -0.185 | -1.05 | -1.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2179 | 0 |  |  |  | 0.105 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2180 | 8 | 87.5 | 3.76 | 0.569 | -0.254 | 4.58 | -1.7 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1201 | 1 | 0.0 | 0.00 | -1.056 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1032 | 5 | 100.0 |  | 1.755 | 0.728 | 8.84 | -0.9 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2179 | 3 | 33.3 | 0.77 | -0.149 | -0.635 | -0.49 | -2.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1302 | 3 | 66.7 | 1.70 | 0.260 |  | 0.78 | -1.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2180 | 4 | 50.0 | 1.62 | 0.334 | 0.301 | 1.31 | -2.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2179 | 1 | 0.0 | 0.00 | -1.045 | -0.962 | -0.98 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2179 | 1 | 0.0 | 0.00 | -0.781 | -0.220 | -0.77 | -1.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1784 | 2 | 50.0 | 0.83 | -0.057 |  | -0.17 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2179 | 0 |  |  |  | 1.140 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 456 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1189 | 1 | 0.0 | 0.00 | -1.069 |  | -1.07 | -2.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2180 | 2 | 0.0 | 0.00 | -1.067 | -0.054 | -2.06 | -3.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2180 | 0 |  |  |  | 0.097 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2180 | 2 | 50.0 | 0.82 | -0.103 | 0.738 | -0.18 | -1.6 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 819 | 3 | 100.0 |  | 1.027 | 0.884 | 3.11 | -0.7 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2179 | 2 | 50.0 | 1.03 | 0.020 | -0.184 | 0.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 2047 | 0 |  |  |  | 0.331 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2179 | 1 | 0.0 | 0.00 | -1.055 | 0.841 | -1.00 | -1.2 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2180 | 1 | 0.0 | 0.00 | -1.079 |  | -1.08 | -2.6 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2180 | 0 |  |  |  | -1.308 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2180 | 4 | 50.0 | 1.56 | 0.280 | 0.146 | 1.02 | -1.7 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2180 | 3 | 100.0 |  | 1.131 | 0.127 | 3.42 | -0.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2180 | 4 | 50.0 | 1.28 | 0.142 | 0.735 | 0.57 | -1.8 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 878 | 5 | 80.0 | 3.47 | 0.698 | 0.481 | 3.51 | -2.1 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2179 | 3 | 0.0 | 0.00 | -0.738 | -0.040 | -2.18 | -2.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2180 | 12 | 75.0 | 3.32 | 0.680 | 0.242 | 8.35 | -2.1 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2179 | 6 | 50.0 | 1.83 | 0.376 | 0.939 | 1.93 | -2.2 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2180 | 6 | 66.7 | 3.42 | 1.126 | 3.935 | 5.55 | -2.7 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2179 | 4 | 50.0 | 1.04 | 0.025 | -0.126 | 0.08 | -2.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2180 | 1 | 0.0 | 0.00 | -1.049 | -1.105 | -1.05 | -1.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2179 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.126 | 0.459 | -0.84 | -2.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1495 | 4 | 50.0 | 1.23 | 0.129 | -1.947 | 0.49 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2179 | 4 | 100.0 |  | 1.353 | 1.216 | 5.49 | -1.4 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2179 | 5 | 60.0 | 6.17 | 1.797 | 0.135 | 7.35 | -1.3 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1254 | 0 |  |  |  | -0.890 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1316 | 30 | 63.3 | 1.52 | 0.230 | -0.020 | 6.96 | -5.8 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1253 | 0 |  |  |  | -0.700 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.033 | 0.330 | -1.03 | -1.2 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2179 | 0 |  |  |  | -0.319 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1610 | 7 | 57.1 | 1.51 | 0.231 | -0.156 | 1.58 | -3.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1696 | 10 | 50.0 | 1.35 | 0.171 | 0.545 | 2.02 | -3.7 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 222 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 900 | 0 |  |  |  | 1.618 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.871 | -0.280 | -1.86 | -2.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 661 | 0 |  |  |  | -1.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2180 | 6 | 83.3 | 7.04 | 1.337 |  | 8.24 | -1.7 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2180 | 6 | 33.3 | 0.71 | -0.273 | 0.529 | -1.19 | -3.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1127 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2179 | 4 | 25.0 | 0.52 | -0.378 | -1.044 | -1.52 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2180 | 1 | 0.0 | 0.00 | -1.034 | 0.928 | -1.02 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1496 | 0 |  |  |  | 0.685 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2179 | 12 | 58.3 | 1.67 | 0.440 | -0.054 | 4.37 | -6.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1274 | 2 | 50.0 | 1.16 | 0.089 |  | 0.16 | -1.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2179 | 1 | 0.0 | 0.00 | -1.304 | -0.202 | -1.30 | -1.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2180 | 1 | 0.0 | 0.00 | -1.036 | -3.466 | -0.83 | -0.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2179 | 8 | 50.0 | 0.80 | -0.103 | 1.248 | -0.84 | -2.5 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2180 | 1 | 0.0 | 0.00 | -1.054 | 0.423 | -1.05 | -1.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2180 | 2 | 50.0 | 2.13 | 0.622 | -0.185 | 1.22 | -1.5 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 395 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1978 | 0 |  |  |  | -1.059 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2180 | 11 | 100.0 |  | 0.809 |  | 9.25 | -0.8 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2179 | 1 | 0.0 | 0.00 | -0.871 | 0.530 | -0.87 | -2.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2180 | 0 |  |  |  | 1.476 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2180 | 5 | 20.0 | 0.20 | -0.664 | -0.435 | -3.25 | -3.6 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2180 | 0 |  |  |  | -0.188 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1513 | 2 | 100.0 |  | 0.970 | 0.240 | 1.94 | -0.7 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2179 | 1 | 0.0 | 0.00 | -0.646 | -0.718 | -0.64 | -1.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2179 | 13 | 84.6 | 3.74 | 0.445 |  | 5.88 | -1.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2179 | 1 | 100.0 |  | 2.632 | -0.163 | 2.63 | -0.9 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2179 | 0 |  |  |  | -0.354 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2179 | 5 | 20.0 | 0.21 | -0.630 | -0.122 | -3.11 | -4.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2180 | 0 |  |  |  | -0.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2180 | 1 | 100.0 |  | 1.036 | 0.634 | 1.04 | 0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.051 | -1.781 | -1.05 | -1.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2180 | 0 |  |  |  | 0.165 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2180 | 7 | 71.4 | 2.97 | 0.586 | 0.119 | 4.09 | -2.3 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2180 | 1 | 0.0 | 0.00 | -1.207 | -0.223 | -1.16 | -1.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2180 | 10 | 80.0 | 4.13 | 0.701 | -0.078 | 7.03 | -1.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2087 | 1 | 100.0 |  | 1.267 | 0.217 | 1.25 | -0.3 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2180 | 2 | 50.0 | 1.31 | 0.169 | -0.351 | 0.32 | -1.2 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2180 | 3 | 0.0 | 0.00 | -1.955 |  | -4.43 | -4.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 2180 | 0 |  |  |  | 2.108 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2179 | 2 | 50.0 | 2.96 | 0.680 | -0.127 | 1.41 | -1.5 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2180 | 0 |  |  |  | -0.059 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2180 | 1 | 0.0 | 0.00 | -1.103 | -0.945 | -1.04 | -1.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1905 | 3 | 100.0 |  | 0.949 | -0.440 | 2.86 | -0.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2179 | 4 | 0.0 | 0.00 | -1.099 | -0.226 | -4.32 | -4.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1905 | 4 | 50.0 | 1.82 | 0.458 | -1.200 | 1.80 | -2.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2045 | 1 | 0.0 | 0.00 | -1.216 | 1.080 | -0.55 | -0.6 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2082 | 4 | 0.0 | 0.00 | -1.055 | -0.374 | -4.12 | -4.6 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2180 | 0 |  |  |  | 0.298 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2180 | 0 |  |  |  | 0.750 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 229 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 2180 | 0 |  |  |  | 0.439 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2179 | 4 | 25.0 | 1.25 | 0.051 | 0.643 | 0.56 | -1.5 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2179 | 0 |  |  |  | 0.266 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2179 | 11 | 90.9 | 7.18 | 0.568 | -0.346 | 6.23 | -0.9 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 2180 | 3 | 0.0 | 0.00 | -1.196 |  | -3.54 | -4.6 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1104 | 1 | 100.0 |  | 1.886 | -1.078 | 1.88 | -0.2 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 2045 | 5 | 40.0 | 0.83 | -0.130 | -0.569 | -0.53 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2179 | 1 | 0.0 | 0.00 | -1.075 | 0.579 | -1.07 | -1.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2180 | 0 |  |  |  | 1.099 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1190 | 2 | 100.0 |  | 1.601 |  | 3.22 | -0.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 2180 | 0 |  |  |  | 0.280 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.033 | -0.033 | -2.05 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1427 | 5 | 60.0 | 1.55 | 0.237 | 0.516 | 1.15 | -1.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1793 | 16 | 62.5 | 0.96 | -0.034 | -1.014 | -0.24 | -2.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2179 | 2 | 0.0 | 0.00 | -1.047 | -0.319 | -2.07 | -2.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2179 | 10 | 70.0 | 1.98 | 0.310 | -0.116 | 3.08 | -2.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2065 | 2 | 50.0 | 0.61 | -0.197 | 0.554 | -0.39 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 2179 | 5 | 20.0 | 0.34 | -0.592 | -0.202 | -2.62 | -4.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 791 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2180 | 4 | 75.0 | 3.17 | 0.560 | -1.074 | 2.24 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2179 | 3 | 0.0 | 0.00 | -1.047 | -1.144 | -3.10 | -3.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 2180 | 2 | 50.0 | 1.28 | 0.138 |  | 0.26 | -1.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2180 | 4 | 25.0 | 0.58 | -0.356 | 0.681 | -1.28 | -2.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2180 | 1 | 0.0 | 0.00 | -1.053 | 0.673 | -1.05 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2180 | 1 | 100.0 |  | 1.185 | 0.709 | 1.18 | -0.8 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2179 | 2 | 0.0 | 0.00 | -1.106 | 0.369 | -2.10 | -2.7 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2179 | 0 |  |  |  | -1.029 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1647 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2179 | 4 | 75.0 | 3.19 | 0.590 | -0.094 | 2.35 | -1.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1420 | 5 | 40.0 | 0.58 | -0.258 | 1.222 | -1.33 | -2.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2180 | 2 | 0.0 | 0.00 | -1.070 | 0.981 | -2.13 | -2.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 965 | 1 | 100.0 |  | 1.727 | 2.190 | 1.72 | -0.7 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2179 | 3 | 33.3 | 0.48 | -0.469 | 0.348 | -0.84 | -2.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2180 | 1 | 0.0 | 0.00 | -1.041 | -0.463 | -1.04 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2180 | 4 | 25.0 | 0.89 | -0.024 | 0.898 | -0.36 | -3.2 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2179 | 2 | 0.0 | 0.00 | -1.027 | -1.031 | -1.99 | -2.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2180 | 4 | 50.0 | 0.91 | -0.040 | -0.773 | -0.18 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2179 | 6 | 66.7 | 3.19 | 0.634 | -0.079 | 3.83 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 787 | 2 | 0.0 | 0.00 | -1.035 | 0.598 | -2.04 | -2.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2179 | 2 | 50.0 | 1.56 | 0.311 | 0.991 | 0.61 | -1.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2180 | 0 |  |  |  | 1.339 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1181 | 0 |  |  |  | -0.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2075 | 3 | 66.7 | 3.73 | 0.959 | -1.142 | 2.88 | -2.6 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2179 | 4 | 75.0 | 5.85 | 1.770 | -1.049 | 5.13 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2179 | 8 | 62.5 | 2.70 | 0.687 | -0.004 | 5.54 | -3.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 798 | 3 | 66.7 | 1.53 | 0.191 | 0.210 | 0.55 | -1.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 2180 | 0 |  |  |  | -1.571 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1981 | 0 |  |  |  | -1.421 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2179 | 4 | 25.0 | 0.62 | -0.292 | -0.264 | -1.20 | -2.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2180 | 9 | 55.6 | 2.54 | 0.814 | 0.224 | 7.41 | -3.2 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 2180 | 2 | 50.0 | 0.13 | -0.455 | 35.181 | -0.79 | -1.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2180 | 11 | 72.7 | 2.28 | 0.377 | -0.141 | 4.18 | -3.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2180 | 6 | 66.7 | 3.28 | 0.463 | 0.170 | 2.75 | -1.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1732 | 2 | 50.0 | 1.65 | 0.351 | -0.155 | 0.68 | -1.2 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1030 | 2 | 50.0 | 1.25 | 0.151 | -0.092 | 0.29 | -1.2 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1039 | 2 | 0.0 | 0.00 | -1.161 |  | -2.30 | -3.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2180 | 1 | 100.0 |  | 0.929 | 0.119 | 0.93 | 0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1051 | 6 | 50.0 | 0.83 | -0.106 | 0.612 | -0.53 | -3.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2180 | 1 | 0.0 | 0.00 | -1.030 | 0.636 | -1.02 | -1.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2179 | 2 | 50.0 | 1.34 | 0.187 | 0.671 | 0.36 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2179 | 1 | 0.0 | 0.00 | -1.071 | -0.349 | -1.07 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 660 | 1 | 0.0 | 0.00 | -1.102 | -1.048 | -1.04 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 842 | 0 |  |  |  | 0.543 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2179 | 2 | 0.0 | 0.00 | -1.666 | 0.429 | -3.30 | -3.5 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 723 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 2180 | 0 |  |  |  | 1.538 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1300 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2179 | 8 | 37.5 | 0.86 | -0.072 | -0.037 | -0.60 | -2.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2180 | 1 | 0.0 | 0.00 | -1.031 | 0.060 | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1685 | 4 | 50.0 | 1.07 | 0.041 | -0.768 | 0.15 | -2.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1912 | 7 | 71.4 | 2.82 | 0.549 | 0.042 | 3.86 | -1.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2179 | 8 | 50.0 | 2.03 | 0.436 | -0.315 | 3.46 | -2.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2180 | 4 | 100.0 |  | 2.458 | 0.058 | 10.19 | -0.9 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1656 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2180 | 2 | 50.0 | 1.51 | 0.283 | -1.012 | 0.55 | -1.3 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 2180 | 3 | 33.3 | 1.39 | 0.210 | 0.586 | 0.60 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1685 | 0 |  |  |  | 0.620 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2179 | 4 | 25.0 | 0.30 | -0.522 | -0.018 | -2.08 | -2.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2179 | 0 |  |  |  | 0.459 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 2023 | 8 | 62.5 | 1.25 | 0.079 | 0.202 | 0.81 | -1.7 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2180 | 0 |  |  |  | -7.597 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2180 | 1 | 100.0 |  | 0.880 |  | 0.88 | -0.6 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2180 | 2 | 50.0 | 1.35 | 0.190 | -0.720 | 0.37 | -1.0 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1745 | 1 | 100.0 |  | 1.475 | -0.634 | 1.48 | -1.0 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2179 | 2 | 50.0 | 1.35 | 0.238 | 0.790 | 0.46 | -1.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2180 | 3 | 0.0 | 0.00 | -1.274 | -1.478 | -3.12 | -3.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2179 | 2 | 50.0 | 0.72 | -0.140 | 1.630 | -0.28 | -1.2 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1493 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 2179 | 0 |  |  |  | 0.641 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2180 | 12 | 75.0 | 1.93 | 0.248 | -0.069 | 2.96 | -2.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2179 | 3 | 0.0 | 0.00 | -0.965 | 0.062 | -2.86 | -2.9 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2180 | 0 |  |  |  | 0.322 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2180 | 1 | 0.0 | 0.00 | -1.038 | -0.140 | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2179 | 1 | 100.0 |  | 1.633 | 0.452 | 1.63 | -0.8 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 387 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1599 | 0 |  |  |  | 1.037 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1797 | 5 | 20.0 | 0.48 | -0.537 | 0.295 | -0.56 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1501 | 4 | 25.0 | 0.32 | -0.534 | 0.503 | -2.06 | -3.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2179 | 3 | 0.0 | 0.00 | -0.770 | 0.665 | -2.09 | -2.6 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2179 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2180 | 0 |  |  |  | 0.386 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2179 | 1 | 100.0 |  | 1.486 |  | 1.49 | -0.2 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2180 | 4 | 50.0 | 1.74 | 0.369 |  | 1.44 | -1.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1537 | 6 | 33.3 | 1.07 | 0.060 | -0.181 | 0.29 | -3.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2180 | 3 | 33.3 | 0.45 | -0.373 | 0.816 | -1.13 | -1.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2180 | 2 | 50.0 | 3.13 | 1.189 | -0.140 | 2.34 | -2.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2179 | 8 | 62.5 | 1.20 | 0.101 |  | 0.75 | -2.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2180 | 0 |  |  |  | 0.477 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2180 | 7 | 85.7 | 8.45 | 1.148 |  | 8.29 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 2179 | 0 |  |  |  | 1.741 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2179 | 0 |  |  |  | -0.170 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2179 | 1 | 0.0 | 0.00 | -1.405 |  | -1.40 | -1.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2179 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2180 | 3 | 0.0 | 0.00 | -1.041 | 0.434 | -3.08 | -3.4 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2179 | 3 | 0.0 | 0.00 | -1.025 | 0.367 | -3.04 | -3.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2180 | 0 |  |  |  | 2.404 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2041 | 2 | 0.0 | 0.00 | -0.626 | -0.591 | -1.24 | -1.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1399 | 1 | 0.0 | 0.00 | -1.060 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2179 | 0 |  |  |  | 0.410 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1614 | 5 | 40.0 | 0.50 | -0.308 | 0.491 | -1.53 | -2.4 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2180 | 1 | 0.0 | 0.00 | -1.075 | 0.159 | -1.07 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1293 | 4 | 50.0 | 0.80 | -0.118 | 0.290 | -0.49 | -2.4 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2180 | 2 | 100.0 |  | 1.511 | 0.220 | 3.04 | -1.1 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2180 | 3 | 0.0 | 0.00 | -0.929 | 0.169 | -2.76 | -2.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2179 | 4 | 25.0 | 0.60 | -0.315 | -0.089 | -1.29 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2180 | 0 |  |  |  | 3.767 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1977 | 2 | 50.0 | 2.25 | 0.391 | 0.200 | 0.77 | -1.4 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.048 | -1.021 | -2.08 | -2.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2180 | 13 | 61.5 | 1.50 | 0.194 | -0.051 | 2.58 | -2.9 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2180 | 0 |  |  |  | 0.210 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2179 | 1 | 0.0 | 0.00 | -0.396 | 0.017 | -0.39 | -1.7 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2180 | 0 |  |  |  | 0.974 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2179 | 3 | 100.0 |  | 1.801 | 0.152 | 5.48 | -0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2180 | 0 |  |  |  | 0.783 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2180 | 2 | 100.0 |  | 1.731 | -1.179 | 3.46 | -0.6 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2180 | 2 | 50.0 | 1.07 | 0.039 | 0.440 | 0.07 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 797 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 707 | 1 | 0.0 | 0.00 | -1.046 | 0.885 | -1.04 | -1.9 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2180 | 1 | 100.0 |  | 2.517 | 1.414 | 2.52 | -0.2 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 1030 | 13 | 76.9 | 2.79 | 0.587 |  | 7.79 | -1.8 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 681 | 3 | 33.3 | 0.39 | -0.419 |  | -1.24 | -1.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2180 | 2 | 50.0 | 1.06 | 0.040 | -0.494 | 0.07 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2180 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2179 | 0 |  |  |  | 0.002 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2180 | 3 | 100.0 |  | 2.376 | 0.286 | 7.27 | -0.4 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2179 | 2 | 100.0 |  | 1.847 | 0.259 | 3.72 | -0.7 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2179 | 2 | 50.0 | 9.17 | 0.554 | 0.493 | 1.09 | -1.7 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2180 | 1 | 0.0 | 0.00 | -1.034 | -0.418 | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2044 | 4 | 75.0 | 4.16 | 0.886 | 0.248 | 3.46 | -2.2 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2180 | 3 | 33.3 | 0.63 | -0.253 | 0.715 | -0.78 | -2.7 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2179 | 3 | 100.0 |  | 2.050 | -1.100 | 6.24 | -2.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 2180 | 3 | 66.7 | 2.85 | 0.655 | -0.324 | 1.95 | -1.1 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1674 | 3 | 66.7 | 2.29 | 0.459 | -0.825 | 1.36 | -1.0 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2179 | 3 | 0.0 | 0.00 | -1.123 | 4.242 | -2.76 | -2.8 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2179 | 0 |  |  |  | 1.201 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2180 | 0 |  |  |  | -1.088 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1690 | 2 | 50.0 | 1.08 | 0.117 | -0.258 | 0.15 | -1.9 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2180 | 2 | 0.0 | 0.00 | -1.022 | 0.713 | -2.02 | -2.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 2179 | 1 | 0.0 | 0.00 | -1.030 | -0.452 | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 921 | 2 | 100.0 |  | 1.810 | 0.732 | 3.65 | 0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2180 | 2 | 50.0 | 0.81 | -0.092 |  | -0.19 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2179 | 5 | 20.0 | 0.49 | -0.275 | -0.011 | -1.38 | -3.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2180 | 1 | 0.0 | 0.00 | -1.942 | 0.914 | -1.94 | -1.9 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 846 | 5 | 40.0 | 0.42 | -0.393 | -0.179 | -1.97 | -3.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 2180 | 1 | 100.0 |  | 2.171 | 0.338 | 2.16 | -0.6 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 650 | 3 | 33.3 | 1.09 | 0.079 | 1.054 | 0.20 | -2.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2180 | 10 | 50.0 | 1.29 | 0.186 |  | 1.69 | -2.4 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2084 | 3 | 0.0 | 0.00 | -0.722 | -0.348 | -2.15 | -2.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2180 | 0 |  |  |  | 0.454 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1668 | 0 |  |  |  | 0.963 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 2091 | 14 | 64.3 | 2.32 | 0.341 | 0.195 | 4.82 | -2.3 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1666 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 945 | 8 | 62.5 | 1.09 | 0.043 | 0.462 | 0.30 | -2.2 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1677 | 3 | 66.7 | 1.48 | 0.165 | -0.093 | 0.50 | -1.0 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 2180 | 0 |  |  |  | 1.217 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2179 | 0 |  |  |  | -0.127 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2180 | 1 | 0.0 | 0.00 | -1.042 | -0.571 | -1.04 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 787 | 0 |  |  |  | -0.033 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 921 | 0 |  |  |  | 0.244 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2180 | 2 | 100.0 |  | 1.152 | 0.339 | 2.31 | -0.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2180 | 0 |  |  |  | -0.236 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 963 | 2 | 50.0 | 0.72 | -0.137 |  | -0.29 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 682 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2179 | 4 | 75.0 | 2.32 | 0.357 |  | 1.42 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2179 | 11 | 63.6 | 1.14 | 0.067 | 0.440 | 0.69 | -1.6 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2180 | 7 | 71.4 | 1.53 | 0.174 |  | 1.15 | -1.6 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 2180 | 7 | 42.9 | 1.32 | 0.202 | 1.172 | 1.33 | -3.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.076 | 0.114 | -2.13 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2180 | 0 |  |  |  | 0.262 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2180 | 3 | 33.3 | 1.11 | 0.095 |  | 0.24 | -2.2 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2180 | 0 |  |  |  | 0.836 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2180 | 1 | 0.0 | 0.00 | -1.047 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 2180 | 0 |  |  |  | -0.657 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2180 | 0 |  |  |  | 0.650 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2179 | 5 | 60.0 | 1.88 | 0.373 | -0.321 | 1.84 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2179 | 0 |  |  |  | -0.354 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1680 | 8 | 62.5 | 2.56 | 0.659 |  | 5.31 | -2.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2180 | 2 | 100.0 |  | 1.284 | 0.068 | 2.58 | -0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1656 | 2 | 50.0 | 1.11 | 0.063 | -0.336 | 0.11 | -1.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1198 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1592 | 7 | 85.7 | 16.03 | 2.617 | 0.627 | 15.10 | -0.9 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2179 | 2 | 0.0 | 0.00 | -1.069 | 0.487 | -2.13 | -2.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2179 | 3 | 33.3 | 1.60 | 0.271 | 0.899 | 0.90 | -2.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2180 | 1 | 0.0 | 0.00 | -1.033 | -0.128 | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2180 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 549 | 4 | 75.0 | 2.89 | 0.509 |  | 2.03 | -1.2 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2180 | 2 | 50.0 | 1.38 | 0.217 | -0.159 | 0.41 | -1.1 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1911 | 1 | 0.0 | 0.00 | -2.265 | -1.038 | -2.22 | -2.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2179 | 0 |  |  |  | -0.976 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2179 | 0 |  |  |  | -0.217 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2180 | 8 | 62.5 | 2.68 | 0.729 | -0.483 | 5.88 | -2.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2179 | 0 |  |  |  | -0.584 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2180 | 0 |  |  |  | 0.448 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 2180 | 5 | 20.0 | 0.28 | -0.600 |  | -2.97 | -4.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2179 | 0 |  |  |  | 0.429 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2180 | 0 |  |  |  | -1.032 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 684 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 901 | 5 | 80.0 | 3.55 | 0.558 | 1.664 | 2.79 | -1.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 610 | 0 |  |  |  | 0.357 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1051 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.227 | -0.562 | -1.22 | -1.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1155 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2041 | 0 |  |  |  | 0.307 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2180 | 2 | 0.0 | 0.00 | -1.055 | -0.744 | -2.09 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2180 | 0 |  |  |  | 0.428 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2180 | 0 |  |  |  | 0.216 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2179 | 3 | 33.3 | 1.55 | 0.192 | 0.229 | 1.00 | -2.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2179 | 0 |  |  |  | 0.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1253 | 3 | 66.7 | 3.41 | 0.859 |  | 2.56 | -1.8 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2179 | 5 | 40.0 | 0.83 | -0.121 | 0.650 | -0.65 | -3.9 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2180 | 1 | 100.0 |  | 0.754 | 12.726 | 0.75 | -0.7 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2179 | 0 |  |  |  | -1.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 334 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2180 | 5 | 60.0 | 0.96 | -0.013 | -0.555 | -0.08 | -1.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1863 | 4 | 50.0 | 0.91 | -0.044 | -1.056 | -0.20 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 2179 | 0 |  |  |  | 0.186 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2180 | 0 |  |  |  | 0.622 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2179 | 3 | 66.7 | 3.46 | 0.873 | 0.555 | 2.61 | -1.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2180 | 0 |  |  |  | 0.139 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2179 | 3 | 0.0 | 0.00 | -1.044 | 0.465 | -3.09 | -3.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2179 | 0 |  |  |  | 1.007 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2180 | 0 |  |  |  | 2.552 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 2179 | 3 | 33.3 | 1.43 | 0.626 | -1.028 | 1.15 | -2.6 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.042 | -1.094 | -1.01 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2180 | 3 | 0.0 | 0.00 | -1.017 | 0.286 | -2.94 | -3.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2179 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2179 | 0 |  |  |  | -1.106 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 1253 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2179 | 3 | 33.3 | 0.47 | -0.359 | 0.053 | -1.08 | -3.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2180 | 0 |  |  |  | 1.026 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 406 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 964 | 0 |  |  |  | 0.653 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 744 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 2180 | 1 | 0.0 | 0.00 | -1.027 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2179 | 0 |  |  |  | -0.519 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1029 | 0 |  |  |  | 1.864 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2179 | 3 | 33.3 | 0.52 | -0.329 | -0.149 | -1.00 | -1.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1652 | 6 | 83.3 | 6.44 | 0.986 | 0.149 | 6.02 | -1.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 787 | 2 | 50.0 | 0.74 | -0.133 | -1.044 | -0.27 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1635 | 2 | 0.0 | 0.00 | -1.177 | -1.358 | -1.30 | -1.6 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1355 | 13 | 84.6 | 3.89 | 0.469 | -0.165 | 6.22 | -1.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1710 | 3 | 33.3 | 0.48 | -0.248 | 0.560 | -0.75 | -1.9 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2179 | 5 | 20.0 | 0.16 | -0.721 | -1.144 | -3.52 | -3.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2180 | 1 | 0.0 | 0.00 | -1.020 | -1.026 | -1.02 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2179 | 0 |  |  |  | 0.211 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2109 | 1 | 0.0 | 0.00 | -1.061 | -1.093 | -1.06 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2180 | 0 |  |  |  | -0.597 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2180 | 0 |  |  |  | 0.438 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2179 | 7 | 85.7 | 5.26 | 0.903 |  | 6.46 | -2.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2180 | 8 | 62.5 | 1.89 | 0.458 | 1.289 | 3.64 | -2.6 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1785 | 2 | 50.0 | 1.64 | 0.350 | 0.938 | 0.68 | -1.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2180 | 9 | 22.2 | 0.30 | -0.641 |  | -5.67 | -6.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1799 | 1 | 100.0 |  | 1.198 | 0.187 | 1.20 | -0.6 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2180 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2179 | 4 | 25.0 | 0.15 | -0.651 | -0.205 | -2.56 | -2.7 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2179 | 2 | 0.0 | 0.00 | -1.047 | 0.011 | -2.08 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1033 | 4 | 50.0 | 0.66 | -0.173 | 0.533 | -0.69 | -1.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2180 | 0 |  |  |  | -0.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2179 | 0 |  |  |  | -0.332 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 2180 | 0 |  |  |  | 0.993 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1649 | 5 | 80.0 | 9.25 | 3.356 | -0.349 | 9.85 | -1.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2179 | 1 | 0.0 | 0.00 | -1.065 | -0.574 | -1.06 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 2180 | 2 | 50.0 | 1.01 | 0.006 | -0.020 | 0.01 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 887 | 1 | 0.0 | 0.00 | -1.014 | 0.176 | -1.01 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 2180 | 0 |  |  |  | -0.182 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2180 | 1 | 100.0 |  | 1.953 |  | 1.95 | -0.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2180 | 0 |  |  |  | -4.226 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2006 | 1 | 0.0 | 0.00 | -1.047 | -1.104 | -1.04 | -1.6 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2180 | 2 | 50.0 | 1.16 | 0.091 | -1.025 | 0.17 | -1.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1429 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1785 | 4 | 25.0 | 0.75 | -0.187 |  | -0.79 | -2.9 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1610 | 1 | 100.0 |  | 0.952 | 0.304 | 0.95 | -0.4 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2180 | 2 | 0.0 | 0.00 | -0.765 | 0.084 | -1.52 | -1.9 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2180 | 1 | 0.0 | 0.00 | -1.031 | -1.168 | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2180 | 6 | 50.0 | 0.75 | -0.124 | 0.602 | -0.76 | -2.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1934 | 2 | 50.0 | 0.94 | -0.027 |  | -0.06 | -1.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2180 | 11 | 63.6 | 1.62 | 0.287 |  | 3.13 | -2.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 2180 | 0 |  |  |  | -1.317 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2179 | 0 |  |  |  | 0.653 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2180 | 1 | 100.0 |  | 1.305 | -0.242 | 1.30 | -0.6 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2180 | 0 |  |  |  | -0.140 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1784 | 12 | 41.7 | 0.79 | -0.130 |  | -1.62 | -3.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 1191 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1933 | 6 | 66.7 | 3.56 | 1.019 | 1.258 | 6.17 | -2.2 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1984 | 5 | 60.0 | 1.09 | 0.040 | 0.136 | 0.19 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 774 | 3 | 33.3 | 0.49 | -0.384 | -1.030 | -1.16 | -1.9 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 845 | 2 | 50.0 | 0.81 | -0.095 |  | -0.19 | -1.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2180 | 0 |  |  |  | 0.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1958 | 1 | 0.0 | 0.00 | -1.036 | -1.041 | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2180 | 0 |  |  |  | 6.503 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1654 | 8 | 75.0 | 2.18 | 0.407 | -0.251 | 3.24 | -2.2 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2180 | 1 | 0.0 | 0.00 | -1.033 | -0.111 | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 894 | 0 |  |  |  | -0.149 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1156 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 922 | 4 | 0.0 | 0.00 | -1.036 | -1.028 | -4.06 | -4.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1096 | 5 | 100.0 |  | 0.832 | -0.081 | 4.22 | -1.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1931 | 1 | 0.0 | 0.00 | -1.020 | -1.201 | -1.02 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 911 | 1 | 0.0 | 0.00 | -1.036 | 0.240 | -1.03 | -1.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1714 | 0 |  |  |  | 1.147 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2180 | 4 | 50.0 | 0.63 | -0.219 | 1.166 | -0.89 | -1.6 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 507 | 3 | 66.7 | 1.82 | 0.289 |  | 0.86 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1431 | 10 | 80.0 | 6.65 | 1.385 |  | 14.57 | -2.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 2180 | 7 | 57.1 | 1.32 | 0.153 | 0.330 | 1.02 | -2.8 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2180 | 1 | 0.0 | 0.00 | -1.026 | -1.025 | -1.02 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 667 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1398 | 9 | 77.8 | 3.20 | 0.726 |  | 6.67 | -3.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2180 | 1 | 100.0 |  | 0.882 | 0.049 | 0.88 | 0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 629 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2180 | 2 | 50.0 | 2.45 | 0.327 | 1.268 | 1.06 | -0.8 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2180 | 2 | 50.0 | 0.37 | -0.354 | 0.128 | -0.75 | -1.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 570 | 1 | 0.0 | 0.00 | -1.060 | -1.054 | -1.06 | -1.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2180 | 1 | 0.0 | 0.00 | -1.027 | -0.492 | -1.02 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2180 | 2 | 100.0 |  | 0.859 | 1.063 | 1.72 | -0.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2179 | 7 | 85.7 | 5.78 | 0.891 |  | 6.37 | -1.2 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 883 | 1 | 0.0 | 0.00 | -1.040 | -1.049 | -1.04 | -1.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 1045 | 2 | 50.0 | 1.06 | 0.039 | -0.038 | 0.07 | -1.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1629 | 4 | 50.0 | 0.53 | -0.275 | 0.349 | -1.10 | -2.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 854 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2180 | 1 | 0.0 | 0.00 | -1.591 |  | -1.59 | -1.6 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2179 | 5 | 60.0 | 4.80 | 1.125 | 0.466 | 5.40 | -2.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1052 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2179 | 4 | 50.0 | 0.81 | -0.096 | -0.214 | -0.40 | -2.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 866 | 1 | 0.0 | 0.00 | -1.021 | 0.220 | -1.02 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1375 | 0 |  |  |  | 0.221 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2077 | 2 | 50.0 | 0.88 | -0.058 |  | -0.13 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 766 | 0 |  |  |  | 0.198 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2180 | 2 | 0.0 | 0.00 | -1.026 | 0.412 | -2.03 | -2.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2179 | 0 |  |  |  | -1.137 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 334 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1110 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1782 | 0 |  |  |  | 0.114 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1167 | 3 | 33.3 | 0.73 | -0.177 |  | -0.55 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2179 | 0 |  |  |  | 0.264 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2179 | 5 | 20.0 | 0.27 | -0.679 | 0.720 | -3.37 | -3.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2180 | 1 | 100.0 |  | 1.118 | 0.028 | 1.11 | 0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2179 | 6 | 33.3 | 0.59 | -0.381 | -1.043 | -2.33 | -3.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2081 | 3 | 100.0 |  | 0.856 |  | 2.59 | -1.2 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2179 | 9 | 55.6 | 1.50 | 0.239 |  | 2.11 | -1.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1665 | 2 | 50.0 | 1.31 | 0.168 | 1.029 | 0.32 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 788 | 3 | 66.7 | 1.82 | 0.292 | 0.966 | 0.86 | -1.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 2179 | 2 | 50.0 | 0.71 | -0.147 | 0.728 | -0.30 | -1.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2179 | 0 |  |  |  | -0.782 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 334 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1252 | 13 | 53.8 | 0.87 | -0.058 | 0.247 | -0.81 | -4.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2179 | 7 | 57.1 | 0.58 | -0.305 |  | -2.18 | -3.9 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2179 | 15 | 73.3 | 2.90 | 0.655 | 0.066 | 10.18 | -2.1 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 2180 | 6 | 50.0 | 1.50 | 0.547 |  | 2.08 | -2.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 2179 | 0 |  |  |  | -0.703 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1496 | 1 | 0.0 | 0.00 | -0.483 | 1.152 | -0.48 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 2179 | 1 | 0.0 | 0.00 | -1.091 | -0.661 | -1.08 | -1.6 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1258 | 0 |  |  |  | -0.870 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 659 | 1 | 0.0 | 0.00 | -0.431 | -0.154 | -0.43 | -1.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2179 | 4 | 50.0 | 0.97 | -0.009 | 0.986 | -0.06 | -1.7 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 1028 | 0 |  |  |  | 0.181 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2180 | 2 | 50.0 | 2.01 | 0.549 | 0.039 | 1.08 | -2.1 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2179 | 0 |  |  |  | 0.545 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1410 | 1 | 100.0 |  | 0.711 | 0.064 | 0.71 | -0.1 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2179 | 2 | 50.0 | 0.57 | -0.236 | -1.025 | -0.48 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 922 | 0 |  |  |  | 0.632 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 702 | 0 |  |  |  | 0.593 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2180 | 13 | 76.9 | 1.86 | 0.211 | -0.623 | 2.64 | -1.2 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1577 | 7 | 28.6 | 0.21 | -0.609 |  | -4.20 | -4.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2180 | 0 |  |  |  | -0.905 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2179 | 2 | 50.0 | 1.18 | 0.101 | -1.030 | 0.19 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2179 | 1 | 0.0 | 0.00 | -0.578 | -0.537 | -0.58 | -1.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1496 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2180 | 8 | 50.0 | 1.08 | 0.063 |  | 0.42 | -4.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1784 | 0 |  |  |  | 0.752 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 786 | 1 | 100.0 |  | 0.830 | -0.260 | 0.83 | -0.3 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 2180 | 1 | 0.0 | 0.00 | -1.039 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1784 | 2 | 100.0 |  | 0.668 | 0.190 | 1.34 | -1.1 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2179 | 2 | 50.0 | 1.43 | 0.235 | 0.096 | 0.45 | -1.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1803 | 2 | 100.0 |  | 2.397 | 0.936 | 4.83 | -0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 746 | 3 | 33.3 | 0.33 | -0.547 |  | -1.65 | -2.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1589 | 6 | 83.3 | 4.50 | 0.593 | -0.149 | 3.58 | -1.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2179 | 0 |  |  |  | -0.134 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2180 | 0 |  |  |  | -0.104 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 963 | 8 | 75.0 | 2.90 | 0.503 | 1.044 | 4.06 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1845 | 2 | 50.0 | 1.34 | 0.188 |  | 0.36 | -1.9 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 482 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 788 | 3 | 0.0 | 0.00 | -1.017 | 0.357 | -3.01 | -3.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2179 | 5 | 60.0 | 0.81 | -0.080 |  | -0.41 | -1.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2180 | 2 | 0.0 | 0.00 | -0.945 | 0.527 | -1.87 | -1.9 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 729 | 1 | 0.0 | 0.00 | -1.017 | 1.008 | -0.91 | -0.9 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1183 | 12 | 75.0 | 2.82 | 0.491 |  | 5.99 | -1.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1799 | 0 |  |  |  | 0.656 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1147 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2180 | 3 | 66.7 | 1.46 | 0.160 | -0.738 | 0.47 | -1.9 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1325 | 4 | 75.0 | 2.79 | 0.751 |  | 4.08 | -3.9 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1282 | 4 | 25.0 | 0.26 | -0.565 | -0.156 | -2.25 | -2.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 743 | 0 |  |  |  | -0.486 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2180 | 2 | 50.0 | 0.64 | -0.182 |  | -0.37 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2179 | 0 |  |  |  | 0.087 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1399 | 0 |  |  |  | 0.185 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1614 | 2 | 50.0 | 0.96 | -0.017 | 0.044 | -0.05 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1314 | 5 | 60.0 | 1.65 | 0.354 |  | 1.74 | -2.6 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2180 | 0 |  |  |  | 0.556 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2180 | 5 | 80.0 | 4.67 | 0.944 | -1.099 | 4.78 | -1.2 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 900 | 0 |  |  |  | 0.780 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1950 | 11 | 45.5 | 0.82 | -0.123 | -1.018 | -1.43 | -2.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2180 | 1 | 0.0 | 0.00 | -1.028 | 0.318 | -1.03 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 807 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2180 | 0 |  |  |  | -0.192 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2179 | 1 | 0.0 | 0.00 | -1.029 | 0.424 | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2179 | 0 |  |  |  | -0.536 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 900 | 0 |  |  |  | 0.151 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 681 | 0 |  |  |  | 0.020 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1783 | 3 | 66.7 | 1.62 | 0.218 | -0.550 | 0.64 | -1.0 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 943 | 6 | 83.3 | 4.33 | 0.740 | 0.213 | 4.48 | -1.7 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2179 | 0 |  |  |  | 0.171 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 860 | 0 |  |  |  | 0.513 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 590 | 0 |  |  |  | -0.378 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 793 | 5 | 80.0 | 5.45 | 0.955 |  | 4.80 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2179 | 1 | 100.0 |  | 1.936 | 1.490 | 1.93 | 0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 824 | 0 |  |  |  | 0.889 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1536 | 13 | 46.2 | 1.09 | 0.060 | 0.546 | 0.69 | -3.1 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 2015 | 6 | 66.7 | 2.31 | 0.530 |  | 3.18 | -3.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2180 | 4 | 50.0 | 2.38 | 0.472 | -0.847 | 1.87 | -1.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1960 | 9 | 22.2 | 0.40 | -0.498 | 0.088 | -4.02 | -5.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 964 | 4 | 100.0 |  | 2.244 | -0.755 | 9.22 | -0.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 745 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2180 | 0 |  |  |  | -0.665 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 661 | 4 | 75.0 | 2.32 | 0.345 |  | 1.37 | -1.6 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 902 | 0 |  |  |  | 0.529 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2179 | 1 | 0.0 | 0.00 | -1.376 |  | -1.37 | -1.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2179 | 6 | 50.0 | 1.44 | 0.267 | 0.227 | 1.52 | -3.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2179 | 1 | 0.0 | 0.00 | -0.694 | -2.205 | -0.69 | -0.9 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1728 | 4 | 75.0 | 1.98 | 0.301 | -1.016 | 1.20 | -1.2 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 660 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1493 | 4 | 75.0 | 1.77 | 0.202 | -0.628 | 0.79 | -1.0 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2179 | 5 | 40.0 | 0.54 | -0.296 |  | -1.49 | -2.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2180 | 2 | 0.0 | 0.00 | -4.997 |  | -0.24 | -0.2 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2179 | 1 | 0.0 | 0.00 | -1.353 | 0.439 | -0.67 | -1.2 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2179 | 4 | 75.0 | 2.37 | 0.505 |  | 2.01 | -1.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2180 | 0 |  |  |  | -0.178 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2180 | 5 | 40.0 | 0.72 | -0.198 | -1.018 | -1.03 | -2.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 550 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 1592 | 0 |  |  |  | 0.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 880 | 2 | 0.0 | 0.00 | -1.030 |  | -2.05 | -2.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2179 | 0 |  |  |  | -0.074 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1198 | 0 |  |  |  | 2.621 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1922 | 0 |  |  |  | -0.300 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 573 | 0 |  |  |  | -0.148 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 609 | 0 |  |  |  | -1.331 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 372 | 2 | 50.0 | 0.51 | -0.258 |  | -0.52 | -1.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 251 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 481 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 862 | 0 |  |  |  | 0.341 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1734 | 1 | 0.0 | 0.00 | -1.021 | 0.808 | -1.02 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 816 | 0 |  |  |  | 0.425 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 746 | 0 |  |  |  | -1.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 683 | 0 |  |  |  | 0.406 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2045 | 0 |  |  |  | -0.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1593 | 4 | 25.0 | 0.56 | -0.421 |  | -1.72 | -4.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 723 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2180 | 0 |  |  |  | -0.157 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1676 | 10 | 70.0 | 2.18 | 0.461 |  | 4.64 | -4.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 658 | 5 | 60.0 | 1.26 | 0.130 | 0.183 | 0.63 | -2.5 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1983 | 8 | 62.5 | 1.72 | 0.292 | 2.172 | 2.25 | -2.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2179 | 6 | 50.0 | 1.28 | 0.160 | 0.377 | 0.91 | -2.1 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2180 | 6 | 50.0 | 0.90 | -0.045 | -0.498 | -0.30 | -2.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 2180 | 1 | 100.0 |  | 1.697 |  | 1.69 | -0.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2180 | 2 | 50.0 | 1.74 | 0.404 |  | 0.79 | -1.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1216 | 0 |  |  |  | -1.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 922 | 2 | 100.0 |  | 0.615 |  | 1.23 | -0.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2179 | 7 | 42.9 | 0.89 | -0.065 | -1.087 | -0.51 | -3.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2180 | 6 | 50.0 | 0.66 | -0.186 | 0.439 | -1.12 | -2.7 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1191 | 2 | 100.0 |  | 0.613 | 0.584 | 1.23 | -0.4 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2180 | 7 | 42.9 | 0.46 | -0.312 | 0.431 | -2.19 | -2.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2180 | 1 | 100.0 |  | 1.233 | 1.134 | 1.23 | -0.6 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1962 | 0 |  |  |  | 0.805 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1642 | 5 | 40.0 | 0.82 | -0.110 |  | -0.58 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2179 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1080 | 8 | 50.0 | 1.05 | 0.037 |  | 0.24 | -3.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 824 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2180 | 2 | 0.0 | 0.00 | -1.108 | -0.878 | -1.98 | -2.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1634 | 13 | 61.5 | 2.03 | 0.511 |  | 6.70 | -4.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1146 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2179 | 0 |  |  |  | 0.218 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2179 | 2 | 100.0 |  | 0.824 | -0.383 | 1.65 | -0.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2117 | 4 | 50.0 | 1.44 | 0.244 | 0.318 | 0.94 | -1.3 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2180 | 5 | 60.0 | 4.60 | 0.819 | -0.416 | 4.13 | -1.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2180 | 2 | 0.0 | 0.00 | -1.026 | 1.134 | -2.04 | -2.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 680 | 2 | 50.0 | 1.19 | 0.106 |  | 0.20 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2179 | 12 | 66.7 | 2.11 | 0.459 |  | 5.56 | -1.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2180 | 0 |  |  |  | -0.053 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1360 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 880 | 1 | 0.0 | 0.00 | -1.585 | 0.431 | -1.58 | -1.6 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1350 | 1 | 100.0 |  | 1.045 |  | 1.04 | -0.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1632 | 6 | 16.7 | 0.16 | -0.726 | 0.653 | -4.29 | -5.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 2179 | 3 | 0.0 | 0.00 | -1.422 | 0.585 | -4.18 | -4.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1503 | 0 |  |  |  | 0.334 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2180 | 3 | 66.7 | 1.28 | 0.100 | 0.793 | 0.29 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1540 | 11 | 54.5 | 1.24 | 0.149 |  | 1.56 | -2.8 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1720 | 0 |  |  |  | 2.218 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2180 | 2 | 100.0 |  | 1.030 | 1.425 | 2.06 | -0.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 905 | 0 |  |  |  | -0.279 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 807 | 8 | 87.5 | 11.24 | 1.278 | 1.531 | 10.63 | -1.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1630 | 12 | 91.7 | 13.93 | 1.206 |  | 15.43 | -1.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2180 | 2 | 50.0 | 0.78 | -0.110 | 0.146 | -0.23 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1944 | 2 | 50.0 | 0.71 | -0.118 | 0.189 | -0.24 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2179 | 1 | 100.0 |  | 0.695 | -1.284 | 0.69 | 0.0 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1255 | 2 | 0.0 | 0.00 | -1.027 | -0.114 | -2.02 | -2.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 2180 | 3 | 100.0 |  | 0.685 | -0.354 | 2.06 | -0.0 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.188 | -0.204 | -2.36 | -2.4 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 2180 | 0 |  |  |  | 0.094 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2180 | 2 | 0.0 | 0.00 | -1.160 | 0.619 | -2.30 | -2.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 946 | 0 |  |  |  | 0.600 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2180 | 1 | 0.0 | 0.00 | -1.277 | 0.355 | -1.28 | -1.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1335 | 13 | 84.6 | 7.07 | 1.184 | 1.125 | 16.42 | -1.4 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2179 | 1 | 0.0 | 0.00 | -1.031 | -0.201 | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1029 | 0 |  |  |  | 0.440 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1786 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2180 | 8 | 62.5 | 1.08 | 0.036 | 1.495 | 0.23 | -1.6 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 406 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2180 | 1 | 100.0 |  | 2.837 | -1.110 | 2.84 | -0.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2179 | 5 | 20.0 | 0.27 | -0.608 | -1.056 | -3.01 | -3.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1153 | 4 | 25.0 | 0.47 | -0.438 |  | -1.77 | -2.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1189 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2180 | 4 | 50.0 | 0.56 | -0.223 | 0.113 | -0.89 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1186 | 3 | 33.3 | 1.15 | 0.117 |  | 0.31 | -2.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2011 | 7 | 28.6 | 0.43 | -0.457 |  | -3.19 | -4.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1965 | 6 | 66.7 | 2.28 | 0.568 | 0.167 | 3.40 | -1.6 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2179 | 2 | 50.0 | 0.62 | -0.192 | -0.021 | -0.39 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2096 | 1 | 0.0 | 0.00 | -0.672 | 0.091 | -0.67 | -0.8 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2179 | 3 | 66.7 | 2.75 | 0.617 |  | 1.84 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1696 | 3 | 33.3 | 0.75 | -0.266 |  | -0.86 | -3.2 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 785 | 4 | 50.0 | 0.73 | -0.157 | 0.085 | -0.65 | -1.7 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 1294 | 3 | 66.7 | 2.78 | 0.639 | -1.029 | 1.90 | -1.1 | 3/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1255 | 7 | 71.4 | 1.83 | 0.280 |  | 1.95 | -1.7 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1495 | 5 | 80.0 | 3.47 | 0.509 | -0.165 | 2.53 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1032 | 9 | 44.4 | 0.60 | -0.226 | 0.481 | -2.52 | -3.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1127 | 3 | 66.7 | 1.79 | 0.280 | -0.044 | 0.83 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2180 | 0 |  |  |  | -0.405 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2179 | 4 | 50.0 | 0.72 | -0.150 | 0.294 | -0.62 | -1.7 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2179 | 5 | 60.0 | 1.23 | 0.147 |  | 0.69 | -2.9 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1314 | 0 |  |  |  | 0.126 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1692 | 2 | 50.0 | 0.55 | -0.230 | -0.507 | -0.47 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1491 | 3 | 66.7 | 3.26 | 0.788 | -1.033 | 2.35 | -1.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1882 | 1 | 100.0 |  | 1.165 | -0.010 | 1.16 | -0.7 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1253 | 2 | 0.0 | 0.00 | -1.047 |  | -2.08 | -2.1 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 572 | 0 |  |  |  | -0.171 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1028 | 2 | 50.0 | 0.62 | -0.191 |  | -0.39 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1735 | 2 | 0.0 | 0.00 | -1.151 |  | -2.29 | -3.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 908 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 723 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 675 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1128 | 5 | 100.0 |  | 1.382 | -1.240 | 7.09 | -0.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2179 | 1 | 0.0 | 0.00 | -1.066 | -0.344 | -1.07 | -3.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1087 | 9 | 88.9 | 11.67 | 1.224 | 0.298 | 11.50 | -1.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 334 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 2179 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 787 | 0 |  |  |  | -0.086 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1029 | 1 | 100.0 |  | 0.613 |  | 0.61 | 0.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1096 | 6 | 66.7 | 2.58 | 0.594 | -0.043 | 3.57 | -1.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1051 | 3 | 33.3 | 0.29 | -0.480 |  | -1.44 | -2.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1030 | 5 | 60.0 | 1.11 | 0.067 |  | 0.30 | -2.8 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1822 | 1 | 0.0 | 0.00 | -1.029 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1221 | 1 | 100.0 |  | 2.065 |  | 2.07 | -0.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1361 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1730 | 4 | 25.0 | 0.16 | -0.711 | 0.775 | -2.82 | -3.3 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 942 | 2 | 0.0 | 0.00 | -1.027 | 0.274 | -2.04 | -2.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2179 | 1 | 0.0 | 0.00 | -1.028 | 0.683 | -1.03 | -1.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2179 | 1 | 100.0 |  | 0.874 | 0.082 | 0.87 | -0.5 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2179 | 2 | 0.0 | 0.00 | -1.023 | -1.053 | -2.03 | -2.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2180 | 4 | 75.0 | 2.59 | 0.418 | 0.862 | 1.67 | -1.0 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1039 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2180 | 3 | 66.7 | 1.56 | 0.192 | 0.652 | 0.57 | -1.7 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2179 | 11 | 72.7 | 2.30 | 0.477 |  | 5.30 | -1.4 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1253 | 2 | 100.0 |  | 0.654 | -0.011 | 1.31 | -0.7 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2179 | 3 | 33.3 | 0.27 | -0.494 | 0.302 | -1.48 | -1.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1942 | 7 | 85.7 | 3.64 | 0.394 | 0.613 | 2.78 | -1.2 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1790 | 7 | 57.1 | 0.70 | -0.134 |  | -0.95 | -1.7 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 2052 | 1 | 0.0 | 0.00 | -0.871 | 0.093 | -0.87 | -1.2 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2179 | 5 | 100.0 |  | 1.620 | 0.392 | 8.33 | 0.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1632 | 5 | 60.0 | 2.46 | 0.696 |  | 3.47 | -2.3 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1034 | 0 |  |  |  | 0.306 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2180 | 3 | 0.0 | 0.00 | -1.127 | 0.223 | -3.33 | -3.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2180 | 0 |  |  |  | -1.123 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1781 | 4 | 50.0 | 0.93 | -0.036 |  | -0.18 | -1.6 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 575 | 0 |  |  |  | -0.323 | 0.00 | 0.0 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 786 | 5 | 80.0 | 2.69 | 0.347 | 0.042 | 1.73 | -1.0 | 5/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 743 | 0 |  |  |  | 0.524 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2180 | 10 | 70.0 | 2.59 | 0.521 |  | 5.27 | -1.5 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1490 | 6 | 50.0 | 0.75 | -0.143 | -1.213 | -0.89 | -3.5 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 764 | 0 |  |  |  | 0.089 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2179 | 2 | 0.0 | 0.00 | -1.029 | 0.462 | -2.05 | -2.3 | 1/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 807 | 0 |  |  |  | 0.177 | 0.00 | 0.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 919 | 1 | 0.0 | 0.00 | -1.022 | 0.442 | -1.02 | -1.0 | 2/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2180 | 4 | 75.0 | 3.56 | 0.682 | 1.531 | 2.73 | -1.1 | 4/6 | iterate | `batch.fb1a15fd6100.idx-52-week-high-hold-v2__IDX-CLEO__1d` |

## Not tested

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

- Steady before ticks: +0.17R to +0.22R in every entry year 2019-2024, in-sample +0.22R vs out-of-sample +0.21R, liquid stocks +0.215R. One IDX tick each way (estimate) takes it to +0.05R, and stocks under Rp200 to -0.03R. Next: a minimum price and real tick modelling. Note: [[IDX 52-Week High Hold]].
