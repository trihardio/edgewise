---
type: backtest
strategy: "[[IDX Elliott Wave 3 Swing v11]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2009-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-29
---
# 2026-11-29 IDX Elliott Wave 3 Swing v11 IDX All IDX swing

**Pooled result: works on 52 of 178 stocks with trades (831 tested); pooled OOS expectancy +0.60R over 251 trades: clears the pooled expectancy and profit-factor gates; not an edge until walk-forward, 2x costs and a forward test pass**

Spec `strategies/idx-elliott-wave3-swing-v11.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2009-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 831 / 178 / 52 |
| Positive share of stocks with trades | 29.2% |
| Median OOS expectancy (R) | -0.706 |
| Pooled OOS trades | 251 |
| Pooled OOS expectancy (R) | 0.601 |
| Pooled OOS win rate | 26.7% |
| Pooled OOS profit factor (in R) | 2.04 |
| Average trade, % of the position (net) | 4.98 |
| Average winner, % of the position (net) | 49.22 |
| Trades reaching the 10% minimum | 16.7% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 155 / 102 / 0.729 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: forward-test**, 6 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 251 | ✅ |
| min_profit_factor | 1.30 | 2.04 | ✅ |
| max_drawdown_pct | 25 | 22.30 | ✅ |
| min_expectancy_r | 0.15 | 0.60 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.73 | ✅ |
| must_survive_2x_costs | True | 0.69 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **187,310,318** (87.31%), max drawdown -19.3%, 159 trades taken, 92 skipped for no room. Hit the 15.0% drawdown halt on 2024-11-11; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BYAN | 3 | 100.0 |  | 9.583 |
| IDX:SMDR | 4 | 50.0 | 41.15 | 3.237 |
| IDX:BRMS | 4 | 25.0 | 6.17 | 2.583 |
| IDX:PKPK | 3 | 66.7 | 4.67 | 1.439 |
| IDX:ADRO | 3 | 33.3 | 3.41 | 1.393 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:WAPO | 3 | 0.0 | 0.00 | -0.921 |
| IDX:RAJA | 3 | 0.0 | 0.00 | -0.912 |
| IDX:DSSA | 3 | 0.0 | 0.00 | -0.911 |
| IDX:ESSA | 5 | 0.0 | 0.00 | -0.546 |
| IDX:BAPA | 3 | 33.3 | 0.01 | -0.462 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 4318 | 0 |  |  |  | 0.085 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 4320 | 0 |  |  |  | -1.069 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 4319 | 1 | 0.0 | 0.00 | -1.108 | 0.662 | -1.09 | -1.1 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1202 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 742 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 3731 | 3 | 100.0 |  | 9.583 | 3.134 | 29.97 | -7.1 | 5/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 4318 | 1 | 0.0 | 0.00 | -1.062 | 1.196 | -1.05 | -2.1 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 4319 | 0 |  |  |  | -0.056 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 4093 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2708 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 4319 | 1 | 0.0 | 0.00 | -1.063 | 1.036 | -1.05 | -1.9 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 3396 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1568 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 3950 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2481 | 3 | 0.0 | 0.00 | -0.911 |  | -2.67 | -3.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2397 | 1 | 100.0 |  | 1.027 |  | 1.01 | -2.6 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 4318 | 0 |  |  |  | 4.811 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 4317 | 0 |  |  |  | 0.379 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 470 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 4299 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 4307 | 1 | 0.0 | 0.00 | -1.036 | 2.424 | -1.01 | -1.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 4317 | 3 | 33.3 | 3.41 | 1.393 | -0.010 | 4.10 | -4.4 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1940 | 1 | 0.0 | 0.00 | -0.561 | 0.558 | -0.55 | -1.3 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 3729 | 0 |  |  |  | -0.481 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 4332 | 0 |  |  |  | -0.570 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 4317 | 1 | 0.0 | 0.00 | -1.042 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2060 | 1 | 0.0 | 0.00 | -0.505 | -0.175 | -0.50 | -1.5 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 4282 | 1 | 100.0 |  | 5.061 | -0.259 | 4.90 | -2.3 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 4258 | 1 | 0.0 | 0.00 | -1.030 | -1.079 | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1401 | 1 | 0.0 | 0.00 | -1.030 |  | -0.84 | -0.8 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1168 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 3453 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 4315 | 0 |  |  |  | -0.743 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 4263 | 2 | 50.0 | 2.43 | 0.521 |  | 1.02 | -4.5 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 859 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 856 | 1 | 0.0 | 0.00 | -0.515 | -1.038 | -0.50 | -1.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2569 | 0 |  |  |  | 2.109 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 4316 | 3 | 0.0 | 0.00 | -0.412 | -0.828 | -1.22 | -2.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 3840 | 4 | 25.0 | 6.17 | 2.583 | 2.569 | 10.08 | -3.4 | 5/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2838 | 0 |  |  |  | -0.759 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2220 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 4311 | 1 | 0.0 | 0.00 | -0.031 | 1.585 | -0.03 | -2.7 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 855 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 4316 | 0 |  |  |  | 6.265 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 4319 | 1 | 0.0 | 0.00 | -0.635 | 3.123 | -0.63 | -1.6 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 4319 | 0 |  |  |  | -0.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 4317 | 0 |  |  |  | 11.894 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 4319 | 0 |  |  |  | 1.116 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 4316 | 1 | 0.0 | 0.00 | -1.178 | -0.564 | -1.16 | -2.1 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1352 | 2 | 50.0 | 95.52 | 4.768 |  | 9.46 | -2.8 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 4293 | 0 |  |  |  | -0.631 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1192 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 4309 | 0 |  |  |  | 1.805 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 4318 | 1 | 0.0 | 0.00 | -1.025 | 3.315 | -0.94 | -1.5 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 4319 | 3 | 33.3 | 0.04 | -0.406 | 2.920 | -1.20 | -2.6 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 3880 | 0 |  |  |  | 2.415 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 3710 | 1 | 100.0 |  | 0.387 |  | 0.38 | -1.8 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 4303 | 2 | 100.0 |  | 2.123 | 2.669 | 4.14 | -2.0 | 5/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 4318 | 1 | 0.0 | 0.00 | -1.039 | -1.069 | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 4251 | 0 |  |  |  | 2.206 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 4298 | 2 | 50.0 | 24.12 | 3.203 | 1.336 | 6.26 | -5.7 | 5/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1392 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 4308 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2722 | 0 |  |  |  | -0.495 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2925 | 0 |  |  |  | 2.528 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 3840 | 0 |  |  |  | -0.568 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 4242 | 2 | 0.0 | 0.00 | -0.494 | -1.111 | -0.99 | -1.6 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1202 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 4250 | 0 |  |  |  | 17.815 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1298 | 1 | 100.0 |  | 0.615 |  | 0.61 | -2.4 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 3175 | 1 | 0.0 | 0.00 | -1.040 | -0.670 | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 4316 | 0 |  |  |  | -0.731 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2804 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1127 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 4318 | 1 | 100.0 |  | 0.420 | -0.212 | 0.41 | -1.6 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 460 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1189 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 4318 | 0 |  |  |  | -0.782 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 4305 | 1 | 0.0 | 0.00 | -0.973 |  | -0.96 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 3746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 812 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 4314 | 2 | 50.0 | 0.76 | -0.123 | 1.199 | -0.25 | -2.9 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 1977 | 0 |  |  |  | 6.680 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 4311 | 0 |  |  |  | -0.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 3422 | 0 |  |  |  | 0.160 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2942 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 4276 | 1 | 100.0 |  | 9.795 |  | 9.31 | -5.2 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 3477 | 0 |  |  |  | 2.819 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 4313 | 1 | 0.0 | 0.00 | -0.765 | 1.434 | -0.75 | -0.8 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 831 | 0 |  |  |  | 7.073 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 1463 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 3622 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2742 | 0 |  |  |  | -0.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2507 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 4071 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 4312 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 4087 | 0 |  |  |  | 0.164 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 4254 | 0 |  |  |  | -0.227 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 4124 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1393 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 3192 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2744 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1265 | 1 | 100.0 |  | 0.311 |  | 0.28 | -2.8 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2585 | 1 | 0.0 | 0.00 | -0.317 | 12.740 | -0.32 | -0.4 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 4313 | 1 | 0.0 | 0.00 | -0.052 | -0.729 | -0.05 | -0.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1557 | 2 | 50.0 | 11.00 | 5.199 |  | 10.28 | -1.8 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1577 | 1 | 100.0 |  | 2.241 |  | 2.09 | -2.4 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 226 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 851 | 0 |  |  |  | 1.895 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 3949 | 0 |  |  |  | 0.471 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 656 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2850 | 1 | 100.0 |  | 0.519 |  | 0.51 | -3.3 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1128 | 1 | 0.0 | 0.00 | -0.888 |  | -0.88 | -0.9 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 4318 | 1 | 0.0 | 0.00 | -0.114 | -1.041 | -0.11 | -1.9 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 4319 | 0 |  |  |  | -0.167 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1403 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 3574 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1274 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2430 | 0 |  |  |  | -0.705 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2844 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 3821 | 3 | 33.3 | 1.73 | 0.373 | 0.393 | 1.09 | -3.2 | 5/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 3111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 4316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 399 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1965 | 0 |  |  |  | -1.065 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 3910 | 1 | 100.0 |  | 15.103 | -1.319 | 15.10 | -2.2 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 4315 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 3165 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 4239 | 3 | 0.0 | 0.00 | -0.912 | -0.809 | -2.70 | -3.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 4259 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1516 | 1 | 0.0 | 0.00 | -1.026 | 1.572 | -1.02 | -1.3 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 4316 | 0 |  |  |  | 0.130 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 3144 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 3726 | 0 |  |  |  | -1.047 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 3112 | 1 | 0.0 | 0.00 | -1.045 | 0.585 | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 3320 | 5 | 0.0 | 0.00 | -0.546 | -0.665 | -2.68 | -3.2 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 3892 | 1 | 0.0 | 0.00 | -0.771 | -0.415 | -0.77 | -2.2 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 4263 | 2 | 0.0 | 0.00 | -0.802 | -0.091 | -1.59 | -1.9 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 3065 | 2 | 50.0 | 0.50 | -0.213 |  | -0.43 | -2.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 4226 | 0 |  |  |  | -0.705 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 4027 | 4 | 25.0 | 1.18 | 0.110 |  | 0.42 | -5.8 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 4311 | 1 | 0.0 | 0.00 | -1.040 | 2.963 | -1.01 | -1.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 4112 | 3 | 66.7 | 4.67 | 1.439 |  | 4.12 | -3.1 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2060 | 0 |  |  |  | 0.086 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 3593 | 0 |  |  |  | -0.668 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 1740 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2760 | 0 |  |  |  | -1.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2553 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 3952 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1840 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 3457 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1475 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2056 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2833 | 0 |  |  |  | 1.678 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2374 | 0 |  |  |  | 0.296 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 223 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 3313 | 1 | 0.0 | 0.00 | -1.046 |  | -1.04 | -1.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 4270 | 0 |  |  |  | -0.482 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2325 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2480 | 1 | 0.0 | 0.00 | -1.028 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 1361 | 1 | 0.0 | 0.00 | -0.871 |  | -0.87 | -0.9 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 1922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 3279 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2210 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1178 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 3090 | 0 |  |  |  | 8.107 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 4316 | 1 | 0.0 | 0.00 | -1.036 |  | -1.03 | -1.9 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1426 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1489 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 4307 | 1 | 0.0 | 0.00 | -1.049 | -0.403 | -1.05 | -1.5 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2264 | 1 | 0.0 | 0.00 | -1.032 |  | -0.99 | -1.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2025 | 0 |  |  |  | 9.190 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 445 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 3000 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 792 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 332 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 3960 | 2 | 100.0 |  | 0.155 | -1.037 | 0.31 | -4.4 | 3/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 3491 | 0 |  |  |  | 0.977 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 4019 | 2 | 0.0 | 0.00 | -0.761 | -1.053 | -1.51 | -1.5 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 3392 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 4305 | 0 |  |  |  | 4.831 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 4227 | 4 | 50.0 | 41.15 | 3.237 |  | 13.34 | -4.7 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 3766 | 1 | 100.0 |  | 0.273 |  | 0.27 | -3.9 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2198 | 0 |  |  |  | -0.810 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 392 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 4274 | 2 | 50.0 | 5.38 | 0.383 | 0.704 | 0.76 | -2.3 | 5/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1417 | 1 | 100.0 |  | 1.885 |  | 1.88 | -3.7 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2838 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 3170 | 1 | 0.0 | 0.00 | -0.742 | 2.571 | -0.74 | -1.5 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 4319 | 0 |  |  |  | -0.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2815 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 3147 | 0 |  |  |  | 0.103 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 4022 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 788 | 0 |  |  |  | 0.286 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 4317 | 2 | 0.0 | 0.00 | -1.048 | 3.321 | -2.08 | -2.2 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1181 | 0 |  |  |  | -0.887 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2018 | 0 |  |  |  | -0.250 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2547 | 1 | 100.0 |  | 3.590 |  | 1.31 | -4.4 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 4318 | 3 | 66.7 | 8.99 | 0.995 | 2.823 | 2.99 | -3.2 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 778 | 0 |  |  |  | 4.440 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 3540 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1381 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 4317 | 1 | 0.0 | 0.00 | -0.673 | 0.931 | -0.67 | -1.3 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 4113 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 3190 | 1 | 0.0 | 0.00 | -0.198 |  | -0.20 | -1.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 3158 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1585 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1040 | 1 | 0.0 | 0.00 | -1.025 |  | -1.02 | -1.9 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 3274 | 0 |  |  |  | -0.693 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1024 | 0 |  |  |  | -0.884 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 3323 | 0 |  |  |  | -0.240 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 4085 | 1 | 0.0 | 0.00 | -1.164 | 1.503 | -1.16 | -1.2 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2895 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 654 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 842 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 4225 | 0 |  |  |  | 9.238 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 1703 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1085 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2258 | 2 | 50.0 | 0.14 | -0.456 | -0.382 | -0.91 | -2.8 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2995 | 0 |  |  |  | -0.861 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1683 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1896 | 1 | 100.0 |  | 2.752 |  | 2.74 | -3.7 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 4278 | 1 | 100.0 |  | 1.322 | -1.050 | 1.31 | -1.0 | 3/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 4177 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 484 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 4315 | 0 |  |  |  | 1.268 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 4080 | 0 |  |  |  | -0.762 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1684 | 1 | 0.0 | 0.00 | -1.034 |  | -1.03 | -1.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 3849 | 1 | 0.0 | 0.00 | -0.710 |  | -0.71 | -1.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 3343 | 1 | 0.0 | 0.00 | -0.795 | 1.508 | -0.79 | -1.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 1956 | 0 |  |  |  | 6.025 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 4170 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2063 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 4319 | 0 |  |  |  | 0.190 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2913 | 1 | 0.0 | 0.00 | -1.040 | -0.330 | -1.03 | -1.1 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1749 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2344 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2108 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 3283 | 2 | 0.0 | 0.00 | -0.794 |  | -1.57 | -1.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 3248 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2062 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 3309 | 2 | 0.0 | 0.00 | -0.918 | 0.912 | -1.82 | -2.5 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 4083 | 1 | 0.0 | 0.00 | -0.317 | -0.585 | -0.31 | -0.4 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 4126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2871 | 0 |  |  |  | -0.525 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 391 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1473 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 4286 | 1 | 0.0 | 0.00 | -0.176 |  | -0.18 | -2.5 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 3138 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2770 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 4099 | 0 |  |  |  | 0.189 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 3989 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1435 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 1919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 3911 | 0 |  |  |  | -0.715 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2333 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 4021 | 0 |  |  |  | 6.531 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2267 | 1 | 0.0 | 0.00 | -0.514 |  | -0.51 | -2.1 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 3960 | 0 |  |  |  | -1.033 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 4249 | 1 | 0.0 | 0.00 | -0.621 | -0.128 | -0.62 | -0.6 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 4288 | 0 |  |  |  | -1.051 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2814 | 1 | 0.0 | 0.00 | -1.036 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 3873 | 1 | 0.0 | 0.00 | -1.022 | -0.725 | -1.02 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 3499 | 0 |  |  |  | 1.164 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 566 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1383 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2493 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 4318 | 0 |  |  |  | 0.197 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1285 | 2 | 0.0 | 0.00 | -0.283 |  | -0.56 | -3.6 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 3821 | 2 | 50.0 | 2.79 | 1.040 | -0.129 | 2.04 | -5.2 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 4293 | 1 | 0.0 | 0.00 | -0.724 | -0.137 | -0.72 | -0.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2938 | 0 |  |  |  | -0.256 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 1467 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1963 | 0 |  |  |  | -0.552 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 4134 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 3317 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2108 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 4161 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 4239 | 0 |  |  |  | 0.110 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 3976 | 0 |  |  |  | -0.933 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2606 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 3651 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2477 | 0 |  |  |  | -0.052 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 798 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 699 | 1 | 0.0 | 0.00 | -0.497 | 5.978 | -0.50 | -0.5 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2832 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 987 | 1 | 100.0 |  | 30.950 |  | 30.82 | -12.3 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 4092 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 682 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2529 | 0 |  |  |  | -0.834 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 3865 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 4309 | 0 |  |  |  | -0.547 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 4001 | 1 | 100.0 |  | 63.165 |  | 52.90 | -19.0 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 3885 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2620 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 4289 | 0 |  |  |  | 0.205 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2027 | 1 | 100.0 |  | 0.926 |  | 0.92 | -1.3 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 3376 | 2 | 0.0 | 0.00 | -1.036 | 3.701 | -2.04 | -2.5 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2595 | 1 | 0.0 | 0.00 | -1.067 |  | -1.07 | -1.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 1948 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 3861 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2240 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 4044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1582 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 3180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 3541 | 1 | 0.0 | 0.00 | -1.030 | 2.007 | -1.03 | -1.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2561 | 0 |  |  |  | -1.020 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2607 | 0 |  |  |  | -0.508 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2160 | 0 |  |  |  | 4.896 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 814 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 566 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 3002 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 640 | 1 | 0.0 | 0.00 | -1.027 |  | -1.01 | -1.4 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2277 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2051 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 3827 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1664 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 1850 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1670 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 933 | 1 | 100.0 |  | 4.511 | 3.629 | 4.51 | -7.0 | 5/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1544 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 3780 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 3793 | 0 |  |  |  | -0.240 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2821 | 0 |  |  |  | -0.435 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 922 | 0 |  |  |  | -0.567 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 4173 | 0 |  |  |  | 1.343 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 3678 | 0 |  |  |  | -0.739 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 963 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 775 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 4102 | 2 | 50.0 | 11.56 | 2.150 | -1.066 | 4.27 | -4.1 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2016 | 1 | 100.0 |  | 2.360 |  | 2.35 | -2.5 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2176 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 3543 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 3512 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 4210 | 0 |  |  |  | -1.134 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 4316 | 0 |  |  |  | 0.500 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 3866 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 4259 | 0 |  |  |  | 0.207 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 3565 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 3092 | 0 |  |  |  | -1.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 3808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1512 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 3841 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1660 | 1 | 0.0 | 0.00 | -1.045 | -0.906 | -1.04 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 4229 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2139 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 4217 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 3211 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 553 | 1 | 0.0 | 0.00 | -0.057 |  | -0.06 | -2.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 4272 | 0 |  |  |  | 1.692 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1601 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2281 | 0 |  |  |  | -1.089 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 4092 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 3515 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 3741 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 3493 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 3934 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 1822 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 3220 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 4049 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 869 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 599 | 0 |  |  |  | 4.540 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1052 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 3866 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1154 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 1994 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 3789 | 1 | 0.0 | 0.00 | -0.792 |  | -0.79 | -0.8 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2395 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 3967 | 2 | 0.0 | 0.00 | -0.569 | -0.061 | -1.13 | -1.1 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 4191 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 4256 | 0 |  |  |  | -0.251 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1247 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 3930 | 0 |  |  |  | 1.981 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2455 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 4315 | 0 |  |  |  | 0.733 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2182 | 1 | 100.0 |  | 1.466 | -0.563 | 1.46 | -3.8 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1782 | 2 | 0.0 | 0.00 | -0.977 |  | -1.93 | -1.9 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 3355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 340 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 4235 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 3208 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 4107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2757 | 1 | 0.0 | 0.00 | -0.834 |  | -0.83 | -0.8 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 3513 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 3176 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 3229 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 3405 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 3253 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 4317 | 0 |  |  |  | 1.239 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 3522 | 1 | 0.0 | 0.00 | -1.049 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 961 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2266 | 0 |  |  |  | 2.606 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 4189 | 0 |  |  |  | -1.034 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 965 | 0 |  |  |  | 2.820 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 735 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 3122 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 4275 | 1 | 0.0 | 0.00 | -0.559 |  | -0.56 | -0.6 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1030 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 4249 | 1 | 0.0 | 0.00 | -1.038 | 3.287 | -1.04 | -1.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1642 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1328 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1703 | 2 | 0.0 | 0.00 | -0.769 | 30.861 | -1.53 | -1.8 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2061 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2445 | 0 |  |  |  | -1.047 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 4257 | 0 |  |  |  | 0.423 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 4116 | 0 |  |  |  | 0.150 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 1890 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2926 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 4308 | 0 |  |  |  | 0.118 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 3461 | 3 | 33.3 | 2.01 | 0.536 |  | 1.57 | -3.8 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2089 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1771 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 1638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1796 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 3649 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2585 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 4061 | 0 |  |  |  | -0.617 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1034 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 3318 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2149 | 0 |  |  |  | -0.236 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 4192 | 1 | 0.0 | 0.00 | -0.932 |  | -0.93 | -1.1 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 3265 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 3349 | 0 |  |  |  | -1.016 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 863 | 1 | 0.0 | 0.00 | -1.018 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 3717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 1890 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 4316 | 0 |  |  |  | -0.750 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1416 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1789 | 1 | 0.0 | 0.00 | -0.859 |  | -0.86 | -2.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1613 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 3947 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2173 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2191 | 0 |  |  |  | -0.547 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 1596 | 4 | 25.0 | 2.74 | 1.181 |  | 4.55 | -5.8 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 3361 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 4222 | 0 |  |  |  | -0.576 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 3941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 3985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1784 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 756 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1733 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 775 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 844 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 3660 | 0 |  |  |  | 8.369 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1833 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2631 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1658 | 2 | 100.0 |  | 0.965 |  | 1.93 | -5.6 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 3551 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1155 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 332 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1077 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1916 | 0 |  |  |  | -0.062 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 912 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1716 | 0 |  |  |  | 15.796 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2094 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 3037 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 511 | 1 | 0.0 | 0.00 | -1.030 |  | -1.03 | -1.2 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1400 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 3251 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2779 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 669 | 0 |  |  |  | -1.031 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1313 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 624 | 0 |  |  |  | -0.862 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 4102 | 0 |  |  |  | 1.168 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2843 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 574 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2411 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 3897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 3905 | 2 | 0.0 | 0.00 | -0.887 | -0.705 | -1.77 | -2.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 883 | 0 |  |  |  | 9.090 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 991 | 0 |  |  |  | -0.278 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1596 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 855 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2691 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 4153 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1053 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 3562 | 1 | 0.0 | 0.00 | -1.004 | -0.794 | -1.00 | -1.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 865 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1360 | 0 |  |  |  | 10.796 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2051 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 767 | 0 |  |  |  | -1.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2791 | 1 | 0.0 | 0.00 | -1.018 |  | -1.00 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2905 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1110 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1769 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1161 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2194 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 3550 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 3378 | 1 | 0.0 | 0.00 | -1.022 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 3980 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2007 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 3390 | 0 |  |  |  | -1.057 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 767 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 3260 | 1 | 0.0 | 0.00 | -1.036 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 894 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 3176 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1241 | 1 | 0.0 | 0.00 | -1.019 |  | -1.02 | -1.4 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2315 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 3367 | 1 | 0.0 | 0.00 | -1.129 | -1.132 | -1.13 | -1.1 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 3014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 4010 | 1 | 0.0 | 0.00 | -0.703 | 0.189 | -0.70 | -1.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1497 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 3436 | 0 |  |  |  | -1.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1259 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 661 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 3055 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 4284 | 1 | 0.0 | 0.00 | -0.230 | -1.203 | -0.23 | -0.2 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2772 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 4159 | 0 |  |  |  | -1.037 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 923 | 1 | 0.0 | 0.00 | -0.055 | -0.745 | -0.05 | -6.8 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 702 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 3199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1581 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 3739 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 3973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 4232 | 2 | 0.0 | 0.00 | -0.777 |  | -1.55 | -2.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1471 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2715 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2633 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 3790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1747 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 4052 | 0 |  |  |  | 3.108 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1748 | 0 |  |  |  | -1.036 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 739 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1591 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 4004 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 3146 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1802 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 486 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 628 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 780 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2039 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 521 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 4020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1182 | 1 | 100.0 |  | 0.512 |  | 0.51 | -1.8 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1802 | 0 |  |  |  | -0.126 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1145 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 3727 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1282 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 713 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2741 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 3319 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1380 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1598 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1210 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 3168 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 1933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1814 | 1 | 0.0 | 0.00 | -0.060 |  | -0.06 | -0.1 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 3436 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2267 | 1 | 0.0 | 0.00 | -0.918 |  | -0.92 | -0.9 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 3328 | 1 | 0.0 | 0.00 | -1.029 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 3281 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 901 | 0 |  |  |  | -0.432 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 667 | 0 |  |  |  | 2.002 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1784 | 1 | 100.0 |  | 1.621 | -0.430 | 1.62 | -3.0 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 921 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 934 | 1 | 100.0 |  | 3.378 |  | 3.38 | -7.8 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2161 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 835 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 594 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 779 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 4095 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 825 | 0 |  |  |  | -1.033 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1526 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 1954 | 1 | 0.0 | 0.00 | -1.262 |  | -1.26 | -1.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 3004 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1819 | 1 | 0.0 | 0.00 | -1.083 | 1.585 | -1.08 | -1.1 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 950 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 739 | 2 | 0.0 | 0.00 | -1.050 |  | -2.09 | -2.1 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2512 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 657 | 1 | 100.0 |  | 0.667 |  | 0.67 | -4.7 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 885 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 4059 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2197 | 0 |  |  |  | 0.354 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 3931 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1697 | 1 | 0.0 | 0.00 | -0.789 |  | -0.79 | -0.8 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 584 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 3976 | 1 | 100.0 |  | 2.740 |  | 2.73 | -4.9 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2455 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 3900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 3573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 3294 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 4218 | 0 |  |  |  | -0.134 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 554 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 836 | 1 | 0.0 | 0.00 | -1.023 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 874 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 450 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1912 | 0 |  |  |  | -1.056 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 577 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 599 | 0 |  |  |  | -1.036 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 364 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 484 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 863 | 0 |  |  |  | -0.639 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1678 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 939 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 746 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 677 | 0 |  |  |  | 0.302 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2010 | 0 |  |  |  | 3.260 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1595 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2998 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1657 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 643 | 2 | 50.0 | 1.32 | 0.201 | -1.093 | 0.38 | -3.9 | 3/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 3361 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 3998 | 3 | 0.0 | 0.00 | -0.921 |  | -2.73 | -2.9 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 3041 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2432 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 923 | 1 | 0.0 | 0.00 | -1.017 |  | -1.02 | -1.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 681 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 3053 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 3191 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1191 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 3066 | 0 |  |  |  | 1.156 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 3223 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1938 | 0 |  |  |  | -0.310 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 3561 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1623 | 1 | 0.0 | 0.00 | -1.034 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1080 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 824 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2727 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1555 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1114 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2619 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2003 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 4023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 3650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 681 | 0 |  |  |  | -1.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2685 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 3978 | 1 | 0.0 | 0.00 | -1.033 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1361 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1784 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 880 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1346 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1556 | 1 | 100.0 |  | 2.807 |  | 2.80 | -3.2 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 3741 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1507 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 4193 | 2 | 50.0 | 0.88 | -0.027 |  | -0.06 | -3.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1515 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1709 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 3425 | 0 |  |  |  | -0.288 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 797 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1549 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 3463 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 3990 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 4172 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1222 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 4267 | 1 | 0.0 | 0.00 | -0.205 | 0.140 | -0.21 | -0.2 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 627 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 3256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 4022 | 0 |  |  |  | -1.075 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 833 | 1 | 100.0 |  | 0.441 |  | 0.44 | -0.0 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2565 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1302 | 0 |  |  |  | -0.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2205 | 1 | 0.0 | 0.00 | -1.031 | 3.437 | -1.03 | -1.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1016 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2549 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 409 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 3563 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 883 | 1 | 0.0 | 0.00 | -0.115 |  | -0.11 | -0.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2688 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1154 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1188 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2427 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1177 | 2 | 0.0 | 0.00 | -1.291 |  | -2.56 | -2.6 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 1976 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1930 | 0 |  |  |  | -0.683 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 3689 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 1993 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 4071 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1600 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 771 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 917 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1462 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1006 | 1 | 0.0 | 0.00 | -1.022 |  | -1.01 | -1.4 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1127 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 3798 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 3610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2767 | 2 | 50.0 | 2.04 | 0.153 |  | 0.30 | -2.7 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1217 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1680 | 1 | 0.0 | 0.00 | -0.362 |  | -0.36 | -0.4 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1457 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1875 | 0 |  |  |  | -0.846 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 571 | 0 |  |  |  | -1.026 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1428 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 715 | 0 |  |  |  | -1.277 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 667 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1097 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 3548 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1073 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 3907 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 787 | 0 |  |  |  | 1.930 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1030 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1097 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1051 | 1 | 0.0 | 0.00 | -1.025 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1796 | 1 | 0.0 | 0.00 | -1.032 |  | -1.03 | -1.7 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1221 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1362 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1733 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.4 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 943 | 2 | 0.0 | 0.00 | -0.270 |  | -0.54 | -0.5 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 4035 | 0 |  |  |  | 0.236 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2797 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 3974 | 0 |  |  |  | -1.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2044 | 0 |  |  |  | -0.544 | 0.00 | 0.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 3599 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 3313 | 1 | 0.0 | 0.00 | -0.896 |  | -0.90 | -0.9 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2211 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1913 | 2 | 50.0 | 0.34 | -0.183 | -1.033 | -0.37 | -3.3 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1610 | 1 | 100.0 |  | 1.023 |  | 1.02 | -2.9 | 4/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 1972 | 1 | 0.0 | 0.00 | -1.018 | -0.886 | -1.02 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 3860 | 3 | 33.3 | 0.01 | -0.462 | -0.776 | -1.38 | -3.4 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1034 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 3582 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2323 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1757 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 568 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 739 | 0 |  |  |  | 0.227 | 0.00 | 0.0 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 3115 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1486 | 1 | 0.0 | 0.00 | -1.023 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 765 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 3943 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 798 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2298 | 1 | 100.0 |  | 0.051 | -0.724 | 0.05 | -2.2 | 2/6 | iterate | `batch.05b4b391eca4.idx-elliott-wave-3-swing-v11__IDX-CLEO__1d` |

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
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
