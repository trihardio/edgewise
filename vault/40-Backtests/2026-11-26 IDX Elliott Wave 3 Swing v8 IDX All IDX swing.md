---
type: backtest
strategy: "[[IDX Elliott Wave 3 Swing v8]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-26
---
# 2026-11-26 IDX Elliott Wave 3 Swing v8 IDX All IDX swing

**Pooled result: works on 104 of 308 stocks with trades (831 tested); pooled OOS expectancy +0.26R over 459 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/idx-elliott-wave3-swing-v8.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 831 / 308 / 104 |
| Positive share of stocks with trades | 33.8% |
| Median OOS expectancy (R) | -0.622 |
| Pooled OOS trades | 459 |
| Pooled OOS expectancy (R) | 0.262 |
| Pooled OOS win rate | 28.5% |
| Pooled OOS profit factor (in R) | 1.42 |
| Average trade, % of the position (net) | 4.23 |
| Average winner, % of the position (net) | 50.59 |
| Trades reaching the 10% minimum | 20.5% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 158 / 134 / 0.752 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 459 | ✅ |
| min_profit_factor | 1.30 | 1.42 | ✅ |
| max_drawdown_pct | 25 | 31.80 | ❌ |
| min_expectancy_r | 0.15 | 0.26 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.52 | ✅ |
| must_survive_2x_costs | True | 0.32 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **134,422,832** (34.42%), max drawdown -5.5%, 111 trades taken, 348 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ARCI | 3 | 100.0 |  | 3.280 |
| IDX:BRMS | 3 | 33.3 | 5.99 | 2.235 |
| IDX:JGLE | 4 | 25.0 | 2.49 | 1.117 |
| IDX:HRTA | 3 | 66.7 | 3.58 | 0.892 |
| IDX:TOTL | 3 | 66.7 | 2.80 | 0.618 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ELSA | 4 | 0.0 | 0.00 | -1.051 |
| IDX:PSDN | 3 | 0.0 | 0.00 | -1.036 |
| IDX:IMJS | 3 | 0.0 | 0.00 | -1.029 |
| IDX:JAWA | 3 | 0.0 | 0.00 | -1.023 |
| IDX:MEDS | 3 | 0.0 | 0.00 | -0.943 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2182 | 0 |  |  |  | -1.058 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2182 | 0 |  |  |  | -1.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1419 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 747 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 810 | 0 |  |  |  | -1.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 2181 | 1 | 0.0 | 0.00 | -1.421 |  | -1.35 | -2.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2181 | 1 | 100.0 |  | 1.181 |  | 1.15 | -0.8 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1979 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2182 | 3 | 0.0 | 0.00 | -0.911 |  | -2.67 | -3.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2181 | 2 | 100.0 |  | 1.705 |  | 3.41 | -2.6 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2181 | 2 | 0.0 | 0.00 | -0.988 |  | -1.71 | -2.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 468 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2182 | 1 | 100.0 |  | 0.161 |  | 0.16 | -1.9 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 285 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2182 | 2 | 50.0 | 0.89 | -0.055 | 1.975 | -0.11 | -2.9 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -0.563 | 0.061 | -0.56 | -1.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1996 | 1 | 0.0 | 0.00 | -0.561 |  | -0.54 | -1.2 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2182 | 2 | 0.0 | 0.00 | -1.039 | -0.066 | -2.03 | -2.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.042 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2089 | 2 | 0.0 | 0.00 | -0.778 |  | -1.52 | -1.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2182 | 1 | 100.0 |  | 6.818 | 2.261 | 6.77 | -1.9 | 5/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2182 | 2 | 50.0 | 4.73 | 1.946 | -0.596 | 3.84 | -3.5 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1538 | 1 | 0.0 | 0.00 | -0.834 |  | -0.68 | -0.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1174 | 1 | 100.0 |  | 0.660 |  | 0.66 | -2.2 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2182 | 0 |  |  |  | 1.232 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 860 | 1 | 0.0 | 0.00 | -0.012 | -0.585 | -0.01 | -0.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 882 | 1 | 0.0 | 0.00 | -0.515 | -1.038 | -0.50 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2182 | 2 | 0.0 | 0.00 | -0.792 | 3.036 | -1.53 | -2.2 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2182 | 0 |  |  |  | 0.293 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2182 | 3 | 33.3 | 5.99 | 2.235 | -1.216 | 6.57 | -3.4 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2182 | 1 | 0.0 | 0.00 | -0.930 | 1.391 | -0.92 | -2.2 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2182 | 1 | 100.0 |  | 0.282 |  | 0.28 | -3.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 856 | 1 | 100.0 |  | 0.240 | 0.909 | 0.24 | -2.3 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 890 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -1.071 | -1.050 | -1.06 | -1.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2181 | 2 | 50.0 | 3.34 | 0.929 | -1.028 | 1.77 | -4.8 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2181 | 2 | 0.0 | 0.00 | -1.048 | 0.119 | -2.03 | -2.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2182 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2181 | 1 | 0.0 | 0.00 | -0.820 | 3.534 | -0.81 | -1.7 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1354 | 1 | 100.0 |  | 5.100 |  | 5.07 | -2.1 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1193 | 0 |  |  |  | -0.739 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2182 | 0 |  |  |  | 0.782 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2181 | 2 | 0.0 | 0.00 | -1.001 | -1.070 | -1.73 | -1.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1107 | 0 |  |  |  | -0.546 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2182 | 0 |  |  |  | 0.166 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2182 | 0 |  |  |  | 0.792 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2182 | 2 | 50.0 | 8.76 | 4.187 | -0.271 | 7.88 | -1.5 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 2181 | 2 | 50.0 | 2.28 | 0.666 |  | 1.31 | -2.3 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2182 | 0 |  |  |  | 0.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2182 | 0 |  |  |  | 1.792 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2181 | 0 |  |  |  | -0.694 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2182 | 2 | 50.0 | 2.81 | 0.920 |  | 1.80 | -2.6 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1203 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1034 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1304 | 3 | 100.0 |  | 3.280 |  | 10.03 | -2.4 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2182 | 1 | 100.0 |  | 0.165 | 1.584 | 0.17 | -1.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2181 | 0 |  |  |  | -1.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 458 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1191 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2182 | 1 | 0.0 | 0.00 | -1.088 | -0.695 | -1.07 | -1.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2182 | 1 | 100.0 |  | 1.262 | 1.446 | 1.25 | -1.1 | 5/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2182 | 1 | 100.0 |  | 0.451 |  | 0.45 | -2.5 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 821 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2181 | 0 |  |  |  | 0.811 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 2049 | 0 |  |  |  | -0.152 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2181 | 2 | 0.0 | 0.00 | -1.060 | 5.956 | -2.07 | -2.1 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2182 | 2 | 50.0 | 3.35 | 1.209 | 1.863 | 2.38 | -3.9 | 5/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2182 | 1 | 0.0 | 0.00 | -1.023 | 3.363 | -1.02 | -1.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -0.531 | 2.386 | -0.53 | -1.2 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 880 | 1 | 100.0 |  | 14.973 | 1.203 | 14.97 | -9.9 | 5/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2181 | 1 | 0.0 | 0.00 | -0.750 | -0.599 | -0.74 | -1.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2182 | 1 | 0.0 | 0.00 | -0.678 | -0.237 | -0.67 | -1.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2181 | 0 |  |  |  | -1.031 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2181 | 2 | 50.0 | 6.04 | 2.758 |  | 5.44 | -1.7 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1256 | 0 |  |  |  | -0.923 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1318 | 1 | 100.0 |  | 0.312 |  | 0.28 | -2.8 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -0.317 | 7.019 | -0.31 | -0.4 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2181 | 0 |  |  |  | 0.851 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1612 | 2 | 100.0 |  | 8.073 | 0.503 | 16.41 | -3.4 | 5/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1698 | 1 | 100.0 |  | 2.241 |  | 2.09 | -2.4 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 224 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 902 | 0 |  |  |  | 1.450 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2182 | 0 |  |  |  | 0.483 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 663 | 0 |  |  |  | 3.514 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2182 | 1 | 100.0 |  | 0.091 |  | 0.09 | -1.5 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2182 | 1 | 100.0 |  | 0.928 |  | 0.91 | -2.9 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1129 | 1 | 0.0 | 0.00 | -0.888 |  | -0.88 | -0.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.047 | -1.048 | -1.04 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2182 | 0 |  |  |  | 0.583 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -3.315 |  | -3.08 | -4.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2181 | 1 | 100.0 |  | 4.630 | 2.216 | 4.47 | -0.7 | 5/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2181 | 4 | 25.0 | 1.71 | 0.318 | -1.028 | 1.23 | -2.4 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2182 | 2 | 0.0 | 0.00 | -1.062 | -1.037 | -2.09 | -2.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 397 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1980 | 0 |  |  |  | 3.386 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2182 | 1 | 100.0 |  | 3.286 |  | 3.28 | -1.3 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2181 | 1 | 0.0 | 0.00 | -1.013 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2182 | 0 |  |  |  | -0.784 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2182 | 2 | 0.0 | 0.00 | -1.078 | 0.628 | -2.12 | -2.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2182 | 0 |  |  |  | 0.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1515 | 2 | 0.0 | 0.00 | -0.603 |  | -1.20 | -3.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2181 | 2 | 50.0 | 18.56 | 15.962 |  | 31.46 | -2.8 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2181 | 3 | 0.0 | 0.00 | -0.862 | 0.021 | -2.54 | -2.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2182 | 1 | 0.0 | 0.00 | -0.341 | -0.164 | -0.34 | -1.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2182 | 1 | 0.0 | 0.00 | -1.030 | -0.574 | -1.03 | -1.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 2182 | 0 |  |  |  | -0.982 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2182 | 1 | 100.0 |  | 0.122 |  | 0.12 | -1.5 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2182 | 1 | 100.0 |  | 2.936 | 3.208 | 2.92 | -2.4 | 5/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2182 | 1 | 100.0 |  | 4.984 | -0.739 | 4.83 | -2.8 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2089 | 1 | 0.0 | 0.00 | -0.241 |  | -0.24 | -1.2 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2182 | 0 |  |  |  | -0.668 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2181 | 0 |  |  |  | 0.925 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1907 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2181 | 0 |  |  |  | -0.803 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1907 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2047 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2084 | 1 | 0.0 | 0.00 | -1.048 | -0.156 | -1.03 | -1.2 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2182 | 2 | 0.0 | 0.00 | -0.863 | -0.706 | -1.67 | -1.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 231 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2181 | 1 | 100.0 |  | 1.998 |  | 1.84 | -0.2 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2181 | 1 | 0.0 | 0.00 | -1.028 | -0.913 | -0.93 | -0.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 2182 | 3 | 0.0 | 0.00 | -0.884 |  | -2.62 | -2.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1106 | 1 | 0.0 | 0.00 | -0.228 |  | -0.23 | -1.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 2047 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1192 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 2182 | 1 | 0.0 | 0.00 | -0.689 | 17.880 | -0.69 | -1.6 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.035 | -1.032 | -1.03 | -2.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1429 | 1 | 0.0 | 0.00 | -1.193 |  | -1.16 | -1.2 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1795 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2181 | 0 |  |  |  | 0.186 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2181 | 3 | 66.7 | 3.58 | 0.892 |  | 2.62 | -3.3 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2067 | 0 |  |  |  | -1.051 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 448 | 0 |  |  |  | 0.703 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 2181 | 0 |  |  |  | 3.524 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2182 | 1 | 100.0 |  | 3.105 |  | 3.10 | -2.6 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 2182 | 1 | 100.0 |  | 3.233 |  | 3.22 | -1.3 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2182 | 0 |  |  |  | -0.866 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2182 | 2 | 0.0 | 0.00 | -0.862 | 0.949 | -1.71 | -2.1 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2181 | 2 | 50.0 | 1.04 | 0.021 | -0.334 | 0.03 | -3.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2181 | 1 | 0.0 | 0.00 | -0.698 | -0.917 | -0.70 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1649 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 390 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2181 | 2 | 50.0 | 5.38 | 0.383 |  | 0.76 | -2.3 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1422 | 1 | 100.0 |  | 5.172 | 4.246 | 5.10 | -1.8 | 5/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 967 | 1 | 0.0 | 0.00 | -1.037 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2181 | 0 |  |  |  | 3.825 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2182 | 0 |  |  |  | -0.652 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2181 | 1 | 100.0 |  | 0.053 | -0.646 | 0.05 | -1.3 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 789 | 1 | 0.0 | 0.00 | -1.041 | 0.154 | -1.04 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2181 | 4 | 0.0 | 0.00 | -1.051 | -1.039 | -4.13 | -4.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2077 | 1 | 0.0 | 0.00 | -0.772 |  | -0.77 | -2.2 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2181 | 1 | 100.0 |  | 3.590 |  | 1.31 | -4.4 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2181 | 3 | 66.7 | 2.80 | 0.618 | -0.167 | 1.84 | -3.2 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 800 | 0 |  |  |  | 8.021 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 2182 | 3 | 0.0 | 0.00 | -0.886 |  | -2.63 | -2.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1983 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2181 | 1 | 0.0 | 0.00 | -0.175 |  | -0.17 | -1.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2182 | 1 | 0.0 | 0.00 | -0.198 |  | -0.20 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2182 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1734 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1041 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2182 | 3 | 0.0 | 0.00 | -0.723 | 0.577 | -2.16 | -3.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1053 | 0 |  |  |  | -0.884 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2181 | 1 | 0.0 | 0.00 | -1.164 | 2.307 | -1.15 | -1.2 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2181 | 1 | 0.0 | 0.00 | -1.051 | -1.033 | -1.04 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 844 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2181 | 0 |  |  |  | 2.231 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 725 | 0 |  |  |  | -0.846 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1302 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2181 | 2 | 50.0 | 0.45 | -0.291 | -0.009 | -0.58 | -2.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1914 | 1 | 100.0 |  | 3.415 |  | 3.40 | -3.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.039 |  | -1.04 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2182 | 1 | 100.0 |  | 4.051 | 2.359 | 4.05 | -0.4 | 5/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1658 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2182 | 0 |  |  |  | -0.974 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1687 | 1 | 0.0 | 0.00 | -1.034 |  | -1.03 | -1.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2181 | 2 | 0.0 | 0.00 | -0.870 | -0.726 | -1.73 | -1.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2181 | 2 | 50.0 | 0.94 | -0.025 | 2.726 | -0.06 | -2.4 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 2025 | 0 |  |  |  | 0.085 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -1.028 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2182 | 0 |  |  |  | -0.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1747 | 3 | 33.3 | 0.24 | -0.529 |  | -1.57 | -3.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2181 | 2 | 0.0 | 0.00 | -0.488 |  | -0.96 | -2.2 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1495 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2181 | 2 | 0.0 | 0.00 | -1.045 | 2.799 | -2.08 | -2.2 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2182 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2182 | 1 | 0.0 | 0.00 | -1.038 | 1.906 | -1.03 | -1.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 389 | 0 |  |  |  | -0.787 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1601 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1799 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1503 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2181 | 0 |  |  |  | -0.176 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2181 | 2 | 0.0 | 0.00 | -0.609 | -0.131 | -1.21 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1539 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2182 | 0 |  |  |  | -0.419 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2181 | 1 | 100.0 |  | 4.388 |  | 4.38 | -3.9 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2182 | 0 |  |  |  | 6.531 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2182 | 6 | 33.3 | 2.02 | 0.578 | -1.086 | 3.31 | -4.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2181 | 2 | 0.0 | 0.00 | -0.824 | -0.303 | -1.64 | -1.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2181 | 1 | 0.0 | 0.00 | -0.906 | 0.754 | -0.90 | -1.5 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2182 | 3 | 33.3 | 1.42 | 0.238 |  | 0.69 | -2.3 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2181 | 3 | 33.3 | 0.22 | -0.533 | -1.031 | -1.59 | -2.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 574 | 0 |  |  |  | -1.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1401 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1616 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2182 | 1 | 0.0 | 0.00 | -1.063 | -1.034 | -1.06 | -1.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1295 | 3 | 0.0 | 0.00 | -0.531 |  | -1.58 | -3.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2182 | 1 | 0.0 | 0.00 | -1.041 | 1.975 | -1.04 | -1.6 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2182 | 2 | 0.0 | 0.00 | -1.177 | -1.026 | -2.33 | -2.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2181 | 0 |  |  |  | 0.248 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1979 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2182 | 0 |  |  |  | -1.133 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2182 | 0 |  |  |  | 0.605 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2181 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -2.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2182 | 0 |  |  |  | 0.943 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 799 | 2 | 0.0 | 0.00 | -1.034 |  | -2.05 | -2.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 709 | 0 |  |  |  | 11.802 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 1032 | 1 | 100.0 |  | 33.203 |  | 33.00 | -2.4 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2182 | 2 | 0.0 | 0.00 | -1.028 |  | -2.04 | -2.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2182 | 3 | 66.7 | 2.25 | 0.399 | -0.613 | 1.18 | -1.6 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2182 | 1 | 100.0 |  | 0.303 | -1.284 | 0.30 | -2.5 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2181 | 1 | 0.0 | 0.00 | -1.030 | -0.826 | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2182 | 1 | 0.0 | 0.00 | -0.533 |  | -0.53 | -0.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2046 | 1 | 0.0 | 0.00 | -0.130 | -0.862 | -0.13 | -0.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2182 | 1 | 100.0 |  | 1.218 | 3.958 | 1.21 | -0.7 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 2182 | 1 | 0.0 | 0.00 | -1.409 |  | -1.38 | -1.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1692 | 1 | 100.0 |  | 26.700 |  | 26.49 | -3.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 2181 | 3 | 0.0 | 0.00 | -1.023 | 3.598 | -3.03 | -3.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2182 | 1 | 100.0 |  | 0.960 | -0.493 | 0.96 | -3.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2181 | 1 | 100.0 |  | 0.108 | 1.266 | 0.11 | -1.1 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1298 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 574 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 652 | 1 | 0.0 | 0.00 | -1.027 |  | -1.01 | -1.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1101 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2086 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1670 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 2093 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 947 | 1 | 100.0 |  | 1.785 | 4.255 | 1.78 | -4.6 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1679 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2181 | 0 |  |  |  | -0.125 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2182 | 3 | 0.0 | 0.00 | -1.029 | 0.354 | -3.05 | -3.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 789 | 0 |  |  |  | -0.702 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 923 | 0 |  |  |  | -0.567 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.035 |  | -1.03 | -1.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.022 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 965 | 1 | 0.0 | 0.00 | -1.226 | 1.634 | -1.22 | -2.1 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 788 | 1 | 100.0 |  | 2.728 | 5.517 | 3.06 | -3.2 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 684 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2181 | 1 | 0.0 | 0.00 | -0.433 | -1.138 | -0.43 | -0.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2181 | 2 | 100.0 |  | 1.920 | -1.016 | 3.87 | -2.5 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2182 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2182 | 1 | 0.0 | 0.00 | -1.207 |  | -1.21 | -1.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2182 | 0 |  |  |  | -1.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1682 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2182 | 1 | 100.0 |  | 0.744 |  | 0.74 | -2.2 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1658 | 1 | 100.0 |  | 0.224 | -1.046 | 0.22 | -1.4 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1200 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1594 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2182 | 1 | 0.0 | 0.00 | -1.028 |  | -1.03 | -1.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2182 | 2 | 0.0 | 0.00 | -0.602 | 3.564 | -1.20 | -1.9 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 551 | 1 | 0.0 | 0.00 | -0.057 |  | -0.06 | -2.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2182 | 0 |  |  |  | 0.329 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1913 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2181 | 1 | 100.0 |  | 0.158 |  | 0.16 | -1.4 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 2182 | 1 | 0.0 | 0.00 | -1.030 |  | -1.03 | -1.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2182 | 1 | 100.0 |  | 0.762 | -1.016 | 0.76 | -2.4 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 686 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 612 | 0 |  |  |  | 3.360 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1053 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2182 | 2 | 50.0 | 0.21 | -0.406 |  | -0.81 | -2.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2182 | 0 |  |  |  | 0.309 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2181 | 0 |  |  |  | -0.697 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2182 | 2 | 50.0 | 1.28 | 0.167 |  | 0.31 | -3.8 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1865 | 2 | 50.0 | 2.57 | 0.837 |  | 1.65 | -3.1 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2181 | 1 | 0.0 | 0.00 | -1.058 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2182 | 3 | 66.7 | 1.28 | 0.106 | 1.142 | 0.28 | -3.8 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2181 | 0 |  |  |  | -0.546 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2181 | 0 |  |  |  | -1.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2181 | 0 |  |  |  | 0.384 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 408 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 966 | 0 |  |  |  | -0.842 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 746 | 0 |  |  |  | 4.594 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2181 | 0 |  |  |  | -0.220 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2181 | 1 | 0.0 | 0.00 | -1.038 | 0.593 | -1.03 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1654 | 1 | 100.0 |  | 22.893 | 2.095 | 22.83 | -9.0 | 5/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 789 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1637 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1357 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1712 | 4 | 0.0 | 0.00 | -0.668 | -0.347 | -2.64 | -2.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 967 | 0 |  |  |  | -0.530 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2182 | 2 | 50.0 | 5.66 | 0.913 |  | 1.81 | -3.4 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2181 | 0 |  |  |  | -0.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2182 | 1 | 0.0 | 0.00 | -0.899 |  | -0.90 | -1.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1045 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2181 | 2 | 50.0 | 3.56 | 1.133 |  | 2.24 | -3.1 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1787 | 1 | 100.0 |  | 0.279 |  | 0.27 | -2.2 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1801 | 2 | 0.0 | 0.00 | -0.556 |  | -1.11 | -1.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.022 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2181 | 1 | 0.0 | 0.00 | -1.025 | 0.293 | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1035 | 2 | 0.0 | 0.00 | -0.944 |  | -1.87 | -1.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1651 | 1 | 0.0 | 0.00 | -1.020 |  | -1.01 | -1.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2181 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 2182 | 1 | 0.0 | 0.00 | -0.309 | 2.268 | -0.31 | -1.6 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 889 | 1 | 0.0 | 0.00 | -1.019 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2008 | 2 | 50.0 | 1.09 | 0.051 |  | 0.09 | -3.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1787 | 1 | 0.0 | 0.00 | -0.859 |  | -0.86 | -2.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1612 | 2 | 50.0 | 1.06 | 0.039 |  | 0.07 | -3.3 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2182 | 2 | 50.0 | 0.23 | -0.397 | -0.220 | -0.80 | -2.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2182 | 1 | 0.0 | 0.00 | -1.019 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1936 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2182 | 4 | 25.0 | 2.49 | 1.117 |  | 4.29 | -6.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2181 | 1 | 100.0 |  | 5.338 |  | 5.33 | -4.5 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1786 | 1 | 100.0 |  | 1.916 |  | 1.91 | -2.7 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 1193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1935 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1986 | 1 | 0.0 | 0.00 | -0.501 |  | -0.50 | -1.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 776 | 0 |  |  |  | 3.670 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 847 | 0 |  |  |  | 0.183 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1960 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1656 | 2 | 100.0 |  | 1.413 | -0.959 | 2.84 | -5.6 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1158 | 2 | 0.0 | 0.00 | -0.547 |  | -1.09 | -1.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 338 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 924 | 1 | 0.0 | 0.00 | -1.020 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1098 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 913 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1716 | 0 |  |  |  | 15.796 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2182 | 1 | 0.0 | 0.00 | -0.073 |  | -0.07 | -0.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2181 | 1 | 0.0 | 0.00 | -0.587 | -0.552 | -0.59 | -0.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 509 | 1 | 0.0 | 0.00 | -1.030 |  | -1.03 | -1.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1433 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 669 | 1 | 0.0 | 0.00 | -1.025 | 1.258 | -1.02 | -1.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1400 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2182 | 2 | 50.0 | 3.33 | 1.213 |  | 2.39 | -3.4 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 631 | 0 |  |  |  | -0.744 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2182 | 1 | 0.0 | 0.00 | -1.020 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2181 | 2 | 0.0 | 0.00 | -0.887 |  | -1.77 | -2.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 885 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 1047 | 1 | 0.0 | 0.00 | -1.021 | -0.192 | -1.02 | -1.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1631 | 1 | 0.0 | 0.00 | -1.044 |  | -1.03 | -1.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 856 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1054 | 2 | 0.0 | 0.00 | -1.022 |  | -2.03 | -2.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2181 | 2 | 50.0 | 1.38 | 0.202 | -0.787 | 0.39 | -1.6 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1377 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2079 | 1 | 100.0 |  | 0.381 |  | 0.38 | -1.9 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 768 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2182 | 1 | 0.0 | 0.00 | -1.020 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1112 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1784 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1169 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 662 | 0 |  |  |  | 0.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2181 | 1 | 0.0 | 0.00 | -0.707 | -0.430 | -0.71 | -0.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2181 | 1 | 0.0 | 0.00 | -1.025 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2083 | 1 | 0.0 | 0.00 | -0.647 | -0.857 | -0.65 | -0.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1667 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 790 | 0 |  |  |  | 0.992 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 2181 | 1 | 0.0 | 0.00 | -1.036 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1254 | 2 | 0.0 | 0.00 | -1.018 |  | -2.03 | -2.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2181 | 1 | 0.0 | 0.00 | -1.129 |  | -1.13 | -1.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 2181 | 0 |  |  |  | -0.703 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1260 | 1 | 0.0 | 0.00 | -0.644 |  | -0.64 | -1.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 663 | 0 |  |  |  | -0.721 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2181 | 1 | 100.0 |  | 1.348 |  | 1.35 | -3.2 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 1030 | 1 | 0.0 | 0.00 | -1.048 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2182 | 1 | 100.0 |  | 0.556 |  | 0.56 | -3.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2181 | 1 | 0.0 | 0.00 | -0.956 |  | -0.95 | -1.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1412 | 2 | 50.0 | 2.61 | 0.851 |  | 1.67 | -1.5 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2181 | 0 |  |  |  | 1.094 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 924 | 1 | 0.0 | 0.00 | -0.055 | -0.745 | -0.05 | -6.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 704 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1579 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2181 | 0 |  |  |  | -0.696 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 2182 | 2 | 0.0 | 0.00 | -1.035 | 1.003 | -2.06 | -2.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1786 | 1 | 100.0 |  | 0.514 |  | 0.51 | -1.4 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2181 | 1 | 0.0 | 0.00 | -0.831 | -0.923 | -0.83 | -1.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1805 | 1 | 100.0 |  | 7.595 |  | 7.55 | -5.3 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 748 | 0 |  |  |  | 3.312 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1591 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 484 | 0 |  |  |  | -1.028 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 626 | 0 |  |  |  | 0.659 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2181 | 1 | 100.0 |  | 5.608 |  | 5.60 | -2.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 731 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1185 | 1 | 0.0 | 0.00 | -1.053 |  | -1.05 | -1.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1801 | 0 |  |  |  | 0.681 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2182 | 2 | 50.0 | 5.32 | 1.692 |  | 3.35 | -2.1 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1327 | 2 | 0.0 | 0.00 | -1.198 |  | -2.38 | -2.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1284 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 745 | 1 | 0.0 | 0.00 | -0.640 | -1.031 | -0.63 | -0.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2182 | 2 | 0.0 | 0.00 | -0.666 |  | -1.33 | -3.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2181 | 2 | 0.0 | 0.00 | -0.948 |  | -1.88 | -1.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1401 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1616 | 1 | 0.0 | 0.00 | -1.076 |  | -1.08 | -1.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1952 | 1 | 0.0 | 0.00 | -0.878 |  | -0.88 | -0.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 809 | 0 |  |  |  | -0.583 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2182 | 0 |  |  |  | 1.873 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2181 | 2 | 0.0 | 0.00 | -0.998 |  | -1.98 | -2.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 683 | 0 |  |  |  | 1.287 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1785 | 1 | 100.0 |  | 1.621 |  | 1.62 | -3.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 945 | 2 | 50.0 | 41.31 | 1.650 |  | 3.29 | -7.9 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2181 | 2 | 0.0 | 0.00 | -0.889 | 0.301 | -1.77 | -1.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 862 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 592 | 0 |  |  |  | 0.215 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 795 | 2 | 50.0 | 9.96 | 4.616 |  | 9.43 | -7.7 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 826 | 0 |  |  |  | -1.033 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 663 | 0 |  |  |  | -1.020 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1538 | 1 | 100.0 |  | 0.506 |  | 0.51 | -3.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 2017 | 2 | 0.0 | 0.00 | -1.144 |  | -2.27 | -2.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1962 | 2 | 100.0 |  | 1.048 |  | 2.02 | -1.2 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 747 | 1 | 0.0 | 0.00 | -1.045 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 663 | 1 | 100.0 |  | 0.667 | -1.035 | 0.67 | -4.7 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2181 | 1 | 0.0 | 0.00 | -1.032 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2181 | 1 | 0.0 | 0.00 | -0.461 | 1.200 | -0.46 | -2.4 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1730 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1495 | 0 |  |  |  | 0.817 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2181 | 2 | 0.0 | 0.00 | -0.720 |  | -1.43 | -2.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2182 | 1 | 0.0 | 0.00 | -1.021 | -0.755 | -1.02 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 552 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 848 | 4 | 25.0 | 0.19 | -0.487 |  | -1.60 | -2.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 1594 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1200 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1924 | 0 |  |  |  | -1.078 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 575 | 0 |  |  |  | -0.818 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 611 | 0 |  |  |  | -0.937 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 374 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 253 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 864 | 0 |  |  |  | -0.639 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1736 | 1 | 0.0 | 0.00 | -1.026 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 940 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 818 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 748 | 0 |  |  |  | -0.066 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 685 | 0 |  |  |  | -0.365 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2047 | 0 |  |  |  | 4.499 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1595 | 0 |  |  |  | -0.379 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 725 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1678 | 1 | 0.0 | 0.00 | -1.018 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 660 | 1 | 0.0 | 0.00 | -1.197 | 0.392 | -1.19 | -1.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1218 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 924 | 1 | 100.0 |  | 1.889 |  | 1.89 | -1.7 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 682 | 1 | 0.0 | 0.00 | -1.254 | -1.018 | -1.25 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1193 | 1 | 0.0 | 0.00 | -0.477 |  | -0.48 | -1.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2182 | 1 | 0.0 | 0.00 | -1.086 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1964 | 0 |  |  |  | -0.703 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1644 | 1 | 0.0 | 0.00 | -1.034 | -0.752 | -1.03 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1082 | 1 | 0.0 | 0.00 | -1.017 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 826 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1636 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1148 | 1 | 0.0 | 0.00 | -0.101 |  | -0.10 | -2.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2181 | 0 |  |  |  | 4.252 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2119 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2182 | 1 | 100.0 |  | 0.712 |  | 0.71 | -2.8 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 682 | 0 |  |  |  | -0.634 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1362 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1352 | 1 | 0.0 | 0.00 | -0.573 |  | -0.57 | -0.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1634 | 1 | 100.0 |  | 2.807 | -1.024 | 2.80 | -3.2 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1505 | 1 | 0.0 | 0.00 | -1.020 | 5.807 | -1.02 | -1.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2182 | 2 | 50.0 | 0.88 | -0.027 |  | -0.06 | -3.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1542 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1722 | 1 | 100.0 |  | 0.098 |  | 0.10 | -2.2 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 907 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1632 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2182 | 3 | 0.0 | 0.00 | -1.036 |  | -3.07 | -3.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2182 | 2 | 50.0 | 0.81 | -0.066 |  | -0.14 | -2.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1946 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2181 | 2 | 0.0 | 0.00 | -0.277 |  | -0.55 | -1.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1257 | 1 | 0.0 | 0.00 | -1.017 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.020 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 626 | 0 |  |  |  | -0.820 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 948 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2181 | 2 | 0.0 | 0.00 | -1.026 | 1.772 | -2.04 | -2.1 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1788 | 1 | 0.0 | 0.00 | -0.796 |  | -0.79 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 408 | 0 |  |  |  | -0.652 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2182 | 1 | 0.0 | 0.00 | -1.016 |  | -1.01 | -1.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 884 | 2 | 0.0 | 0.00 | -0.172 |  | -0.34 | -0.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1155 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1191 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1188 | 5 | 20.0 | 0.02 | -0.775 |  | -3.82 | -3.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2013 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1967 | 0 |  |  |  | -0.683 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2181 | 1 | 100.0 |  | 4.177 |  | 4.17 | -4.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2098 | 1 | 0.0 | 0.00 | -0.320 |  | -0.32 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1698 | 1 | 0.0 | 0.00 | -1.025 | -0.472 | -1.02 | -1.2 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 1296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1257 | 1 | 0.0 | 0.00 | -0.762 |  | -0.76 | -2.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1034 | 2 | 50.0 | 0.77 | -0.116 |  | -0.24 | -2.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1129 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2181 | 1 | 100.0 |  | 0.308 |  | 0.31 | -1.6 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2181 | 2 | 50.0 | 2.04 | 0.153 |  | 0.30 | -2.7 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1316 | 0 |  |  |  | 4.316 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1694 | 2 | 0.0 | 0.00 | -0.691 |  | -1.38 | -1.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1493 | 2 | 0.0 | 0.00 | -0.821 |  | -1.63 | -1.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1884 | 2 | 0.0 | 0.00 | -1.028 | -1.071 | -2.04 | -2.3 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 574 | 0 |  |  |  | 0.038 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1030 | 3 | 0.0 | 0.00 | -0.943 |  | -2.80 | -3.2 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1737 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 910 | 1 | 100.0 |  | 0.195 | -0.735 | 0.19 | -3.1 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 725 | 1 | 0.0 | 0.00 | -1.027 | -1.277 | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 677 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2181 | 1 | 0.0 | 0.00 | -0.410 |  | -0.41 | -2.2 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1089 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 2181 | 3 | 66.7 | 2.81 | 0.257 |  | 0.77 | -2.8 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1108 | 1 | 0.0 | 0.00 | -1.032 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1031 | 2 | 0.0 | 0.00 | -0.716 |  | -1.43 | -1.4 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1098 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1053 | 3 | 33.3 | 0.08 | -0.628 |  | -1.87 | -2.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1032 | 1 | 0.0 | 0.00 | -1.371 |  | -1.37 | -2.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1824 | 2 | 0.0 | 0.00 | -0.656 |  | -1.31 | -2.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1223 | 2 | 0.0 | 0.00 | -0.954 |  | -1.90 | -2.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1363 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1732 | 2 | 0.0 | 0.00 | -0.771 | -0.474 | -1.53 | -3.2 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 944 | 2 | 0.0 | 0.00 | -0.270 |  | -0.54 | -0.5 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2181 | 2 | 0.0 | 0.00 | -0.616 | -0.648 | -1.23 | -1.6 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2182 | 1 | 100.0 |  | 6.063 |  | 6.06 | -2.5 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1041 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2182 | 1 | 0.0 | 0.00 | -0.486 |  | -0.49 | -2.7 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1944 | 1 | 100.0 |  | 1.327 | -1.061 | 1.33 | -1.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1792 | 2 | 50.0 | 0.70 | -0.152 |  | -0.31 | -3.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 2054 | 2 | 0.0 | 0.00 | -0.948 | 0.643 | -1.88 | -1.9 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2181 | 1 | 0.0 | 0.00 | -0.781 |  | -0.78 | -0.8 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1634 | 1 | 100.0 |  | 0.715 |  | 0.71 | -3.0 | 4/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1036 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2182 | 1 | 0.0 | 0.00 | -1.089 |  | -1.09 | -1.1 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1783 | 1 | 100.0 |  | 0.097 |  | 0.10 | 0.0 | 3/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 577 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 745 | 0 |  |  |  | 1.141 | 0.00 | 0.0 | 2/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1492 | 1 | 0.0 | 0.00 | -1.023 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 766 | 0 |  |  |  | -1.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2182 | 0 |  |  |  | -1.046 | 0.00 | 0.0 | 1/6 | iterate | `batch.37ce3204d1e1.idx-elliott-wave-3-swing-v8__IDX-CLEO__1d` |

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

- Demo account +25.0% → +34.4% (drawdown 8.1% → 5.5%); out-of-sample expectancy 0.215R → 0.262R on 477 → 459 trades; win rate 24.9% → 28.5%; grade D → C.
- Failed gates: max_drawdown_pct. Stocks with a positive result: 33.8% (the cap at C lifts at 50% with a positive median stock).
- Candidate only: found in-sample by a research agent, looked at out of sample at most twice, then run once as an official batch. No forward test yet.
