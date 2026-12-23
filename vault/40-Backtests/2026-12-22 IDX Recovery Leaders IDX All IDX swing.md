---
type: backtest
strategy: "[[IDX Recovery Leaders]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-12-22
---
# 2026-12-22 IDX Recovery Leaders IDX All IDX swing

**Pooled result: works on 112 of 252 stocks with trades (832 tested); pooled OOS expectancy +1.68R over 323 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/idx-recovery-leaders.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading it exits on the first close in profit) · universe All IDX, 841 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 1 tick · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 832 / 252 / 112 |
| Positive share of stocks with trades | 44.4% |
| Median OOS expectancy (R) | -0.174 |
| Pooled OOS trades | 323 |
| Pooled OOS expectancy (R) | 1.684 |
| Pooled OOS win rate | 41.5% |
| Pooled OOS profit factor (in R) | 4.29 |
| Average trade, % of the position (net) | 21.75 |
| Average winner, % of the position (net) | 67.84 |
| Trades reaching the 10% minimum | 29.1% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 137 / 100 / 2.790 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 323 | ✅ |
| min_profit_factor | 1.30 | 4.29 | ✅ |
| max_drawdown_pct | 25 | 51.60 | ❌ |
| min_expectancy_r | 0.15 | 1.68 | ✅ |
| min_oos_to_is_ratio | 0.50 | 3.89 | ✅ |
| must_survive_2x_costs | True | 1.50 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **209,327,432** (109.33%), max drawdown -8.7%, 54 trades taken, 269 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:DSSA | 3 | 100.0 |  | 2.815 |
| IDX:SIMP | 3 | 33.3 | 0.62 | -0.282 |
| IDX:LSIP | 3 | 33.3 | 0.38 | -0.283 |
| IDX:PGAS | 3 | 0.0 | 0.00 | -0.458 |
| IDX:WIFI | 3 | 33.3 | 0.08 | -0.504 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:MEDS | 3 | 0.0 | 0.00 | -1.195 |
| IDX:NISP | 3 | 0.0 | 0.00 | -1.160 |
| IDX:HEAL | 3 | 0.0 | 0.00 | -1.081 |
| IDX:LAJU | 3 | 0.0 | 0.00 | -1.029 |
| IDX:ATLA | 3 | 33.3 | 0.06 | -0.848 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2158 | 1 | 100.0 |  | 0.567 | -0.611 | 0.56 | -1.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2160 | 0 |  |  |  | 1.557 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2159 | 1 | 0.0 | 0.00 | -1.140 | 1.340 | -1.11 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BMRI__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 759 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BREN__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1217 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DCII__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 826 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AMMN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 1902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BYAN__1d` |
| IDX:ASII | PT Astra International Tbk | 2158 | 1 | 100.0 |  | 3.619 |  | 3.54 | -1.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2158 | 1 | 100.0 |  | 0.031 |  | 0.03 | -1.8 | 2/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2112 | 1 | 0.0 | 0.00 | -1.117 |  | -1.10 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMMA__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 1966 | 2 | 50.0 | 9.55 | 4.700 |  | 8.96 | -1.0 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SRAJ__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2159 | 0 |  |  |  | -1.162 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBNI__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1581 | 1 | 100.0 |  | 15.657 |  | 15.51 | -3.4 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2157 | 1 | 0.0 | 0.00 | -0.420 |  | -0.40 | -1.3 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TPIA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2068 | 2 | 50.0 | 4.35 | 0.540 |  | 1.07 | -0.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CASA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 1299 | 3 | 100.0 |  | 2.815 |  | 8.58 | -1.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DSSA__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2158 | 1 | 100.0 |  | 0.106 | -0.085 | 0.10 | -1.0 | 2/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UNTR__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2167 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HMSP__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2159 | 1 | 100.0 |  | 0.622 | -1.118 | 0.60 | -1.0 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ICBP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 304 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-EMAS__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AADI__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2158 | 1 | 100.0 |  | 3.989 | -1.070 | 3.99 | -1.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ADRO__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2167 | 2 | 50.0 | 9.42 | 0.986 | -0.963 | 1.97 | -1.0 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INDF__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2167 | 2 | 50.0 | 0.22 | -0.413 | 7.128 | -0.80 | -2.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ANTM__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2159 | 1 | 100.0 |  | 4.832 | 0.923 | 4.81 | -2.4 | 5/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BRPT__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2158 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UNVR__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2158 | 1 | 0.0 | 0.00 | -1.070 | -1.072 | -1.06 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BNLI__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2077 | 1 | 0.0 | 0.00 | -0.048 | 3.671 | -0.05 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BRIS__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2167 | 0 |  |  |  | -1.115 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BUMI__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 1882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MEGA__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2159 | 0 |  |  |  | 1.610 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MDKA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2157 | 1 | 0.0 | 0.00 | -1.339 | -1.130 | -1.23 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BDMN__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MORA__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 876 | 1 | 100.0 |  | 2.821 |  | 2.81 | -0.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NCKL__1d` |
| IDX:ISAT | PT Indosat Tbk | 2155 | 1 | 0.0 | 0.00 | -1.090 | 2.453 | -1.07 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ISAT__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 872 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MBMA__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1185 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ADMR__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1957 | 1 | 100.0 |  | 14.211 | 10.404 | 14.12 | -3.7 | 5/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PANI__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 1376 | 1 | 100.0 |  | 14.806 |  | 14.37 | -4.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GEMS__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2160 | 1 | 100.0 |  | 0.286 |  | 0.28 | -1.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AMRT__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 353 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CDIA__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2129 | 1 | 100.0 |  | 43.898 | -1.037 | 43.86 | -6.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IMPC__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1418 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PGUN__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2159 | 3 | 0.0 | 0.00 | -0.458 |  | -1.36 | -2.3 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PGAS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2158 | 0 |  |  |  | 1.429 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BNGA__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2158 | 0 |  |  |  | 1.421 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INCO__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CPIN__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 873 | 2 | 0.0 | 0.00 | -0.888 |  | -1.74 | -1.8 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CUAN__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1209 | 2 | 0.0 | 0.00 | -0.747 |  | -1.46 | -1.5 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2160 | 1 | 100.0 |  | 1.459 |  | 1.45 | -2.4 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-EXCL__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 906 | 1 | 100.0 |  | 0.431 |  | 0.42 | -1.7 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PGEO__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2157 | 2 | 50.0 | 0.56 | -0.248 | 0.374 | -0.49 | -1.6 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PTBA__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2153 | 2 | 100.0 |  | 5.194 | -1.356 | 10.64 | -4.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BRMS__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KLBF__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1369 | 2 | 100.0 |  | 6.701 |  | 13.83 | -1.2 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2158 | 1 | 0.0 | 0.00 | -0.980 | -0.165 | -0.98 | -1.5 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MYOR__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2158 | 0 |  |  |  | -0.978 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GGRM__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2158 | 0 |  |  |  | 0.180 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INKP__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2159 | 0 |  |  |  | 0.870 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TBIG__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2159 | 0 |  |  |  | -0.219 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MEDC__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2167 | 1 | 0.0 | 0.00 | -0.574 | -0.619 | -0.57 | -0.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ITMG__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2140 | 3 | 0.0 | 0.00 | -1.160 | 7.037 | -3.22 | -3.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NISP__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1405 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FAPA__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1123 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GOTO__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2146 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BINA__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2159 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AKRA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2119 | 1 | 100.0 |  | 1.424 | -1.134 | 1.42 | -2.2 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SRTG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 983 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BELI__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2158 | 1 | 100.0 |  | 6.421 | 2.266 | 6.41 | -1.3 | 5/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ENRG__1d` |
| IDX:TINS | PT TIMAH Tbk | 2149 | 2 | 50.0 | 0.50 | -0.263 | 4.490 | -0.53 | -2.8 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TINS__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2158 | 2 | 50.0 | 4.80 | 2.114 | -1.090 | 4.13 | -1.6 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PTRO__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1315 | 1 | 100.0 |  | 8.333 | -1.079 | 8.30 | -1.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ARCI__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2157 | 0 |  |  |  | -1.060 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ULTJ__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1035 | 1 | 100.0 |  | 66.796 |  | 66.65 | -40.0 | 3/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JARR__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2158 | 0 |  |  |  | 0.392 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JSMR__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INTP__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TOWR__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2159 | 1 | 0.0 | 0.00 | -0.846 | -0.746 | -0.84 | -1.5 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MIKA__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1206 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AVIA__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 477 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MDIY__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2159 | 1 | 100.0 |  | 0.939 | -1.055 | 0.94 | -2.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SILO__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2159 | 1 | 100.0 |  | 2.058 |  | 2.00 | -1.4 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AALI__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1219 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MTEL__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2167 | 1 | 100.0 |  | 1.879 |  | 1.87 | -1.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PNBN__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2144 | 1 | 0.0 | 0.00 | -0.014 | -0.945 | -0.01 | -0.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ADES__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 1932 | 1 | 100.0 |  | 0.888 |  | 0.86 | -3.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMAR__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 1994 | 0 |  |  |  | 0.102 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MAPA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1439 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MKPI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 243 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SUPA__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2158 | 0 |  |  |  | -0.357 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MAPI__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2158 | 1 | 100.0 |  | 0.329 | -1.058 | 0.33 | -1.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JPFA__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2157 | 1 | 0.0 | 0.00 | -0.153 | -1.121 | -0.15 | -1.3 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PWON__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2159 | 0 |  |  |  | -1.074 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JRPT__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 1777 | 0 |  |  |  | 1.931 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GIAA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2158 | 1 | 0.0 | 0.00 | -1.054 | -0.196 | -0.96 | -1.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TKIM__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2023 | 1 | 100.0 |  | 11.373 | 9.563 | 11.33 | -3.3 | 5/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-EMTK__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 848 | 2 | 100.0 |  | 2.035 |  | 4.10 | -1.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NSSS__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1282 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MGLV__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2156 | 2 | 100.0 |  | 3.720 | 0.869 | 7.49 | -1.5 | 5/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DSNG__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2158 | 1 | 0.0 | 0.00 | -1.184 | 2.531 | -1.17 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AUTO__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VKTR__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2152 | 4 | 0.0 | 0.00 | -0.622 | -1.183 | -2.40 | -2.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-POWR__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1144 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LIFE__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 1919 | 2 | 100.0 |  | 43.856 |  | 89.59 | -22.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MLPT__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2072 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BSIM__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2074 | 2 | 50.0 | 3.12 | 0.952 | -1.107 | 2.04 | -2.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BSSR__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2133 | 1 | 0.0 | 0.00 | -1.131 |  | -1.10 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MLBI__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1574 | 2 | 50.0 | 2.66 | 0.581 | -0.670 | 1.15 | -1.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CARE__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 464 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CBDK__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1271 | 0 |  |  |  | -0.821 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CMNT__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2160 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBTN__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MCOL__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2158 | 0 |  |  |  | 0.108 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BNII__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 219 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BSWD__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 1938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CITA__1d` |
| IDX:STTP | PT Siantar Top Tbk | 1425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-STTP__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1420 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBSI__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2159 | 0 |  |  |  | 0.553 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BFIN__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2147 | 1 | 100.0 |  | 1.845 | 11.483 | 1.83 | -0.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBHI__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2145 | 0 |  |  |  | 5.910 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AGII__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1145 | 1 | 100.0 |  | 12.853 |  | 12.78 | -1.2 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-STAA__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 983 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PRAY__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2159 | 2 | 0.0 | 0.00 | -1.081 | -1.075 | -2.13 | -3.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TSPC__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BNBR__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 868 | 1 | 0.0 | 0.00 | -1.033 |  | -0.97 | -2.3 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PACK__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 673 | 1 | 100.0 |  | 0.208 |  | 0.21 | -0.7 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ALII__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2160 | 0 |  |  |  | -1.128 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SIDO__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2159 | 3 | 33.3 | 0.38 | -0.283 | -1.081 | -0.85 | -4.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMGR__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2159 | 0 |  |  |  | -0.531 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMSM__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 1393 | 0 |  |  |  | -0.932 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ADMF__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 416 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-YUPI__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2158 | 2 | 100.0 |  | 1.605 |  | 3.21 | -1.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PSAB__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1594 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SINI__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2093 | 1 | 100.0 |  | 1.799 |  | 1.80 | -0.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DEWA__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2157 | 0 |  |  |  | -0.748 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SSMS__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1533 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SGER__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1291 | 1 | 0.0 | 0.00 | -0.141 |  | -0.14 | -1.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BUKA__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GOOD__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1472 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DUTI__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 1618 | 1 | 100.0 |  | 25.659 |  | 25.64 | -3.4 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BUVA__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2157 | 0 |  |  |  | -0.503 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RAJA__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 1764 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FORU__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2077 | 1 | 0.0 | 0.00 | -0.656 |  | -0.65 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BTPS__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2157 | 1 | 0.0 | 0.00 | -0.244 | -1.092 | -0.24 | -0.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CTRA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2159 | 3 | 33.3 | 0.62 | -0.282 |  | -0.86 | -2.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SIMP__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2160 | 0 |  |  |  | 12.467 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HRUM__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CMNP__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2167 | 1 | 100.0 |  | 3.837 | 2.532 | 3.84 | -4.2 | 5/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SCMA__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2159 | 2 | 0.0 | 0.00 | -0.683 |  | -1.35 | -1.6 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ESSA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2159 | 1 | 0.0 | 0.00 | -0.316 | -1.076 | -0.31 | -2.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BSDE__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2125 | 0 |  |  |  | 0.748 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMMT__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 1874 | 1 | 0.0 | 0.00 | -1.068 |  | -1.04 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ABMM__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 1295 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBMD__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2036 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RISE__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1857 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NATO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1710 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INPP__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2160 | 0 |  |  |  | -0.744 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BJBR__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1492 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CLAY__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2159 | 1 | 0.0 | 0.00 | -1.153 | 1.318 | -1.15 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BJTM__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PKPK__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2159 | 0 |  |  |  | -0.454 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DMAS__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2160 | 0 |  |  |  | 0.751 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INDY__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2110 | 1 | 100.0 |  | 8.140 |  | 8.07 | -2.2 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SGRO__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 1698 | 1 | 0.0 | 0.00 | -1.091 | -0.962 | -1.09 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MIDI__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2160 | 1 | 0.0 | 0.00 | -0.503 | 1.286 | -0.50 | -0.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ERAA__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2097 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BOGA__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2073 | 3 | 0.0 | 0.00 | -1.081 | -1.100 | -3.19 | -3.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HEAL__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 1889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-EPMT__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 462 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RATU__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2050 | 0 |  |  |  | 3.869 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ARTO__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1122 | 2 | 0.0 | 0.00 | -0.809 |  | -1.61 | -2.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TLDN__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 240 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RLCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1195 | 1 | 100.0 |  | 36.421 |  | 36.38 | -5.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RMKE__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2158 | 0 |  |  |  | -0.581 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ACES__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 1939 | 0 |  |  |  | -1.216 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TCPI__1d` |
| IDX:TMAS | PT Temas Tbk. | 2090 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TMAS__1d` |
| IDX:BKSL | PT Sentul City Tbk | 1098 | 2 | 0.0 | 0.00 | -0.845 |  | -1.68 | -1.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BKSL__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2157 | 2 | 50.0 | 5.20 | 2.256 | -0.694 | 4.42 | -4.5 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HRTA__1d` |
| IDX:BIKE | PT Bhineka Inovasi Ketahanan Energi Tbk | 1022 | 2 | 100.0 |  | 0.818 | -0.071 | 1.64 | -1.6 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BIKE__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2158 | 1 | 0.0 | 0.00 | -1.114 | 2.235 | -1.11 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBKP__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2042 | 1 | 100.0 |  | 4.206 |  | 4.17 | -2.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MSIN__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1591 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CNMA__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VICI__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 1937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BMAS__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1506 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-POLU__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MTLA__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 1919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UNIC__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 1005 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TFCO__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1627 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DMND__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2031 | 1 | 0.0 | 0.00 | -1.111 |  | -1.11 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-APIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2159 | 1 | 0.0 | 0.00 | -0.453 | 2.231 | -0.45 | -1.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2158 | 1 | 0.0 | 0.00 | -1.066 | -0.939 | -1.06 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMDR__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 409 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FORE__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 1883 | 1 | 100.0 |  | 0.845 |  | 0.84 | -1.4 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PNLF__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 805 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CYBR__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2159 | 1 | 0.0 | 0.00 | -0.356 |  | -0.35 | -2.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SSIA__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 1895 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ALDO__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2097 | 1 | 0.0 | 0.00 | -1.094 | -1.729 | -1.09 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BIPI__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GMFI__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2084 | 2 | 50.0 | 0.49 | -0.299 |  | -0.57 | -1.3 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MPMX__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2069 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BALI__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 983 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-OMED__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2068 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TRIM__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2165 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PBID__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SHIP__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1626 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1198 | 0 |  |  |  | 1.213 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2035 | 1 | 0.0 | 0.00 | -0.715 |  | -0.71 | -1.5 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TUGU__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 349 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-COIN__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 1713 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MAYA__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2159 | 3 | 33.3 | 0.09 | -0.704 | 0.520 | -2.10 | -3.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ELSA__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2159 | 1 | 0.0 | 0.00 | -0.998 |  | -1.00 | -1.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMRA__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2051 | 2 | 50.0 | 2.53 | 0.673 |  | 0.91 | -7.2 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ANJT__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 879 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BPII__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1043 | 1 | 100.0 |  | 1.043 |  | 1.04 | -1.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ELPI__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2159 | 1 | 100.0 |  | 1.600 | -0.168 | 1.60 | -2.0 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DKFT__1d` |
| IDX:SURE | PT Super Energy Tbk | 1392 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SURE__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 1973 | 0 |  |  |  | -0.764 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FILM__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 671 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MKAP__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GGRP__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2158 | 0 |  |  |  | 3.452 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GJTL__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1434 | 3 | 33.3 | 0.08 | -0.504 |  | -1.50 | -2.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WIFI__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2153 | 1 | 0.0 | 0.00 | -0.744 | 5.521 | -0.74 | -1.6 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SAME__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1057 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HATM__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2159 | 1 | 100.0 |  | 0.843 | 0.089 | 0.84 | -1.5 | 5/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MARK__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 1930 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CASS__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2159 | 2 | 50.0 | 20.73 | 0.902 | -1.110 | 1.80 | -1.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TOTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2084 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UNSP__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2159 | 1 | 0.0 | 0.00 | -1.098 | -1.053 | -1.09 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BIRD__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2158 | 0 |  |  |  | 3.988 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ARNA__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2152 | 1 | 100.0 |  | 3.550 | 0.695 | 3.55 | -0.9 | 5/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JTPE__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1700 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PSGO__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2159 | 0 |  |  |  | -1.051 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MBSS__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2150 | 2 | 50.0 | 1.97 | 0.528 | 5.025 | 1.03 | -1.7 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KRAS__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2101 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PALM__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 795 | 1 | 0.0 | 0.00 | -0.640 |  | -0.64 | -2.5 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INET__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 741 | 1 | 0.0 | 0.00 | -1.074 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MSTI__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1041 | 1 | 100.0 |  | 0.131 |  | 0.13 | -2.3 | 3/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ARKO__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2076 | 1 | 0.0 | 0.00 | -1.066 | 0.120 | -1.06 | -1.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BULL__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2158 | 0 |  |  |  | 2.662 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WIIM__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KEJU__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MASB__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2155 | 1 | 0.0 | 0.00 | -1.076 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASGR__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2158 | 1 | 100.0 |  | 0.205 | -1.118 | 0.20 | -1.9 | 3/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TBLA__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 1811 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DAYA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 1978 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LPLI__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2091 | 1 | 100.0 |  | 8.340 |  | 8.34 | -7.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KPIG__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 1855 | 1 | 0.0 | 0.00 | -2.030 | -0.058 | -2.02 | -3.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NOBU__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1564 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RDTX__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1766 | 0 |  |  |  | -0.638 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KEEN__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1677 | 1 | 0.0 | 0.00 | -1.088 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AMAR__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 609 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ABDA__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VOKS__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2098 | 2 | 100.0 |  | 3.043 |  | 6.14 | -2.6 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TOBA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2159 | 2 | 50.0 | 5.41 | 1.589 |  | 3.14 | -1.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ISSP__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2158 | 0 |  |  |  | -0.328 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IMAS__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 1227 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JSPT__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2119 | 0 |  |  |  | 0.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PRDA__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1801 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SFAN__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 1991 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NIRO__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1400 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BANK__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 859 | 1 | 100.0 |  | 1.293 |  | 1.29 | -4.0 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMIL__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 1869 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IATA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2159 | 1 | 0.0 | 0.00 | -0.123 | -1.063 | -0.12 | -1.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LPKR__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2134 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AGRS__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1489 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PNGO__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2152 | 0 |  |  |  | 1.731 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AGRO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1913 | 2 | 50.0 | 21.77 | 1.839 | -1.076 | 3.66 | -5.5 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BEEF__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 962 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CBUT__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 408 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MDLA__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DAAZ__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SAMF__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2155 | 2 | 0.0 | 0.00 | -1.171 | -0.160 | -2.10 | -2.8 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HEXA__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2152 | 0 |  |  |  | -1.133 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SOCI__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2042 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MGRO__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TOTO__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1040 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ROCK__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 1686 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PSKT__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2158 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PNIN__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 1760 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PORT__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2147 | 1 | 100.0 |  | 4.810 |  | 4.81 | -3.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BWPT__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ARGO__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2160 | 0 |  |  |  | -1.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LPCK__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2159 | 1 | 0.0 | 0.00 | -0.612 | 0.556 | -0.61 | -0.8 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RALS__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2159 | 0 |  |  |  | 0.981 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ROTI__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 1119 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-OMRE__1d` |
| IDX:UANG | PT Pakuan Tbk | 1452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UANG__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2158 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MBAP__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2150 | 2 | 50.0 | 0.43 | -0.176 | -1.067 | -0.35 | -1.5 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KIJA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BNBA__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2137 | 0 |  |  |  | 1.538 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WINS__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MYOH__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1860 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MAPB__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 716 | 1 | 100.0 |  | 1.119 |  | 1.12 | -0.6 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AYAM__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2141 | 0 |  |  |  | 5.104 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FPNI__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1302 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NICL__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1980 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SKRN__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2034 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ARII__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 1860 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SDRA__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2125 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INPC__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 1965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SCCO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 583 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GOLF__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2112 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BUKK__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2157 | 1 | 0.0 | 0.00 | -1.061 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CENT__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1208 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FISH__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2160 | 0 |  |  |  | -1.284 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MCOR__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 815 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MAHA__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BRAM__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1627 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BESS__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2127 | 1 | 0.0 | 0.00 | -1.125 |  | -1.12 | -1.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBYB__1d` |
| IDX:LINK | PT Link Net Tbk | 2153 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LINK__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1599 | 1 | 100.0 |  | 7.800 |  | 7.74 | -13.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TEBE__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 1004 | 1 | 100.0 |  | 0.746 |  | 0.74 | -4.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-EURO__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 1868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AMAG__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2149 | 0 |  |  |  | 0.483 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KAEF__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1139 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BCIC__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 1543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LPGI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2044 | 1 | 100.0 |  | 0.710 | 1.153 | 0.71 | -1.3 | 5/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IPCC__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 1773 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MDIA__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 1673 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VICO__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 1856 | 1 | 100.0 |  | 25.666 |  | 25.63 | -5.7 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PBSA__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2036 | 1 | 0.0 | 0.00 | -1.153 |  | -1.15 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CPRO__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 1140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BLTZ__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1116 | 1 | 0.0 | 0.00 | -1.041 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MTMH__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2152 | 0 |  |  |  | -1.069 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2160 | 1 | 100.0 |  | 0.122 | -1.084 | 0.12 | -2.2 | 2/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASRI__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 699 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MSJA__1d` |
| IDX:BISI | PT BISI International Tbk | 2167 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BISI__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1693 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IFII__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2160 | 0 |  |  |  | -0.922 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-APLN__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KMTR__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1313 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BMHS__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2066 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMDM__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 583 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BLES__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2056 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DVLA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2153 | 1 | 100.0 |  | 0.689 | -0.077 | 0.69 | -1.6 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BGTG__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2160 | 1 | 0.0 | 0.00 | -0.171 |  | -0.17 | -1.8 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASSA__1d` |
| IDX:TRUK | PT Guna Timur Raya Tbk | 2003 | 1 | 100.0 |  | 2.449 |  | 2.45 | -0.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TRUK__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1187 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CTBN__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2007 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ALKA__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2140 | 1 | 100.0 |  | 0.433 |  | 0.43 | -1.7 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KKGI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 886 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IRSX__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2042 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BACA__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 1864 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NICK__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2021 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BOLT__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1681 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PMJS__1d` |
| IDX:MERK | PT Merck Tbk | 2121 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MERK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UCID__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2068 | 1 | 100.0 |  | 0.903 |  | 0.90 | -0.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SPTO__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 464 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DGWG__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 1952 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DNAR__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2160 | 0 |  |  |  | -1.056 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PSSI__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 1881 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MINA__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 1997 | 1 | 0.0 | 0.00 | -1.040 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JAWA__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2103 | 1 | 0.0 | 0.00 | -1.107 | -0.687 | -1.10 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MMLP__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2120 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INDR__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2156 | 0 |  |  |  | -1.083 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BEKS__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 939 | 1 | 0.0 | 0.00 | -1.053 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SUNI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2015 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BKSW__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 805 | 2 | 0.0 | 0.00 | -1.068 |  | -2.12 | -2.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ERAL__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1561 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IFSH__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 1933 | 0 |  |  |  | -1.089 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AMFG__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2159 | 2 | 0.0 | 0.00 | -0.835 | -0.706 | -1.66 | -1.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IMJS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 1710 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TRST__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 1987 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HERO__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 1717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FMII__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 980 | 1 | 100.0 |  | 3.593 |  | 3.58 | -2.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KETR__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DLTA__1d` |
| IDX:INDS | PT Indospring Tbk | 2119 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INDS__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2158 | 0 |  |  |  | -1.164 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BHIT__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2059 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CSAP__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2166 | 1 | 0.0 | 0.00 | -1.079 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ACST__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2158 | 1 | 100.0 |  | 0.871 | -0.033 | 0.87 | -1.2 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DOID__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2109 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DWGL__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2152 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IPCM__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2158 | 0 |  |  |  | -1.190 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PNBS__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 792 | 1 | 100.0 |  | 2.298 |  | 2.29 | -4.6 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HUMI__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2158 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KBLI__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DEPO__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 634 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASLI__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2138 | 1 | 0.0 | 0.00 | -1.070 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BVIC__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 1036 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SONA__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2152 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CFIN__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1171 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NETV__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1677 | 1 | 100.0 |  | 0.028 |  | 0.03 | -1.6 | 2/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CSRA__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RONY__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 831 | 1 | 100.0 |  | 0.082 |  | 0.08 | -1.2 | 2/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DOOH__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 657 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VISI__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2127 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CEKA__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MKTR__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2139 | 1 | 100.0 |  | 1.351 |  | 1.35 | -2.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CARS__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FAST__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 700 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 1980 | 1 | 100.0 |  | 1.233 |  | 1.23 | -2.7 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PYFA__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1618 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-POLI__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 920 | 1 | 100.0 |  | 47.757 |  | 47.67 | -19.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CBRE__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 570 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NEST__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 1847 | 1 | 0.0 | 0.00 | -1.065 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JKON__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 1090 | 1 | 100.0 |  | 0.966 |  | 0.96 | -1.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MAIN__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2158 | 1 | 100.0 |  | 1.154 |  | 1.15 | -1.8 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PTSN__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BMTR__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 1848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SIPD__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LTLS__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2158 | 1 | 0.0 | 0.00 | -1.054 | 2.445 | -1.05 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMBR__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2149 | 0 |  |  |  | -1.067 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PANS__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 1921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ATIC__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 880 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FUTR__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2066 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-STAR__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 1409 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SKLT__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1529 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AGAR__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2158 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MNCN__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2157 | 1 | 0.0 | 0.00 | -0.947 |  | -0.95 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DILD__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2011 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NFCX__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 950 | 1 | 100.0 |  | 4.904 |  | 4.89 | -1.5 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MMIX__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 1874 | 2 | 50.0 | 0.12 | -0.173 | -1.056 | -0.35 | -2.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-OASA__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BLOG__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 1955 | 1 | 0.0 | 0.00 | -0.251 |  | -0.25 | -1.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GSMF__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 1735 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TIFA__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2156 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-EKAD__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2137 | 1 | 0.0 | 0.00 | -1.145 |  | -1.14 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MLIA__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 1983 | 1 | 100.0 |  | 0.707 |  | 0.70 | -2.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ITMA__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1758 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TCID__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 1988 | 1 | 0.0 | 0.00 | -0.926 | 4.084 | -0.92 | -0.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TPMA__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2158 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BUDI__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1264 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GTSI__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 616 | 1 | 100.0 |  | 4.868 |  | 4.76 | -4.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DATA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1641 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PTPW__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1069 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TRGU__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WOMF__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2159 | 1 | 0.0 | 0.00 | -1.086 | -1.144 | -1.09 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BEST__1d` |
| IDX:ARTA | PT Arthavest Tbk | 1831 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ARTA__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2141 | 1 | 100.0 |  | 4.830 |  | 4.82 | -4.4 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NRCA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2124 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GWSA__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1051 | 1 | 0.0 | 0.00 | -1.265 |  | -1.26 | -4.3 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GULA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2132 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BABP__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1047 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BUAH__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1618 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RELI__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 983 | 2 | 0.0 | 0.00 | -1.105 |  | -2.20 | -3.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BSBK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2159 | 1 | 0.0 | 0.00 | -0.483 |  | -0.48 | -0.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WOOD__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 1731 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBLD__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 978 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RSGK__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1061 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AXIO__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 357 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PSAT__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1345 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LFLO__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 804 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GRIA__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 466 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HGII__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1799 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-COCO__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 982 | 1 | 0.0 | 0.00 | -1.095 |  | -1.09 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PDPP__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 1907 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GHON__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2028 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BKDP__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1720 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DMMX__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2018 | 1 | 0.0 | 0.00 | -1.139 | -1.052 | -1.14 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BCAP__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2026 | 0 |  |  |  | -1.071 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RANC__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 427 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MINE__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 1837 | 0 |  |  |  | -0.817 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PPRO__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 1979 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DGIK__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 1897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2155 | 0 |  |  |  | -0.062 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GDST__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BLUE__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 1658 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TALF__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1850 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SOSS__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1889 | 0 |  |  |  | -1.062 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SQMI__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 752 | 1 | 100.0 |  | 14.145 |  | 14.13 | -3.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-STRK__1d` |
| IDX:INPS | PT Indah Prakasa Sentosa Tbk | 1877 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INPS__1d` |
| IDX:SPMA | PT Suparma Tbk | 2117 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SPMA__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2152 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MPPA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1813 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BOLA__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CAMP__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2150 | 1 | 0.0 | 0.00 | -1.075 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MLPL__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 1966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TBMS__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 349 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASPR__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1433 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AMOR__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 864 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RAAM__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1917 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CITY__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 1831 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JIHD__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2063 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KDSI__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 1580 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ELTY__1d` |
| IDX:BRNA | PT Berlina Tbk | 1364 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BRNA__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1806 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IPTV__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 1957 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TAMU__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 1725 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BLTA__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 1577 | 2 | 0.0 | 0.00 | -0.542 | 1.359 | -1.08 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MITI__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2154 | 1 | 0.0 | 0.00 | -0.996 |  | -0.99 | -1.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MTWI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1675 | 1 | 100.0 |  | 0.403 |  | 0.40 | -1.2 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INDO__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2158 | 0 |  |  |  | -1.065 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ADMG__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1588 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PGJO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2086 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IKBI__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1630 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AMAN__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2050 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PJAA__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1890 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-URBN__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2062 | 1 | 100.0 |  | 6.197 |  | 6.19 | -4.5 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GZCO__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 1907 | 0 |  |  |  | 0.697 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MOLI__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 792 | 1 | 100.0 |  | 0.094 |  | 0.09 | -1.0 | 2/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RSCH__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1172 | 1 | 0.0 | 0.00 | -1.092 |  | -1.09 | -1.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASLC__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 464 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KSIX__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 1678 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SHID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TRIN__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2154 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IPOL__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2167 | 1 | 0.0 | 0.00 | -1.097 | -0.811 | -1.10 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PPRE__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 1008 | 1 | 0.0 | 0.00 | -0.409 |  | -0.41 | -1.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DEWI__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1750 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SOTS__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 1040 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GMTD__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 900 | 2 | 50.0 | 0.72 | -0.149 |  | -0.31 | -1.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BDKR__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 591 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LABS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 1500 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BPFI__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1377 | 1 | 0.0 | 0.00 | -0.028 |  | -0.03 | -0.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UNIQ__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 1257 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JGLE__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1801 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KOTA__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 528 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VERN__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 911 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CHIP__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1733 | 0 |  |  |  | 7.853 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IRRA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GUNA__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ZONE__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WTON__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 773 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WMPP__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CHEK__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 1732 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KONI__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2138 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CLPI__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ATAP__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 1271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PTSP__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2051 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BELL__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1330 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WMUU__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GTRA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PBRX__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 1284 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JECC__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 940 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CBPE__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2068 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PZZA__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 1968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-APEX__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1831 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-POLA__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KDTN__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 1140 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MGNA__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2145 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MDKI__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 1494 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GTBO__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 872 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AWAN__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 686 | 1 | 0.0 | 0.00 | -1.076 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMGA__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2141 | 1 | 0.0 | 0.00 | -1.058 | -0.710 | -1.06 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BAJA__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1427 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DGNS__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2073 | 0 |  |  |  | -1.075 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TRIS__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1250 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IDEA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 784 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BABY__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2149 | 2 | 0.0 | 0.00 | -0.793 |  | -1.58 | -1.6 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SRSN__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 1955 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IDPR__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 861 | 1 | 0.0 | 0.00 | -1.046 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MPXL__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMKL__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1679 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GLVA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 678 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LIVE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 929 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PEVE__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1276 | 0 |  |  |  | -0.479 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HAIS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PMUI__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 1820 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BTEK__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 641 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AREA__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 678 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HYGN__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 1949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PEGE__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 1933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VIVA__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1094 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IBOS__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1613 | 1 | 100.0 |  | 1.362 | 2.951 | 1.35 | -4.0 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASPI__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 1963 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 1859 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HDFA__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1070 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SWID__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1764 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FUJI__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2159 | 1 | 0.0 | 0.00 | -1.092 | -1.126 | -1.09 | -1.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PANR__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 1838 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BAYU__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1127 | 1 | 0.0 | 0.00 | -0.723 |  | -0.72 | -2.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WIRG__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 1002 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CRAB__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 895 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KING__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2157 | 1 | 0.0 | 0.00 | -1.081 |  | -1.08 | -2.6 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GPRA__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1178 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SEMA__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1598 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CASH__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1514 | 1 | 0.0 | 0.00 | -1.095 |  | -1.09 | -3.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KMDS__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 1671 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GDYR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2088 | 0 |  |  |  | -1.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NELY__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 1851 | 1 | 0.0 | 0.00 | -0.397 |  | -0.40 | -0.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MDLN__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2137 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KBLM__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1805 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-EAST__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UNTD__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SULI__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2016 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PADI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 1374 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SSTM__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2024 | 1 | 0.0 | 0.00 | -1.097 |  | -1.10 | -1.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PRIM__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 1939 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VRNA__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 719 | 1 | 0.0 | 0.00 | -0.576 |  | -0.58 | -0.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SURI__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1548 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-YPAS__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2079 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RODA__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 645 | 1 | 100.0 |  | 2.267 |  | 2.26 | -2.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MHKI__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CCSI__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 1634 | 1 | 0.0 | 0.00 | -1.068 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AISA__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2104 | 1 | 100.0 |  | 0.798 |  | 0.80 | -2.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LEAD__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 1962 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BIPP__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2147 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RIGS__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1488 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SCNP__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 940 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ELIT__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 804 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MUTU__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 1893 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TARA__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-APLI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2152 | 0 |  |  |  | 2.263 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NIKL__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 1314 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DART__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 954 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ZATA__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1397 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UFOE__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 864 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TYRE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2007 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GOLD__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 1886 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AKPI__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TOSK__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1615 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ESTA__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1608 | 1 | 0.0 | 0.00 | -0.112 | 0.024 | -0.11 | -0.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBSS__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KOBX__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 784 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FOLK__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 538 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TGUK__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1162 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ENAK__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2060 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BMSR__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MSKY__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 1889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TRUS__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2122 | 2 | 0.0 | 0.00 | -0.667 |  | -1.33 | -4.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-OKAS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1835 | 2 | 50.0 | 1.21 | 0.127 |  | 0.24 | -1.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SATU__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 503 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BOAT__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MICE__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2160 | 0 |  |  |  | -0.582 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HOKI__1d` |
| IDX:CRSN | PT Carsurin Tbk | 825 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CRSN__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2151 | 1 | 0.0 | 0.00 | -0.867 |  | -0.87 | -0.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DYAN__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 1797 | 2 | 0.0 | 0.00 | -0.598 |  | -1.19 | -1.6 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BBRM__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 700 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UDNG__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 756 | 1 | 100.0 |  | 2.046 |  | 2.05 | -2.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KOCI__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1801 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INOV__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1765 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FITT__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 730 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KOKA__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 796 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RMKO__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 1853 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NASA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 1971 | 1 | 0.0 | 0.00 | -1.312 | -1.170 | -1.31 | -2.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ANDI__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2100 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AHAP__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 684 | 1 | 0.0 | 0.00 | -1.067 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMLE__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 1569 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DPUM__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 611 | 1 | 0.0 | 0.00 | -0.094 |  | -0.09 | -1.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BATR__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BSML__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WINE__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2159 | 0 |  |  |  | 2.765 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 852 | 2 | 50.0 | 8.41 | 4.095 |  | 8.08 | -15.0 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PIPA__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1313 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HOPE__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 698 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MANG__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 918 | 1 | 100.0 |  | 0.623 |  | 0.62 | -4.4 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HALO__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 880 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HAJJ__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 918 | 1 | 0.0 | 0.00 | -0.362 |  | -0.36 | -3.5 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VAST__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 756 | 1 | 100.0 |  | 5.374 |  | 5.37 | -1.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 1331 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASRM__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 1961 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LPIN__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HRME__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SOFA__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 797 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HBAT__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2100 | 1 | 100.0 |  | 5.753 |  | 5.75 | -1.7 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CSIS__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2082 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BTON__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1469 | 0 |  |  |  | -1.347 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HOMI__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2084 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SDPC__1d` |
| IDX:PEHA | PT Phapros Tbk | 1929 | 0 |  |  |  | -1.102 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PEHA__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1634 | 1 | 100.0 |  | 8.155 |  | 8.11 | -3.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SAPX__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 467 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-YOII__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 594 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PART__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1299 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-UVCR__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 1994 | 1 | 0.0 | 0.00 | -1.366 |  | -1.36 | -1.4 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TMPO__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 381 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DKHH__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NAIK__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 842 | 1 | 100.0 |  | 1.286 |  | 1.29 | -4.4 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KLAS__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 660 | 1 | 0.0 | 0.00 | -0.580 |  | -0.58 | -2.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BAIK__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BINO__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 601 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MEJA__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 674 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MPIX__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 951 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PADA__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 891 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TRON__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DOSS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BPTR__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1208 | 0 |  |  |  | -0.648 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WGSH__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 1143 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PNSE__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ESTI__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AMIN__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1714 | 1 | 100.0 |  | 0.176 |  | 0.18 | -0.5 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NZIA__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 853 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JATI__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASJT__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 1968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IKAI__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 694 | 2 | 0.0 | 0.00 | -0.577 |  | -1.15 | -1.5 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CGAS__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 616 | 1 | 0.0 | 0.00 | -1.224 |  | -1.22 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SOLA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1227 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TRUE__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 272 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PJHB__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 741 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IKPM__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1695 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TFAS__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1612 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KBAG__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 763 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IOTF__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1711 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 1954 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-APII__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KREN__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 1772 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1955 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CAKK__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1233 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BOBA__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VTNY__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2093 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CINT__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 841 | 1 | 0.0 | 0.00 | -0.805 |  | -0.80 | -0.8 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MAXI__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 834 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RELF__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2077 | 1 | 0.0 | 0.00 | -1.050 |  | -1.05 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WAPO__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INCI__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TAMA__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 1939 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-EMDE__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HELI__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1674 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-REAL__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2138 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-VINS__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CSMI__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1194 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NASI__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 464 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-OBAT__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1524 | 0 |  |  |  | -1.045 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TRJA__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2118 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASMI__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 940 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BEER__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1097 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASHA__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 698 | 1 | 0.0 | 0.00 | -1.084 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ACRO__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2001 | 1 | 0.0 | 0.00 | -1.063 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PSDN__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SAGE__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2058 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AKSI__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1801 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ITIC__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2158 | 0 |  |  |  | 1.633 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MCAS__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 1996 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MRAT__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ERTX__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 1953 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LMPI__1d` |
| IDX:LAPD | PT Leyand International Tbk | 948 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LAPD__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1378 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ZYRX__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2138 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LPPS__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 1680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PUDP__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-OBMD__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 1773 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ASBI__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1532 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-EPAC__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2158 | 0 |  |  |  | -0.994 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WEHA__1d` |
| IDX:INTD | PT Inter Delta Tbk | 1968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INTD__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NAYZ__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1363 | 1 | 0.0 | 0.00 | -0.149 |  | -0.15 | -1.6 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NPGF__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 1746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PTIS__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2158 | 1 | 0.0 | 0.00 | -1.088 |  | -1.09 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DSFI__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MSIE__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 1982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RUIS__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 1862 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LION__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 850 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NINE__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 1512 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TIRA__1d` |
| IDX:KBLV | PT First Media Tbk | 1914 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KBLV__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 1823 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ECII__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KLIN__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FWCT__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1806 | 1 | 0.0 | 0.00 | -0.843 |  | -0.84 | -0.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PAMG__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1131 | 1 | 0.0 | 0.00 | -1.346 |  | -1.35 | -1.3 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NTBK__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1726 | 2 | 0.0 | 0.00 | -1.074 |  | -2.14 | -2.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SLIS__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1640 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PURA__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1940 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DIVA__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2070 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KOPI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AMMS__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1566 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DADA__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2105 | 1 | 100.0 |  | 2.259 |  | 2.26 | -4.9 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MBTO__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PTMP__1d` |
| IDX:PPGL | PT Prima Globalindo Logistik Tbk | 1473 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PPGL__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1573 | 1 | 0.0 | 0.00 | -1.085 |  | -1.09 | -1.2 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AYLS__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GPSO__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 1903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PGLI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2082 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SDMU__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1171 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BAUT__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2010 | 2 | 0.0 | 0.00 | -1.079 |  | -2.14 | -2.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DFAM__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 1917 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GEMA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 426 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KAQI__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1892 | 0 |  |  |  | -1.155 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JAYA__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1479 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PURI__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1474 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ENZO__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1234 | 1 | 100.0 |  | 3.082 |  | 3.08 | -4.5 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LABA__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 732 | 1 | 0.0 | 0.00 | -1.071 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RGAS__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 814 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GRPM__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WOWS__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 644 | 3 | 33.3 | 0.06 | -0.848 |  | -2.29 | -2.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ATLA__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 1565 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TAXI__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1272 | 1 | 100.0 |  | 5.052 |  | 5.04 | -2.7 | 3/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-OILS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2030 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PCAR__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 1993 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LAND__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1090 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-OLIV__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 1653 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AIMS__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SBMA__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WIDI__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1319 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LUCY__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2049 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RBMS__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1041 | 3 | 0.0 | 0.00 | -1.195 |  | -3.54 | -3.5 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MEDS__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1697 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ESIP__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 588 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ISEA__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1144 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-NANO__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1114 | 1 | 100.0 |  | 2.889 |  | 2.89 | -7.5 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2075 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ICON__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1124 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SICO__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 919 | 3 | 0.0 | 0.00 | -1.029 |  | -3.05 | -3.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LAJU__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 354 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MERI__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1947 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-YELO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1047 | 1 | 0.0 | 0.00 | -1.110 |  | -1.11 | -1.5 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TOOL__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PICO__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BAPI__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RUNS__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1068 | 1 | 0.0 | 0.00 | -0.110 |  | -0.11 | -0.9 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CHEM__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 960 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-ISAP__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 804 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PPRI__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2153 | 1 | 100.0 |  | 1.850 | -1.057 | 1.85 | -2.3 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BCIP__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1813 | 1 | 100.0 |  | 0.225 |  | 0.22 | -1.1 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-JAST__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1049 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KRYA__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1238 | 1 | 0.0 | 0.00 | -0.138 |  | -0.14 | -0.6 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KUAS__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1503 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-PLAN__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 684 | 1 | 0.0 | 0.00 | -1.143 |  | -1.14 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-GRPH__1d` |
| IDX:CTTH | PT Citatah Tbk | 1958 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CTTH__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2079 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LRNA__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 585 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SPRE__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2098 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-INAI__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1114 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-WINR__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1750 | 1 | 0.0 | 0.00 | -1.067 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-OPMS__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1627 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KJEN__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1379 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-SNLK__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 1546 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MIRA__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2010 | 1 | 100.0 |  | 1.645 |  | 1.64 | -1.4 | 4/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KIOS__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 934 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-FLMC__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 1989 | 0 |  |  |  | 0.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-TNCA__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1930 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LUCK__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2110 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-MPOW__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1037 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KKES__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 1976 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-KICI__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 756 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LOPI__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1634 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1051 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RCCC__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 803 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-LMAX__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2026 | 1 | 0.0 | 0.00 | -0.613 |  | -0.61 | -1.7 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BAPA__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1055 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1774 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HDIT__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 782 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2069 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-RICY__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 463 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BRRC__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 1464 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-HADE__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2160 | 0 |  |  |  | -1.106 | 0.00 | 0.0 | 1/6 | iterate | `batch.94c6ad10673c.idx-recovery-leaders__IDX-CLEO__1d` |

## Not tested

- IDX:WBSA: only 167 1d bars since 2018-01-01 (need at least 200)
- IDX:JECX: only 119 1d bars since 2018-01-01 (need at least 200)
- IDX:RANS: only 116 1d bars since 2018-01-01 (need at least 200)
- IDX:BACH: only 118 1d bars since 2018-01-01 (need at least 200)
- IDX:EMMI: only 118 1d bars since 2018-01-01 (need at least 200)
- IDX:BUAT: only 10 1d bars since 2018-01-01 (need at least 200)
- IDX:JELI: only 119 1d bars since 2018-01-01 (need at least 200)
- IDX:PRDL: only 117 1d bars since 2018-01-01 (need at least 200)
- IDX:ANDA: only 6 1d bars since 2018-01-01 (need at least 200)

## Caveats

- **Survivorship bias.** All IDX is today's list (Yahoo's Jakarta listing via the IDX Brief's cache). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 841 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Slippage is 1 tick (fraksi harga) a fill**, the tick of the price's band (a median 48-61 bps of price on 2018-2026 entries). Yahoo's dividend-adjusted prices are not tick-aligned, so fills are not rounded to the tick.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
