---
type: backtest
strategy: "[[IDX Daily Prior-Day High Break]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2009-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-12-22
---
# 2026-12-22 IDX Daily Prior-Day High Break IDX All IDX swing

**Pooled result: works on 227 of 559 stocks with trades (831 tested); pooled OOS expectancy +0.08R over 2500 trades: positive but below the gates (needs 0.15R and profit factor 1.3)**

Spec `strategies/idx-daily-prior-day-high-break.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2009-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 1 tick · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 831 / 559 / 227 |
| Positive share of stocks with trades | 40.6% |
| Median OOS expectancy (R) | -0.166 |
| Pooled OOS trades | 2500 |
| Pooled OOS expectancy (R) | 0.081 |
| Pooled OOS win rate | 38.8% |
| Pooled OOS profit factor (in R) | 1.18 |
| Average trade, % of the position (net) | 1.06 |
| Average winner, % of the position (net) | 19.32 |
| Trades reaching the 10% minimum | 18.4% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 155 / 935 / 0.198 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 2 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 2500 | ✅ |
| min_profit_factor | 1.30 | 1.18 | ❌ |
| max_drawdown_pct | 25 | 69.60 | ❌ |
| min_expectancy_r | 0.15 | 0.08 | ❌ |
| min_oos_to_is_ratio | 0.50 | 3.22 | ✅ |
| must_survive_2x_costs | True | -0.06 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **114,774,648** (14.77%), max drawdown -8.9%, 343 trades taken, 2157 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:MSJA | 3 | 100.0 |  | 3.848 |
| IDX:KOCI | 3 | 33.3 | 8.39 | 3.332 |
| IDX:KETR | 3 | 66.7 | 47.75 | 3.082 |
| IDX:BUVA | 4 | 50.0 | 6.09 | 2.864 |
| IDX:PBSA | 5 | 60.0 | 6.59 | 2.591 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:MPPA | 3 | 0.0 | 0.00 | -1.125 |
| IDX:AISA | 3 | 0.0 | 0.00 | -1.087 |
| IDX:BSBK | 5 | 0.0 | 0.00 | -1.041 |
| IDX:HMSP | 7 | 0.0 | 0.00 | -1.022 |
| IDX:MAYA | 3 | 0.0 | 0.00 | -1.005 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 4318 | 7 | 14.3 | 0.05 | -0.367 | 0.055 | -2.19 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 4320 | 4 | 25.0 | 0.18 | -0.422 | -0.138 | -1.66 | -1.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 4319 | 10 | 60.0 | 0.91 | -0.025 | -0.078 | -0.22 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1202 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 742 | 5 | 20.0 | 0.11 | -0.627 |  | -3.01 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 3731 | 4 | 50.0 | 0.79 | -0.018 | 1.660 | -0.15 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 809 | 1 | 0.0 | 0.00 | -0.444 |  | -0.43 | -0.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 4318 | 11 | 27.3 | 0.12 | -0.357 | -0.049 | -3.78 | -4.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 4319 | 11 | 63.6 | 1.32 | 0.050 | -0.149 | 0.78 | -3.0 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 4093 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2708 | 0 |  |  |  | 0.230 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 4319 | 6 | 16.7 | 0.23 | -0.440 | 0.079 | -2.61 | -3.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 3396 | 9 | 77.8 | 11.15 | 1.522 |  | 14.05 | -2.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1568 | 2 | 100.0 |  | 3.145 |  | 6.25 | -0.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 3950 | 4 | 25.0 | 0.10 | -0.394 | 0.633 | -1.53 | -2.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2481 | 7 | 57.1 | 3.52 | 0.669 |  | 4.62 | -2.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2397 | 7 | 71.4 | 12.55 | 0.868 | -0.545 | 6.14 | -1.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 4318 | 5 | 20.0 | 0.06 | -0.526 | -0.031 | -2.57 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 4317 | 10 | 40.0 | 0.63 | -0.150 | 0.060 | -1.35 | -3.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 470 | 4 | 50.0 | 1.13 | 0.091 |  | 0.28 | -1.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 4299 | 7 | 0.0 | 0.00 | -1.022 | -0.453 | -6.92 | -6.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 4307 | 8 | 25.0 | 1.12 | 0.065 | 0.681 | 0.45 | -2.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 4317 | 15 | 73.3 | 1.97 | 0.231 | 0.012 | 3.46 | -2.5 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1940 | 8 | 87.5 | 25.25 | 1.719 |  | 13.90 | -0.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 3729 | 9 | 33.3 | 1.57 | 0.320 | -0.178 | 2.79 | -2.8 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 4332 | 11 | 27.3 | 0.41 | -0.347 | -0.156 | -3.66 | -4.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 4317 | 4 | 100.0 |  | 0.899 | -0.404 | 3.61 | -1.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2060 | 6 | 33.3 | 0.79 | -0.094 | 1.926 | -0.58 | -2.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 4282 | 5 | 80.0 | 3.26 | 0.477 | -0.042 | 2.34 | -2.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 4258 | 7 | 42.9 | 2.89 | 0.997 | 0.006 | 7.00 | -2.9 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1401 | 1 | 0.0 | 0.00 | -1.037 |  | -0.85 | -0.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1168 | 5 | 60.0 | 2.37 | 0.379 |  | 1.86 | -1.8 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 3453 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 4315 | 7 | 42.9 | 0.11 | -0.394 | -0.056 | -2.72 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 4263 | 7 | 85.7 | 26.28 | 0.466 | 0.167 | 3.27 | -1.2 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 859 | 4 | 50.0 | 1.27 | 0.143 |  | 0.55 | -1.9 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 856 | 9 | 44.4 | 1.24 | 0.141 |  | 1.18 | -3.1 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2569 | 9 | 44.4 | 0.79 | -0.092 | 0.462 | -0.82 | -3.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 4316 | 13 | 38.5 | 0.36 | -0.323 | 0.159 | -4.09 | -5.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 3840 | 12 | 58.3 | 3.33 | 0.517 | -0.251 | 6.14 | -2.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2838 | 10 | 50.0 | 2.27 | 0.530 | -1.100 | 5.11 | -4.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2220 | 1 | 100.0 |  | 3.266 |  | 3.08 | -1.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 4311 | 14 | 50.0 | 0.56 | -0.169 | -0.100 | -2.20 | -3.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 855 | 3 | 66.7 | 2.93 | 0.700 |  | 2.07 | -1.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 4316 | 2 | 0.0 | 0.00 | -0.773 | 0.044 | -1.51 | -1.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 889 | 5 | 20.0 | 0.22 | -0.694 |  | -3.41 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 4319 | 10 | 70.0 | 6.63 | 0.477 | -0.375 | 4.83 | -1.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 4319 | 6 | 33.3 | 0.38 | -0.231 | 0.142 | -1.28 | -2.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 4317 | 4 | 25.0 | 0.23 | -0.372 | 0.209 | -1.42 | -2.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 4319 | 5 | 40.0 | 0.47 | -0.341 | -0.055 | -1.70 | -3.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 4316 | 8 | 37.5 | 0.80 | -0.089 | 0.024 | -0.56 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1352 | 16 | 50.0 | 1.55 | 0.209 |  | 3.31 | -3.9 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 4293 | 3 | 33.3 | 0.02 | -0.613 | 0.163 | -1.82 | -1.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1192 | 6 | 33.3 | 0.51 | -0.193 |  | -1.14 | -2.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 4309 | 7 | 28.6 | 2.11 | 0.370 | 0.169 | 2.54 | -2.1 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 4318 | 3 | 66.7 | 2.27 | 0.470 | -0.026 | 1.16 | -1.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 4319 | 10 | 20.0 | 0.57 | -0.322 | -0.007 | -3.22 | -7.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1106 | 2 | 0.0 | 0.00 | -1.125 |  | -2.24 | -2.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 3880 | 2 | 50.0 | 1.01 | 0.006 | 0.078 | 0.02 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 3710 | 11 | 45.5 | 0.37 | -0.227 |  | -2.45 | -2.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 4303 | 12 | 41.7 | 1.04 | -0.057 | 0.146 | 0.18 | -4.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 4318 | 15 | 26.7 | 0.25 | -0.447 | 0.029 | -6.54 | -7.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 4251 | 0 |  |  |  | 0.318 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 4298 | 19 | 52.6 | 1.55 | 0.231 | 0.017 | 4.09 | -3.9 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1392 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 4308 | 10 | 60.0 | 6.50 | 1.461 | 0.008 | 14.76 | -2.3 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2722 | 2 | 50.0 | 0.90 | -0.020 | -0.034 | -0.04 | -0.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2925 | 8 | 62.5 | 2.27 | 0.270 | 0.138 | 2.12 | -2.3 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 3840 | 1 | 0.0 | 0.00 | -0.489 | -0.227 | -0.49 | -0.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 4242 | 12 | 33.3 | 0.78 | -0.124 | 0.237 | -1.61 | -5.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1202 | 1 | 0.0 | 0.00 | -0.533 |  | -0.53 | -0.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1018 | 2 | 100.0 |  | 2.344 |  | 4.69 | -3.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 4250 | 6 | 50.0 | 3.28 | 0.601 | -0.328 | 3.53 | -2.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1298 | 8 | 62.5 | 2.68 | 0.469 |  | 3.73 | -2.8 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 3175 | 11 | 36.4 | 0.98 | -0.000 | -0.208 | -0.08 | -3.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 4316 | 2 | 0.0 | 0.00 | -1.180 | -0.374 | -2.29 | -2.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2804 | 3 | 0.0 | 0.00 | -0.180 | 0.143 | -0.53 | -0.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1127 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 4318 | 2 | 50.0 | 0.10 | -0.486 | 0.104 | -0.94 | -1.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 460 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1189 | 4 | 25.0 | 0.81 | -0.089 |  | -0.37 | -1.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 4318 | 5 | 20.0 | 0.41 | -0.304 | -0.180 | -1.49 | -2.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 4305 | 3 | 100.0 |  | 0.770 | 0.094 | 2.31 | -1.1 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 3746 | 4 | 25.0 | 1.09 | 0.026 |  | 0.14 | -4.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 812 | 5 | 80.0 | 5.48 | 1.313 |  | 6.62 | -1.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 4314 | 7 | 28.6 | 0.74 | -0.083 | 0.250 | -0.59 | -1.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 1977 | 7 | 57.1 | 1.40 | 0.146 |  | 0.99 | -1.3 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 4311 | 3 | 33.3 | 0.50 | -0.204 | 1.173 | -0.58 | -1.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 3422 | 3 | 33.3 | 5.46 | 2.504 | 0.001 | 7.36 | -5.1 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2942 | 0 |  |  |  | 0.429 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 4276 | 5 | 20.0 | 0.06 | -0.238 | 0.936 | -1.08 | -2.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 3477 | 5 | 20.0 | 1.97 | 0.604 | 0.930 | 2.88 | -2.2 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 4313 | 8 | 25.0 | 0.12 | -0.428 | 0.337 | -3.36 | -4.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 831 | 10 | 70.0 | 4.01 | 0.860 |  | 8.82 | -1.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 1463 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 3622 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2742 | 3 | 66.7 | 11.40 | 1.809 | -1.429 | 5.40 | -1.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2507 | 8 | 50.0 | 1.41 | 0.094 | -0.715 | 0.91 | -2.3 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 4071 | 0 |  |  |  | 0.130 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 4312 | 13 | 69.2 | 1.77 | 0.174 | 0.116 | 2.25 | -2.0 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 4087 | 7 | 42.9 | 0.27 | -0.375 | -0.306 | -2.59 | -2.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 4254 | 2 | 0.0 | 0.00 | -0.808 | -0.345 | -1.61 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 4124 | 1 | 0.0 | 0.00 | -0.369 | 2.986 | -0.37 | -0.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1393 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 3192 | 9 | 55.6 | 1.08 | 0.044 | -0.080 | 0.35 | -2.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2744 | 8 | 75.0 | 4.13 | 0.883 |  | 5.42 | -2.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1265 | 3 | 66.7 | 3.37 | 0.703 |  | 2.01 | -1.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1254 | 3 | 0.0 | 0.00 | -0.934 |  | -2.77 | -2.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2585 | 8 | 37.5 | 0.69 | -0.166 | -1.054 | -1.34 | -3.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 4313 | 0 |  |  |  | 0.220 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1557 | 12 | 50.0 | 1.24 | 0.079 |  | 0.90 | -3.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1577 | 1 | 100.0 |  | 2.011 |  | 1.83 | -1.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 226 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 851 | 3 | 33.3 | 0.63 | -0.187 |  | -0.49 | -3.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 3949 | 6 | 16.7 | 0.28 | -0.316 | 0.451 | -1.88 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 656 | 4 | 50.0 | 5.04 | 0.710 |  | 2.82 | -1.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2850 | 4 | 25.0 | 2.18 | 0.351 |  | 1.35 | -2.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1128 | 5 | 60.0 | 2.11 | 0.511 |  | 2.49 | -5.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 4318 | 10 | 40.0 | 0.92 | -0.021 | -0.081 | -0.25 | -3.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 4319 | 3 | 0.0 | 0.00 | -0.966 | -0.268 | -2.81 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1403 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 3574 | 1 | 0.0 | 0.00 | -3.313 | 0.770 | -3.31 | -4.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1274 | 5 | 40.0 | 0.77 | -0.109 |  | -0.57 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2430 | 6 | 33.3 | 0.35 | -0.231 | 1.991 | -1.37 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2844 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 3821 | 12 | 50.0 | 3.18 | 0.487 | 0.016 | 5.91 | -2.1 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 3111 | 5 | 20.0 | 0.56 | -0.327 | 0.478 | -1.51 | -2.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 4316 | 7 | 28.6 | 0.12 | -0.565 | -0.250 | -3.87 | -4.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 399 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1965 | 3 | 33.3 | 1.85 | 0.349 | 0.507 | 1.03 | -0.8 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 3910 | 13 | 61.5 | 2.09 | 0.373 | 0.144 | 4.82 | -2.2 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 4315 | 2 | 50.0 | 0.00 | -0.570 | 0.108 | -1.14 | -1.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 3165 | 3 | 0.0 | 0.00 | -0.550 |  | -1.36 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 4239 | 8 | 50.0 | 1.19 | 0.108 | 0.006 | 0.79 | -2.8 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 4259 | 6 | 50.0 | 0.65 | -0.178 | -0.227 | -0.81 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1516 | 6 | 66.7 | 2.67 | 0.370 |  | 2.21 | -3.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 4316 | 8 | 25.0 | 0.09 | -0.524 | -0.083 | -4.09 | -4.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 3144 | 4 | 50.0 | 6.09 | 2.864 |  | 11.39 | -3.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 3726 | 7 | 28.6 | 1.00 | 0.016 | 0.171 | 0.00 | -4.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 3112 | 11 | 27.3 | 0.24 | -0.279 | -0.153 | -3.03 | -4.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 3320 | 10 | 30.0 | 0.22 | -0.374 | 0.331 | -3.68 | -4.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 3892 | 5 | 60.0 | 4.04 | 1.398 | 0.326 | 6.96 | -1.6 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 4263 | 8 | 37.5 | 2.02 | 0.349 | 0.179 | 2.74 | -2.2 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 3065 | 8 | 25.0 | 0.51 | -0.179 | 0.132 | -1.44 | -2.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 4226 | 0 |  |  |  | -0.314 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 4027 | 8 | 75.0 | 3.26 | 0.359 | -0.275 | 2.83 | -1.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 4311 | 8 | 50.0 | 0.72 | -0.153 | 0.211 | -1.23 | -2.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 4112 | 8 | 75.0 | 15.71 | 1.676 | -0.372 | 13.89 | -3.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2060 | 5 | 0.0 | 0.00 | -0.760 | -0.366 | -3.73 | -3.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 3593 | 11 | 27.3 | 0.63 | -0.141 | 0.893 | -1.58 | -3.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 1740 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2760 | 4 | 25.0 | 3.70 | 0.856 | 0.190 | 3.36 | -1.9 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2553 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 3952 | 5 | 20.0 | 0.04 | -0.799 | 0.120 | -3.50 | -3.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1840 | 5 | 20.0 | 0.17 | -0.335 |  | -1.66 | -1.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 3457 | 8 | 25.0 | 0.17 | -0.438 | -0.067 | -3.42 | -3.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1475 | 1 | 100.0 |  | 0.082 |  | 0.08 | -0.5 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2019 | 2 | 0.0 | 0.00 | -1.081 |  | -2.00 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2056 | 9 | 44.4 | 0.34 | -0.239 | 0.091 | -2.13 | -2.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2833 | 8 | 75.0 | 8.02 | 0.664 |  | 5.27 | -2.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2374 | 5 | 0.0 | 0.00 | -0.756 | 1.018 | -3.58 | -3.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 223 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 3313 | 1 | 0.0 | 0.00 | -0.689 |  | -0.69 | -0.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 4270 | 4 | 100.0 |  | 0.991 | 0.431 | 3.88 | -1.5 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2325 | 0 |  |  |  | -1.196 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2480 | 4 | 25.0 | 0.23 | -0.247 | -1.053 | -0.89 | -1.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 1361 | 6 | 50.0 | 0.87 | -0.051 |  | -0.32 | -3.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1105 | 2 | 50.0 | 1.15 | 0.114 |  | 0.21 | -1.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 1922 | 3 | 66.7 | 3.07 | 0.240 | 0.643 | 0.69 | -0.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 3279 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2210 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1178 | 7 | 57.1 | 4.88 | 1.731 |  | 12.19 | -4.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 3090 | 5 | 20.0 | 1.86 | 0.726 | -1.616 | 3.40 | -3.5 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 4316 | 5 | 20.0 | 0.03 | -0.546 | 0.271 | -2.70 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1426 | 2 | 50.0 | 0.37 | -0.156 |  | -0.31 | -1.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1489 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 4307 | 5 | 0.0 | 0.00 | -0.907 | -0.244 | -4.44 | -4.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2264 | 11 | 72.7 | 2.97 | 0.408 |  | 4.50 | -2.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2025 | 6 | 0.0 | 0.00 | -0.786 |  | -4.60 | -4.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 3000 | 1 | 100.0 |  | 0.507 |  | 0.50 | -0.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 792 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 332 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 3960 | 8 | 25.0 | 0.73 | -0.155 | -0.896 | -1.29 | -7.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 3491 | 0 |  |  |  | -0.114 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 4019 | 6 | 66.7 | 4.83 | 0.871 | -0.193 | 5.28 | -1.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 3392 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 4305 | 8 | 37.5 | 0.69 | -0.094 | -0.112 | -0.75 | -2.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 4227 | 8 | 37.5 | 0.70 | -0.176 | -0.558 | -1.45 | -4.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 3766 | 7 | 57.1 | 5.71 | 1.065 | 0.224 | 7.50 | -5.5 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2198 | 1 | 100.0 |  | 0.776 | 0.628 | 0.78 | -7.1 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 392 | 3 | 33.3 | 0.61 | -0.174 |  | -0.53 | -1.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 4274 | 11 | 18.2 | 0.88 | -0.056 | -0.343 | -0.68 | -3.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1417 | 12 | 50.0 | 1.25 | 0.083 |  | 1.06 | -3.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2838 | 6 | 33.3 | 0.32 | -0.506 | -0.523 | -3.00 | -4.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 966 | 2 | 0.0 | 0.00 | -0.800 |  | -1.59 | -1.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 3170 | 13 | 46.2 | 3.58 | 0.475 |  | 6.23 | -2.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 4319 | 3 | 33.3 | 0.05 | -0.698 | 0.224 | -2.07 | -2.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2159 | 1 | 0.0 | 0.00 | -1.156 |  | -1.16 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2815 | 1 | 0.0 | 0.00 | -1.062 |  | -1.05 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 3147 | 3 | 66.7 | 4.85 | 0.163 | -0.386 | 0.49 | -0.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 4022 | 5 | 40.0 | 6.55 | 0.251 |  | 1.26 | -2.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 788 | 8 | 50.0 | 1.11 | 0.044 |  | 0.32 | -2.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 4317 | 14 | 42.9 | 1.55 | 0.195 | 0.388 | 2.67 | -5.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1181 | 2 | 50.0 | 4.52 | 0.194 |  | 0.38 | -0.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2018 | 10 | 40.0 | 0.87 | -0.054 |  | -0.56 | -3.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2547 | 6 | 50.0 | 4.42 | 2.142 |  | 4.06 | -4.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 4318 | 16 | 50.0 | 1.52 | 0.204 | -0.037 | 3.16 | -3.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 778 | 5 | 40.0 | 5.76 | 1.410 |  | 6.93 | -1.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 3540 | 3 | 0.0 | 0.00 | -1.005 | 0.221 | -2.98 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1381 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 4317 | 8 | 25.0 | 0.27 | -0.432 | 0.566 | -3.41 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 4113 | 0 |  |  |  | -0.471 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 3190 | 11 | 54.5 | 3.56 | 0.730 | -0.855 | 8.19 | -2.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 3158 | 0 |  |  |  | 0.928 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1585 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1026 | 7 | 85.7 | 15.05 | 0.954 |  | 6.81 | -1.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1040 | 6 | 50.0 | 0.98 | -0.003 |  | -0.04 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 3274 | 9 | 44.4 | 1.44 | 0.197 | 0.307 | 1.72 | -2.7 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1024 | 4 | 50.0 | 8.41 | 2.457 |  | 9.64 | -3.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 3323 | 4 | 25.0 | 0.32 | -0.460 | -0.052 | -1.84 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 4085 | 10 | 30.0 | 1.45 | 0.196 | -0.106 | 1.85 | -4.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2895 | 7 | 57.1 | 0.99 | -0.007 |  | -0.03 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 654 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 842 | 7 | 85.7 | 9.91 | 1.436 |  | 10.42 | -1.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 4225 | 3 | 66.7 | 2.04 | 0.214 | -0.166 | 0.64 | -1.2 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 724 | 2 | 50.0 | 0.01 | -0.543 |  | -1.08 | -1.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 1703 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1085 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2258 | 11 | 45.5 | 1.01 | 0.006 | 0.612 | 0.04 | -4.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2995 | 5 | 0.0 | 0.00 | -0.937 | -1.076 | -4.59 | -4.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1683 | 1 | 100.0 |  | 0.390 |  | 0.39 | -0.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1896 | 7 | 42.9 | 1.27 | 0.081 |  | 0.56 | -6.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 4278 | 6 | 66.7 | 4.69 | 0.970 | -0.099 | 5.84 | -1.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 4177 | 6 | 50.0 | 0.27 | -0.225 | 0.102 | -1.35 | -2.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 484 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 4315 | 4 | 25.0 | 0.02 | -0.614 | -0.397 | -2.44 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 4080 | 0 |  |  |  | -0.362 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1684 | 3 | 33.3 | 0.31 | -0.245 |  | -0.73 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 3849 | 5 | 80.0 | 5.08 | 0.912 | 0.136 | 4.55 | -2.6 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 3343 | 9 | 55.6 | 1.89 | 0.360 | -0.350 | 3.15 | -3.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 1956 | 10 | 40.0 | 1.15 | 0.052 | 1.064 | 0.53 | -2.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 4170 | 3 | 66.7 | 0.75 | -0.086 | -0.689 | -0.27 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2063 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 4319 | 4 | 25.0 | 0.07 | -0.723 | 0.045 | -2.87 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2913 | 1 | 0.0 | 0.00 | -1.925 | -0.071 | -1.92 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1749 | 10 | 50.0 | 0.72 | -0.119 |  | -1.23 | -3.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2344 | 4 | 75.0 | 1.94 | 0.271 | 0.444 | 1.06 | -1.4 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2108 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 3283 | 6 | 33.3 | 1.15 | 0.069 |  | 0.38 | -2.1 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 3248 | 0 |  |  |  | -1.128 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2062 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 3309 | 9 | 44.4 | 0.97 | -0.007 | -0.474 | -0.12 | -4.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 4083 | 3 | 0.0 | 0.00 | -0.670 | 3.335 | -1.97 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 4126 | 4 | 25.0 | 0.26 | -0.588 | 0.605 | -2.31 | -3.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2871 | 5 | 40.0 | 3.05 | 1.166 | 0.791 | 5.65 | -2.9 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 391 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1593 | 1 | 100.0 |  | 1.722 |  | 1.71 | -0.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1473 | 1 | 100.0 |  | 0.621 |  | 0.61 | -1.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 4286 | 10 | 40.0 | 0.82 | -0.093 | -1.107 | -0.66 | -3.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 3138 | 1 | 0.0 | 0.00 | -0.038 |  | -0.04 | -1.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2770 | 2 | 0.0 | 0.00 | -0.715 |  | -1.42 | -1.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 4099 | 5 | 20.0 | 0.06 | -0.729 | -0.107 | -3.60 | -3.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 3989 | 0 |  |  |  | -0.614 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1435 | 2 | 0.0 | 0.00 | -1.023 |  | -1.95 | -3.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 1919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 3911 | 4 | 50.0 | 6.72 | 0.896 | -1.143 | 3.57 | -2.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2333 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 4021 | 3 | 66.7 | 11.06 | 1.611 | -1.036 | 4.76 | -1.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2267 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 3960 | 1 | 100.0 |  | 0.351 | -0.734 | 0.35 | -1.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 4249 | 3 | 33.3 | 4.12 | 1.864 | -0.266 | 5.48 | -3.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 4288 | 3 | 33.3 | 0.69 | -0.121 | 0.020 | -0.37 | -1.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2814 | 9 | 44.4 | 2.25 | 0.445 | -0.523 | 3.94 | -2.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 3873 | 7 | 28.6 | 0.51 | -0.145 | 0.008 | -1.02 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 3499 | 0 |  |  |  | 0.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2025 | 5 | 0.0 | 0.00 | -0.629 |  | -3.10 | -3.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 566 | 1 | 0.0 | 0.00 | -1.418 |  | -1.41 | -3.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1383 | 3 | 33.3 | 0.22 | -0.564 |  | -1.68 | -1.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2493 | 4 | 25.0 | 0.06 | -0.773 |  | -2.95 | -2.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1610 | 1 | 0.0 | 0.00 | -1.068 |  | -1.06 | -1.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 4318 | 5 | 20.0 | 0.49 | -0.227 | -0.392 | -1.14 | -2.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1285 | 11 | 18.2 | 0.04 | -0.466 |  | -4.96 | -5.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 3821 | 14 | 28.6 | 1.95 | 0.233 | 0.267 | 3.20 | -3.4 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 4293 | 4 | 25.0 | 0.46 | -0.406 | 0.044 | -1.63 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2938 | 3 | 33.3 | 0.13 | -0.628 | 0.314 | -1.84 | -2.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 1467 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1963 | 1 | 0.0 | 0.00 | -1.036 | -1.101 | -1.03 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 4134 | 1 | 0.0 | 0.00 | -1.144 | -0.342 | -1.14 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 3317 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2108 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 4161 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1920 | 2 | 0.0 | 0.00 | -0.587 |  | -1.17 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 4239 | 2 | 0.0 | 0.00 | -1.110 | 0.565 | -2.18 | -2.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 3976 | 1 | 0.0 | 0.00 | -0.022 | 0.759 | -0.02 | -0.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2606 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 3651 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2477 | 4 | 75.0 | 3.55 | 0.153 |  | 0.61 | -0.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 798 | 2 | 0.0 | 0.00 | -1.076 |  | -2.14 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 699 | 8 | 87.5 | 97.34 | 1.855 |  | 15.20 | -1.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2832 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 987 | 5 | 60.0 | 3.47 | 1.037 |  | 5.21 | -2.8 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 4092 | 5 | 40.0 | 1.78 | 0.397 | -0.202 | 1.91 | -6.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 682 | 3 | 100.0 |  | 3.848 |  | 11.85 | -1.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2529 | 7 | 28.6 | 1.61 | 0.310 | -0.627 | 2.08 | -3.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 3865 | 2 | 50.0 | 5.73 | 1.237 | -0.432 | 2.46 | -3.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 4309 | 0 |  |  |  | 0.375 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 4001 | 1 | 100.0 |  | 0.919 |  | 0.91 | -1.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 3885 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2620 | 0 |  |  |  | -0.474 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 4289 | 7 | 14.3 | 0.12 | -0.538 | 0.331 | -3.71 | -4.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2027 | 10 | 10.0 | 0.04 | -0.389 | 0.821 | -3.81 | -3.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 3376 | 13 | 53.8 | 0.78 | -0.089 | 0.973 | -1.22 | -4.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2595 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 1948 | 5 | 60.0 | 6.59 | 2.591 |  | 13.15 | -3.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 3861 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2240 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 4044 | 1 | 100.0 |  | 1.523 | -1.178 | 1.52 | -2.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1582 | 2 | 50.0 | 2.17 | 0.601 |  | 1.19 | -1.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 3180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 3541 | 7 | 57.1 | 0.71 | -0.078 |  | -0.55 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 903 | 2 | 50.0 | 512.03 | 13.820 |  | 27.58 | -2.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2561 | 5 | 40.0 | 1.55 | 0.210 |  | 1.01 | -2.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2607 | 5 | 20.0 | 0.18 | -0.312 | 0.352 | -1.52 | -2.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2160 | 4 | 50.0 | 0.38 | -0.325 |  | -1.30 | -2.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 814 | 5 | 80.0 | 17.90 | 1.037 |  | 5.25 | -1.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 566 | 1 | 0.0 | 0.00 | -0.204 |  | -0.20 | -0.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 3002 | 0 |  |  |  | -0.742 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 640 | 2 | 50.0 | 1.26 | 0.010 |  | 0.02 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2277 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2051 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 3827 | 0 |  |  |  | 1.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1664 | 1 | 0.0 | 0.00 | -1.044 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 1850 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1670 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 933 | 9 | 77.8 | 6.43 | 0.690 |  | 6.32 | -1.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1544 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 3780 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 3793 | 0 |  |  |  | 0.829 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2821 | 5 | 40.0 | 1.75 | 0.416 | 0.128 | 2.01 | -2.7 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 788 | 5 | 20.0 | 0.51 | -0.243 |  | -1.23 | -1.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 922 | 3 | 66.7 | 1.37 | 0.135 |  | 0.39 | -2.1 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 4173 | 6 | 33.3 | 0.47 | -0.172 | 0.787 | -1.03 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 3678 | 2 | 0.0 | 0.00 | -0.859 | -0.319 | -1.71 | -1.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 963 | 3 | 66.7 | 47.75 | 3.082 |  | 9.40 | -0.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 775 | 3 | 33.3 | 1.67 | 0.495 |  | 1.42 | -3.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 683 | 4 | 0.0 | 0.00 | -0.849 |  | -3.35 | -3.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 4102 | 6 | 66.7 | 2.40 | 0.248 | -0.514 | 1.47 | -1.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2016 | 4 | 50.0 | 4.55 | 0.805 | 0.233 | 3.22 | -2.8 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2176 | 0 |  |  |  | -1.471 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 3543 | 0 |  |  |  | 0.011 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 3512 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 4210 | 0 |  |  |  | -0.058 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 4316 | 3 | 33.3 | 0.42 | -0.469 | 0.084 | -1.42 | -1.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 3866 | 1 | 0.0 | 0.00 | -1.093 | 1.378 | -1.05 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 4259 | 2 | 0.0 | 0.00 | -0.400 | -0.320 | -0.80 | -2.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 3565 | 0 |  |  |  | 0.166 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 3092 | 1 | 0.0 | 0.00 | -0.384 | -0.175 | -0.38 | -0.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 3808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1512 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 3841 | 5 | 20.0 | 0.76 | -0.207 |  | -1.11 | -6.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1660 | 7 | 57.1 | 1.97 | 0.187 |  | 1.29 | -2.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1199 | 1 | 0.0 | 0.00 | -1.047 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 4229 | 4 | 0.0 | 0.00 | -0.726 | 1.061 | -2.87 | -2.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2139 | 2 | 0.0 | 0.00 | -0.688 | -1.844 | -1.37 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 4217 | 5 | 20.0 | 0.34 | -0.225 | -0.858 | -1.13 | -3.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 3211 | 4 | 0.0 | 0.00 | -0.598 | 1.694 | -2.37 | -2.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 553 | 5 | 80.0 | 2.63 | 0.347 |  | 1.72 | -1.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 4272 | 0 |  |  |  | 0.356 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1601 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2281 | 4 | 50.0 | 0.86 | -0.057 | -0.290 | -0.24 | -5.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 4092 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 3515 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 3741 | 0 |  |  |  | 1.524 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 3493 | 2 | 0.0 | 0.00 | -1.105 |  | -2.20 | -2.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 3934 | 1 | 0.0 | 0.00 | -0.573 | -0.430 | -0.57 | -0.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 1822 | 5 | 20.0 | 0.12 | -0.763 | -0.420 | -3.74 | -5.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 3220 | 7 | 0.0 | 0.00 | -0.500 | 1.105 | -3.45 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 4049 | 3 | 33.3 | 3.86 | 0.552 | -0.292 | 1.64 | -1.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 617 | 1 | 0.0 | 0.00 | -1.034 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 869 | 2 | 50.0 | 6.09 | 2.838 |  | 5.58 | -1.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 599 | 4 | 50.0 | 3.27 | 1.109 |  | 4.40 | -4.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1052 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 3866 | 0 |  |  |  | 0.803 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1154 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 1994 | 1 | 100.0 |  | 0.094 |  | 0.09 | -0.7 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 3789 | 3 | 33.3 | 0.09 | -0.412 |  | -1.23 | -1.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2395 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 3967 | 6 | 33.3 | 1.09 | 0.042 | 1.443 | 0.23 | -3.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 4191 | 0 |  |  |  | -1.047 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 4256 | 2 | 50.0 | 0.23 | -0.410 | 0.255 | -0.82 | -1.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1247 | 2 | 50.0 | 3.16 | 1.182 |  | 2.32 | -2.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 3930 | 0 |  |  |  | -0.414 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2455 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 4315 | 3 | 33.3 | 0.01 | -0.694 | 0.080 | -2.07 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2182 | 10 | 50.0 | 3.79 | 0.580 |  | 5.88 | -2.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1782 | 1 | 0.0 | 0.00 | -1.392 |  | -1.38 | -1.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 3355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 340 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 4235 | 0 |  |  |  | 0.100 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 3208 | 1 | 100.0 |  | 2.843 | -0.456 | 2.79 | -0.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 4107 | 2 | 50.0 | 0.13 | -0.350 | -0.954 | -0.70 | -0.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2757 | 7 | 14.3 | 0.14 | -0.617 |  | -4.25 | -5.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 3513 | 2 | 50.0 | 0.34 | -0.341 | -1.085 | -0.68 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 3176 | 0 |  |  |  | -1.065 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 3229 | 2 | 50.0 | 3.00 | 0.613 | -0.662 | 1.22 | -1.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 3405 | 1 | 0.0 | 0.00 | -1.057 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 3253 | 4 | 75.0 | 0.86 | -0.038 | -0.382 | -0.13 | -1.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 4317 | 0 |  |  |  | -0.168 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 3522 | 7 | 14.3 | 0.09 | -0.602 | -0.608 | -4.15 | -4.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 961 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2266 | 9 | 33.3 | 0.68 | -0.129 | 0.187 | -1.18 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 4189 | 0 |  |  |  | -0.474 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 965 | 4 | 25.0 | 0.35 | -0.526 |  | -2.09 | -2.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 735 | 5 | 40.0 | 1.64 | 0.314 |  | 1.53 | -2.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 3122 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 4275 | 2 | 0.0 | 0.00 | -0.404 | 0.311 | -0.81 | -0.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1030 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 4249 | 5 | 40.0 | 1.57 | 0.135 | 0.142 | 0.67 | -2.0 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1642 | 1 | 100.0 |  | 0.228 |  | 0.23 | -0.7 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 787 | 4 | 75.0 | 1.78 | 0.222 |  | 0.87 | -2.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1328 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1703 | 6 | 16.7 | 0.08 | -0.626 | 0.504 | -3.66 | -4.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 966 | 5 | 0.0 | 0.00 | -1.041 |  | -5.09 | -5.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2061 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2445 | 0 |  |  |  | 0.819 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 4257 | 5 | 40.0 | 0.65 | -0.224 | 0.576 | -1.15 | -4.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 4116 | 5 | 80.0 | 4.98 | 0.866 | 0.313 | 4.36 | -1.7 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 1890 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2926 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 4308 | 3 | 0.0 | 0.00 | -1.125 | -0.135 | -3.32 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 3461 | 2 | 0.0 | 0.00 | -1.283 | -1.054 | -2.55 | -2.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2089 | 0 |  |  |  | -0.872 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1771 | 1 | 100.0 |  | 3.033 |  | 2.93 | -0.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 1638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1796 | 3 | 0.0 | 0.00 | -0.639 |  | -1.90 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 3649 | 1 | 0.0 | 0.00 | -0.566 | -1.267 | -0.57 | -0.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2585 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 4061 | 1 | 100.0 |  | 1.449 | -0.100 | 1.45 | -0.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1034 | 7 | 57.1 | 1.57 | 0.142 |  | 0.99 | -2.0 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 3318 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2149 | 1 | 0.0 | 0.00 | -1.083 | -0.297 | -1.08 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 4192 | 1 | 100.0 |  | 1.968 | -0.909 | 1.97 | -0.8 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1571 | 1 | 0.0 | 0.00 | -0.279 |  | -0.28 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 3265 | 2 | 50.0 | 2.76 | 0.093 | -0.872 | 0.18 | -0.3 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 3349 | 7 | 42.9 | 1.29 | 0.107 | -0.489 | 0.72 | -2.9 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 863 | 1 | 0.0 | 0.00 | -0.041 |  | -0.04 | -0.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 3717 | 0 |  |  |  | -0.521 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2789 | 1 | 0.0 | 0.00 | -1.146 | -0.111 | -1.15 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2443 | 0 |  |  |  | -0.203 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 1890 | 3 | 66.7 | 2.24 | 0.446 |  | 1.32 | -1.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 4316 | 3 | 0.0 | 0.00 | -0.395 | -0.649 | -1.18 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1416 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1613 | 6 | 66.7 | 1.18 | 0.315 |  | 0.39 | -1.6 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 3947 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2173 | 3 | 33.3 | 0.31 | -0.400 | -0.149 | -1.20 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2191 | 4 | 25.0 | 0.02 | -0.524 |  | -2.08 | -2.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 1596 | 3 | 66.7 | 0.94 | -0.018 |  | -0.07 | -1.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 3361 | 0 |  |  |  | 0.189 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 4222 | 4 | 50.0 | 1.82 | 0.360 | 0.127 | 1.41 | -2.8 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 3941 | 3 | 0.0 | 0.00 | -0.459 | -0.161 | -1.37 | -1.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 3985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1784 | 2 | 100.0 |  | 0.661 | -0.798 | 1.32 | -1.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 756 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1733 | 0 |  |  |  | 1.057 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1900 | 3 | 66.7 | 50.19 | 0.949 |  | 2.85 | -2.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 775 | 6 | 33.3 | 0.29 | -0.355 |  | -2.12 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 844 | 2 | 50.0 | 1.86 | 0.304 |  | 0.60 | -0.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 3660 | 0 |  |  |  | 0.845 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1833 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2631 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1658 | 8 | 37.5 | 1.56 | 0.210 |  | 1.63 | -3.2 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 3551 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1155 | 2 | 0.0 | 0.00 | -0.963 |  | -1.92 | -1.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 332 | 1 | 0.0 | 0.00 | -0.560 |  | -0.56 | -0.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1077 | 2 | 50.0 | 10.80 | 1.090 |  | 2.17 | -2.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1916 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 912 | 1 | 0.0 | 0.00 | -0.651 |  | -0.65 | -0.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1716 | 0 |  |  |  | 1.404 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2094 | 4 | 25.0 | 4.87 | 1.593 | -1.015 | 6.25 | -5.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 3037 | 5 | 0.0 | 0.00 | -0.561 | -0.597 | -2.78 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 511 | 3 | 33.3 | 0.57 | -0.160 |  | -0.49 | -1.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1400 | 1 | 100.0 |  | 0.219 |  | 0.22 | -0.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 3251 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2779 | 0 |  |  |  | -1.217 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 669 | 6 | 16.7 | 0.59 | -0.248 |  | -1.51 | -4.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1313 | 1 | 100.0 |  | 8.477 |  | 8.48 | -0.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2829 | 3 | 66.7 | 6.13 | 1.913 |  | 5.71 | -1.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 624 | 4 | 25.0 | 0.55 | -0.110 |  | -0.44 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 4102 | 0 |  |  |  | 0.037 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2843 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 574 | 1 | 0.0 | 0.00 | -1.062 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2411 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 3897 | 5 | 40.0 | 1.96 | 0.494 | -0.691 | 2.38 | -3.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 3905 | 3 | 0.0 | 0.00 | -0.648 | -0.364 | -1.94 | -4.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 883 | 7 | 42.9 | 0.62 | -0.175 |  | -1.25 | -3.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 991 | 9 | 55.6 | 1.77 | 0.234 |  | 2.07 | -2.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1596 | 6 | 83.3 | 6.66 | 1.005 |  | 6.14 | -3.1 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 855 | 1 | 0.0 | 0.00 | -0.321 |  | -0.32 | -0.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2691 | 1 | 0.0 | 0.00 | -0.237 |  | -0.24 | -0.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 4153 | 0 |  |  |  | -0.589 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1053 | 4 | 0.0 | 0.00 | -0.551 |  | -2.19 | -2.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 3562 | 9 | 33.3 | 0.31 | -0.318 | 0.450 | -2.84 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 865 | 2 | 0.0 | 0.00 | -0.723 |  | -1.44 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1360 | 5 | 40.0 | 0.17 | -0.535 |  | -2.65 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2051 | 1 | 100.0 |  | 0.033 |  | 0.03 | -0.4 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 767 | 3 | 0.0 | 0.00 | -0.778 |  | -2.31 | -2.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2791 | 0 |  |  |  | 1.597 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2905 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1110 | 1 | 0.0 | 0.00 | -0.525 |  | -0.52 | -1.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1769 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1161 | 1 | 0.0 | 0.00 | -1.063 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 661 | 2 | 50.0 | 0.61 | -0.203 |  | -0.41 | -1.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2194 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 3550 | 7 | 42.9 | 0.22 | -0.405 | 0.018 | -2.81 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 3378 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 3980 | 0 |  |  |  | -0.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2007 | 8 | 50.0 | 0.80 | -0.079 |  | -0.66 | -2.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 3390 | 1 | 0.0 | 0.00 | -1.107 | -0.592 | -1.11 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 767 | 2 | 50.0 | 2.92 | 1.082 |  | 2.13 | -1.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 3260 | 1 | 100.0 |  | 1.572 |  | 1.57 | -0.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 894 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 3176 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1241 | 1 | 100.0 |  | 0.766 |  | 0.76 | -1.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2315 | 1 | 0.0 | 0.00 | -1.050 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 3367 | 2 | 0.0 | 0.00 | -1.098 | -0.240 | -2.18 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 3014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 4010 | 6 | 16.7 | 0.14 | -0.290 | 0.016 | -1.73 | -2.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 3436 | 0 |  |  |  | -0.622 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1259 | 2 | 50.0 | 0.43 | -0.220 |  | -0.44 | -0.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 663 | 2 | 0.0 | 0.00 | -0.807 |  | -1.61 | -1.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 3055 | 5 | 40.0 | 1.99 | 0.509 | 1.510 | 2.49 | -4.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 4284 | 3 | 66.7 | 5.65 | 1.862 | -0.197 | 5.60 | -1.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2772 | 2 | 0.0 | 0.00 | -0.681 |  | -1.36 | -1.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1410 | 1 | 100.0 |  | 0.778 |  | 0.78 | -0.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 4159 | 4 | 25.0 | 1.01 | 0.009 | -0.617 | 0.01 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 923 | 8 | 37.5 | 0.95 | -0.015 |  | -0.15 | -2.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 702 | 2 | 0.0 | 0.00 | -0.709 |  | -1.41 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 3199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1581 | 1 | 0.0 | 0.00 | -1.042 |  | -1.04 | -1.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 3739 | 1 | 0.0 | 0.00 | -0.240 | -0.276 | -0.24 | -0.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 3973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 4232 | 8 | 25.0 | 0.50 | -0.315 | 1.540 | -2.53 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1471 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2715 | 0 |  |  |  | -0.436 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1788 | 2 | 0.0 | 0.00 | -0.547 |  | -1.09 | -1.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2633 | 0 |  |  |  | -1.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 787 | 3 | 0.0 | 0.00 | -0.636 |  | -1.90 | -2.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 3790 | 3 | 0.0 | 0.00 | -1.087 | -0.263 | -3.22 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1747 | 3 | 33.3 | 1.43 | 0.214 |  | 0.62 | -2.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 4052 | 2 | 50.0 | 0.38 | -0.324 | 0.405 | -0.65 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1748 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 739 | 3 | 33.3 | 8.39 | 3.332 |  | 9.83 | -2.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1591 | 2 | 0.0 | 0.00 | -0.687 |  | -1.37 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 4004 | 1 | 100.0 |  | 0.176 |  | 0.18 | -0.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 3146 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 937 | 2 | 50.0 | 0.15 | -0.460 |  | -0.92 | -2.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1802 | 2 | 0.0 | 0.00 | -0.513 |  | -1.02 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 486 | 1 | 100.0 |  | 0.405 |  | 0.41 | -0.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 628 | 4 | 50.0 | 1.00 | 0.004 |  | -0.01 | -3.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 780 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2039 | 1 | 100.0 |  | 2.936 |  | 2.93 | -0.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 521 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 4020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1182 | 7 | 42.9 | 3.04 | 0.449 |  | 3.12 | -2.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1802 | 1 | 100.0 |  | 0.634 |  | 0.63 | -0.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1145 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 3727 | 4 | 0.0 | 0.00 | -0.907 |  | -3.57 | -3.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1296 | 4 | 25.0 | 0.13 | -0.410 |  | -1.63 | -4.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1282 | 4 | 75.0 | 3.03 | 0.539 |  | 2.15 | -1.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 713 | 4 | 25.0 | 4.05 | 1.669 |  | 6.51 | -5.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2741 | 4 | 25.0 | 2.37 | 0.799 |  | 3.09 | -2.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 3319 | 3 | 0.0 | 0.00 | -0.722 |  | -2.14 | -2.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1380 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1598 | 1 | 100.0 |  | 1.637 |  | 1.63 | -1.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1210 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 3168 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 1933 | 0 |  |  |  | -1.376 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 901 | 6 | 16.7 | 0.47 | -0.227 |  | -1.37 | -2.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1814 | 1 | 0.0 | 0.00 | -0.965 |  | -0.96 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 3436 | 4 | 0.0 | 0.00 | -0.692 |  | -2.73 | -2.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 808 | 2 | 50.0 | 13.73 | 0.147 |  | 0.29 | -2.3 | 3/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2267 | 0 |  |  |  | -0.168 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 3328 | 4 | 0.0 | 0.00 | -0.728 |  | -2.88 | -3.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 3281 | 2 | 50.0 | 1.54 | 0.070 | -0.207 | 0.14 | -0.4 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 901 | 4 | 25.0 | 0.20 | -0.532 |  | -2.12 | -4.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 667 | 2 | 100.0 |  | 3.859 |  | 7.81 | -3.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1784 | 2 | 0.0 | 0.00 | -0.602 |  | -1.20 | -1.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 934 | 1 | 0.0 | 0.00 | -0.664 |  | -0.66 | -0.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2161 | 2 | 0.0 | 0.00 | -0.315 | 0.001 | -0.63 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 835 | 4 | 50.0 | 4.79 | 2.135 |  | 8.41 | -1.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 594 | 1 | 0.0 | 0.00 | -0.477 |  | -0.48 | -0.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 779 | 2 | 50.0 | 11.70 | 5.612 |  | 11.10 | -1.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 4095 | 0 |  |  |  | -0.583 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 825 | 7 | 42.9 | 1.25 | 0.126 |  | 0.84 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 663 | 3 | 33.3 | 0.32 | -0.486 |  | -1.46 | -2.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1526 | 1 | 0.0 | 0.00 | -1.023 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 1954 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 3004 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1819 | 9 | 22.2 | 1.54 | 0.121 |  | 1.39 | -2.4 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 950 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 739 | 6 | 50.0 | 0.56 | -0.216 |  | -1.31 | -3.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2512 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 657 | 4 | 50.0 | 4.88 | 0.931 |  | 3.73 | -1.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 885 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 4059 | 2 | 50.0 | 0.09 | -0.070 | -0.554 | -0.14 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2197 | 7 | 57.1 | 4.28 | 0.684 | 1.084 | 4.79 | -2.3 | 5/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 3931 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1697 | 4 | 0.0 | 0.00 | -0.831 |  | -3.28 | -3.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 584 | 1 | 100.0 |  | 0.954 |  | 0.95 | -1.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1452 | 2 | 0.0 | 0.00 | -0.612 |  | -1.21 | -1.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 3976 | 2 | 0.0 | 0.00 | -0.438 | -1.054 | -0.87 | -2.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2455 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 3900 | 0 |  |  |  | -0.298 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 3573 | 0 |  |  |  | -1.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 3294 | 3 | 66.7 | 2.52 | 0.557 | -0.777 | 1.66 | -3.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 4218 | 2 | 0.0 | 0.00 | -1.057 | -0.055 | -2.10 | -2.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 554 | 2 | 50.0 | 0.29 | -0.373 |  | -0.74 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 836 | 1 | 100.0 |  | 0.498 |  | 0.50 | -1.0 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 874 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 450 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1912 | 0 |  |  |  | -0.492 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 577 | 4 | 25.0 | 0.07 | -0.743 |  | -2.94 | -2.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 599 | 2 | 50.0 | 0.87 | -0.048 |  | -0.10 | -1.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 364 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 484 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 863 | 1 | 0.0 | 0.00 | -1.054 |  | -1.05 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1678 | 3 | 33.3 | 2.30 | 0.898 | 3.712 | 2.67 | -2.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 939 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 746 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 677 | 5 | 60.0 | 2.54 | 0.195 |  | 0.97 | -1.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2010 | 2 | 50.0 | 3.16 | 1.147 |  | 2.26 | -1.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1595 | 1 | 100.0 |  | 2.085 |  | 2.08 | -0.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2998 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1657 | 2 | 0.0 | 0.00 | -1.066 |  | -2.12 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 643 | 6 | 50.0 | 1.80 | 0.587 |  | 3.31 | -3.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1617 | 4 | 75.0 | 5.72 | 1.312 |  | 5.16 | -1.8 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 3361 | 0 |  |  |  | -1.074 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 3998 | 8 | 37.5 | 1.97 | 0.257 |  | 2.02 | -4.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 3041 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2432 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 923 | 2 | 50.0 | 3.57 | 0.831 |  | 1.64 | -0.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 681 | 1 | 0.0 | 0.00 | -1.069 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 3053 | 0 |  |  |  | -0.511 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 3191 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1191 | 3 | 0.0 | 0.00 | -0.850 |  | -2.52 | -2.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 3066 | 1 | 0.0 | 0.00 | -1.026 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 3223 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1938 | 6 | 50.0 | 2.29 | 0.247 |  | 1.47 | -2.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 3561 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1623 | 1 | 0.0 | 0.00 | -2.232 |  | -2.23 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2919 | 1 | 0.0 | 0.00 | -1.041 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1080 | 4 | 25.0 | 0.08 | -0.952 |  | -3.77 | -5.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 824 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2727 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1555 | 2 | 50.0 | 0.82 | -0.087 |  | -0.19 | -1.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1114 | 1 | 0.0 | 0.00 | -1.346 |  | -1.35 | -1.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2181 | 2 | 100.0 |  | 0.284 | 1.175 | 0.53 | -1.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2619 | 2 | 0.0 | 0.00 | -0.501 |  | -1.00 | -1.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2003 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 4023 | 0 |  |  |  | -1.225 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 3650 | 3 | 66.7 | 1.14 | 0.052 |  | 0.14 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 681 | 4 | 25.0 | 0.33 | -0.221 |  | -0.88 | -2.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2685 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 3978 | 3 | 0.0 | 0.00 | -0.979 | -0.711 | -2.90 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1361 | 3 | 33.3 | 0.26 | -0.317 |  | -0.95 | -1.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1784 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 880 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1346 | 4 | 25.0 | 0.34 | -0.278 |  | -1.11 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1556 | 2 | 100.0 |  | 5.614 |  | 11.51 | -3.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 3741 | 2 | 50.0 | 0.23 | -0.395 |  | -0.79 | -1.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1507 | 4 | 50.0 | 6.64 | 1.522 |  | 6.11 | -1.2 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 4193 | 3 | 33.3 | 0.61 | -0.198 | 1.056 | -0.60 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1515 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1709 | 6 | 0.0 | 0.00 | -0.663 |  | -3.91 | -3.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 3425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 797 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1549 | 1 | 0.0 | 0.00 | -1.265 |  | -1.26 | -1.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 3463 | 4 | 0.0 | 0.00 | -0.639 |  | -2.53 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 3990 | 2 | 0.0 | 0.00 | -0.987 |  | -1.96 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1923 | 3 | 33.3 | 0.49 | -0.157 |  | -0.47 | -1.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 4172 | 8 | 12.5 | 0.08 | -0.310 | -0.061 | -2.45 | -3.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1222 | 1 | 0.0 | 0.00 | -0.362 |  | -0.36 | -0.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 4267 | 4 | 25.0 | 0.01 | -0.790 | -0.366 | -3.12 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 627 | 5 | 20.0 | 0.10 | -0.726 |  | -3.58 | -3.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 3256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 4022 | 2 | 0.0 | 0.00 | -0.474 | -0.589 | -0.94 | -0.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 833 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2565 | 0 |  |  |  | 0.702 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1302 | 1 | 0.0 | 0.00 | -1.090 |  | -1.09 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2205 | 2 | 50.0 | 0.06 | -0.503 | 3.701 | -1.01 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1016 | 2 | 0.0 | 0.00 | -1.115 |  | -2.22 | -2.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1789 | 2 | 0.0 | 0.00 | -0.332 | -0.816 | -0.66 | -0.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2549 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 409 | 2 | 50.0 | 1.00 | 0.001 |  | 0.00 | -0.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 3563 | 2 | 50.0 | 0.02 | -0.512 | 0.127 | -1.02 | -1.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 883 | 3 | 0.0 | 0.00 | -0.909 |  | -2.70 | -2.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2688 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1154 | 1 | 0.0 | 0.00 | -1.587 |  | -1.59 | -1.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1188 | 2 | 0.0 | 0.00 | -0.649 |  | -1.29 | -1.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2427 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1177 | 7 | 42.9 | 0.62 | -0.196 |  | -1.39 | -3.9 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 1976 | 4 | 0.0 | 0.00 | -0.943 |  | -3.72 | -3.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1930 | 4 | 25.0 | 0.71 | -0.142 |  | -0.59 | -4.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 3689 | 3 | 0.0 | 0.00 | -0.299 |  | -0.89 | -1.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 1993 | 4 | 25.0 | 0.04 | -0.641 |  | -2.54 | -2.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 4071 | 1 | 0.0 | 0.00 | -0.312 |  | -0.31 | -0.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1600 | 2 | 0.0 | 0.00 | -0.672 | -0.621 | -1.34 | -1.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 771 | 1 | 0.0 | 0.00 | -0.242 |  | -0.24 | -2.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 917 | 2 | 50.0 | 0.15 | -0.433 |  | -0.86 | -1.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1255 | 6 | 16.7 | 0.20 | -0.428 |  | -2.54 | -4.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1462 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1006 | 2 | 50.0 | 0.67 | -0.171 |  | -0.35 | -2.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1127 | 1 | 0.0 | 0.00 | -0.836 |  | -0.83 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 3798 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 3610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2767 | 2 | 50.0 | 0.58 | -0.271 | -0.248 | -0.55 | -3.1 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1217 | 2 | 50.0 | 4.87 | 1.694 |  | 3.35 | -2.3 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1680 | 3 | 0.0 | 0.00 | -0.936 |  | -2.78 | -2.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1457 | 3 | 33.3 | 0.04 | -0.682 |  | -2.04 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1875 | 5 | 20.0 | 1.80 | 0.358 | -0.726 | 1.73 | -2.5 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 571 | 4 | 0.0 | 0.00 | -0.849 |  | -3.35 | -3.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1024 | 3 | 0.0 | 0.00 | -0.488 |  | -1.46 | -2.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1428 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 902 | 4 | 50.0 | 1.88 | 0.292 |  | 1.15 | -3.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 715 | 2 | 50.0 | 3.07 | 0.286 |  | 0.57 | -0.9 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 667 | 2 | 50.0 | 1.09 | 0.027 |  | 0.05 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1097 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 3548 | 6 | 33.3 | 1.33 | 0.044 |  | 0.26 | -1.3 | 2/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1073 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 3907 | 5 | 0.0 | 0.00 | -0.520 |  | -2.57 | -5.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 787 | 3 | 0.0 | 0.00 | -0.945 |  | -2.81 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1107 | 4 | 50.0 | 0.86 | -0.045 |  | -0.19 | -1.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1030 | 5 | 0.0 | 0.00 | -0.726 |  | -3.58 | -3.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1097 | 1 | 0.0 | 0.00 | -1.464 |  | -1.46 | -1.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1051 | 5 | 20.0 | 0.20 | -0.500 |  | -2.48 | -2.5 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1020 | 1 | 0.0 | 0.00 | -0.086 |  | -0.09 | -0.6 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1796 | 7 | 28.6 | 0.91 | -0.034 |  | -0.28 | -2.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1221 | 7 | 28.6 | 0.17 | -0.307 |  | -2.14 | -2.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1362 | 1 | 0.0 | 0.00 | -0.390 |  | -0.39 | -0.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1733 | 3 | 0.0 | 0.00 | -0.719 | 1.359 | -2.14 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 943 | 1 | 0.0 | 0.00 | -1.170 |  | -1.17 | -3.2 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 4035 | 6 | 16.7 | 0.01 | -0.693 | -0.127 | -4.09 | -5.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2797 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 3974 | 0 |  |  |  | -1.132 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2044 | 6 | 33.3 | 1.99 | 0.440 |  | 2.59 | -5.8 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1032 | 3 | 0.0 | 0.00 | -0.908 |  | -2.69 | -2.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 3599 | 4 | 75.0 | 10.25 | 1.016 |  | 4.07 | -2.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 3313 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2211 | 8 | 0.0 | 0.00 | -0.496 |  | -3.90 | -4.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1913 | 8 | 75.0 | 3.97 | 0.200 |  | 1.60 | -1.7 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1610 | 3 | 33.3 | 0.90 | -0.041 |  | -0.13 | -3.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 1972 | 3 | 33.3 | 1.57 | 0.257 | 1.142 | 0.73 | -2.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 3860 | 7 | 0.0 | 0.00 | -0.684 | 0.203 | -4.69 | -4.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1617 | 4 | 25.0 | 1.50 | 0.267 |  | 1.02 | -2.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1034 | 2 | 50.0 | 3.51 | 1.358 |  | 2.67 | -1.4 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 3582 | 4 | 25.0 | 0.01 | -0.409 |  | -1.62 | -3.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2323 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1757 | 4 | 0.0 | 0.00 | -0.638 |  | -2.52 | -3.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 568 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 739 | 4 | 50.0 | 2.12 | 0.472 |  | 1.86 | -1.6 | 4/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 3115 | 0 |  |  |  | -0.216 | 0.00 | 0.0 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1486 | 1 | 0.0 | 0.00 | -0.684 |  | -0.68 | -1.7 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 765 | 1 | 0.0 | 0.00 | -0.817 |  | -0.82 | -1.4 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 3943 | 1 | 0.0 | 0.00 | -0.300 | 0.283 | -0.30 | -0.8 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 798 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2298 | 8 | 37.5 | 0.40 | -0.315 | -0.160 | -2.49 | -3.3 | 1/6 | iterate | `batch.204c5c6e3c92.idx-daily-prior-day-high-break__IDX-CLEO__1d` |

## Not tested

- IDX:WBSA: only 150 1d bars since 2009-01-01 (need at least 200)
- IDX:JECX: only 102 1d bars since 2009-01-01 (need at least 200)
- IDX:RANS: only 99 1d bars since 2009-01-01 (need at least 200)
- IDX:BACH: only 101 1d bars since 2009-01-01 (need at least 200)
- IDX:EMMI: only 101 1d bars since 2009-01-01 (need at least 200)
- IDX:JELI: only 102 1d bars since 2009-01-01 (need at least 200)
- IDX:PRDL: only 100 1d bars since 2009-01-01 (need at least 200)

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
