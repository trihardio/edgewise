---
type: backtest
strategy: "[[IDX Near-High Squeeze Release Momentum]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 IDX Near-High Squeeze Release Momentum IDX All IDX swing

**Pooled result: works on 69 of 179 stocks with trades (831 tested); pooled OOS expectancy +0.35R over 234 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/idx-near-high-squeeze-release-momentum.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 831 / 179 / 69 |
| Positive share of stocks with trades | 38.5% |
| Median OOS expectancy (R) | -0.397 |
| Pooled OOS trades | 234 |
| Pooled OOS expectancy (R) | 0.348 |
| Pooled OOS win rate | 38.0% |
| Pooled OOS profit factor (in R) | 1.66 |
| Average trade, % of the position (net) | 3.68 |
| Average winner, % of the position (net) | 30.95 |
| Trades reaching the 10% minimum | 23.9% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 158 / 73 / 0.823 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: forward-test**, 6 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 234 | ✅ |
| min_profit_factor | 1.30 | 1.66 | ✅ |
| max_drawdown_pct | 25 | 24.30 | ✅ |
| min_expectancy_r | 0.15 | 0.35 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.57 | ✅ |
| must_survive_2x_costs | True | 0.40 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **167,453,531** (67.45%), max drawdown -4.2%, 90 trades taken, 144 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:PTRO | 4 | 50.0 | 5.52 | 2.196 |
| IDX:TOTL | 4 | 75.0 | 8.60 | 2.080 |
| IDX:CARE | 4 | 25.0 | 1.68 | 0.288 |
| IDX:SATU | 4 | 50.0 | 0.97 | -0.010 |
| IDX:BGTG | 3 | 33.3 | 0.71 | -0.196 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BULL | 3 | 0.0 | 0.00 | -0.947 |
| IDX:CENT | 4 | 0.0 | 0.00 | -0.926 |
| IDX:PSAB | 4 | 50.0 | 0.45 | -0.255 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2183 | 0 |  |  |  | -0.409 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2183 | 0 |  |  |  | -0.442 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2183 | 1 | 100.0 |  | 0.489 |  | 0.48 | -1.0 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1420 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 748 | 0 |  |  |  | -1.046 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 811 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 2182 | 1 | 100.0 |  | 1.024 | -0.082 | 0.99 | -1.3 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -0.399 |  | -0.39 | -1.5 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2183 | 1 | 0.0 | 0.00 | -0.054 |  | -0.05 | -1.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1980 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2183 | 1 | 0.0 | 0.00 | -0.666 |  | -0.61 | -1.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2183 | 2 | 50.0 | 2.85 | 0.854 |  | 1.63 | -1.5 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2182 | 2 | 100.0 |  | 1.348 |  | 2.71 | -2.3 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2182 | 0 |  |  |  | -1.097 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2182 | 1 | 0.0 | 0.00 | -1.063 | -0.359 | -0.99 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 469 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 286 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2183 | 1 | 100.0 |  | 0.927 |  | 0.93 | -2.0 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2182 | 1 | 100.0 |  | 0.736 |  | 0.73 | -1.2 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1997 | 1 | 100.0 |  | 14.260 |  | 13.88 | -3.7 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2183 | 1 | 0.0 | 0.00 | -0.832 |  | -0.83 | -1.1 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2090 | 1 | 100.0 |  | 0.890 |  | 0.87 | -1.1 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2183 | 2 | 100.0 |  | 3.799 |  | 7.44 | -1.8 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1539 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1175 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2183 | 1 | 0.0 | 0.00 | -0.225 |  | -0.22 | -1.9 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2183 | 0 |  |  |  | 0.755 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 861 | 0 |  |  |  | -0.728 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 883 | 0 |  |  |  | -0.726 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2183 | 1 | 100.0 |  | 1.238 | 2.450 | 1.23 | -2.2 | 5/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2183 | 1 | 0.0 | 0.00 | -0.408 | 0.287 | -0.40 | -1.4 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2183 | 2 | 50.0 | 5.75 | 2.597 | -0.561 | 5.14 | -3.9 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2183 | 0 |  |  |  | 0.606 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2183 | 1 | 100.0 |  | 1.155 |  | 1.13 | -2.2 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2182 | 0 |  |  |  | -0.678 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 857 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 891 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2182 | 2 | 50.0 | 0.02 | -0.417 | -1.057 | -0.83 | -3.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2183 | 0 |  |  |  | 3.133 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2182 | 0 |  |  |  | -1.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1355 | 1 | 100.0 |  | 5.335 |  | 5.30 | -2.0 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2183 | 0 |  |  |  | -0.618 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1194 | 0 |  |  |  | -1.052 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2183 | 1 | 100.0 |  | 2.227 | 0.290 | 2.22 | -4.5 | 5/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1108 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2183 | 1 | 0.0 | 0.00 | -0.885 | 2.300 | -0.88 | -0.9 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2183 | 2 | 0.0 | 0.00 | -0.671 |  | -1.34 | -1.3 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2183 | 1 | 0.0 | 0.00 | -2.064 | -0.295 | -2.04 | -2.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2183 | 4 | 50.0 | 5.52 | 2.196 |  | 8.47 | -1.5 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 2182 | 2 | 50.0 | 0.25 | -0.382 |  | -0.73 | -1.8 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2182 | 0 |  |  |  | -1.047 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2183 | 1 | 100.0 |  | 1.646 | -1.446 | 1.63 | -2.3 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1204 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1035 | 0 |  |  |  | -0.930 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2182 | 1 | 100.0 |  | 2.289 |  | 2.28 | -1.0 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1305 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2183 | 1 | 100.0 |  | 0.012 |  | 0.01 | -1.5 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 459 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1192 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2183 | 2 | 0.0 | 0.00 | -0.805 |  | -1.56 | -1.9 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 822 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2182 | 0 |  |  |  | 1.376 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 2050 | 0 |  |  |  | 0.002 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2183 | 1 | 0.0 | 0.00 | -0.803 | 0.010 | -0.79 | -1.1 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 881 | 1 | 100.0 |  | 14.789 | 1.694 | 14.74 | -10.2 | 5/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2182 | 1 | 0.0 | 0.00 | -1.057 | -0.682 | -1.06 | -1.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2182 | 0 |  |  |  | -0.773 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2182 | 2 | 50.0 | 12.02 | 3.020 |  | 5.97 | -1.3 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1257 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1319 | 1 | 100.0 |  | 1.026 |  | 0.99 | -1.7 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2182 | 0 |  |  |  | 1.431 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1613 | 4 | 25.0 | 1.68 | 0.288 | 1.125 | 1.12 | -1.8 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1699 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 225 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2183 | 0 |  |  |  | -1.047 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 664 | 0 |  |  |  | 4.281 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2183 | 1 | 100.0 |  | 1.772 |  | 1.75 | -2.1 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2182 | 1 | 100.0 |  | 1.112 | -0.340 | 1.11 | -1.5 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1499 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1277 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2182 | 1 | 100.0 |  | 4.228 | 3.267 | 4.11 | -1.8 | 5/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2182 | 4 | 50.0 | 0.45 | -0.255 |  | -1.02 | -3.6 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2183 | 0 |  |  |  | 3.408 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2183 | 1 | 0.0 | 0.00 | -0.535 |  | -0.52 | -0.7 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 398 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1981 | 0 |  |  |  | 2.513 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2183 | 2 | 100.0 |  | 3.131 |  | 6.34 | -2.2 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2182 | 1 | 0.0 | 0.00 | -1.042 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2183 | 0 |  |  |  | 1.094 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1516 | 1 | 0.0 | 0.00 | -0.439 |  | -0.44 | -2.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2182 | 0 |  |  |  | -0.874 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2182 | 1 | 100.0 |  | 8.073 |  | 8.07 | -2.7 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2182 | 0 |  |  |  | -1.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2182 | 1 | 0.0 | 0.00 | -0.382 | 0.955 | -0.38 | -1.4 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2183 | 0 |  |  |  | 0.159 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2183 | 0 |  |  |  | 2.090 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 2183 | 0 |  |  |  | 0.270 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2183 | 1 | 100.0 |  | 2.421 | 0.642 | 2.31 | -3.4 | 5/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2090 | 1 | 0.0 | 0.00 | -0.335 |  | -0.33 | -1.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2183 | 0 |  |  |  | 1.348 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2182 | 0 |  |  |  | -1.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1908 | 0 |  |  |  | 0.330 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1908 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2048 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2085 | 0 |  |  |  | -0.156 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 232 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2182 | 1 | 0.0 | 0.00 | -1.135 |  | -0.80 | -0.9 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2182 | 0 |  |  |  | -0.854 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 2048 | 0 |  |  |  | -0.513 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 2183 | 0 |  |  |  | 13.317 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2183 | 2 | 0.0 | 0.00 | -0.912 |  | -1.82 | -1.8 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1430 | 1 | 0.0 | 0.00 | -1.193 |  | -1.16 | -1.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1796 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2182 | 2 | 0.0 | 0.00 | -0.534 | 0.013 | -1.06 | -1.3 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2068 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 794 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2183 | 2 | 50.0 | 2.99 | 1.039 |  | 2.05 | -2.6 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 2183 | 1 | 0.0 | 0.00 | -0.544 |  | -0.54 | -0.9 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2183 | 0 |  |  |  | 1.676 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2183 | 0 |  |  |  | -0.520 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2182 | 0 |  |  |  | 3.131 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 391 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1423 | 2 | 50.0 | 0.02 | -0.170 | 8.670 | -0.33 | -2.4 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 968 | 1 | 0.0 | 0.00 | -1.037 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2182 | 1 | 0.0 | 0.00 | -0.271 | 6.762 | -0.22 | -0.9 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2183 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2182 | 0 |  |  |  | 0.671 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 790 | 0 |  |  |  | 0.970 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2182 | 1 | 0.0 | 0.00 | -0.973 |  | -0.97 | -1.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1184 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2078 | 1 | 100.0 |  | 0.015 |  | 0.02 | -1.6 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2182 | 1 | 100.0 |  | 5.823 |  | 3.20 | -2.8 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2182 | 4 | 75.0 | 8.60 | 2.080 |  | 8.43 | -2.6 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 801 | 0 |  |  |  | 8.445 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1984 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2182 | 0 |  |  |  | -0.723 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2183 | 1 | 0.0 | 0.00 | -1.031 | -1.024 | -1.02 | -1.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1735 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1033 | 0 |  |  |  | 2.109 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1042 | 1 | 0.0 | 0.00 | -1.045 |  | -1.04 | -1.3 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2183 | 3 | 0.0 | 0.00 | -0.947 | 2.764 | -2.81 | -2.8 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1054 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2183 | 1 | 0.0 | 0.00 | -0.409 |  | -0.41 | -1.4 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2182 | 1 | 0.0 | 0.00 | -1.222 | 2.027 | -1.22 | -1.2 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 663 | 0 |  |  |  | 5.970 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 845 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2182 | 0 |  |  |  | 1.330 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 726 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1303 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2182 | 2 | 50.0 | 1.14 | 0.076 |  | 0.15 | -1.5 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1688 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1915 | 1 | 100.0 |  | 3.270 |  | 3.26 | -3.5 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 486 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1688 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2182 | 2 | 0.0 | 0.00 | -0.657 | 0.300 | -1.31 | -1.9 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2182 | 0 |  |  |  | -0.628 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 2026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1748 | 2 | 50.0 | 0.01 | -0.514 | -1.032 | -1.02 | -2.7 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1496 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2182 | 2 | 0.0 | 0.00 | -0.693 | 3.238 | -1.38 | -1.4 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2183 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2182 | 1 | 100.0 |  | 6.457 |  | 6.44 | -2.8 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 390 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1504 | 1 | 0.0 | 0.00 | -1.042 |  | -1.02 | -1.5 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2182 | 1 | 0.0 | 0.00 | -1.083 | -0.021 | -1.08 | -1.7 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2182 | 1 | 100.0 |  | 5.571 |  | 5.57 | -2.1 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1540 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2182 | 0 |  |  |  | 1.930 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2182 | 4 | 0.0 | 0.00 | -0.926 | -1.031 | -3.65 | -3.6 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1402 | 1 | 0.0 | 0.00 | -1.037 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2183 | 1 | 100.0 |  | 0.011 | 0.601 | 0.01 | -1.4 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2183 | 2 | 50.0 | 1.86 | 0.187 |  | 0.37 | -2.2 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2182 | 0 |  |  |  | -1.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1980 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2182 | 1 | 100.0 |  | 0.010 |  | 0.01 | -1.0 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 800 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 710 | 0 |  |  |  | 6.532 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 1033 | 1 | 100.0 |  | 3.299 |  | 3.29 | -2.4 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2183 | 2 | 50.0 | 0.43 | -0.294 |  | -0.59 | -1.7 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 684 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2183 | 3 | 33.3 | 0.71 | -0.196 | 6.460 | -0.60 | -2.8 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2183 | 1 | 100.0 |  | 0.799 | -0.817 | 0.80 | -2.1 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2182 | 0 |  |  |  | -1.036 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2182 | 0 |  |  |  | -0.935 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2047 | 1 | 0.0 | 0.00 | -0.397 |  | -0.40 | -0.8 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2183 | 1 | 0.0 | 0.00 | -1.039 | 0.379 | -1.03 | -1.5 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1677 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1693 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 2182 | 1 | 100.0 |  | 0.535 |  | 0.54 | -1.2 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 924 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2183 | 1 | 0.0 | 0.00 | -0.042 |  | -0.04 | -0.9 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2182 | 1 | 0.0 | 0.00 | -0.497 |  | -0.49 | -0.9 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1299 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 849 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 653 | 1 | 0.0 | 0.00 | -1.027 |  | -1.01 | -1.4 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2087 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1671 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 2094 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1669 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 948 | 1 | 0.0 | 0.00 | -1.040 | 5.726 | -1.04 | -1.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2182 | 0 |  |  |  | -0.125 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2183 | 1 | 0.0 | 0.00 | -1.042 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 790 | 0 |  |  |  | -0.672 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 924 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2183 | 1 | 0.0 | 0.00 | -0.601 |  | -0.60 | -1.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 685 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2182 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2182 | 1 | 100.0 |  | 2.213 |  | 2.20 | -2.5 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1659 | 1 | 100.0 |  | 0.463 |  | 0.46 | -1.2 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1201 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1595 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2182 | 0 |  |  |  | -0.474 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2183 | 1 | 0.0 | 0.00 | -0.737 |  | -0.74 | -1.5 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2183 | 1 | 100.0 |  | 0.003 |  | 0.00 | -1.4 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 552 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2183 | 0 |  |  |  | 0.113 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1914 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2182 | 2 | 0.0 | 0.00 | -1.038 |  | -2.06 | -2.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 613 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1054 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1158 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1256 | 1 | 100.0 |  | 1.247 |  | 1.24 | -1.3 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2183 | 1 | 0.0 | 0.00 | -0.919 |  | -0.92 | -1.1 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1866 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2182 | 1 | 100.0 |  | 0.013 |  | 0.01 | -2.0 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2182 | 0 |  |  |  | -1.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 2182 | 1 | 0.0 | 0.00 | -1.045 |  | -1.04 | -1.7 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2182 | 0 |  |  |  | -1.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 1256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2182 | 1 | 100.0 |  | 1.321 | 0.070 | 1.31 | -1.9 | 5/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 409 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 967 | 0 |  |  |  | -1.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 747 | 0 |  |  |  | -1.076 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2182 | 1 | 0.0 | 0.00 | -0.693 |  | -0.69 | -1.1 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1655 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 790 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1358 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1713 | 2 | 0.0 | 0.00 | -0.821 |  | -1.63 | -1.6 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 849 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2182 | 0 |  |  |  | -1.029 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2112 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1046 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1788 | 1 | 100.0 |  | 0.890 |  | 0.86 | -1.6 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1802 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2182 | 1 | 0.0 | 0.00 | -1.025 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1036 | 1 | 0.0 | 0.00 | -1.033 |  | -1.02 | -1.3 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1652 | 1 | 0.0 | 0.00 | -0.919 |  | -0.91 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2182 | 0 |  |  |  | -0.239 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 890 | 1 | 0.0 | 0.00 | -1.019 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2009 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2183 | 1 | 0.0 | 0.00 | -1.023 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1432 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1613 | 2 | 50.0 | 1.75 | 0.398 |  | 0.78 | -2.5 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2183 | 1 | 0.0 | 0.00 | -0.124 |  | -0.12 | -1.3 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2182 | 1 | 100.0 |  | 5.739 | -1.036 | 5.74 | -4.0 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2183 | 0 |  |  |  | -0.629 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 1194 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1936 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1987 | 2 | 50.0 | 2.92 | 0.683 |  | 1.35 | -1.4 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 777 | 0 |  |  |  | -0.420 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1961 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1657 | 1 | 0.0 | 0.00 | -0.192 |  | -0.19 | -1.3 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 925 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1934 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 914 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1717 | 0 |  |  |  | 17.788 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2183 | 1 | 100.0 |  | 3.813 |  | 3.81 | -3.2 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 510 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1434 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 574 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 670 | 0 |  |  |  | -0.663 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1401 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 632 | 0 |  |  |  | -1.029 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2183 | 1 | 100.0 |  | 1.971 |  | 1.97 | -3.5 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 886 | 0 |  |  |  | -1.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 1048 | 2 | 50.0 | 0.42 | -0.304 | -0.353 | -0.61 | -2.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1632 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 857 | 0 |  |  |  | -0.285 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1055 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2182 | 2 | 50.0 | 0.43 | -0.289 |  | -0.58 | -2.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 869 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1378 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2080 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 769 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1113 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1170 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2182 | 0 |  |  |  | -0.593 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2084 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2182 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 791 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 2182 | 1 | 0.0 | 0.00 | -1.036 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 2182 | 0 |  |  |  | -0.861 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1499 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1261 | 1 | 0.0 | 0.00 | -1.028 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 664 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2182 | 1 | 100.0 |  | 1.335 | -1.086 | 1.33 | -1.8 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 1031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2183 | 1 | 100.0 |  | 0.010 | 4.400 | 0.01 | -2.6 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1413 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2182 | 1 | 0.0 | 0.00 | -1.017 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 925 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 705 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1580 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2183 | 0 |  |  |  | -1.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2182 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1499 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 789 | 0 |  |  |  | 0.009 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 2183 | 2 | 0.0 | 0.00 | -1.037 | 1.903 | -2.06 | -2.1 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1787 | 2 | 50.0 | 0.20 | -0.357 |  | -0.71 | -2.6 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1806 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 749 | 1 | 100.0 |  | 2.401 | -0.559 | 2.40 | -3.0 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 849 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 627 | 0 |  |  |  | 2.229 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 791 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2182 | 1 | 100.0 |  | 7.623 |  | 7.62 | -2.3 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 732 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1186 | 1 | 0.0 | 0.00 | -1.048 |  | -1.05 | -1.6 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1802 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1150 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1328 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1285 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 746 | 0 |  |  |  | 7.211 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2183 | 1 | 0.0 | 0.00 | -1.034 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2182 | 1 | 0.0 | 0.00 | -1.026 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1402 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1617 | 1 | 0.0 | 0.00 | -0.468 |  | -0.47 | -1.1 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1317 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2183 | 0 |  |  |  | -1.446 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 903 | 0 |  |  |  | 1.386 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1953 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 810 | 1 | 0.0 | 0.00 | -1.016 | -1.048 | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2182 | 1 | 0.0 | 0.00 | -1.029 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 684 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1786 | 1 | 100.0 |  | 2.293 |  | 2.29 | -2.3 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 946 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 863 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 796 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 827 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 664 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1539 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 2018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1963 | 4 | 50.0 | 0.97 | -0.010 |  | -0.07 | -2.5 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 748 | 0 |  |  |  | 2.703 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 664 | 1 | 100.0 |  | 2.459 | -1.035 | 2.46 | -3.0 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 905 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2182 | 2 | 100.0 |  | 1.276 | 1.445 | 2.54 | -1.9 | 5/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1731 | 1 | 100.0 |  | 0.170 |  | 0.17 | -0.5 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1496 | 1 | 100.0 |  | 0.004 |  | 0.00 | -1.7 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2183 | 0 |  |  |  | -0.855 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 553 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 849 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 1595 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1201 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1925 | 0 |  |  |  | -1.056 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 576 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 612 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 375 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 484 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 865 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1737 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 749 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 686 | 0 |  |  |  | 0.476 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2048 | 0 |  |  |  | 5.482 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1596 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 726 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1679 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1986 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2183 | 1 | 100.0 |  | 0.007 |  | 0.01 | -1.4 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1219 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 925 | 1 | 0.0 | 0.00 | -0.732 |  | -0.73 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1194 | 1 | 0.0 | 0.00 | -0.280 |  | -0.28 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1965 | 0 |  |  |  | -1.069 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1645 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1083 | 1 | 0.0 | 0.00 | -1.017 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 827 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1637 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1149 | 1 | 0.0 | 0.00 | -0.101 |  | -0.10 | -2.3 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2182 | 0 |  |  |  | -1.116 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2120 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2183 | 1 | 0.0 | 0.00 | -1.023 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 683 | 0 |  |  |  | -1.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1363 | 1 | 0.0 | 0.00 | -1.022 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1353 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1635 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1506 | 0 |  |  |  | 1.737 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1723 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 908 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1633 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2183 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1947 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2182 | 2 | 0.0 | 0.00 | -1.088 | -1.284 | -2.16 | -2.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1258 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 627 | 0 |  |  |  | -1.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2182 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 409 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2183 | 1 | 0.0 | 0.00 | -1.017 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 885 | 0 |  |  |  | -1.016 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1156 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1192 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1189 | 1 | 0.0 | 0.00 | -1.032 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1968 | 0 |  |  |  | -0.314 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1699 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 1297 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1258 | 1 | 0.0 | 0.00 | -1.025 |  | -1.02 | -1.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1035 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1317 | 0 |  |  |  | 4.316 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1695 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1494 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1885 | 1 | 0.0 | 0.00 | -0.796 | -1.071 | -0.80 | -0.8 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 575 | 0 |  |  |  | -1.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1031 | 2 | 0.0 | 0.00 | -1.021 |  | -2.03 | -2.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1738 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 911 | 1 | 100.0 |  | 0.482 |  | 0.48 | -2.4 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 726 | 0 |  |  |  | -1.277 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 678 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1131 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.014 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1090 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 790 | 0 |  |  |  | -1.279 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1109 | 2 | 0.0 | 0.00 | -1.095 |  | -2.17 | -2.2 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1032 | 1 | 0.0 | 0.00 | -0.751 |  | -0.75 | -0.8 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1054 | 2 | 0.0 | 0.00 | -1.025 |  | -2.04 | -2.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1033 | 1 | 100.0 |  | 0.005 |  | 0.01 | -0.5 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1825 | 1 | 100.0 |  | 0.059 |  | 0.06 | -1.9 | 3/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1224 | 1 | 0.0 | 0.00 | -1.029 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1364 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1733 | 1 | 0.0 | 0.00 | -1.025 | -1.025 | -1.02 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2182 | 1 | 0.0 | 0.00 | -0.294 |  | -0.29 | -1.7 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2183 | 1 | 100.0 |  | 6.063 |  | 6.06 | -2.5 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1042 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2182 | 1 | 0.0 | 0.00 | -1.288 |  | -1.29 | -1.7 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1945 | 1 | 100.0 |  | 1.327 | -0.578 | 1.33 | -1.0 | 4/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 2055 | 0 |  |  |  | 0.007 | 0.00 | 0.0 | 2/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2182 | 0 |  |  |  | -1.112 | 0.00 | 0.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1635 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1037 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1784 | 1 | 0.0 | 0.00 | -1.015 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 578 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1493 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 767 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2183 | 1 | 0.0 | 0.00 | -0.482 | -1.078 | -0.48 | -1.3 | 1/6 | iterate | `batch.492d606ab289.idx-near-high-squeeze-release-momentum__IDX-CLEO__1d` |

## Not tested

- IDX:WBSA: only 156 1d bars since 2018-01-01 (need at least 200)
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
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
