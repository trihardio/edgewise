---
type: backtest
strategy: "[[IDX Elliott Wave 3 Swing v7]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Elliott Wave 3 Swing v7 IDX All IDX swing

**Pooled result: works on 91 of 309 stocks with trades (831 tested); pooled OOS expectancy +0.22R over 477 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/idx-elliott-wave3-swing-v7.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 831 / 309 / 91 |
| Positive share of stocks with trades | 29.4% |
| Median OOS expectancy (R) | -0.533 |
| Pooled OOS trades | 477 |
| Pooled OOS expectancy (R) | 0.215 |
| Pooled OOS win rate | 24.9% |
| Pooled OOS profit factor (in R) | 1.37 |
| Average trade, % of the position (net) | 3.22 |
| Average winner, % of the position (net) | 51.00 |
| Trades reaching the 10% minimum | 17.2% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 158 / 140 / 0.875 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 4 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 477 | ✅ |
| min_profit_factor | 1.30 | 1.37 | ✅ |
| max_drawdown_pct | 25 | 45.90 | ❌ |
| min_expectancy_r | 0.15 | 0.21 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.46 | ❌ |
| must_survive_2x_costs | True | 0.27 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **125,037,974** (25.04%), max drawdown -8.1%, 117 trades taken, 360 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ARCI | 3 | 100.0 |  | 2.914 |
| IDX:PSKT | 3 | 66.7 | 5.22 | 1.478 |
| IDX:BRMS | 4 | 25.0 | 3.62 | 1.470 |
| IDX:TOTL | 3 | 66.7 | 2.18 | 0.404 |
| IDX:BRPT | 3 | 33.3 | 2.42 | 0.265 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:PSDN | 3 | 0.0 | 0.00 | -1.036 |
| IDX:IMJS | 3 | 0.0 | 0.00 | -1.029 |
| IDX:JAWA | 3 | 0.0 | 0.00 | -1.023 |
| IDX:MEDS | 3 | 0.0 | 0.00 | -0.877 |
| IDX:CENT | 4 | 0.0 | 0.00 | -0.866 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2182 | 0 |  |  |  | -1.058 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2182 | 0 |  |  |  | -0.726 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1419 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 747 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 810 | 0 |  |  |  | -0.670 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 2181 | 1 | 0.0 | 0.00 | -0.272 |  | -0.26 | -1.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.550 |  | 0.54 | -0.8 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1979 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2182 | 3 | 0.0 | 0.00 | -0.723 |  | -2.11 | -3.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2181 | 2 | 100.0 |  | 2.458 |  | 4.94 | -1.3 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2181 | 1 | 0.0 | 0.00 | -0.796 |  | -0.67 | -2.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 468 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2182 | 1 | 100.0 |  | 1.323 |  | 1.31 | -2.0 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 285 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2182 | 3 | 33.3 | 2.42 | 0.265 | 4.057 | 0.76 | -2.0 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -0.136 | 0.787 | -0.13 | -1.5 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1996 | 1 | 0.0 | 0.00 | -0.561 |  | -0.54 | -1.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2182 | 2 | 0.0 | 0.00 | -0.887 | -0.374 | -1.74 | -1.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.042 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2089 | 2 | 50.0 | 0.01 | -0.521 |  | -1.02 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2182 | 1 | 100.0 |  | 6.818 | 1.981 | 6.81 | -1.9 | 5/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2182 | 2 | 50.0 | 1.61 | 0.324 | -0.690 | 0.63 | -6.4 | 3/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1538 | 1 | 0.0 | 0.00 | -1.030 |  | -0.84 | -0.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1174 | 1 | 100.0 |  | 1.138 |  | 1.14 | -2.1 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2182 | 0 |  |  |  | 2.887 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 860 | 1 | 0.0 | 0.00 | -0.012 | -0.413 | -0.01 | -0.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 882 | 1 | 0.0 | 0.00 | -0.419 | -1.038 | -0.40 | -1.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2182 | 2 | 0.0 | 0.00 | -0.641 | 2.888 | -1.24 | -1.8 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2182 | 0 |  |  |  | 0.012 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2182 | 4 | 25.0 | 3.62 | 1.470 | -1.216 | 5.71 | -3.4 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2182 | 1 | 0.0 | 0.00 | -0.930 | 1.391 | -0.92 | -2.2 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2182 | 1 | 100.0 |  | 0.718 |  | 0.70 | -2.6 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2181 | 0 |  |  |  | -0.456 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 856 | 1 | 0.0 | 0.00 | -0.039 | -0.153 | -0.04 | -0.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 890 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -0.674 | -1.050 | -0.67 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -0.382 | -1.028 | -0.74 | -1.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2181 | 2 | 0.0 | 0.00 | -1.048 | 0.242 | -2.02 | -2.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2182 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -0.429 | 3.398 | -0.42 | -1.3 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1354 | 1 | 100.0 |  | 5.100 | 6.417 | 5.07 | -2.1 | 5/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1193 | 0 |  |  |  | -0.718 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2182 | 0 |  |  |  | 0.186 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2181 | 2 | 0.0 | 0.00 | -1.033 | -1.070 | -1.78 | -1.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1107 | 0 |  |  |  | -0.546 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2182 | 0 |  |  |  | 0.172 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2182 | 0 |  |  |  | 1.013 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2182 | 2 | 50.0 | 8.76 | 4.187 | -0.271 | 7.88 | -1.5 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 2181 | 3 | 33.3 | 0.40 | -0.312 |  | -0.93 | -3.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2182 | 0 |  |  |  | 0.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2182 | 0 |  |  |  | 1.792 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2181 | 0 |  |  |  | -0.522 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2182 | 2 | 50.0 | 9.24 | 1.264 |  | 2.52 | -2.1 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1203 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1034 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1304 | 3 | 100.0 |  | 2.914 |  | 8.87 | -2.4 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2182 | 1 | 100.0 |  | 0.165 | 1.584 | 0.17 | -1.0 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2181 | 0 |  |  |  | -1.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 458 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1191 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2182 | 1 | 0.0 | 0.00 | -1.088 | -0.255 | -1.07 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2182 | 1 | 100.0 |  | 0.725 | 1.907 | 0.71 | -1.1 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2182 | 1 | 0.0 | 0.00 | -0.079 |  | -0.08 | -3.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 821 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2181 | 0 |  |  |  | 0.925 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 2049 | 0 |  |  |  | 0.077 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2181 | 2 | 0.0 | 0.00 | -1.060 | 5.956 | -2.07 | -2.1 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2182 | 1 | 100.0 |  | 10.622 | 2.340 | 10.62 | -5.0 | 5/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2182 | 1 | 0.0 | 0.00 | -1.023 | 7.665 | -1.01 | -1.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2182 | 2 | 0.0 | 0.00 | -0.686 | 1.678 | -1.34 | -1.9 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 880 | 0 |  |  |  | 1.276 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2181 | 1 | 0.0 | 0.00 | -0.339 | -0.345 | -0.34 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2182 | 2 | 0.0 | 0.00 | -0.836 | 0.615 | -1.64 | -2.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2181 | 2 | 50.0 | 14.94 | 3.067 | -1.029 | 6.10 | -1.2 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1256 | 0 |  |  |  | -0.581 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1318 | 1 | 100.0 |  | 1.398 |  | 1.27 | -1.8 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -0.364 | 2.990 | -0.36 | -0.5 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2181 | 0 |  |  |  | 0.218 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1612 | 2 | 50.0 | 2.48 | 0.593 | 0.503 | 1.17 | -0.8 | 5/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1698 | 1 | 100.0 |  | 17.549 |  | 16.34 | -3.6 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 224 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 902 | 0 |  |  |  | 1.536 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2182 | 0 |  |  |  | 0.393 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 663 | 0 |  |  |  | 2.266 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2182 | 1 | 0.0 | 0.00 | -1.105 |  | -1.11 | -2.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2182 | 2 | 0.0 | 0.00 | -0.299 |  | -0.59 | -2.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1129 | 3 | 0.0 | 0.00 | -0.462 |  | -1.37 | -1.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.047 | -0.804 | -1.03 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2182 | 0 |  |  |  | -0.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.034 |  | 0.03 | -0.0 | 3/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2181 | 1 | 0.0 | 0.00 | -0.266 | 1.646 | -0.26 | -0.7 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2181 | 5 | 20.0 | 0.66 | -0.130 | -1.028 | -0.66 | -3.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2182 | 2 | 0.0 | 0.00 | -1.062 | -1.037 | -2.09 | -2.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 397 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1980 | 0 |  |  |  | 3.386 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2182 | 2 | 50.0 | 65.83 | 3.373 |  | 6.73 | -1.6 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2181 | 1 | 0.0 | 0.00 | -0.532 |  | -0.53 | -0.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2182 | 0 |  |  |  | -0.856 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2182 | 2 | 0.0 | 0.00 | -1.078 | 1.087 | -2.14 | -2.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2182 | 0 |  |  |  | -0.535 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1515 | 2 | 0.0 | 0.00 | -0.603 |  | -1.20 | -3.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2181 | 2 | 50.0 | 18.56 | 15.962 |  | 31.46 | -2.8 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2181 | 3 | 0.0 | 0.00 | -0.702 | -0.044 | -2.08 | -2.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2182 | 1 | 0.0 | 0.00 | -0.109 | 0.255 | -0.11 | -1.6 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2182 | 1 | 0.0 | 0.00 | -0.581 | -0.395 | -0.58 | -1.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 2182 | 0 |  |  |  | -0.961 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2182 | 1 | 100.0 |  | 0.019 |  | 0.02 | -1.5 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2182 | 1 | 100.0 |  | 2.962 | 4.103 | 2.92 | -2.3 | 5/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2182 | 1 | 100.0 |  | 4.984 | -0.784 | 4.83 | -2.8 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2089 | 2 | 0.0 | 0.00 | -0.473 |  | -0.93 | -1.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2182 | 0 |  |  |  | -0.854 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2181 | 0 |  |  |  | 0.337 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1907 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2181 | 0 |  |  |  | -1.036 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1907 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2047 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2084 | 1 | 0.0 | 0.00 | -1.048 | -0.109 | -1.03 | -1.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2182 | 1 | 0.0 | 0.00 | -1.052 |  | -1.02 | -1.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2182 | 2 | 0.0 | 0.00 | -0.775 | -0.706 | -1.50 | -1.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 231 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2181 | 1 | 100.0 |  | 1.998 |  | 1.84 | -0.2 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2181 | 1 | 0.0 | 0.00 | -1.028 | -0.749 | -0.92 | -0.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 2182 | 3 | 0.0 | 0.00 | -0.846 |  | -2.51 | -2.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1106 | 1 | 0.0 | 0.00 | -0.376 |  | -0.37 | -1.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 2047 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1192 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 2182 | 1 | 0.0 | 0.00 | -1.032 | 17.880 | -1.03 | -1.9 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2182 | 2 | 0.0 | 0.00 | -0.715 | -1.032 | -1.42 | -1.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1429 | 1 | 0.0 | 0.00 | -1.193 |  | -1.16 | -1.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1795 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2181 | 2 | 50.0 | 4.33 | 1.728 |  | 3.38 | -3.3 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2067 | 0 |  |  |  | -0.760 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 448 | 0 |  |  |  | -0.082 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 2181 | 0 |  |  |  | 3.524 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2182 | 1 | 0.0 | 0.00 | -0.410 |  | -0.41 | -5.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 2182 | 1 | 100.0 |  | 3.233 |  | 3.22 | -1.3 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2182 | 0 |  |  |  | -0.331 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2182 | 2 | 0.0 | 0.00 | -0.734 | 0.894 | -1.46 | -2.1 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2181 | 2 | 50.0 | 1.29 | 0.093 | -0.734 | 0.17 | -3.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2181 | 1 | 0.0 | 0.00 | -0.999 | -0.856 | -1.00 | -1.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1649 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 390 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2181 | 1 | 0.0 | 0.00 | -0.441 |  | -0.44 | -0.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1422 | 1 | 100.0 |  | 0.801 | 1.913 | 0.78 | -1.8 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 967 | 1 | 0.0 | 0.00 | -1.037 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2181 | 0 |  |  |  | 3.825 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2182 | 0 |  |  |  | 3.012 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.225 | -0.356 | 0.23 | -0.7 | 3/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 789 | 1 | 0.0 | 0.00 | -1.041 | 0.231 | -1.03 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2181 | 4 | 0.0 | 0.00 | -0.777 | -1.039 | -3.07 | -3.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2077 | 1 | 0.0 | 0.00 | -1.519 |  | -1.51 | -2.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2181 | 1 | 100.0 |  | 3.891 |  | 1.42 | -7.1 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2181 | 3 | 66.7 | 2.18 | 0.404 | -0.217 | 1.20 | -3.8 | 3/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 800 | 0 |  |  |  | 2.897 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 2182 | 4 | 0.0 | 0.00 | -0.610 |  | -2.42 | -2.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1983 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2181 | 1 | 0.0 | 0.00 | -0.058 |  | -0.06 | -0.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2182 | 2 | 50.0 | 10.86 | 0.795 |  | 1.59 | -3.2 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2182 | 0 |  |  |  | -0.668 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1734 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1041 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2182 | 3 | 0.0 | 0.00 | -0.761 | 0.088 | -2.26 | -3.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1053 | 0 |  |  |  | -0.849 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2181 | 1 | 0.0 | 0.00 | -0.237 | 2.601 | -0.24 | -0.2 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2181 | 1 | 0.0 | 0.00 | -0.435 | -0.679 | -0.43 | -0.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 844 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2181 | 0 |  |  |  | 2.231 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 725 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1302 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2181 | 2 | 50.0 | 0.68 | -0.099 | 0.405 | -0.20 | -2.1 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1914 | 1 | 100.0 |  | 3.241 |  | 3.23 | -4.6 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.039 |  | -1.04 | -1.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2182 | 1 | 100.0 |  | 4.051 | -0.652 | 4.05 | -0.4 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1658 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2182 | 0 |  |  |  | -0.780 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1687 | 1 | 0.0 | 0.00 | -0.461 |  | -0.46 | -1.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2181 | 2 | 0.0 | 0.00 | -0.671 | -0.762 | -1.34 | -1.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2181 | 2 | 50.0 | 4.35 | 1.791 | 0.419 | 3.49 | -3.4 | 5/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 2025 | 0 |  |  |  | 0.370 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.028 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2182 | 0 |  |  |  | -0.310 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1747 | 3 | 33.3 | 0.43 | -0.289 |  | -0.87 | -3.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2181 | 2 | 50.0 | 0.07 | -0.478 |  | -0.96 | -2.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1495 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -0.790 | 1.028 | -1.57 | -1.7 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2182 | 0 |  |  |  | -0.622 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2182 | 1 | 0.0 | 0.00 | -1.038 | 3.110 | -1.03 | -1.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 389 | 0 |  |  |  | -0.320 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1601 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1799 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1503 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2181 | 0 |  |  |  | -0.176 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2181 | 3 | 0.0 | 0.00 | -0.622 | 1.648 | -1.85 | -1.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1539 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2182 | 0 |  |  |  | -0.369 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2181 | 1 | 100.0 |  | 4.645 |  | 4.64 | -3.6 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2182 | 0 |  |  |  | 5.222 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2182 | 3 | 66.7 | 5.22 | 1.478 | -1.086 | 4.39 | -4.3 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2181 | 2 | 0.0 | 0.00 | -0.961 | -0.532 | -1.91 | -1.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2181 | 1 | 0.0 | 0.00 | -0.534 | 0.081 | -0.53 | -1.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2182 | 4 | 25.0 | 0.09 | -0.495 |  | -1.97 | -4.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2181 | 4 | 0.0 | 0.00 | -0.866 | -1.031 | -3.41 | -3.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 574 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1401 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1616 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2182 | 1 | 0.0 | 0.00 | -0.756 | -0.637 | -0.76 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1295 | 3 | 0.0 | 0.00 | -0.531 |  | -1.58 | -3.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2182 | 1 | 0.0 | 0.00 | -1.041 | 0.601 | -1.04 | -1.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2182 | 2 | 0.0 | 0.00 | -1.177 | -1.026 | -2.33 | -2.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2181 | 0 |  |  |  | 0.248 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1979 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2182 | 0 |  |  |  | -1.133 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2182 | 0 |  |  |  | 0.688 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2181 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -2.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2182 | 0 |  |  |  | 0.825 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 799 | 2 | 0.0 | 0.00 | -1.034 |  | -2.05 | -2.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 709 | 0 |  |  |  | 10.203 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 1032 | 1 | 100.0 |  | 33.203 |  | 33.00 | -2.4 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2182 | 2 | 0.0 | 0.00 | -0.787 |  | -1.57 | -1.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2182 | 4 | 25.0 | 0.33 | -0.416 | -0.730 | -1.66 | -2.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2182 | 1 | 0.0 | 0.00 | -1.033 | -1.284 | -1.03 | -3.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2181 | 1 | 0.0 | 0.00 | -0.774 | -0.911 | -0.77 | -0.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2182 | 1 | 0.0 | 0.00 | -0.533 |  | -0.53 | -0.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2046 | 1 | 100.0 |  | 0.188 | -1.151 | 0.19 | -0.6 | 3/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2182 | 1 | 100.0 |  | 1.218 | 4.326 | 1.21 | -0.7 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 2182 | 1 | 0.0 | 0.00 | -1.409 |  | -1.38 | -1.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1692 | 1 | 100.0 |  | 26.700 |  | 26.49 | -3.0 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 2181 | 3 | 0.0 | 0.00 | -1.023 | 3.598 | -3.03 | -3.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2182 | 1 | 100.0 |  | 0.830 | -0.540 | 0.83 | -3.0 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2181 | 1 | 0.0 | 0.00 | -0.417 | -0.026 | -0.42 | -1.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1298 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 574 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 652 | 1 | 0.0 | 0.00 | -1.027 |  | -1.01 | -1.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1101 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2086 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1670 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 2093 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 947 | 1 | 100.0 |  | 1.785 | 4.255 | 1.78 | -4.6 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1679 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2181 | 0 |  |  |  | -0.125 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2182 | 3 | 0.0 | 0.00 | -1.029 | 1.780 | -3.05 | -3.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 789 | 0 |  |  |  | -0.328 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 923 | 0 |  |  |  | -0.567 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.035 |  | -1.03 | -1.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.022 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 965 | 1 | 0.0 | 0.00 | -0.644 | 3.142 | -0.64 | -1.6 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 788 | 1 | 100.0 |  | 2.976 | 4.492 | 3.31 | -3.6 | 5/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 684 | 0 |  |  |  | -0.772 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2181 | 1 | 0.0 | 0.00 | -0.352 | -1.138 | -0.35 | -0.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2181 | 2 | 100.0 |  | 1.583 | -0.791 | 3.18 | -5.5 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2182 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2182 | 1 | 0.0 | 0.00 | -1.207 |  | -1.21 | -1.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2182 | 0 |  |  |  | -1.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1682 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.401 |  | -1.39 | -4.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1658 | 1 | 100.0 |  | 0.087 | -1.046 | 0.09 | -1.5 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1200 | 1 | 0.0 | 0.00 | -0.863 |  | -0.86 | -0.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1594 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2182 | 1 | 0.0 | 0.00 | -1.028 |  | -1.03 | -1.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2182 | 2 | 0.0 | 0.00 | -0.890 | 2.529 | -1.77 | -2.4 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 551 | 1 | 0.0 | 0.00 | -0.531 |  | -0.53 | -2.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2182 | 0 |  |  |  | -0.462 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1913 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2181 | 1 | 100.0 |  | 0.013 |  | 0.01 | -1.4 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 2182 | 1 | 0.0 | 0.00 | -1.030 |  | -1.03 | -1.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2182 | 1 | 100.0 |  | 1.213 | -0.699 | 1.21 | -1.7 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 686 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 612 | 0 |  |  |  | 3.879 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1053 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2182 | 4 | 0.0 | 0.00 | -0.483 |  | -1.91 | -2.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2182 | 0 |  |  |  | 0.442 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2181 | 0 |  |  |  | -0.265 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2182 | 3 | 66.7 | 1.41 | 0.160 |  | 0.46 | -2.9 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1865 | 2 | 50.0 | 1.15 | 0.081 |  | 0.15 | -4.5 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2181 | 1 | 0.0 | 0.00 | -1.058 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2182 | 3 | 66.7 | 1.25 | 0.089 | 0.955 | 0.25 | -3.6 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2181 | 0 |  |  |  | -0.425 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2181 | 0 |  |  |  | -1.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2181 | 0 |  |  |  | -0.315 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 408 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 966 | 0 |  |  |  | -0.372 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 746 | 0 |  |  |  | 4.494 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2181 | 0 |  |  |  | -0.220 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2181 | 1 | 0.0 | 0.00 | -1.038 | 2.167 | -1.03 | -1.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1654 | 1 | 100.0 |  | 40.923 | -0.703 | 40.86 | -12.6 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 789 | 1 | 0.0 | 0.00 | -0.461 |  | -0.46 | -0.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1637 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1357 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1712 | 4 | 0.0 | 0.00 | -0.510 | 7.600 | -2.02 | -2.1 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 967 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2182 | 2 | 50.0 | 15.65 | 0.464 |  | 0.93 | -4.4 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2181 | 0 |  |  |  | 0.199 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2182 | 2 | 0.0 | 0.00 | -0.615 |  | -1.23 | -1.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1045 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2181 | 2 | 50.0 | 4.12 | 1.699 |  | 3.35 | -12.9 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1787 | 1 | 100.0 |  | 0.279 |  | 0.27 | -2.2 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1801 | 2 | 0.0 | 0.00 | -0.659 |  | -1.31 | -1.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -0.807 |  | -0.81 | -0.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2181 | 1 | 0.0 | 0.00 | -1.025 | 0.245 | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1035 | 2 | 0.0 | 0.00 | -0.944 |  | -1.87 | -1.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1651 | 1 | 0.0 | 0.00 | -0.919 |  | -0.91 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2181 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 2182 | 1 | 0.0 | 0.00 | -0.186 | 1.726 | -0.19 | -1.5 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 889 | 1 | 0.0 | 0.00 | -0.704 |  | -0.70 | -0.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2008 | 2 | 50.0 | 0.86 | -0.071 |  | -0.15 | -3.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1787 | 1 | 0.0 | 0.00 | -1.369 |  | -1.37 | -2.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1612 | 2 | 50.0 | 0.47 | -0.272 | -0.365 | -0.55 | -3.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2182 | 2 | 50.0 | 0.56 | -0.225 | 0.111 | -0.45 | -2.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2182 | 1 | 0.0 | 0.00 | -0.954 |  | -0.95 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1936 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2182 | 4 | 25.0 | 1.16 | 0.123 |  | 0.43 | -9.5 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2181 | 1 | 100.0 |  | 6.300 |  | 6.30 | -4.5 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1786 | 1 | 100.0 |  | 2.439 |  | 2.44 | -2.2 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 1193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1935 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1986 | 1 | 0.0 | 0.00 | -0.349 |  | -0.35 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 776 | 0 |  |  |  | 3.670 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 847 | 0 |  |  |  | 0.183 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1960 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1656 | 2 | 100.0 |  | 0.725 | -0.032 | 1.45 | -6.9 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1158 | 2 | 0.0 | 0.00 | -0.547 |  | -1.09 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 338 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 924 | 1 | 0.0 | 0.00 | -1.020 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1098 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 913 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1716 | 0 |  |  |  | 7.059 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2182 | 2 | 0.0 | 0.00 | -0.777 |  | -1.55 | -1.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2181 | 1 | 0.0 | 0.00 | -0.679 | -0.214 | -0.68 | -0.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 509 | 1 | 0.0 | 0.00 | -0.652 |  | -0.65 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1433 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 669 | 1 | 0.0 | 0.00 | -1.025 | -0.271 | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1400 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2182 | 2 | 50.0 | 3.67 | 1.388 |  | 2.74 | -3.4 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 631 | 0 |  |  |  | -0.691 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2182 | 1 | 0.0 | 0.00 | -0.763 |  | -0.76 | -0.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2181 | 2 | 0.0 | 0.00 | -1.035 |  | -2.06 | -3.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 885 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 1047 | 1 | 0.0 | 0.00 | -1.021 | -0.572 | -1.02 | -1.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1631 | 1 | 0.0 | 0.00 | -1.044 |  | -1.03 | -1.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 856 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1054 | 2 | 0.0 | 0.00 | -0.987 |  | -1.96 | -2.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2181 | 2 | 50.0 | 1.38 | 0.202 | -0.787 | 0.39 | -1.6 | 3/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1377 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2079 | 1 | 100.0 |  | 0.381 |  | 0.38 | -1.9 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 768 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2182 | 1 | 0.0 | 0.00 | -1.020 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1112 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1784 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1169 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 662 | 0 |  |  |  | 0.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2181 | 1 | 0.0 | 0.00 | -0.707 | 0.020 | -0.71 | -0.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2181 | 1 | 0.0 | 0.00 | -1.025 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2083 | 1 | 0.0 | 0.00 | -0.647 | -0.500 | -0.65 | -0.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1667 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 790 | 0 |  |  |  | 0.992 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 2181 | 1 | 0.0 | 0.00 | -1.036 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1254 | 2 | 0.0 | 0.00 | -1.018 |  | -2.03 | -2.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2181 | 1 | 0.0 | 0.00 | -1.129 |  | -1.13 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 2181 | 0 |  |  |  | -0.614 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1260 | 1 | 0.0 | 0.00 | -0.644 |  | -0.64 | -1.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 663 | 0 |  |  |  | -0.783 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2181 | 1 | 100.0 |  | 0.745 |  | 0.74 | -3.8 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 1030 | 1 | 0.0 | 0.00 | -1.048 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2182 | 1 | 100.0 |  | 0.556 |  | 0.56 | -3.0 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2181 | 1 | 0.0 | 0.00 | -0.956 |  | -0.95 | -1.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1412 | 2 | 50.0 | 1.43 | 0.233 |  | 0.45 | -1.5 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2181 | 0 |  |  |  | 1.094 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 924 | 1 | 100.0 |  | 1.456 | -0.423 | 1.45 | -5.6 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 704 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1579 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2181 | 0 |  |  |  | -0.101 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 2182 | 2 | 0.0 | 0.00 | -1.035 | 1.003 | -2.06 | -2.4 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1786 | 1 | 100.0 |  | 0.486 |  | 0.48 | -1.5 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2181 | 2 | 0.0 | 0.00 | -0.827 | -0.824 | -1.64 | -1.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1805 | 1 | 100.0 |  | 5.939 |  | 5.90 | -6.7 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 748 | 1 | 100.0 |  | 0.550 | 0.898 | 0.55 | -5.1 | 5/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1591 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 484 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 626 | 0 |  |  |  | 0.659 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2181 | 1 | 100.0 |  | 3.829 |  | 3.82 | -3.6 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 731 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1185 | 1 | 0.0 | 0.00 | -1.053 |  | -1.05 | -1.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1801 | 0 |  |  |  | 0.681 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2182 | 3 | 33.3 | 0.60 | -0.115 |  | -0.35 | -2.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1327 | 2 | 0.0 | 0.00 | -1.198 |  | -2.38 | -2.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1284 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 745 | 1 | 0.0 | 0.00 | -0.534 | -1.031 | -0.53 | -0.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2182 | 2 | 50.0 | 1.18 | 0.100 |  | 0.18 | -2.5 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2181 | 1 | 0.0 | 0.00 | -0.575 |  | -0.57 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1401 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1616 | 1 | 0.0 | 0.00 | -1.076 |  | -1.08 | -1.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1952 | 1 | 0.0 | 0.00 | -0.560 |  | -0.56 | -0.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 809 | 0 |  |  |  | -0.689 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2182 | 0 |  |  |  | 1.161 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2181 | 2 | 0.0 | 0.00 | -0.786 |  | -1.56 | -1.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 683 | 0 |  |  |  | 0.062 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1785 | 1 | 0.0 | 0.00 | -0.531 |  | -0.53 | -1.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 945 | 2 | 50.0 | 18.97 | 2.382 |  | 4.75 | -7.0 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2181 | 2 | 0.0 | 0.00 | -0.889 | 1.148 | -1.77 | -1.8 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 862 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 592 | 0 |  |  |  | 0.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 795 | 2 | 50.0 | 4.97 | 1.601 |  | 3.47 | -13.4 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 826 | 0 |  |  |  | -1.033 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 663 | 0 |  |  |  | -1.020 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1538 | 1 | 100.0 |  | 1.089 |  | 1.09 | -2.4 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 2017 | 2 | 0.0 | 0.00 | -1.144 |  | -2.27 | -2.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1962 | 2 | 100.0 |  | 1.048 |  | 2.02 | -1.2 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 747 | 1 | 0.0 | 0.00 | -0.484 | -0.431 | -0.48 | -0.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 663 | 1 | 100.0 |  | 2.459 | -1.035 | 2.46 | -3.0 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2181 | 1 | 0.0 | 0.00 | -1.032 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2181 | 1 | 0.0 | 0.00 | -0.596 | 1.200 | -0.59 | -2.5 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1730 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1495 | 0 |  |  |  | 0.817 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2181 | 2 | 0.0 | 0.00 | -1.000 |  | -1.99 | -2.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2182 | 1 | 0.0 | 0.00 | -1.021 | -0.711 | -1.02 | -1.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 552 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 848 | 3 | 0.0 | 0.00 | -0.345 |  | -0.69 | -1.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 1594 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1200 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1924 | 0 |  |  |  | -1.078 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 575 | 0 |  |  |  | -0.714 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 611 | 0 |  |  |  | -0.494 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 374 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 253 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 864 | 0 |  |  |  | -0.639 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1736 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 940 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 818 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 748 | 0 |  |  |  | 0.207 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 685 | 0 |  |  |  | -0.108 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2047 | 0 |  |  |  | 2.234 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1595 | 0 |  |  |  | -0.882 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 725 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1678 | 1 | 0.0 | 0.00 | -1.018 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 660 | 1 | 0.0 | 0.00 | -1.197 | -0.102 | -1.19 | -1.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1218 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 924 | 1 | 100.0 |  | 1.861 |  | 1.86 | -1.7 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 682 | 1 | 0.0 | 0.00 | -0.609 | -0.897 | -0.61 | -0.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1193 | 1 | 0.0 | 0.00 | -0.326 |  | -0.32 | -1.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2182 | 1 | 0.0 | 0.00 | -1.086 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1964 | 0 |  |  |  | -0.814 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1644 | 1 | 0.0 | 0.00 | -1.034 | -0.752 | -1.03 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1082 | 1 | 0.0 | 0.00 | -1.017 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 826 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1636 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1148 | 1 | 100.0 |  | 1.114 |  | 1.11 | -3.1 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2181 | 0 |  |  |  | 5.043 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2119 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2182 | 1 | 100.0 |  | 0.435 |  | 0.44 | -3.1 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 682 | 0 |  |  |  | -0.826 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1362 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1352 | 1 | 0.0 | 0.00 | -0.573 |  | -0.57 | -0.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1634 | 1 | 100.0 |  | 6.565 | -1.024 | 6.56 | -3.2 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1505 | 1 | 0.0 | 0.00 | -1.020 | 5.807 | -1.02 | -1.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2182 | 2 | 0.0 | 0.00 | -0.281 |  | -0.56 | -3.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1542 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1722 | 1 | 100.0 |  | 0.098 |  | 0.10 | -2.2 | 3/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 907 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1632 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2182 | 3 | 0.0 | 0.00 | -1.036 |  | -3.07 | -3.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2182 | 2 | 50.0 | 0.27 | -0.325 |  | -0.65 | -2.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1946 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2181 | 2 | 0.0 | 0.00 | -0.221 |  | -0.44 | -1.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1257 | 1 | 0.0 | 0.00 | -0.782 |  | -0.78 | -0.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.020 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 626 | 0 |  |  |  | -0.775 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 948 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2181 | 2 | 0.0 | 0.00 | -0.923 | 1.578 | -1.84 | -1.9 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1788 | 1 | 0.0 | 0.00 | -0.413 |  | -0.41 | -0.8 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 408 | 0 |  |  |  | -0.514 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2182 | 1 | 0.0 | 0.00 | -1.016 |  | -1.01 | -1.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 884 | 2 | 0.0 | 0.00 | -0.198 |  | -0.39 | -0.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1155 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1191 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1188 | 5 | 20.0 | 0.01 | -0.783 |  | -3.86 | -3.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2013 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1967 | 0 |  |  |  | -1.053 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2181 | 1 | 100.0 |  | 3.313 |  | 3.31 | -4.8 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2098 | 1 | 0.0 | 0.00 | -0.386 |  | -0.39 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1698 | 1 | 0.0 | 0.00 | -0.711 | -0.750 | -0.71 | -0.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 1296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1257 | 1 | 0.0 | 0.00 | -0.030 |  | -0.03 | -1.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1034 | 2 | 50.0 | 0.88 | -0.053 |  | -0.11 | -2.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1129 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2181 | 1 | 100.0 |  | 0.057 |  | 0.06 | -1.8 | 3/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2181 | 2 | 50.0 | 5.62 | 0.116 |  | 0.23 | -7.0 | 3/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1316 | 0 |  |  |  | 3.398 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1694 | 2 | 0.0 | 0.00 | -0.824 |  | -1.64 | -1.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1493 | 2 | 0.0 | 0.00 | -0.821 |  | -1.63 | -1.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1884 | 2 | 0.0 | 0.00 | -0.937 | -1.071 | -1.86 | -2.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 574 | 0 |  |  |  | -0.675 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1030 | 3 | 0.0 | 0.00 | -0.877 |  | -2.61 | -3.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1737 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 910 | 1 | 100.0 |  | 0.502 | -0.735 | 0.50 | -3.0 | 3/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 725 | 1 | 0.0 | 0.00 | -1.027 | -1.277 | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 677 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.532 |  | 0.53 | -1.3 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1089 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 2181 | 3 | 33.3 | 0.01 | -0.632 |  | -1.88 | -4.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1108 | 1 | 0.0 | 0.00 | -1.032 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1031 | 2 | 0.0 | 0.00 | -0.667 |  | -1.33 | -1.3 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1098 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1053 | 4 | 25.0 | 0.01 | -0.679 |  | -2.69 | -2.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1032 | 1 | 0.0 | 0.00 | -1.371 |  | -1.37 | -2.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1824 | 2 | 50.0 | 0.33 | -0.347 |  | -0.70 | -2.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1223 | 2 | 0.0 | 0.00 | -0.971 |  | -1.93 | -2.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1363 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1732 | 2 | 0.0 | 0.00 | -0.771 | -0.997 | -1.53 | -3.2 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 944 | 2 | 0.0 | 0.00 | -0.270 |  | -0.54 | -4.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2181 | 2 | 0.0 | 0.00 | -0.588 | -0.648 | -1.17 | -1.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2182 | 1 | 100.0 |  | 2.490 |  | 2.49 | -5.7 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1041 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2182 | 1 | 0.0 | 0.00 | -0.396 |  | -0.40 | -2.9 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1944 | 1 | 0.0 | 0.00 | -0.463 | -1.061 | -0.46 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1792 | 2 | 0.0 | 0.00 | -0.414 |  | -0.82 | -4.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 2054 | 2 | 0.0 | 0.00 | -0.855 | 0.091 | -1.70 | -1.7 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2181 | 1 | 0.0 | 0.00 | -0.516 |  | -0.52 | -0.6 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1634 | 1 | 100.0 |  | 1.781 |  | 1.78 | -1.9 | 4/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1036 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2182 | 1 | 0.0 | 0.00 | -1.089 |  | -1.09 | -1.1 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1783 | 1 | 0.0 | 0.00 | -0.386 |  | -0.39 | -0.5 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 577 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 745 | 0 |  |  |  | 1.402 | 0.00 | 0.0 | 2/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1492 | 1 | 0.0 | 0.00 | -1.023 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 766 | 0 |  |  |  | -0.676 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2182 | 0 |  |  |  | -1.046 | 0.00 | 0.0 | 1/6 | iterate | `batch.fe0edd00e3c4.idx-elliott-wave-3-swing-v7__IDX-CLEO__1d` |

## Not tested

- IDX:WBSA: only 155 1d bars since 2018-01-01 (need at least 200)
- IDX:JECX: only 100 1d bars since 2018-01-01 (need at least 200)
- IDX:RANS: only 97 1d bars since 2018-01-01 (need at least 200)
- IDX:BACH: only 99 1d bars since 2018-01-01 (need at least 200)
- IDX:EMMI: only 99 1d bars since 2018-01-01 (need at least 200)
- IDX:JELI: only 100 1d bars since 2018-01-01 (need at least 200)
- IDX:PRDL: only 98 1d bars since 2018-01-01 (need at least 200)

## Caveats

- **Survivorship bias.** All IDX is today's list (Yahoo's Jakarta listing via the IDX Brief's cache). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 838 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- Demo account +3.0% → +25.0% (drawdown 16.3% → 8.1%); out-of-sample expectancy 0.122R → 0.215R on 190 → 477 trades; grade F → D.
- Failed gates now: max_drawdown_pct, min_oos_to_is_ratio. By entry year: 2024 -0.10R (41), 2025 0.51R (301), 2026 -0.35R (135).
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.
