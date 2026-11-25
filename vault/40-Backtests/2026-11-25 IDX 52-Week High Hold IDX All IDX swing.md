---
type: backtest
strategy: "[[IDX 52-Week High Hold]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX 52-Week High Hold IDX All IDX swing

**Pooled result: works on 194 of 532 stocks with trades (831 tested); pooled OOS expectancy +1.11R over 1112 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/idx-52w-high-hold.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe All IDX, 838 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 831 / 532 / 194 |
| Positive share of stocks with trades | 36.5% |
| Median OOS expectancy (R) | -0.697 |
| Pooled OOS trades | 1112 |
| Pooled OOS expectancy (R) | 1.110 |
| Pooled OOS win rate | 28.3% |
| Pooled OOS profit factor (in R) | 2.48 |
| Average trade, % of the position (net) | 12.43 |
| Average winner, % of the position (net) | 76.80 |
| Trades reaching the 10% minimum | 21.2% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 159 / 270 / 1.330 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 1112 | ✅ |
| min_profit_factor | 1.30 | 2.48 | ✅ |
| max_drawdown_pct | 25 | 59.90 | ❌ |
| min_expectancy_r | 0.15 | 1.11 | ✅ |
| min_oos_to_is_ratio | 0.50 | 1.02 | ✅ |
| must_survive_2x_costs | True | 0.99 | ✅ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ATAP | 3 | 33.3 | 15.60 | 14.470 |
| IDX:SMDM | 3 | 66.7 | 39.90 | 10.973 |
| IDX:STAR | 3 | 33.3 | 12.19 | 9.147 |
| IDX:EURO | 3 | 33.3 | 17.99 | 8.310 |
| IDX:TRUE | 3 | 33.3 | 8.39 | 8.274 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:DUTI | 3 | 0.0 | 0.00 | -1.955 |
| IDX:KBLV | 3 | 0.0 | 0.00 | -1.422 |
| IDX:BDMN | 3 | 0.0 | 0.00 | -1.421 |
| IDX:RODA | 4 | 0.0 | 0.00 | -1.330 |
| IDX:JSPT | 3 | 0.0 | 0.00 | -1.274 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2181 | 1 | 100.0 |  | 0.778 | -0.033 | 0.70 | -1.2 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2181 | 0 |  |  |  | 0.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -1.084 | 0.702 | -1.05 | -1.2 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1418 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.071 | 12.748 | -1.01 | -1.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 2180 | 2 | 50.0 | 3.38 | 1.326 | 0.254 | 2.61 | -2.6 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.062 | 0.403 | -2.07 | -3.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2181 | 4 | 25.0 | 3.47 | 1.923 | 0.387 | 7.38 | -6.5 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2181 | 2 | 0.0 | 0.00 | -0.611 | -1.219 | -0.98 | -1.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2181 | 2 | 0.0 | 0.00 | -0.931 | -0.349 | -1.81 | -1.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2181 | 5 | 80.0 | 39.07 | 7.955 | -0.507 | 44.83 | -2.7 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1978 | 2 | 100.0 |  | 20.255 | -1.698 | 42.72 | -3.9 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2181 | 2 | 50.0 | 1.95 | 0.614 | -0.142 | 1.02 | -1.6 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2181 | 6 | 33.3 | 2.27 | 0.896 | 10.371 | 5.36 | -4.4 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2180 | 4 | 75.0 | 3.28 | 0.601 | -0.555 | 2.38 | -2.6 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2180 | 1 | 0.0 | 0.00 | -0.199 | -0.099 | -0.19 | -1.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2180 | 5 | 40.0 | 1.13 | 0.042 | -0.455 | 0.27 | -1.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 467 | 1 | 0.0 | 0.00 | -1.049 | -0.562 | -1.01 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2181 | 1 | 0.0 | 0.00 | -1.037 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 284 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2181 | 2 | 100.0 |  | 3.620 | 3.458 | 7.21 | -2.2 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2180 | 6 | 33.3 | 1.08 | 0.067 | 0.858 | 0.34 | -3.6 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1995 | 2 | 50.0 | 13.11 | 6.573 | 4.126 | 12.97 | -4.6 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2181 | 2 | 0.0 | 0.00 | -1.071 | 9.038 | -2.10 | -3.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2181 | 2 | 50.0 | 1.31 | 0.187 | -0.773 | 0.33 | -2.2 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.041 | -1.074 | -1.03 | -1.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2088 | 1 | 0.0 | 0.00 | -0.505 | 2.021 | -0.49 | -1.5 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1031 | 1 | 100.0 |  | 150.805 |  | 149.92 | -20.0 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2181 | 2 | 50.0 | 69.72 | 3.008 | -1.055 | 5.92 | -2.4 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2181 | 1 | 100.0 |  | 0.448 | 3.875 | 0.45 | -7.6 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1537 | 2 | 50.0 | 39.79 | 33.537 | 2.577 | 68.13 | -38.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1173 | 1 | 100.0 |  | 0.278 | -1.038 | 0.27 | -2.2 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 2181 | 1 | 0.0 | 0.00 | -1.083 | -1.933 | -1.08 | -1.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2181 | 3 | 0.0 | 0.00 | -1.421 | -0.332 | -4.06 | -4.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2181 | 1 | 0.0 | 0.00 | -0.422 | -0.117 | -0.42 | -2.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 859 | 1 | 0.0 | 0.00 | -0.991 | -1.033 | -0.98 | -1.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 881 | 0 |  |  |  | -0.289 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2181 | 1 | 100.0 |  | 1.582 | 1.235 | 1.54 | -2.5 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2181 | 2 | 0.0 | 0.00 | -0.903 | 0.478 | -1.77 | -2.9 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2181 | 3 | 33.3 | 2.80 | 1.324 | 0.627 | 3.87 | -3.2 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2181 | 2 | 50.0 | 14.66 | 7.888 | 0.022 | 15.59 | -4.6 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2181 | 1 | 100.0 |  | 27.296 | 11.594 | 24.65 | -3.3 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2180 | 3 | 0.0 | 0.00 | -1.124 | 0.336 | -2.62 | -3.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 855 | 2 | 0.0 | 0.00 | -0.983 | -1.025 | -1.94 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2180 | 0 |  |  |  | -0.922 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2180 | 4 | 50.0 | 2.26 | 0.685 | -0.782 | 2.66 | -2.6 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2180 | 2 | 50.0 | 0.21 | -0.411 | 1.079 | -0.78 | -3.7 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2180 | 2 | 0.0 | 0.00 | -1.049 | 0.063 | -2.02 | -2.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2181 | 0 |  |  |  | -0.412 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2180 | 3 | 33.3 | 0.09 | -0.655 | 1.663 | -1.95 | -3.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1353 | 4 | 50.0 | 1.95 | 0.636 | 2.468 | 2.43 | -4.7 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2181 | 0 |  |  |  | -0.223 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1192 | 0 |  |  |  | -0.589 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2181 | 2 | 100.0 |  | 1.409 | 0.072 | 2.82 | -5.8 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2180 | 1 | 100.0 |  | 0.122 | -0.761 | 0.11 | -2.3 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2181 | 1 | 0.0 | 0.00 | -1.043 | 0.461 | -1.04 | -1.4 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2181 | 1 | 0.0 | 0.00 | -1.059 | -0.046 | -1.04 | -1.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2181 | 4 | 25.0 | 0.09 | -0.655 | 3.098 | -2.32 | -2.5 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2181 | 3 | 0.0 | 0.00 | -0.809 | 0.699 | -2.09 | -4.4 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2181 | 5 | 0.0 | 0.00 | -1.148 | -0.160 | -5.57 | -5.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.047 | -0.621 | -2.05 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2181 | 6 | 66.7 | 9.19 | 2.916 | 0.672 | 18.26 | -4.8 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1420 | 4 | 25.0 | 1.37 | 0.187 | 2.269 | 0.68 | -1.7 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 2180 | 4 | 25.0 | 3.24 | 2.113 | 4.345 | 7.95 | -4.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2181 | 3 | 0.0 | 0.00 | -0.651 | 0.228 | -1.66 | -1.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2181 | 1 | 0.0 | 0.00 | -1.064 | 0.225 | -1.06 | -1.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2180 | 0 |  |  |  | -0.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2181 | 2 | 50.0 | 5.39 | 2.680 | -1.238 | 5.27 | -3.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1202 | 1 | 0.0 | 0.00 | -1.056 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1033 | 0 |  |  |  | 55.501 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2180 | 2 | 50.0 | 2.20 | 0.654 | -0.635 | 1.25 | -2.0 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1303 | 2 | 50.0 | 6.21 | 2.852 |  | 5.63 | -2.0 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2181 | 2 | 50.0 | 1.44 | 0.246 | 0.182 | 0.46 | -2.2 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2180 | 1 | 0.0 | 0.00 | -1.045 | -0.962 | -0.98 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2180 | 1 | 0.0 | 0.00 | -0.781 | -0.095 | -0.77 | -1.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1785 | 1 | 0.0 | 0.00 | -1.022 |  | -0.85 | -1.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2180 | 0 |  |  |  | 0.070 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 457 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1190 | 1 | 0.0 | 0.00 | -1.069 |  | -1.07 | -2.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2181 | 2 | 0.0 | 0.00 | -1.067 | 0.403 | -2.04 | -3.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2181 | 0 |  |  |  | -0.780 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2181 | 2 | 0.0 | 0.00 | -1.078 | -0.525 | -2.02 | -2.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 820 | 0 |  |  |  | 16.343 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2180 | 1 | 100.0 |  | 0.676 | -0.085 | 0.67 | -1.5 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 2048 | 0 |  |  |  | 0.468 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.055 | -0.302 | -1.02 | -1.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -1.079 |  | -1.08 | -2.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2181 | 0 |  |  |  | -1.308 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2181 | 3 | 33.3 | 6.73 | 3.450 | 1.298 | 10.41 | -1.9 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2181 | 1 | 100.0 |  | 11.491 | 1.694 | 11.42 | -3.3 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2181 | 3 | 33.3 | 0.98 | -0.001 | 0.692 | -0.04 | -1.8 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 879 | 1 | 100.0 |  | 6.353 | 1.078 | 6.33 | -17.7 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2180 | 3 | 0.0 | 0.00 | -0.738 | -0.195 | -2.17 | -2.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2181 | 4 | 25.0 | 0.63 | -0.275 | -0.196 | -1.13 | -16.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2180 | 6 | 50.0 | 3.37 | 1.033 | 1.282 | 5.47 | -2.7 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2181 | 5 | 60.0 | 3.69 | 1.605 | 3.935 | 6.21 | -2.7 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2180 | 3 | 33.3 | 1.29 | 0.212 | -0.472 | 0.62 | -2.3 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -1.049 | -1.105 | -1.05 | -1.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2180 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.126 | 0.459 | -0.84 | -2.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1496 | 2 | 50.0 | 13.18 | 7.183 | -1.947 | 14.19 | -2.4 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2180 | 2 | 100.0 |  | 3.918 | -0.376 | 7.90 | -1.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2180 | 4 | 50.0 | 6.94 | 2.785 | -0.387 | 8.35 | -3.0 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1255 | 0 |  |  |  | -0.890 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1317 | 5 | 80.0 | 26.26 | 5.715 | -1.254 | 30.24 | -6.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1254 | 0 |  |  |  | -0.700 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.033 | 3.504 | -1.03 | -1.2 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2180 | 0 |  |  |  | 2.961 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1611 | 6 | 50.0 | 3.08 | 1.089 | -0.268 | 6.46 | -7.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1697 | 2 | 50.0 | 14.59 | 8.177 | 5.922 | 15.97 | -3.8 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 223 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 901 | 0 |  |  |  | 47.783 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.871 | 0.503 | -1.87 | -2.2 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 662 | 0 |  |  |  | -1.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2181 | 1 | 100.0 |  | 3.048 |  | 3.05 | -17.6 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2181 | 4 | 0.0 | 0.00 | -1.031 | -0.455 | -3.54 | -3.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2180 | 3 | 33.3 | 0.37 | -0.442 | -1.044 | -1.32 | -2.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -1.034 | 0.928 | -1.02 | -1.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1497 | 0 |  |  |  | 2.858 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2180 | 4 | 25.0 | 2.74 | 2.381 | 1.583 | 9.60 | -17.0 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1275 | 1 | 100.0 |  | 1.069 |  | 1.07 | -1.8 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2180 | 1 | 0.0 | 0.00 | -1.304 | -0.990 | -1.25 | -1.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2181 | 1 | 0.0 | 0.00 | -1.036 | -3.466 | -0.83 | -0.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2180 | 5 | 40.0 | 0.21 | -0.487 | 0.362 | -2.41 | -3.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2181 | 1 | 0.0 | 0.00 | -1.054 | 0.274 | -1.05 | -1.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2181 | 2 | 50.0 | 3.45 | 1.377 | -0.185 | 2.71 | -2.2 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 396 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1979 | 0 |  |  |  | -1.059 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2181 | 3 | 100.0 |  | 4.113 |  | 12.69 | -2.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2180 | 1 | 0.0 | 0.00 | -0.871 | 0.632 | -0.87 | -2.2 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2181 | 0 |  |  |  | 2.005 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2181 | 4 | 0.0 | 0.00 | -1.034 | -1.100 | -4.06 | -4.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2181 | 0 |  |  |  | 0.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1514 | 1 | 0.0 | 0.00 | -0.650 | 1.984 | -0.65 | -2.4 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2180 | 1 | 0.0 | 0.00 | -0.646 | -0.842 | -0.64 | -1.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2180 | 2 | 50.0 | 33.97 | 11.123 |  | 22.11 | -4.6 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2180 | 1 | 100.0 |  | 8.073 | -0.225 | 8.07 | -2.7 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2180 | 0 |  |  |  | -0.362 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2180 | 5 | 0.0 | 0.00 | -1.004 | 0.473 | -4.88 | -4.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2181 | 0 |  |  |  | 0.623 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2181 | 1 | 100.0 |  | 4.003 | 1.892 | 4.00 | -4.2 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.051 | -1.845 | -1.05 | -1.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2181 | 0 |  |  |  | 1.053 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2181 | 3 | 0.0 | 0.00 | -0.802 | 3.526 | -2.34 | -4.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2181 | 1 | 0.0 | 0.00 | -1.207 | -0.510 | -1.16 | -1.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2181 | 3 | 66.7 | 14.78 | 5.256 | -0.240 | 15.93 | -6.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2088 | 1 | 0.0 | 0.00 | -0.241 | -0.557 | -0.24 | -1.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2181 | 2 | 0.0 | 0.00 | -0.632 | 0.904 | -1.26 | -3.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2181 | 3 | 0.0 | 0.00 | -1.955 |  | -4.43 | -4.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 2181 | 0 |  |  |  | 2.300 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2180 | 2 | 50.0 | 1.17 | 0.031 | -0.026 | 0.12 | -5.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2181 | 0 |  |  |  | 0.986 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2181 | 1 | 0.0 | 0.00 | -1.103 | -0.945 | -1.04 | -1.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1906 | 2 | 50.0 | 2.78 | 1.073 | -0.440 | 2.11 | -7.4 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2180 | 4 | 0.0 | 0.00 | -1.099 | 0.239 | -4.32 | -4.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1906 | 2 | 50.0 | 13.90 | 8.050 | -1.200 | 15.90 | -2.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2046 | 1 | 0.0 | 0.00 | -1.216 | 2.743 | -0.55 | -0.6 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2083 | 4 | 0.0 | 0.00 | -1.055 | 0.085 | -4.13 | -4.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2181 | 0 |  |  |  | 1.064 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2181 | 0 |  |  |  | 15.546 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 230 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 2181 | 0 |  |  |  | 2.323 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2180 | 4 | 25.0 | 3.52 | 1.357 | -0.479 | 5.62 | -3.4 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2180 | 0 |  |  |  | -0.710 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2180 | 2 | 100.0 |  | 3.469 | -0.634 | 6.90 | -2.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 2181 | 3 | 0.0 | 0.00 | -1.196 |  | -3.54 | -4.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1105 | 1 | 100.0 |  | 6.298 | -1.078 | 6.27 | -1.7 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 2046 | 3 | 33.3 | 1.19 | 0.145 | -0.837 | 0.43 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.075 | 0.535 | -1.06 | -1.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2181 | 0 |  |  |  | -1.176 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1191 | 1 | 100.0 |  | 34.551 |  | 34.51 | -5.8 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 2181 | 0 |  |  |  | 5.092 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -1.033 | 1.986 | -2.05 | -2.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1428 | 3 | 0.0 | 0.00 | -0.805 | -0.087 | -2.37 | -4.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1794 | 3 | 100.0 |  | 4.930 | -1.014 | 14.38 | -4.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.047 | -0.306 | -2.07 | -2.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2180 | 3 | 66.7 | 6.90 | 2.070 | -0.681 | 6.15 | -4.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2066 | 1 | 0.0 | 0.00 | -1.018 | 47.676 | -1.00 | -1.5 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 2180 | 5 | 0.0 | 0.00 | -0.920 | -0.072 | -4.17 | -4.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 792 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2181 | 2 | 0.0 | 0.00 | -1.031 | -1.074 | -2.05 | -5.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2180 | 3 | 0.0 | 0.00 | -1.047 | -1.144 | -3.10 | -3.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 2181 | 1 | 100.0 |  | 1.037 |  | 1.03 | -1.3 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2181 | 4 | 25.0 | 1.46 | 0.373 | 2.673 | 1.39 | -4.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2181 | 1 | 0.0 | 0.00 | -1.053 | 2.775 | -1.05 | -1.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.038 | 3.978 | -1.04 | -2.4 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2180 | 2 | 0.0 | 0.00 | -1.106 | 0.568 | -2.10 | -2.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2180 | 0 |  |  |  | -1.029 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1648 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 389 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2180 | 2 | 50.0 | 13.70 | 4.046 | -0.150 | 8.04 | -3.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1421 | 2 | 50.0 | 2.99 | 1.054 | 14.984 | 2.06 | -1.3 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2181 | 2 | 0.0 | 0.00 | -1.070 | 1.139 | -2.12 | -2.3 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 966 | 1 | 0.0 | 0.00 | -1.056 | 0.640 | -1.05 | -2.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2180 | 3 | 33.3 | 0.48 | -0.469 | 0.619 | -0.84 | -2.3 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2181 | 1 | 0.0 | 0.00 | -1.041 | -0.910 | -1.04 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2181 | 4 | 25.0 | 0.20 | -0.634 | 2.283 | -2.56 | -5.6 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2180 | 2 | 0.0 | 0.00 | -1.027 | -1.031 | -1.99 | -2.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2181 | 4 | 25.0 | 1.65 | 0.354 | -0.773 | 1.35 | -4.0 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2180 | 4 | 50.0 | 5.69 | 2.120 | -0.394 | 8.46 | -2.9 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 788 | 2 | 0.0 | 0.00 | -1.035 | 5.158 | -2.04 | -2.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2180 | 2 | 50.0 | 1.08 | 0.050 | 0.583 | 0.09 | -2.7 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2181 | 0 |  |  |  | 1.339 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1182 | 0 |  |  |  | 1.035 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2076 | 3 | 0.0 | 0.00 | -1.224 | -1.142 | -3.62 | -4.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2180 | 2 | 100.0 |  | 15.079 | -1.049 | 27.36 | -4.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2180 | 4 | 75.0 | 3.65 | 0.709 | 0.325 | 2.83 | -4.9 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 799 | 0 |  |  |  | -0.741 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 2181 | 0 |  |  |  | -1.571 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1982 | 0 |  |  |  | -1.421 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2180 | 3 | 0.0 | 0.00 | -1.214 | 3.562 | -3.58 | -4.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2181 | 4 | 50.0 | 4.00 | 1.780 | -0.129 | 7.12 | -19.8 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 2181 | 2 | 50.0 | 0.13 | -0.455 | 83.471 | -0.79 | -1.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2181 | 5 | 60.0 | 4.98 | 1.783 | -1.028 | 9.03 | -3.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2181 | 4 | 50.0 | 3.02 | 0.611 | 0.786 | 2.41 | -1.7 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1733 | 1 | 0.0 | 0.00 | -1.057 | -0.257 | -1.06 | -2.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1031 | 1 | 0.0 | 0.00 | -1.033 | -0.103 | -1.02 | -2.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1040 | 2 | 0.0 | 0.00 | -1.161 |  | -2.30 | -3.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2181 | 1 | 0.0 | 0.00 | -1.029 | -0.358 | -1.03 | -1.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1052 | 1 | 100.0 |  | 16.514 | -0.312 | 16.27 | -13.3 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2181 | 1 | 0.0 | 0.00 | -1.030 | 1.424 | -1.03 | -1.3 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2180 | 1 | 100.0 |  | 1.031 | 0.860 | 1.02 | -2.1 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2180 | 1 | 0.0 | 0.00 | -1.071 | -0.288 | -1.06 | -1.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 661 | 1 | 0.0 | 0.00 | -1.102 | -1.048 | -1.04 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 843 | 0 |  |  |  | -0.557 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.666 | 0.758 | -3.30 | -3.5 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 724 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 2181 | 0 |  |  |  | 1.538 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2180 | 4 | 75.0 | 3.73 | 0.728 | 0.085 | 2.90 | -2.4 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2181 | 1 | 0.0 | 0.00 | -1.031 | 1.893 | -1.03 | -1.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1686 | 2 | 100.0 |  | 0.916 | -0.768 | 1.83 | -2.3 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1913 | 2 | 100.0 |  | 1.916 | 0.612 | 3.85 | -5.4 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2180 | 6 | 50.0 | 2.71 | 0.944 | -0.720 | 5.57 | -3.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2181 | 2 | 100.0 |  | 14.140 | 0.554 | 25.49 | -1.8 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1657 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 484 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2181 | 1 | 100.0 |  | 0.044 | -1.012 | 0.04 | -2.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 2181 | 2 | 0.0 | 0.00 | -0.449 | -0.058 | -0.89 | -5.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1686 | 0 |  |  |  | 0.801 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2180 | 4 | 0.0 | 0.00 | -1.001 | 0.975 | -3.94 | -3.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2180 | 0 |  |  |  | 1.900 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 2024 | 2 | 0.0 | 0.00 | -0.567 | 0.671 | -1.10 | -6.5 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2181 | 0 |  |  |  | -7.597 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2181 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2181 | 1 | 0.0 | 0.00 | -1.914 | -0.720 | -1.91 | -2.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1746 | 1 | 100.0 |  | 0.516 | -1.049 | 0.51 | -2.4 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2180 | 1 | 100.0 |  | 1.959 | 0.332 | 1.92 | -2.0 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2181 | 3 | 0.0 | 0.00 | -1.274 | -1.478 | -3.12 | -3.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2180 | 1 | 100.0 |  | 0.368 | 0.296 | 0.36 | -1.1 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1494 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 2180 | 0 |  |  |  | 1.852 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2181 | 4 | 75.0 | 2.61 | 0.447 | 1.256 | 1.76 | -2.7 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2180 | 3 | 0.0 | 0.00 | -0.965 | -0.035 | -2.86 | -2.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2181 | 0 |  |  |  | 4.333 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2181 | 1 | 0.0 | 0.00 | -1.038 | -1.152 | -1.02 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2180 | 1 | 100.0 |  | 1.158 | -1.049 | 1.16 | -1.1 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1600 | 0 |  |  |  | 2.934 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1798 | 5 | 20.0 | 0.48 | -0.537 | 0.371 | -0.56 | -1.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1502 | 3 | 33.3 | 0.21 | -0.555 | -0.934 | -1.60 | -3.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2180 | 3 | 0.0 | 0.00 | -0.770 | 2.398 | -2.08 | -2.6 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2180 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2181 | 0 |  |  |  | 7.433 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2180 | 1 | 0.0 | 0.00 | -1.038 |  | -1.04 | -1.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2181 | 3 | 66.7 | 3.23 | 0.626 |  | 1.87 | -1.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1538 | 2 | 0.0 | 0.00 | -1.246 | 1.598 | -2.34 | -17.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2181 | 2 | 0.0 | 0.00 | -0.533 | -1.110 | -1.05 | -3.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2181 | 1 | 100.0 |  | 12.152 | -1.023 | 12.15 | -5.7 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2180 | 3 | 0.0 | 0.00 | -1.034 |  | -3.07 | -6.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2181 | 0 |  |  |  | -0.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2181 | 2 | 100.0 |  | 4.225 |  | 8.46 | -8.0 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 2180 | 0 |  |  |  | -1.058 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2180 | 0 |  |  |  | -0.170 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2180 | 1 | 0.0 | 0.00 | -1.405 |  | -1.40 | -1.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2180 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2181 | 3 | 0.0 | 0.00 | -1.041 | 0.169 | -3.07 | -3.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2180 | 3 | 0.0 | 0.00 | -1.025 | -0.265 | -3.04 | -3.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2181 | 0 |  |  |  | 0.323 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2042 | 2 | 0.0 | 0.00 | -0.626 | -0.591 | -1.24 | -1.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1400 | 1 | 0.0 | 0.00 | -1.060 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2180 | 0 |  |  |  | 0.839 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1615 | 3 | 0.0 | 0.00 | -1.031 | 2.449 | -3.03 | -4.6 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2181 | 1 | 0.0 | 0.00 | -1.075 | 0.187 | -1.07 | -1.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1294 | 1 | 0.0 | 0.00 | -1.028 | 6.433 | -1.01 | -1.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2181 | 2 | 50.0 | 0.02 | -0.515 | 2.399 | -1.03 | -3.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2181 | 3 | 0.0 | 0.00 | -0.929 | 0.650 | -2.76 | -2.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2180 | 2 | 0.0 | 0.00 | -1.040 | 0.093 | -2.05 | -4.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2181 | 0 |  |  |  | 22.976 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1978 | 2 | 50.0 | 3.37 | 0.739 | 0.709 | 1.46 | -8.4 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -1.048 | -1.021 | -2.08 | -2.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2181 | 2 | 100.0 |  | 9.113 | -1.020 | 18.80 | -9.7 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2181 | 0 |  |  |  | -1.306 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2180 | 1 | 0.0 | 0.00 | -0.396 | -0.441 | -0.39 | -1.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2181 | 0 |  |  |  | -1.031 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2180 | 1 | 100.0 |  | 6.058 | 0.617 | 6.06 | -25.9 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2181 | 0 |  |  |  | -0.593 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2181 | 2 | 0.0 | 0.00 | -1.059 | -1.179 | -2.09 | -3.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2181 | 1 | 0.0 | 0.00 | -0.046 | 1.403 | -0.05 | -3.3 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 798 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 708 | 1 | 0.0 | 0.00 | -1.046 | 4.560 | -1.04 | -1.9 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2181 | 1 | 100.0 |  | 0.207 | 6.005 | 0.20 | -2.6 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 1031 | 3 | 33.3 | 17.99 | 8.310 |  | 24.44 | -5.3 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 682 | 2 | 0.0 | 0.00 | -1.028 |  | -2.03 | -2.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2181 | 2 | 50.0 | 1.41 | 0.220 | -1.017 | 0.43 | -1.8 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2181 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2180 | 0 |  |  |  | -0.549 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2181 | 3 | 66.7 | 39.90 | 10.973 | -0.826 | 27.83 | -35.4 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2180 | 2 | 100.0 |  | 0.924 | -0.421 | 1.85 | -1.8 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -0.155 | -0.113 | -0.31 | -1.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2181 | 1 | 0.0 | 0.00 | -1.034 | -1.093 | -1.03 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2045 | 3 | 100.0 |  | 2.380 | 0.031 | 7.15 | -2.2 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2181 | 2 | 50.0 | 0.64 | -0.184 | 3.941 | -0.37 | -2.9 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2180 | 3 | 66.7 | 4.35 | 1.286 | -1.100 | 3.82 | -1.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 2181 | 1 | 100.0 |  | 2.740 | -0.865 | 2.74 | -1.1 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1675 | 1 | 100.0 |  | 0.285 | -0.825 | 0.29 | -1.3 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2180 | 3 | 0.0 | 0.00 | -1.123 | 0.525 | -2.75 | -2.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2180 | 0 |  |  |  | 1.468 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2181 | 0 |  |  |  | -1.088 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1691 | 1 | 0.0 | 0.00 | -2.247 | -1.017 | -2.23 | -5.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2181 | 2 | 0.0 | 0.00 | -1.022 | 1.985 | -2.03 | -2.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 2180 | 1 | 0.0 | 0.00 | -1.030 | -0.731 | -1.03 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 922 | 0 |  |  |  | 38.252 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.032 |  | -1.03 | -1.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2180 | 3 | 33.3 | 0.57 | -0.220 | 3.454 | -0.66 | -3.5 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1297 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2181 | 1 | 0.0 | 0.00 | -1.942 | 1.979 | -1.94 | -1.9 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 847 | 3 | 0.0 | 0.00 | -1.191 | -0.626 | -3.52 | -6.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 2181 | 1 | 100.0 |  | 0.001 | 0.714 | 0.00 | -3.2 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 651 | 1 | 0.0 | 0.00 | -1.027 | 15.722 | -1.03 | -1.4 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1100 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2181 | 4 | 25.0 | 3.77 | 2.454 |  | 9.44 | -4.4 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2085 | 3 | 0.0 | 0.00 | -0.722 | -0.348 | -2.15 | -2.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2181 | 0 |  |  |  | 3.599 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1669 | 0 |  |  |  | -1.104 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 2092 | 6 | 33.3 | 5.33 | 1.277 | -0.123 | 7.59 | -3.6 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1667 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 946 | 3 | 33.3 | 5.80 | 2.531 | 2.008 | 7.47 | -6.1 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1678 | 1 | 0.0 | 0.00 | -1.337 | 0.069 | -1.31 | -3.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 2181 | 0 |  |  |  | 1.327 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2180 | 0 |  |  |  | -0.910 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2181 | 1 | 0.0 | 0.00 | -1.042 | -1.121 | -1.04 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 788 | 0 |  |  |  | -0.621 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 922 | 0 |  |  |  | -0.565 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2181 | 1 | 100.0 |  | 1.194 | 2.682 | 1.19 | -1.6 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2181 | 0 |  |  |  | -1.080 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 964 | 1 | 0.0 | 0.00 | -1.023 |  | -1.01 | -2.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2180 | 1 | 100.0 |  | 2.358 |  | 2.35 | -2.7 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2180 | 3 | 0.0 | 0.00 | -0.742 | 1.616 | -2.21 | -9.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2181 | 1 | 100.0 |  | 9.740 |  | 9.51 | -8.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 2181 | 4 | 0.0 | 0.00 | -1.110 | 1.085 | -4.35 | -24.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -1.076 | -1.151 | -2.13 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2181 | 0 |  |  |  | 0.142 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2181 | 1 | 0.0 | 0.00 | -1.082 |  | -1.08 | -5.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2181 | 0 |  |  |  | 0.633 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2181 | 1 | 0.0 | 0.00 | -1.047 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 2181 | 0 |  |  |  | -0.657 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2181 | 0 |  |  |  | 1.629 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2180 | 2 | 0.0 | 0.00 | -1.028 | -1.034 | -2.04 | -4.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2180 | 0 |  |  |  | -0.354 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1681 | 1 | 100.0 |  | 9.000 |  | 8.96 | -9.8 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.034 | 0.814 | -1.03 | -3.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1657 | 2 | 50.0 | 0.35 | -0.338 | 0.755 | -0.67 | -2.3 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1593 | 1 | 100.0 |  | 67.797 | 3.908 | 31.94 | -23.7 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.069 | 2.901 | -2.12 | -2.4 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2180 | 2 | 50.0 | 5.06 | 0.776 | 1.527 | 1.67 | -1.1 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2181 | 1 | 0.0 | 0.00 | -1.033 | -1.025 | -1.03 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2181 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 550 | 2 | 50.0 | 3.00 | 1.126 |  | 2.22 | -2.0 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2181 | 1 | 100.0 |  | 1.053 | 0.511 | 1.05 | -0.7 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1912 | 1 | 0.0 | 0.00 | -2.265 | -1.038 | -2.22 | -2.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2180 | 0 |  |  |  | -0.976 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2180 | 0 |  |  |  | -0.329 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2181 | 3 | 33.3 | 12.19 | 9.147 | -0.585 | 26.71 | -7.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2180 | 0 |  |  |  | -0.584 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2181 | 0 |  |  |  | 2.853 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 2181 | 4 | 25.0 | 0.24 | -0.595 |  | -2.35 | -4.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2180 | 0 |  |  |  | 3.141 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2181 | 0 |  |  |  | -1.032 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 685 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 902 | 1 | 100.0 |  | 6.533 | 29.841 | 6.51 | -5.8 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 611 | 0 |  |  |  | 4.901 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1052 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.227 | -0.544 | -1.22 | -1.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1156 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2042 | 0 |  |  |  | 0.372 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2181 | 2 | 0.0 | 0.00 | -1.055 | -1.304 | -2.09 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2181 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2181 | 0 |  |  |  | 1.500 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2180 | 3 | 33.3 | 1.66 | 0.280 | -0.261 | 1.22 | -1.8 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2180 | 0 |  |  |  | 0.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1254 | 3 | 33.3 | 6.13 | 3.874 |  | 11.35 | -5.0 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2180 | 4 | 0.0 | 0.00 | -1.229 | -1.020 | -4.82 | -6.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2181 | 1 | 100.0 |  | 0.354 | 16.813 | 0.35 | -1.1 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2180 | 0 |  |  |  | -1.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2181 | 2 | 0.0 | 0.00 | -0.788 | -1.107 | -1.57 | -3.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1864 | 2 | 0.0 | 0.00 | -1.041 | -1.056 | -2.07 | -4.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 2180 | 0 |  |  |  | 0.370 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2181 | 0 |  |  |  | 0.541 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2180 | 3 | 66.7 | 1.00 | 0.003 | -0.243 | 0.00 | -4.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2181 | 0 |  |  |  | -1.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2180 | 3 | 0.0 | 0.00 | -1.044 | 3.029 | -3.09 | -3.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2180 | 0 |  |  |  | -0.357 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2181 | 0 |  |  |  | 4.324 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.287 | -1.028 | -1.10 | -6.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.042 | -1.094 | -1.01 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2181 | 3 | 0.0 | 0.00 | -1.017 | -0.287 | -2.94 | -3.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2180 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2180 | 0 |  |  |  | -1.106 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2180 | 3 | 0.0 | 0.00 | -0.909 | 0.347 | -2.70 | -3.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2181 | 0 |  |  |  | 3.284 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 407 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 965 | 0 |  |  |  | 1.273 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 745 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 2181 | 1 | 0.0 | 0.00 | -1.027 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2180 | 0 |  |  |  | -0.519 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1030 | 0 |  |  |  | 6.774 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2180 | 2 | 50.0 | 0.41 | -0.305 | -1.034 | -0.61 | -1.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1653 | 1 | 100.0 |  | 23.812 | 3.185 | 23.80 | -9.5 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 788 | 1 | 0.0 | 0.00 | -1.025 | -1.044 | -1.02 | -1.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1636 | 2 | 0.0 | 0.00 | -1.177 | -1.358 | -1.30 | -1.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1356 | 2 | 50.0 | 3.24 | 1.635 | 0.433 | 3.20 | -3.0 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1711 | 2 | 50.0 | 1.29 | 0.115 | 9.343 | 0.22 | -1.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2180 | 4 | 0.0 | 0.00 | -1.015 | -1.144 | -3.93 | -3.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2181 | 1 | 0.0 | 0.00 | -1.020 | -1.026 | -1.02 | -1.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2180 | 0 |  |  |  | -0.451 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2110 | 1 | 0.0 | 0.00 | -1.061 | -1.093 | -1.06 | -1.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2181 | 0 |  |  |  | -0.471 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2181 | 0 |  |  |  | 12.276 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2180 | 2 | 50.0 | 2.31 | 1.017 |  | 1.98 | -12.3 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2181 | 3 | 0.0 | 0.00 | -1.247 | -0.556 | -3.70 | -11.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1786 | 1 | 100.0 |  | 123.180 | 0.510 | 123.03 | -11.8 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2181 | 7 | 14.3 | 0.47 | -0.531 |  | -3.75 | -7.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1800 | 1 | 100.0 |  | 3.713 | -0.572 | 3.71 | -2.9 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2181 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2180 | 3 | 0.0 | 0.00 | -1.021 | -1.021 | -3.02 | -3.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2180 | 2 | 0.0 | 0.00 | -1.047 | -0.522 | -2.08 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1034 | 2 | 50.0 | 1.81 | 0.425 | -1.034 | 0.83 | -1.4 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2181 | 0 |  |  |  | 0.278 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2180 | 0 |  |  |  | -0.796 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 2181 | 0 |  |  |  | 2.834 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1650 | 3 | 33.3 | 12.42 | 6.957 | -0.850 | 21.60 | -4.3 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2180 | 1 | 0.0 | 0.00 | -1.065 | 2.227 | -1.06 | -1.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 2181 | 1 | 0.0 | 0.00 | -1.035 | 0.545 | -1.03 | -1.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 888 | 0 |  |  |  | 1.387 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 2181 | 0 |  |  |  | -1.062 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2181 | 1 | 0.0 | 0.00 | -1.050 |  | -1.05 | -3.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2181 | 0 |  |  |  | -4.226 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2007 | 1 | 0.0 | 0.00 | -1.047 | -1.104 | -1.04 | -1.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2181 | 2 | 50.0 | 1.74 | 0.397 | -1.025 | 0.78 | -3.1 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1430 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1786 | 3 | 0.0 | 0.00 | -1.156 |  | -3.43 | -5.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1611 | 1 | 100.0 |  | 3.020 | 0.304 | 3.02 | -4.0 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2181 | 2 | 0.0 | 0.00 | -0.765 | 0.701 | -1.52 | -1.9 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2181 | 1 | 0.0 | 0.00 | -1.031 | -1.168 | -1.03 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2181 | 3 | 33.3 | 1.67 | 0.483 | 3.714 | 1.39 | -2.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1935 | 2 | 0.0 | 0.00 | -1.032 |  | -2.05 | -5.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2181 | 2 | 100.0 |  | 3.323 |  | 6.72 | -10.6 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 2181 | 0 |  |  |  | -1.317 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2180 | 0 |  |  |  | -1.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2181 | 1 | 0.0 | 0.00 | -0.617 | 1.484 | -0.62 | -0.8 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2181 | 0 |  |  |  | -0.506 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1785 | 5 | 40.0 | 1.54 | 0.360 |  | 1.73 | -6.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 1192 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1934 | 1 | 100.0 |  | 1.842 | 1.332 | 1.81 | -13.9 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1985 | 2 | 50.0 | 0.07 | -0.477 | -1.022 | -0.95 | -3.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 775 | 2 | 0.0 | 0.00 | -1.036 | -1.030 | -2.06 | -2.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 846 | 2 | 0.0 | 0.00 | -1.023 |  | -2.03 | -2.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2181 | 0 |  |  |  | -1.063 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1959 | 1 | 0.0 | 0.00 | -1.036 | -1.041 | -1.03 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2181 | 0 |  |  |  | 9.066 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1655 | 3 | 66.7 | 0.39 | -0.299 | -0.973 | -0.90 | -5.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2181 | 1 | 0.0 | 0.00 | -1.033 | 12.405 | -1.03 | -1.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 895 | 0 |  |  |  | -0.149 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 923 | 4 | 0.0 | 0.00 | -1.036 | -1.028 | -3.88 | -3.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1097 | 1 | 100.0 |  | 1.142 | -0.635 | 1.14 | -4.9 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1932 | 1 | 0.0 | 0.00 | -1.020 | -1.201 | -1.02 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 912 | 1 | 0.0 | 0.00 | -1.036 | 1.642 | -1.03 | -1.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1715 | 0 |  |  |  | 14.465 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2181 | 3 | 0.0 | 0.00 | -1.026 | -0.935 | -3.04 | -3.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 508 | 1 | 0.0 | 0.00 | -1.041 |  | -1.04 | -3.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1432 | 3 | 33.3 | 15.60 | 14.470 |  | 42.28 | -5.3 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 2181 | 4 | 0.0 | 0.00 | -0.841 | -1.024 | -3.32 | -8.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2181 | 1 | 0.0 | 0.00 | -1.026 | -1.025 | -1.02 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 668 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1399 | 2 | 100.0 |  | 8.205 |  | 17.03 | -7.0 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2181 | 1 | 0.0 | 0.00 | -1.030 | -1.049 | -1.03 | -3.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 630 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2181 | 2 | 0.0 | 0.00 | -1.099 | -1.041 | -1.77 | -1.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2181 | 2 | 0.0 | 0.00 | -1.102 | -1.157 | -2.12 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 571 | 1 | 0.0 | 0.00 | -1.060 | -1.054 | -1.06 | -1.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2181 | 1 | 0.0 | 0.00 | -1.027 | -1.487 | -1.01 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2181 | 1 | 0.0 | 0.00 | -0.390 | -0.608 | -0.39 | -3.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2180 | 1 | 100.0 |  | 0.559 |  | 0.56 | -15.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 884 | 1 | 0.0 | 0.00 | -1.040 | -1.049 | -1.04 | -1.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 1046 | 1 | 100.0 |  | 0.665 | -0.220 | 0.66 | -1.9 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1630 | 1 | 100.0 |  | 4.684 | 1.194 | 4.66 | -3.0 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 855 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2181 | 1 | 0.0 | 0.00 | -1.591 |  | -1.59 | -1.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2180 | 5 | 60.0 | 5.03 | 1.192 | 0.315 | 5.75 | -2.7 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1053 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2180 | 2 | 50.0 | 0.24 | -0.390 | 0.704 | -0.78 | -2.4 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 867 | 1 | 0.0 | 0.00 | -1.021 | 8.563 | -1.02 | -1.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1376 | 0 |  |  |  | 0.617 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2078 | 1 | 0.0 | 0.00 | -0.305 |  | -0.30 | -1.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 767 | 0 |  |  |  | 0.998 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2181 | 2 | 0.0 | 0.00 | -1.026 | 5.883 | -2.03 | -2.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2180 | 0 |  |  |  | -1.137 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1783 | 0 |  |  |  | 0.847 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1168 | 2 | 0.0 | 0.00 | -1.034 |  | -2.06 | -3.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2180 | 0 |  |  |  | 1.159 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2180 | 4 | 0.0 | 0.00 | -1.330 | -0.664 | -5.21 | -5.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2181 | 1 | 0.0 | 0.00 | -1.036 | -0.781 | -1.03 | -2.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2180 | 3 | 33.3 | 0.35 | -0.503 | -1.043 | -1.52 | -7.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2082 | 2 | 50.0 | 1.04 | 0.025 |  | 0.04 | -1.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2180 | 2 | 50.0 | 1.18 | 0.101 |  | 0.19 | -6.4 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1666 | 1 | 100.0 |  | 1.676 | 5.035 | 1.68 | -1.9 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 789 | 0 |  |  |  | 12.576 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 2180 | 2 | 50.0 | 0.72 | -0.139 | 12.494 | -0.29 | -2.5 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2180 | 0 |  |  |  | -0.782 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1253 | 7 | 28.6 | 0.58 | -0.313 | -0.819 | -2.22 | -11.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2180 | 2 | 50.0 | 1.84 | 1.349 |  | 2.53 | -6.0 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2180 | 4 | 50.0 | 8.14 | 4.953 | -1.037 | 19.44 | -10.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 2181 | 3 | 33.3 | 0.92 | -0.134 |  | -0.17 | -7.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 2180 | 0 |  |  |  | -0.703 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1497 | 1 | 0.0 | 0.00 | -0.483 | -1.036 | -0.48 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 2180 | 1 | 0.0 | 0.00 | -1.091 | -0.661 | -1.08 | -1.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1259 | 0 |  |  |  | -0.870 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 660 | 1 | 0.0 | 0.00 | -0.431 | -0.029 | -0.43 | -1.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2180 | 2 | 50.0 | 1.72 | 0.380 | -0.588 | 0.74 | -2.8 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 1029 | 0 |  |  |  | 0.780 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2181 | 2 | 50.0 | 2.31 | 0.710 | -0.282 | 1.40 | -4.0 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2180 | 0 |  |  |  | 2.243 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1411 | 1 | 0.0 | 0.00 | -1.021 | -1.029 | -1.02 | -1.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2180 | 2 | 0.0 | 0.00 | -1.066 | -1.025 | -2.12 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 923 | 0 |  |  |  | -0.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 703 | 0 |  |  |  | -1.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2181 | 3 | 33.3 | 8.91 | 5.744 | -1.021 | 16.71 | -5.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1578 | 5 | 0.0 | 0.00 | -0.927 |  | -4.54 | -4.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2181 | 0 |  |  |  | -0.905 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2180 | 1 | 0.0 | 0.00 | -1.040 | -1.030 | -1.04 | -2.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2180 | 1 | 0.0 | 0.00 | -0.578 | -1.031 | -0.58 | -1.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2181 | 3 | 33.3 | 1.20 | 0.209 |  | 0.56 | -11.0 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1785 | 0 |  |  |  | 0.458 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 787 | 1 | 0.0 | 0.00 | -1.025 | -1.033 | -1.02 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 2181 | 1 | 0.0 | 0.00 | -1.039 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1785 | 1 | 100.0 |  | 1.199 | 1.756 | 1.19 | -1.4 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2180 | 1 | 0.0 | 0.00 | -1.042 | 2.398 | -1.04 | -1.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1804 | 1 | 0.0 | 0.00 | -1.061 | 3.404 | -1.06 | -6.6 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 747 | 1 | 0.0 | 0.00 | -1.028 |  | -1.03 | -6.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1590 | 3 | 33.3 | 0.60 | -0.265 | -0.308 | -0.81 | -3.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2180 | 0 |  |  |  | 1.412 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2181 | 0 |  |  |  | -0.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 964 | 1 | 0.0 | 0.00 | -1.026 | 50.115 | -1.03 | -1.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1846 | 2 | 0.0 | 0.00 | -1.212 |  | -2.41 | -3.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 483 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 625 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 789 | 3 | 0.0 | 0.00 | -1.017 | 1.813 | -3.01 | -3.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2180 | 2 | 50.0 | 0.16 | -0.444 |  | -0.89 | -3.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2181 | 2 | 0.0 | 0.00 | -0.945 | 0.561 | -1.88 | -1.9 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 730 | 1 | 0.0 | 0.00 | -1.017 | 15.528 | -0.99 | -1.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1184 | 5 | 60.0 | 4.06 | 1.346 |  | 6.76 | -1.8 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1800 | 0 |  |  |  | 0.516 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1148 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2181 | 2 | 50.0 | 0.63 | -0.185 | -0.738 | -0.37 | -4.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1326 | 1 | 100.0 |  | 15.271 |  | 15.26 | -3.3 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1283 | 3 | 0.0 | 0.00 | -1.023 | -0.912 | -3.03 | -3.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 744 | 0 |  |  |  | 1.149 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2181 | 2 | 0.0 | 0.00 | -0.711 |  | -1.42 | -1.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2180 | 0 |  |  |  | -0.117 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1400 | 0 |  |  |  | 0.124 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1615 | 2 | 0.0 | 0.00 | -1.031 | 1.850 | -2.05 | -2.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1315 | 3 | 33.3 | 8.39 | 8.274 |  | 24.13 | -6.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2181 | 0 |  |  |  | -0.173 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2181 | 1 | 0.0 | 0.00 | -0.060 | -1.099 | -0.06 | -12.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 901 | 0 |  |  |  | 1.192 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1951 | 4 | 25.0 | 1.25 | 0.234 | -1.018 | 0.83 | -13.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2181 | 1 | 0.0 | 0.00 | -1.028 | 2.130 | -1.03 | -1.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 808 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2181 | 0 |  |  |  | -0.599 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2180 | 1 | 0.0 | 0.00 | -1.029 | -1.062 | -1.03 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2180 | 0 |  |  |  | -0.165 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 901 | 0 |  |  |  | 0.406 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 682 | 0 |  |  |  | 1.223 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1784 | 1 | 0.0 | 0.00 | -0.083 | -0.856 | -0.08 | -4.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 944 | 1 | 100.0 |  | 4.342 | 7.609 | 4.33 | -8.5 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2180 | 0 |  |  |  | 4.671 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 861 | 0 |  |  |  | 3.336 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 591 | 0 |  |  |  | -0.617 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 794 | 1 | 0.0 | 0.00 | -1.030 |  | -1.03 | -13.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2180 | 1 | 100.0 |  | 0.559 | 0.494 | 0.56 | -6.0 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 825 | 0 |  |  |  | 2.290 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1537 | 5 | 20.0 | 2.79 | 1.648 | 2.253 | 7.79 | -4.1 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 2016 | 3 | 33.3 | 1.77 | 0.354 |  | 1.03 | -6.8 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2181 | 2 | 50.0 | 48.28 | 7.218 | -0.847 | 14.35 | -6.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1961 | 8 | 12.5 | 0.23 | -0.704 | 0.062 | -5.11 | -5.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 965 | 1 | 100.0 |  | 17.245 | -0.755 | 17.22 | -16.6 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2181 | 0 |  |  |  | -0.665 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 662 | 2 | 50.0 | 0.95 | -0.021 |  | 0.99 | -4.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 903 | 0 |  |  |  | 2.835 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2180 | 1 | 0.0 | 0.00 | -1.376 |  | -1.37 | -1.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2180 | 2 | 50.0 | 4.74 | 2.024 | 0.354 | 4.00 | -4.5 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2180 | 1 | 0.0 | 0.00 | -0.694 | -2.205 | -0.69 | -0.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1729 | 3 | 33.3 | 0.11 | -0.661 | -1.016 | -1.97 | -2.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 661 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1494 | 2 | 0.0 | 0.00 | -1.019 | -1.030 | -2.02 | -3.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2180 | 2 | 50.0 | 2.32 | 0.784 |  | 1.54 | -5.0 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2181 | 2 | 0.0 | 0.00 | -4.997 |  | -0.24 | -0.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2180 | 1 | 0.0 | 0.00 | -1.353 | 0.542 | -0.67 | -1.2 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2180 | 1 | 0.0 | 0.00 | -1.055 |  | -1.05 | -7.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2181 | 0 |  |  |  | -0.229 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2181 | 2 | 0.0 | 0.00 | -1.479 | -1.018 | -2.94 | -9.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 551 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 1593 | 0 |  |  |  | 0.977 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 881 | 2 | 0.0 | 0.00 | -1.030 |  | -2.05 | -2.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2180 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1199 | 0 |  |  |  | -0.125 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1923 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 574 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 610 | 0 |  |  |  | -1.331 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 373 | 1 | 0.0 | 0.00 | -1.015 |  | -1.01 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 252 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 482 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 863 | 0 |  |  |  | 0.130 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1735 | 1 | 0.0 | 0.00 | -1.021 | 14.381 | -1.02 | -1.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 939 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 817 | 0 |  |  |  | 2.132 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 747 | 0 |  |  |  | -1.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 684 | 0 |  |  |  | 0.192 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2046 | 0 |  |  |  | 0.467 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1594 | 3 | 33.3 | 0.20 | -0.762 |  | -2.28 | -7.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2181 | 0 |  |  |  | -1.002 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1677 | 3 | 33.3 | 5.76 | 3.820 |  | 11.19 | -7.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 659 | 2 | 0.0 | 0.00 | -1.193 | 2.134 | -2.35 | -3.6 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1984 | 4 | 25.0 | 1.78 | 0.658 | 4.146 | 2.45 | -2.9 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2180 | 5 | 40.0 | 0.68 | -0.149 | 0.630 | -0.75 | -3.2 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2181 | 5 | 0.0 | 0.00 | -1.020 | -1.034 | -4.99 | -5.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 2181 | 1 | 100.0 |  | 4.039 |  | 4.03 | -2.6 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -0.709 |  | -1.41 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1217 | 0 |  |  |  | -1.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 923 | 1 | 0.0 | 0.00 | -1.017 |  | -1.01 | -1.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 681 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2180 | 3 | 33.3 | 0.59 | -0.335 | -1.087 | -1.03 | -9.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2181 | 3 | 0.0 | 0.00 | -1.141 | 0.694 | -3.34 | -5.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1192 | 2 | 0.0 | 0.00 | -0.679 | 4.192 | -1.35 | -1.8 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2181 | 4 | 0.0 | 0.00 | -0.942 | 1.446 | -3.70 | -4.5 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2181 | 1 | 100.0 |  | 0.985 | 0.580 | 0.98 | -1.1 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1963 | 0 |  |  |  | 2.744 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1643 | 3 | 0.0 | 0.00 | -1.074 |  | -3.19 | -6.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2180 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1081 | 1 | 100.0 |  | 2.791 |  | 2.79 | -15.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 825 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2181 | 2 | 0.0 | 0.00 | -1.108 | -1.214 | -1.98 | -2.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1635 | 5 | 40.0 | 2.56 | 1.394 |  | 6.85 | -8.7 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1147 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2180 | 0 |  |  |  | 2.512 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2180 | 2 | 100.0 |  | 0.411 | -1.026 | 0.82 | -3.6 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2118 | 1 | 0.0 | 0.00 | -1.573 | 2.828 | -1.57 | -5.7 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2181 | 4 | 50.0 | 1.72 | 0.209 | 0.066 | 0.82 | -3.1 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2181 | 2 | 0.0 | 0.00 | -1.026 | 0.707 | -2.04 | -2.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 681 | 1 | 0.0 | 0.00 | -1.039 |  | -1.10 | -1.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2180 | 2 | 50.0 | 14.89 | 8.896 |  | 17.55 | -14.0 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2181 | 0 |  |  |  | 1.032 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1361 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 881 | 1 | 0.0 | 0.00 | -1.585 | 4.839 | -1.58 | -1.6 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1351 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.7 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1633 | 3 | 33.3 | 0.94 | -0.032 | -1.035 | -0.12 | -2.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 2180 | 3 | 0.0 | 0.00 | -1.422 | 0.224 | -4.19 | -4.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1504 | 0 |  |  |  | 0.040 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2181 | 1 | 0.0 | 0.00 | -1.021 | 1.235 | -1.02 | -3.9 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1541 | 4 | 25.0 | 0.88 | -0.086 |  | -0.41 | -10.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1721 | 0 |  |  |  | -1.465 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2181 | 0 |  |  |  | 1.588 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 906 | 0 |  |  |  | -0.513 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 808 | 2 | 50.0 | 14.38 | 7.036 | -1.118 | 13.90 | -11.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1631 | 1 | 100.0 |  | 12.660 |  | 12.66 | -29.9 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2181 | 2 | 0.0 | 0.00 | -0.720 | -0.373 | -1.43 | -2.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1945 | 1 | 0.0 | 0.00 | -0.469 | -0.517 | -0.47 | -1.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2180 | 1 | 0.0 | 0.00 | -1.505 | -1.284 | -1.50 | -1.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1256 | 2 | 0.0 | 0.00 | -1.027 | -1.041 | -2.03 | -2.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 2181 | 2 | 0.0 | 0.00 | -0.700 | -1.091 | -1.39 | -4.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -1.188 | 0.881 | -2.36 | -2.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 625 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 2181 | 0 |  |  |  | 0.764 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2181 | 2 | 0.0 | 0.00 | -1.160 | 0.082 | -2.30 | -2.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 947 | 0 |  |  |  | 11.590 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2181 | 1 | 0.0 | 0.00 | -1.277 | 0.079 | -1.27 | -1.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1336 | 1 | 100.0 |  | 75.336 | 1.696 | 75.33 | -6.2 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2180 | 1 | 0.0 | 0.00 | -1.031 | -1.120 | -1.03 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1030 | 0 |  |  |  | 16.952 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1787 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2181 | 1 | 100.0 |  | 10.939 | -0.045 | 10.94 | -1.4 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 407 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2181 | 1 | 100.0 |  | 19.967 | -1.110 | 19.97 | -5.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2180 | 3 | 33.3 | 1.35 | 0.256 | -1.056 | 0.71 | -2.2 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1154 | 3 | 0.0 | 0.00 | -1.073 |  | -3.18 | -4.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1190 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2181 | 2 | 50.0 | 0.20 | -0.407 | -0.608 | -0.82 | -1.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1187 | 3 | 0.0 | 0.00 | -1.204 |  | -3.57 | -3.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2012 | 4 | 0.0 | 0.00 | -0.944 |  | -3.73 | -4.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1966 | 3 | 33.3 | 8.18 | 3.811 | 1.735 | 11.25 | -5.0 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2180 | 1 | 100.0 |  | 2.319 | -0.595 | 2.32 | -4.9 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2097 | 1 | 0.0 | 0.00 | -0.672 | -0.285 | -0.67 | -0.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2180 | 2 | 0.0 | 0.00 | -1.159 |  | -2.30 | -4.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1697 | 2 | 0.0 | 0.00 | -1.084 |  | -2.16 | -4.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 786 | 2 | 0.0 | 0.00 | -1.090 | -0.137 | -2.16 | -3.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 1295 | 1 | 0.0 | 0.00 | -1.034 | -1.029 | -1.03 | -5.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1256 | 3 | 66.7 | 2.07 | 0.376 |  | 1.12 | -3.5 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1496 | 1 | 0.0 | 0.00 | -1.184 | -0.889 | -1.18 | -5.6 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1033 | 2 | 0.0 | 0.00 | -1.043 | 3.770 | -2.07 | -2.1 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1128 | 1 | 100.0 |  | 0.275 | -0.527 | 0.28 | -3.2 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2181 | 0 |  |  |  | -0.405 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2180 | 2 | 50.0 | 1.24 | 0.128 | 0.039 | 0.24 | -2.7 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2180 | 2 | 0.0 | 0.00 | -1.212 |  | -2.41 | -8.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1315 | 0 |  |  |  | -2.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1693 | 2 | 0.0 | 0.00 | -1.032 | 0.150 | -2.05 | -2.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1492 | 2 | 0.0 | 0.00 | -0.548 | -1.033 | -1.10 | -7.4 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1883 | 1 | 0.0 | 0.00 | -0.471 | -0.295 | -0.47 | -2.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1254 | 2 | 0.0 | 0.00 | -1.047 |  | -2.08 | -2.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 573 | 0 |  |  |  | -0.894 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1029 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1736 | 2 | 0.0 | 0.00 | -1.151 |  | -2.29 | -3.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 909 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 724 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1129 | 1 | 100.0 |  | 2.533 | -1.240 | 2.53 | -7.8 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.066 | -0.344 | -1.07 | -3.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1088 | 1 | 100.0 |  | 12.834 | 0.251 | 12.83 | -10.1 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 2180 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 788 | 0 |  |  |  | -0.806 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1030 | 1 | 0.0 | 0.00 | -1.018 |  | -1.02 | -1.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1097 | 3 | 33.3 | 0.68 | -0.236 | -0.043 | -0.73 | -8.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1052 | 3 | 0.0 | 0.00 | -1.023 |  | -3.03 | -3.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1031 | 3 | 33.3 | 0.16 | -0.738 |  | -2.21 | -4.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1823 | 1 | 0.0 | 0.00 | -1.029 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1222 | 1 | 100.0 |  | 3.476 |  | 3.48 | -3.1 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1362 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1731 | 3 | 0.0 | 0.00 | -1.126 | 9.151 | -3.34 | -4.2 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 943 | 0 |  |  |  | 1.190 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2180 | 1 | 0.0 | 0.00 | -1.028 | -0.639 | -1.03 | -1.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2180 | 1 | 0.0 | 0.00 | -1.026 | -0.330 | -1.03 | -3.9 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2180 | 2 | 0.0 | 0.00 | -1.023 | -1.053 | -2.03 | -2.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.284 | -0.965 | 0.28 | -7.8 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1040 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2181 | 2 | 0.0 | 0.00 | -0.549 | 32.770 | -1.09 | -2.9 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2180 | 2 | 50.0 | 11.25 | 6.466 |  | 12.75 | -7.3 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1254 | 1 | 0.0 | 0.00 | -0.278 | -0.359 | -0.28 | -2.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2180 | 3 | 0.0 | 0.00 | -0.851 | -1.141 | -2.53 | -2.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1943 | 2 | 50.0 | 2.35 | 0.163 | -0.651 | 0.33 | -2.2 | 3/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1791 | 3 | 33.3 | 0.32 | -0.456 |  | -1.37 | -3.1 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 2053 | 1 | 0.0 | 0.00 | -0.871 | -0.539 | -0.87 | -1.2 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2180 | 1 | 100.0 |  | 7.007 | -1.024 | 6.99 | -7.2 | 4/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1633 | 1 | 0.0 | 0.00 | -0.850 |  | -0.85 | -12.8 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1035 | 0 |  |  |  | 0.987 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2181 | 3 | 0.0 | 0.00 | -1.127 | -1.071 | -3.33 | -3.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2181 | 0 |  |  |  | -1.123 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1782 | 1 | 0.0 | 0.00 | -1.397 |  | -1.40 | -7.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 576 | 0 |  |  |  | -1.181 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 787 | 2 | 50.0 | 0.63 | -0.186 | 1.476 | -0.38 | -2.4 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 744 | 0 |  |  |  | 1.661 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2181 | 4 | 25.0 | 0.70 | -0.212 |  | -0.88 | -10.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1491 | 4 | 25.0 | 0.19 | -0.706 | -1.213 | -2.80 | -4.5 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 765 | 0 |  |  |  | -0.849 | 0.00 | 0.0 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2180 | 2 | 0.0 | 0.00 | -1.029 | 0.462 | -2.05 | -2.3 | 1/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 808 | 0 |  |  |  | 0.547 | 0.00 | 0.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 920 | 1 | 0.0 | 0.00 | -1.022 | 5.354 | -1.02 | -1.0 | 2/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2181 | 3 | 33.3 | 5.52 | 2.036 | 1.812 | 6.01 | -1.8 | 5/6 | iterate | `batch.ae8eb0350984.idx-52-week-high-hold__IDX-CLEO__1d` |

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
- **Filter: none.** Every bar of every stock could trade, junk included.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
