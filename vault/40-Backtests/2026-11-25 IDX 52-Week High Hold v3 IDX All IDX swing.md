---
type: backtest
strategy: "[[IDX 52-Week High Hold v3]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX 52-Week High Hold v3 IDX All IDX swing

**Pooled result: works on 124 of 328 stocks with trades (830 tested); pooled OOS expectancy +0.55R over 600 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/idx-52w-high-hold-v3.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 830 / 328 / 124 |
| Positive share of stocks with trades | 37.8% |
| Median OOS expectancy (R) | -0.506 |
| Pooled OOS trades | 600 |
| Pooled OOS expectancy (R) | 0.552 |
| Pooled OOS win rate | 33.0% |
| Pooled OOS profit factor (in R) | 1.90 |
| Average trade, % of the position (net) | 5.00 |
| Average winner, % of the position (net) | 38.96 |
| Trades reaching the 10% minimum | 21.3% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 158 / 254 / 0.517 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 600 | ✅ |
| min_profit_factor | 1.30 | 1.90 | ✅ |
| max_drawdown_pct | 25 | 38.90 | ❌ |
| min_expectancy_r | 0.15 | 0.55 | ✅ |
| min_oos_to_is_ratio | 0.50 | 1.15 | ✅ |
| must_survive_2x_costs | True | 0.44 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **191,870,607** (91.87%), max drawdown -18.8%, 217 trades taken, 383 skipped for no room. Hit the 15.0% drawdown halt on 2025-02-05; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BUVA | 3 | 66.7 | 11.42 | 3.864 |
| IDX:DEWA | 3 | 66.7 | 25.95 | 3.562 |
| IDX:SRAJ | 6 | 50.0 | 7.62 | 2.833 |
| IDX:BSSR | 4 | 50.0 | 6.83 | 2.771 |
| IDX:CLEO | 3 | 66.7 | 6.61 | 2.117 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BDMN | 3 | 0.0 | 0.00 | -1.421 |
| IDX:KOTA | 3 | 0.0 | 0.00 | -1.309 |
| IDX:NASI | 3 | 0.0 | 0.00 | -1.204 |
| IDX:BNGA | 3 | 0.0 | 0.00 | -1.124 |
| IDX:AKRA | 5 | 0.0 | 0.00 | -1.117 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2181 | 1 | 100.0 |  | 0.458 | -0.180 | 0.42 | -1.2 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2181 | 0 |  |  |  | -0.082 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -1.084 | 0.784 | -1.08 | -1.2 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1418 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.071 | 4.894 | -1.00 | -1.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 2180 | 2 | 100.0 |  | 1.916 | 0.254 | 3.83 | -1.6 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2180 | 2 | 50.0 | 0.10 | -0.278 | -0.309 | -0.54 | -2.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.096 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2181 | 2 | 0.0 | 0.00 | -0.931 | -0.336 | -1.81 | -1.8 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2181 | 6 | 50.0 | 7.62 | 2.833 |  | 17.13 | -2.9 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1978 | 1 | 100.0 |  | 12.639 |  | 12.34 | -0.3 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2181 | 2 | 50.0 | 3.41 | 0.809 | 0.313 | 1.59 | -1.2 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2181 | 6 | 33.3 | 3.36 | 1.381 |  | 8.26 | -4.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2180 | 4 | 50.0 | 2.58 | 0.570 | -0.119 | 2.24 | -2.3 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2180 | 1 | 100.0 |  | 0.353 | -0.107 | 0.34 | -1.3 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2180 | 5 | 40.0 | 0.29 | -0.572 | 0.156 | -2.53 | -3.8 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 467 | 1 | 100.0 |  | 0.007 | 0.635 | 0.01 | -1.1 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2181 | 1 | 0.0 | 0.00 | -1.037 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 284 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2181 | 2 | 50.0 | 16.19 | 1.146 | 3.953 | 2.25 | -2.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2180 | 7 | 28.6 | 1.10 | 0.068 | 1.308 | 0.39 | -3.2 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1995 | 2 | 50.0 | 12.82 | 6.573 | 3.808 | 12.92 | -4.6 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2181 | 2 | 50.0 | 0.43 | -0.261 | 6.881 | -0.50 | -2.1 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2181 | 2 | 50.0 | 2.07 | 0.385 | -0.730 | 0.72 | -1.8 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -0.905 | -1.074 | -0.90 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2088 | 1 | 0.0 | 0.00 | -0.306 | 1.122 | -0.30 | -1.4 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2181 | 2 | 100.0 |  | 1.485 | -1.055 | 2.87 | -2.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CDIA__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1537 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1173 | 1 | 100.0 |  | 0.834 | -1.038 | 0.82 | -1.7 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2181 | 3 | 0.0 | 0.00 | -1.421 | -0.335 | -4.06 | -4.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2181 | 1 | 100.0 |  | 0.736 | 0.177 | 0.72 | -1.4 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 859 | 2 | 0.0 | 0.00 | -0.794 | -0.463 | -1.58 | -2.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 881 | 0 |  |  |  | -0.500 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2181 | 2 | 50.0 | 0.52 | -0.256 | 1.280 | -0.47 | -2.6 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2181 | 2 | 0.0 | 0.00 | -0.767 | 0.296 | -1.51 | -2.6 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2181 | 3 | 33.3 | 2.16 | 0.835 | 0.720 | 2.43 | -4.5 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2181 | 1 | 0.0 | 0.00 | -1.029 | -0.418 | -1.03 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2181 | 1 | 100.0 |  | 26.939 |  | 26.81 | -2.9 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2180 | 3 | 0.0 | 0.00 | -1.124 | 0.381 | -2.62 | -3.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 855 | 2 | 0.0 | 0.00 | -0.873 | -1.025 | -1.72 | -1.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2180 | 0 |  |  |  | -0.285 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2180 | 4 | 25.0 | 2.38 | 0.598 | -0.914 | 2.33 | -2.9 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2180 | 2 | 50.0 | 2.75 | 0.732 | 1.079 | 1.42 | -2.0 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2180 | 2 | 0.0 | 0.00 | -1.049 | -0.122 | -2.03 | -2.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2181 | 0 |  |  |  | -0.395 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2180 | 3 | 66.7 | 0.91 | -0.034 | 1.161 | -0.10 | -1.7 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1353 | 4 | 75.0 | 6.36 | 1.442 | 2.468 | 5.78 | -2.8 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2181 | 0 |  |  |  | -0.454 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1192 | 0 |  |  |  | -0.724 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2181 | 2 | 100.0 |  | 1.631 | 0.072 | 3.27 | -4.6 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2180 | 1 | 100.0 |  | 1.381 | -0.179 | 1.26 | -1.1 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2181 | 1 | 0.0 | 0.00 | -1.043 | 0.710 | -1.03 | -1.4 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2181 | 1 | 0.0 | 0.00 | -1.059 | 0.253 | -1.04 | -1.2 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2181 | 4 | 25.0 | 0.09 | -0.655 | 3.507 | -2.32 | -2.5 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2181 | 4 | 25.0 | 0.77 | -0.049 | 0.011 | -0.55 | -2.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2181 | 5 | 0.0 | 0.00 | -1.117 | -0.229 | -5.43 | -5.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2181 | 7 | 57.1 | 7.67 | 1.963 | 0.330 | 13.53 | -3.6 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1420 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 2180 | 4 | 50.0 | 4.09 | 1.368 | 2.920 | 5.43 | -3.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2181 | 0 |  |  |  | 6.218 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2181 | 1 | 0.0 | 0.00 | -1.064 | 0.496 | -1.05 | -1.2 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2180 | 0 |  |  |  | 0.150 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2181 | 2 | 100.0 |  | 3.361 | -0.856 | 6.70 | -2.5 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1202 | 1 | 0.0 | 0.00 | -1.056 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1033 | 0 |  |  |  | 1.618 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2180 | 2 | 50.0 | 5.71 | 0.974 | -1.078 | 1.92 | -1.3 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1303 | 2 | 50.0 | 8.53 | 2.992 |  | 5.92 | -1.9 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2181 | 2 | 50.0 | 0.73 | -0.133 | 0.301 | -0.28 | -2.9 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2180 | 1 | 0.0 | 0.00 | -1.045 | -0.992 | -0.98 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2180 | 1 | 0.0 | 0.00 | -0.781 | -0.095 | -0.77 | -1.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2180 | 0 |  |  |  | 0.081 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 457 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1190 | 1 | 0.0 | 0.00 | -1.069 |  | -1.07 | -2.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2181 | 2 | 0.0 | 0.00 | -0.809 | 0.599 | -1.53 | -2.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2181 | 0 |  |  |  | -0.528 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2181 | 1 | 0.0 | 0.00 | -1.109 |  | -1.10 | -2.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 820 | 0 |  |  |  | 7.636 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2180 | 2 | 50.0 | 2.23 | 0.204 | -0.310 | 0.40 | -1.7 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 2048 | 0 |  |  |  | 0.946 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2180 | 1 | 0.0 | 0.00 | -1.055 | 1.207 | -1.01 | -1.2 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -0.648 |  | -0.65 | -2.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2181 | 2 | 50.0 | 13.07 | 5.699 | 0.239 | 10.85 | -1.8 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2181 | 1 | 100.0 |  | 7.570 | -0.679 | 7.53 | -3.1 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2181 | 3 | 33.3 | 0.98 | -0.001 | 0.806 | -0.04 | -1.8 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 879 | 1 | 100.0 |  | 13.655 | 0.936 | 13.59 | -9.8 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2181 | 1 | 100.0 |  | 17.155 | -1.028 | 17.07 | -3.7 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2180 | 6 | 50.0 | 3.37 | 1.033 | 1.394 | 5.47 | -2.7 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2180 | 3 | 33.3 | 1.28 | 0.212 | -0.407 | 0.59 | -2.3 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -0.867 | -1.080 | -0.87 | -1.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2180 | 0 |  |  |  | -0.981 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.105 |  | -1.01 | -1.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1496 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2180 | 2 | 100.0 |  | 3.332 | -0.296 | 6.69 | -1.6 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2180 | 4 | 50.0 | 6.83 | 2.771 | -0.342 | 8.25 | -3.1 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1255 | 0 |  |  |  | -1.067 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1317 | 4 | 75.0 | 4.19 | 0.829 |  | 3.18 | -2.5 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1254 | 0 |  |  |  | -0.529 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.033 | 1.841 | -1.02 | -1.2 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2180 | 0 |  |  |  | 0.285 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1611 | 6 | 33.3 | 3.01 | 0.998 | -0.268 | 5.89 | -4.7 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1697 | 2 | 50.0 | 2.60 | 0.775 | -0.249 | 1.51 | -2.8 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 223 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 901 | 0 |  |  |  | 0.502 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -0.812 | -0.057 | -0.81 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 662 | 0 |  |  |  | -1.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2181 | 1 | 100.0 |  | 20.278 |  | 20.26 | -4.8 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2181 | 1 | 100.0 |  | 0.609 |  | 0.61 | -2.1 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2180 | 3 | 33.3 | 0.22 | -0.547 | -1.044 | -1.63 | -2.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -0.995 | -0.532 | -0.96 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1275 | 1 | 100.0 |  | 0.003 |  | 0.00 | -1.3 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2180 | 1 | 0.0 | 0.00 | -0.883 | -0.301 | -0.88 | -0.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2180 | 5 | 40.0 | 0.28 | -0.447 | 0.017 | -2.21 | -3.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2181 | 1 | 0.0 | 0.00 | -1.054 | 0.058 | -1.05 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2181 | 2 | 0.0 | 0.00 | -0.617 | 0.158 | -1.22 | -2.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 396 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1979 | 0 |  |  |  | -0.870 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2181 | 3 | 66.7 | 25.95 | 3.562 |  | 10.85 | -1.8 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2180 | 1 | 100.0 |  | 0.029 | -0.118 | 0.03 | -1.3 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2181 | 0 |  |  |  | -0.601 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2181 | 4 | 0.0 | 0.00 | -0.814 | 0.427 | -3.19 | -3.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2181 | 0 |  |  |  | 0.072 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1514 | 1 | 100.0 |  | 0.315 | -0.296 | 0.31 | -1.5 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2180 | 1 | 0.0 | 0.00 | -0.646 | -0.757 | -0.64 | -1.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2180 | 3 | 66.7 | 11.42 | 3.864 |  | 11.81 | -4.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2180 | 1 | 100.0 |  | 8.073 | -0.053 | 8.06 | -2.7 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2180 | 0 |  |  |  | -0.399 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2180 | 5 | 0.0 | 0.00 | -0.890 | 0.464 | -4.35 | -4.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2181 | 0 |  |  |  | -0.326 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2181 | 1 | 100.0 |  | 5.082 | 2.337 | 5.08 | -3.2 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.051 | -0.897 | -1.05 | -1.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2181 | 0 |  |  |  | -1.045 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2181 | 2 | 50.0 | 0.89 | -0.034 | 0.566 | -0.06 | -2.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2181 | 1 | 0.0 | 0.00 | -1.207 | -0.079 | -1.15 | -1.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2181 | 1 | 100.0 |  | 4.605 | 1.148 | 4.47 | -1.8 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2088 | 1 | 0.0 | 0.00 | -0.335 | 0.234 | -0.33 | -1.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2181 | 2 | 50.0 | 0.21 | -0.410 | 1.025 | -0.82 | -2.7 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2180 | 2 | 50.0 | 7.61 | 1.571 | -0.026 | 3.17 | -2.7 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2181 | 0 |  |  |  | -0.766 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2181 | 1 | 0.0 | 0.00 | -1.103 | -0.665 | -1.04 | -1.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1906 | 0 |  |  |  | -0.440 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2180 | 4 | 0.0 | 0.00 | -0.988 | 0.055 | -3.89 | -3.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2046 | 1 | 0.0 | 0.00 | -1.216 | 0.360 | -0.55 | -0.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2083 | 4 | 0.0 | 0.00 | -0.944 | 0.283 | -3.69 | -4.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2181 | 0 |  |  |  | 0.457 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2181 | 0 |  |  |  | 1.716 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 230 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2180 | 1 | 0.0 | 0.00 | -0.484 |  | -0.48 | -0.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2180 | 0 |  |  |  | -0.561 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2180 | 2 | 0.0 | 0.00 | -0.778 | -0.658 | -1.40 | -1.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 2181 | 3 | 0.0 | 0.00 | -0.774 |  | -2.30 | -3.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 2046 | 3 | 33.3 | 1.56 | 0.325 | -0.654 | 0.93 | -1.9 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2180 | 0 |  |  |  | -1.082 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1191 | 1 | 100.0 |  | 22.654 |  | 22.63 | -6.1 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 2181 | 0 |  |  |  | 2.563 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -1.033 | 1.576 | -2.05 | -2.1 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1428 | 1 | 0.0 | 0.00 | -0.355 |  | -0.35 | -1.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1794 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.047 | -0.447 | -2.07 | -2.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2180 | 5 | 40.0 | 1.75 | 0.309 | 0.013 | 1.49 | -2.9 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2066 | 0 |  |  |  | 11.947 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 2180 | 0 |  |  |  | 1.732 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 792 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2181 | 2 | 50.0 | 2.98 | 1.038 | -1.074 | 2.04 | -2.6 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 2181 | 1 | 100.0 |  | 0.911 |  | 0.91 | -1.3 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2181 | 1 | 0.0 | 0.00 | -1.053 | 1.289 | -1.05 | -1.1 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -0.691 | 2.701 | -0.69 | -2.1 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2180 | 2 | 0.0 | 0.00 | -1.106 | 1.466 | -2.16 | -2.7 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1648 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 389 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2180 | 2 | 100.0 |  | 3.199 | -0.916 | 6.39 | -3.1 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1421 | 3 | 0.0 | 0.00 | -0.805 | 4.040 | -2.36 | -3.4 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2181 | 2 | 0.0 | 0.00 | -1.070 | 0.690 | -2.12 | -2.3 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 966 | 1 | 0.0 | 0.00 | -1.056 |  | -1.06 | -2.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2180 | 3 | 33.3 | 0.91 | -0.145 | 1.015 | -0.07 | -1.7 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2181 | 1 | 0.0 | 0.00 | -1.041 | -0.900 | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2181 | 0 |  |  |  | -1.071 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2180 | 0 |  |  |  | -0.860 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2181 | 0 |  |  |  | -0.844 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2180 | 1 | 100.0 |  | 1.281 | -0.395 | 1.28 | -2.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 788 | 2 | 0.0 | 0.00 | -1.035 | 5.158 | -2.04 | -2.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2180 | 2 | 50.0 | 0.78 | -0.111 | 0.898 | -0.23 | -3.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1182 | 0 |  |  |  | 1.163 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2076 | 3 | 0.0 | 0.00 | -0.333 |  | -0.99 | -2.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2180 | 2 | 100.0 |  | 11.248 |  | 19.34 | -2.9 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2180 | 5 | 80.0 | 9.74 | 1.645 | -1.056 | 8.39 | -2.5 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 799 | 0 |  |  |  | 2.685 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1982 | 0 |  |  |  | -1.421 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2180 | 3 | 33.3 | 0.66 | -0.231 | 0.398 | -0.70 | -2.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2181 | 5 | 40.0 | 4.27 | 1.656 | -0.944 | 8.32 | -3.6 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1733 | 1 | 0.0 | 0.00 | -1.040 |  | -1.04 | -1.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1031 | 0 |  |  |  | 1.338 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1040 | 2 | 0.0 | 0.00 | -1.161 |  | -2.30 | -3.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2181 | 1 | 0.0 | 0.00 | -1.029 | 0.400 | -1.03 | -1.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1052 | 1 | 100.0 |  | 5.459 | 0.656 | 5.45 | -3.7 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2181 | 1 | 0.0 | 0.00 | -1.030 | 1.424 | -1.03 | -1.3 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2180 | 2 | 0.0 | 0.00 | -0.607 | 0.260 | -1.20 | -2.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2180 | 1 | 0.0 | 0.00 | -1.071 | -0.192 | -1.06 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 661 | 1 | 0.0 | 0.00 | -0.393 |  | -0.37 | -1.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 843 | 0 |  |  |  | 2.421 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2180 | 2 | 0.0 | 0.00 | -1.666 | 0.624 | -3.30 | -3.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 724 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2180 | 6 | 16.7 | 0.31 | -0.348 | -0.948 | -2.07 | -3.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2181 | 1 | 0.0 | 0.00 | -1.031 | 1.012 | -1.03 | -1.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1686 | 0 |  |  |  | -1.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1913 | 2 | 100.0 |  | 1.820 | -1.028 | 3.64 | -3.5 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2180 | 4 | 50.0 | 2.25 | 0.532 |  | 2.06 | -2.1 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2181 | 1 | 100.0 |  | 3.767 | -0.872 | 3.76 | -0.9 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1657 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 484 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2181 | 1 | 100.0 |  | 0.812 | -1.012 | 0.81 | -1.5 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1686 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2180 | 3 | 0.0 | 0.00 | -0.892 | 1.155 | -2.65 | -2.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2180 | 0 |  |  |  | 2.082 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 2024 | 3 | 66.7 | 1.97 | 0.246 | 0.870 | 0.67 | -2.4 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2181 | 1 | 0.0 | 0.00 | -0.459 |  | -0.46 | -1.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2181 | 1 | 0.0 | 0.00 | -1.914 | -0.720 | -1.91 | -2.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1746 | 1 | 100.0 |  | 0.673 | -0.407 | 0.67 | -2.3 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2180 | 1 | 100.0 |  | 0.445 | -0.507 | 0.44 | -1.6 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2180 | 2 | 0.0 | 0.00 | -0.880 |  | -1.72 | -2.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1494 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2180 | 3 | 0.0 | 0.00 | -0.589 | 0.209 | -1.76 | -1.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2181 | 0 |  |  |  | 2.810 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2181 | 1 | 0.0 | 0.00 | -1.038 | 0.173 | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2180 | 0 |  |  |  | -0.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1600 | 0 |  |  |  | 20.890 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1798 | 0 |  |  |  | -1.093 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1502 | 1 | 0.0 | 0.00 | -1.052 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2180 | 3 | 0.0 | 0.00 | -1.036 | -0.702 | -2.84 | -3.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2180 | 1 | 0.0 | 0.00 | -1.045 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1538 | 1 | 0.0 | 0.00 | -0.574 |  | -0.53 | -0.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2181 | 0 |  |  |  | -0.466 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2181 | 2 | 50.0 | 8.59 | 1.979 |  | 3.93 | -2.7 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2180 | 0 |  |  |  | 0.157 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2180 | 0 |  |  |  | -0.848 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2181 | 3 | 0.0 | 0.00 | -1.014 | 0.958 | -3.00 | -3.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2180 | 3 | 0.0 | 0.00 | -1.025 | 0.016 | -3.04 | -3.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2042 | 2 | 0.0 | 0.00 | -0.552 | -0.591 | -1.10 | -1.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1400 | 1 | 0.0 | 0.00 | -1.060 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2180 | 0 |  |  |  | 0.059 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1615 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2181 | 1 | 0.0 | 0.00 | -1.075 | 0.187 | -1.07 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1294 | 1 | 0.0 | 0.00 | -1.028 | 5.843 | -1.01 | -1.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2181 | 2 | 50.0 | 0.02 | -0.515 | 1.328 | -1.03 | -3.1 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2181 | 3 | 0.0 | 0.00 | -0.863 | -1.109 | -2.56 | -2.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2180 | 0 |  |  |  | 0.098 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1978 | 0 |  |  |  | -0.432 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.040 | -1.021 | -1.04 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2181 | 0 |  |  |  | -0.723 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2180 | 1 | 100.0 |  | 32.359 | 3.086 | 32.30 | -7.5 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2181 | 0 |  |  |  | 1.144 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 798 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 708 | 1 | 0.0 | 0.00 | -1.046 | 7.368 | -1.04 | -1.9 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 1031 | 1 | 100.0 |  | 3.299 |  | 3.29 | -2.4 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 682 | 1 | 0.0 | 0.00 | -1.031 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2181 | 2 | 50.0 | 1.41 | 0.220 | -0.973 | 0.42 | -1.8 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2181 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2180 | 0 |  |  |  | 4.352 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2181 | 2 | 50.0 | 73.86 | 31.006 |  | 51.90 | -19.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2180 | 0 |  |  |  | -0.214 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2181 | 1 | 0.0 | 0.00 | -1.034 | -1.041 | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2045 | 2 | 50.0 | 1.86 | 0.484 | 0.576 | 0.93 | -1.4 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2181 | 2 | 50.0 | 0.70 | -0.154 | 3.987 | -0.31 | -2.8 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2180 | 2 | 0.0 | 0.00 | -0.695 |  | -1.38 | -1.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 2181 | 1 | 100.0 |  | 14.297 |  | 14.28 | -4.7 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1675 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1691 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2181 | 0 |  |  |  | -1.153 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 2180 | 1 | 0.0 | 0.00 | -1.030 | -1.083 | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -0.551 |  | -0.55 | -1.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2180 | 2 | 0.0 | 0.00 | -0.692 | 0.053 | -1.38 | -2.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1297 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2181 | 0 |  |  |  | 1.458 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 847 | 2 | 50.0 | 0.57 | -0.221 | -0.642 | -0.44 | -3.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 651 | 1 | 0.0 | 0.00 | -1.027 |  | -1.01 | -1.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1100 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2085 | 1 | 0.0 | 0.00 | -1.070 | -0.431 | -1.07 | -1.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2181 | 0 |  |  |  | 9.104 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1669 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 2092 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1667 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 946 | 3 | 33.3 | 6.37 | 1.274 | 5.028 | 3.78 | -6.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1678 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2180 | 0 |  |  |  | -0.477 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2181 | 1 | 0.0 | 0.00 | -1.042 | -0.594 | -1.04 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 788 | 0 |  |  |  | -0.355 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 922 | 0 |  |  |  | -0.724 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.650 | -0.605 | 0.65 | -1.5 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2181 | 0 |  |  |  | -1.020 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 964 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2180 | 1 | 100.0 |  | 1.544 |  | 1.54 | -1.6 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2180 | 2 | 100.0 |  | 0.895 | -1.025 | 1.79 | -1.9 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 2181 | 0 |  |  |  | -0.564 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2181 | 1 | 100.0 |  | 0.225 |  | 0.23 | -1.6 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2181 | 0 |  |  |  | -1.052 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2181 | 1 | 0.0 | 0.00 | -1.047 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2181 | 0 |  |  |  | 0.255 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1681 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.260 |  | 0.26 | -1.8 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1657 | 1 | 100.0 |  | 0.180 | 1.003 | 0.18 | -1.6 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2180 | 1 | 0.0 | 0.00 | -0.004 | 5.427 | -0.00 | -1.3 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2181 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 550 | 2 | 50.0 | 0.54 | -0.361 |  | -0.73 | -2.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2181 | 0 |  |  |  | 1.354 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1912 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2180 | 0 |  |  |  | -0.924 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 2181 | 4 | 25.0 | 0.27 | -0.497 |  | -1.98 | -3.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2180 | 0 |  |  |  | 3.494 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 685 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 902 | 1 | 100.0 |  | 4.319 |  | 4.30 | -2.5 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 611 | 0 |  |  |  | 4.021 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1052 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1156 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2042 | 0 |  |  |  | 1.621 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2181 | 2 | 0.0 | 0.00 | -1.055 | -0.221 | -2.09 | -2.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2181 | 0 |  |  |  | 0.435 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2180 | 0 |  |  |  | 0.179 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2180 | 0 |  |  |  | 0.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2180 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2180 | 0 |  |  |  | -1.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2181 | 2 | 50.0 | 0.43 | -0.331 | -0.904 | -0.67 | -2.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1864 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2181 | 0 |  |  |  | -0.096 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2180 | 3 | 0.0 | 0.00 | -1.044 | 0.653 | -3.09 | -3.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.499 | -0.527 | -1.50 | -1.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2181 | 3 | 0.0 | 0.00 | -1.017 | -0.233 | -2.93 | -3.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2180 | 0 |  |  |  | -0.819 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2180 | 0 |  |  |  | -0.915 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2180 | 3 | 33.3 | 0.56 | -0.152 | 0.100 | -0.46 | -2.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 407 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 965 | 0 |  |  |  | 1.273 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 745 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2180 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1030 | 0 |  |  |  | -1.092 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2180 | 2 | 50.0 | 0.41 | -0.305 | -0.397 | -0.61 | -1.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1653 | 0 |  |  |  | 4.253 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 788 | 1 | 0.0 | 0.00 | -0.470 | -1.044 | -0.47 | -1.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1636 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1711 | 2 | 50.0 | 1.29 | 0.115 | 14.528 | 0.22 | -1.1 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2181 | 1 | 0.0 | 0.00 | -1.020 |  | -1.02 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2180 | 0 |  |  |  | -0.643 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2110 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2181 | 0 |  |  |  | 12.276 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2180 | 1 | 100.0 |  | 2.203 |  | 2.20 | -2.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2181 | 0 |  |  |  | 1.764 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1800 | 0 |  |  |  | 0.871 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2180 | 0 |  |  |  | -0.686 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1034 | 2 | 50.0 | 1.22 | 0.121 | -0.431 | 0.23 | -1.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2180 | 0 |  |  |  | -0.721 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 2181 | 0 |  |  |  | 0.709 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2180 | 0 |  |  |  | 5.522 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 2181 | 1 | 0.0 | 0.00 | -1.027 | 1.149 | -1.02 | -1.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 888 | 0 |  |  |  | -0.037 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2007 | 1 | 0.0 | 0.00 | -1.047 |  | -1.05 | -1.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2181 | 0 |  |  |  | -0.936 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1430 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1786 | 1 | 0.0 | 0.00 | -0.859 |  | -0.86 | -2.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1611 | 1 | 100.0 |  | 1.645 | 1.843 | 1.64 | -2.7 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2181 | 1 | 0.0 | 0.00 | -1.031 | -1.168 | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2181 | 0 |  |  |  | -1.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1935 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2181 | 1 | 100.0 |  | 1.626 |  | 1.63 | -1.6 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2180 | 0 |  |  |  | -0.414 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2181 | 0 |  |  |  | -1.081 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1785 | 3 | 0.0 | 0.00 | -1.309 |  | -3.88 | -3.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 1192 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1934 | 0 |  |  |  | 1.638 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1985 | 1 | 100.0 |  | 4.636 |  | 4.62 | -1.8 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 775 | 2 | 0.0 | 0.00 | -0.589 | -0.887 | -1.18 | -2.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 846 | 2 | 0.0 | 0.00 | -0.979 |  | -1.94 | -2.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2181 | 0 |  |  |  | -1.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1959 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1655 | 2 | 100.0 |  | 0.745 |  | 1.49 | -4.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 895 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1097 | 1 | 100.0 |  | 2.383 | 2.087 | 2.38 | -1.8 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1932 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 912 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1715 | 0 |  |  |  | 20.053 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2181 | 2 | 0.0 | 0.00 | -1.027 |  | -2.04 | -2.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 508 | 1 | 0.0 | 0.00 | -1.041 |  | -1.04 | -3.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1432 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 668 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1399 | 2 | 50.0 | 9.85 | 2.343 |  | 4.66 | -4.5 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2181 | 1 | 100.0 |  | 0.599 |  | 0.60 | -2.3 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 630 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2181 | 1 | 0.0 | 0.00 | -0.213 |  | -0.21 | -1.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2181 | 1 | 100.0 |  | 0.099 |  | 0.10 | -3.0 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 884 | 1 | 0.0 | 0.00 | -1.040 | -1.049 | -1.04 | -1.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 1046 | 2 | 0.0 | 0.00 | -0.959 | -0.619 | -1.91 | -1.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1630 | 1 | 100.0 |  | 0.016 | 0.290 | 0.02 | -1.5 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 855 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1053 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2180 | 3 | 33.3 | 0.08 | -0.626 | -0.793 | -1.87 | -3.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 867 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1376 | 0 |  |  |  | 1.304 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2078 | 1 | 100.0 |  | 0.015 |  | 0.02 | -1.3 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 767 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2181 | 1 | 0.0 | 0.00 | -1.020 | -1.020 | -1.02 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1783 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1168 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2180 | 0 |  |  |  | -0.664 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2181 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2082 | 2 | 50.0 | 0.81 | -0.094 |  | -0.20 | -1.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2180 | 1 | 0.0 | 0.00 | -0.050 |  | -0.05 | -1.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1666 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 789 | 1 | 100.0 |  | 1.691 |  | 1.68 | -3.6 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 2180 | 2 | 50.0 | 0.88 | -0.057 |  | -0.13 | -2.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1253 | 1 | 100.0 |  | 2.012 |  | 2.00 | -0.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2180 | 2 | 0.0 | 0.00 | -1.082 | -0.136 | -2.15 | -2.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 2180 | 0 |  |  |  | -0.614 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1259 | 0 |  |  |  | -0.870 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2180 | 1 | 100.0 |  | 1.335 | 0.272 | 1.33 | -1.8 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 1029 | 0 |  |  |  | -0.188 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2181 | 1 | 0.0 | 0.00 | -1.045 | 0.095 | -1.04 | -2.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2180 | 0 |  |  |  | -1.029 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1411 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2180 | 1 | 0.0 | 0.00 | -1.017 | -0.956 | -1.02 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 923 | 0 |  |  |  | -1.032 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 703 | 0 |  |  |  | -1.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1578 | 2 | 0.0 | 0.00 | -1.147 |  | -2.27 | -2.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2180 | 0 |  |  |  | -0.913 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1785 | 0 |  |  |  | -0.566 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 787 | 1 | 0.0 | 0.00 | -1.025 | -0.539 | -1.02 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 2181 | 1 | 0.0 | 0.00 | -1.039 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2180 | 1 | 0.0 | 0.00 | -1.042 | 3.021 | -1.04 | -1.1 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1804 | 0 |  |  |  | -0.057 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 747 | 1 | 100.0 |  | 2.401 |  | 2.40 | -3.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1590 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 964 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 483 | 0 |  |  |  | -0.863 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 625 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2180 | 1 | 100.0 |  | 2.426 |  | 2.42 | -1.4 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 730 | 1 | 0.0 | 0.00 | -1.017 |  | -0.91 | -0.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1184 | 5 | 60.0 | 4.06 | 1.346 |  | 6.76 | -1.8 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1800 | 0 |  |  |  | 0.516 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1148 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2181 | 1 | 100.0 |  | 2.645 |  | 2.64 | -2.3 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1326 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1283 | 3 | 0.0 | 0.00 | -0.852 | -1.022 | -2.53 | -2.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 744 | 0 |  |  |  | 3.097 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2181 | 2 | 0.0 | 0.00 | -0.788 |  | -1.57 | -1.8 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2180 | 0 |  |  |  | -0.149 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1400 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1615 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1315 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2181 | 0 |  |  |  | -0.658 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 901 | 0 |  |  |  | 2.097 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1951 | 0 |  |  |  | -1.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2181 | 0 |  |  |  | -0.833 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2181 | 0 |  |  |  | -0.706 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2180 | 1 | 0.0 | 0.00 | -1.029 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2180 | 0 |  |  |  | -0.766 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 901 | 0 |  |  |  | 0.003 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 682 | 0 |  |  |  | 1.935 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1784 | 1 | 100.0 |  | 2.293 | -0.192 | 2.29 | -2.3 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 944 | 1 | 100.0 |  | 4.727 |  | 4.72 | -1.9 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2180 | 0 |  |  |  | 4.671 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 861 | 0 |  |  |  | 10.338 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 591 | 0 |  |  |  | 0.215 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 794 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 825 | 0 |  |  |  | 1.455 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1537 | 2 | 50.0 | 0.75 | -0.103 |  | -0.21 | -2.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 2016 | 2 | 0.0 | 0.00 | -0.658 |  | -1.32 | -3.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1961 | 6 | 16.7 | 0.29 | -0.643 | -0.742 | -3.72 | -4.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 662 | 2 | 50.0 | 2.35 | 0.712 |  | 2.46 | -3.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2180 | 1 | 0.0 | 0.00 | -1.376 |  | -1.37 | -1.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2180 | 1 | 100.0 |  | 0.239 | 1.411 | 0.24 | -1.5 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1729 | 1 | 100.0 |  | 0.245 |  | 0.24 | -0.5 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 661 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1494 | 2 | 0.0 | 0.00 | -0.468 | -0.926 | -0.93 | -1.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2180 | 2 | 50.0 | 2.65 | 0.983 |  | 1.93 | -2.6 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2181 | 0 |  |  |  | 0.197 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2181 | 0 |  |  |  | -1.010 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 551 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 1593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 881 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1923 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 574 | 0 |  |  |  | -0.654 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 610 | 0 |  |  |  | -1.331 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 373 | 1 | 100.0 |  | 0.106 |  | 0.11 | -1.0 | 3/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 252 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 482 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 863 | 0 |  |  |  | -0.434 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1735 | 0 |  |  |  | 9.095 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 939 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 747 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 684 | 0 |  |  |  | 0.040 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2046 | 0 |  |  |  | 1.642 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1594 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1677 | 1 | 100.0 |  | 0.648 |  | 0.65 | -2.3 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 659 | 1 | 0.0 | 0.00 | -1.361 | 1.410 | -1.36 | -1.8 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1984 | 2 | 50.0 | 5.24 | 1.824 |  | 3.57 | -4.2 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2181 | 4 | 0.0 | 0.00 | -1.015 | -1.019 | -3.99 | -4.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1217 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 923 | 1 | 0.0 | 0.00 | -0.330 |  | -0.33 | -1.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 681 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1192 | 1 | 0.0 | 0.00 | -0.411 |  | -0.41 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2181 | 1 | 0.0 | 0.00 | -1.015 | 0.158 | -1.01 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1963 | 0 |  |  |  | 2.188 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1643 | 1 | 0.0 | 0.00 | -1.034 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 825 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1635 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1147 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2180 | 0 |  |  |  | 0.064 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 444 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2118 | 2 | 0.0 | 0.00 | -1.330 |  | -2.64 | -5.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2181 | 1 | 0.0 | 0.00 | -1.023 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 681 | 1 | 0.0 | 0.00 | -1.039 |  | -1.10 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2181 | 0 |  |  |  | 5.823 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1361 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 881 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1351 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1633 | 3 | 0.0 | 0.00 | -0.622 | -0.969 | -1.86 | -3.8 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1504 | 0 |  |  |  | -0.387 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2181 | 1 | 100.0 |  | 0.984 |  | 0.98 | -2.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1541 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1721 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1631 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2181 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1945 | 1 | 0.0 | 0.00 | -0.258 | 0.140 | -0.26 | -0.9 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2180 | 1 | 0.0 | 0.00 | -1.505 | -1.284 | -1.50 | -1.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1256 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -1.188 | 0.825 | -2.36 | -2.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 625 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2181 | 0 |  |  |  | -1.112 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 947 | 0 |  |  |  | -0.951 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1336 | 0 |  |  |  | 2.776 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2180 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1030 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 407 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2181 | 0 |  |  |  | -1.110 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2180 | 1 | 0.0 | 0.00 | -1.057 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1154 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1190 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1187 | 3 | 0.0 | 0.00 | -1.204 |  | -3.57 | -3.6 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1966 | 1 | 0.0 | 0.00 | -1.034 | 1.623 | -1.03 | -1.2 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2180 | 1 | 100.0 |  | 4.237 |  | 4.23 | -3.1 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2097 | 1 | 0.0 | 0.00 | -0.672 |  | -0.67 | -0.8 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1697 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 786 | 1 | 0.0 | 0.00 | -0.654 |  | -0.65 | -1.7 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 1295 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1256 | 2 | 50.0 | 2.26 | 0.539 |  | 1.06 | -3.4 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1496 | 0 |  |  |  | -0.339 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1033 | 3 | 33.3 | 0.06 | -0.638 |  | -1.90 | -2.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2180 | 1 | 100.0 |  | 0.558 |  | 0.55 | -1.3 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1315 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1693 | 0 |  |  |  | 0.862 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1492 | 0 |  |  |  | -0.833 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1883 | 0 |  |  |  | -0.451 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 573 | 0 |  |  |  | -0.894 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1029 | 1 | 0.0 | 0.00 | -0.800 |  | -0.80 | -1.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1736 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 909 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 724 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1129 | 1 | 100.0 |  | 7.896 | -1.240 | 7.89 | -3.0 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1088 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 335 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 788 | 0 |  |  |  | -0.900 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1030 | 1 | 0.0 | 0.00 | -1.018 |  | -1.02 | -1.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1097 | 2 | 50.0 | 1.59 | 0.256 |  | 0.50 | -4.1 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1052 | 3 | 0.0 | 0.00 | -1.023 |  | -3.03 | -3.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1031 | 1 | 0.0 | 0.00 | -1.371 |  | -1.37 | -2.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1823 | 1 | 0.0 | 0.00 | -1.029 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1222 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1362 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1731 | 2 | 0.0 | 0.00 | -0.625 | 4.927 | -1.25 | -2.1 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 943 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2180 | 1 | 0.0 | 0.00 | -0.983 | -0.182 | -0.98 | -1.4 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2181 | 1 | 100.0 |  | 6.063 | -0.027 | 6.06 | -2.5 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1040 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2181 | 2 | 50.0 | 0.45 | -0.277 | -1.046 | -0.56 | -1.8 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2180 | 3 | 0.0 | 0.00 | -0.851 |  | -2.53 | -2.5 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1943 | 2 | 50.0 | 1.94 | 0.326 | -0.443 | 0.64 | -1.4 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1791 | 1 | 100.0 |  | 1.444 |  | 1.44 | -1.3 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 2053 | 1 | 0.0 | 0.00 | -0.871 | 0.107 | -0.87 | -1.2 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2180 | 1 | 100.0 |  | 7.688 | -0.907 | 7.67 | -4.2 | 4/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1633 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1035 | 0 |  |  |  | 5.104 | 0.00 | 0.0 | 2/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2181 | 2 | 0.0 | 0.00 | -1.180 | -0.252 | -2.34 | -2.3 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1782 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 576 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 744 | 0 |  |  |  | -0.054 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1491 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.1 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 765 | 0 |  |  |  | -0.453 | 0.00 | 0.0 | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2181 | 3 | 66.7 | 6.61 | 2.117 | 3.078 | 6.27 | -1.7 | 5/6 | iterate | `batch.99fef49180d0.idx-52-week-high-hold-v3__IDX-CLEO__1d` |

## Not tested

- IDX:BUMI: no data from yfinance for BUMI.JK 1d. Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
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
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
