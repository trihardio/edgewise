---
type: backtest
strategy: "[[IDX Intraday Prior-Day High Break]]"
symbols: [IDX All IDX]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday Prior-Day High Break IDX All IDX intraday

**Pooled result: works on 150 of 449 stocks with trades (838 tested); pooled OOS expectancy -0.19R over 1809 trades: no edge**

Spec `strategies/idx-intraday-prior-day-high-break.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 838 / 449 / 150 |
| Positive share of stocks with trades | 33.4% |
| Median OOS expectancy (R) | -0.230 |
| Pooled OOS trades | 1809 |
| Pooled OOS expectancy (R) | -0.187 |
| Pooled OOS win rate | 41.8% |
| Pooled OOS profit factor (in R) | 0.69 |
| Average trade, % of the position (net) | -0.60 |
| Average winner, % of the position (net) | 4.34 |
| Trades reaching the 3% minimum | 37.1% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 130 / 730 / -0.172 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 1809 | ✅ |
| min_profit_factor | 1.30 | 0.69 | ❌ |
| max_drawdown_pct | 25 | 97.00 | ❌ |
| min_expectancy_r | 0.15 | -0.19 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.36 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **64,941,826** (-35.06%), max drawdown -35.4%, 463 trades taken, 1346 skipped for no room. Hit the 15.0% drawdown halt on 2026-06-08; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:OMED | 4 | 50.0 | 3.35 | 1.459 |
| IDX:BMRI | 3 | 100.0 |  | 1.237 |
| IDX:GGRM | 6 | 66.7 | 5.63 | 1.075 |
| IDX:APIC | 3 | 100.0 |  | 1.014 |
| IDX:AADI | 7 | 85.7 | 4.82 | 1.006 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:MLBI | 3 | 0.0 | 0.00 | -2.162 |
| IDX:BJBR | 5 | 40.0 | 0.10 | -1.824 |
| IDX:BRPT | 6 | 0.0 | 0.00 | -1.453 |
| IDX:RBMS | 3 | 0.0 | 0.00 | -1.241 |
| IDX:MIDI | 3 | 0.0 | 0.00 | -1.193 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 3136 | 6 | 33.3 | 0.49 | -0.488 | -0.975 | -1.10 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBCA__1h` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 3134 | 6 | 0.0 | 0.00 | -0.758 | -0.395 | -1.59 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBRI__1h` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 3133 | 3 | 100.0 |  | 1.237 | -0.250 | 1.87 | -0.6 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BMRI__1h` |
| IDX:DCII | PT DCI Indonesia Tbk | 1793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DCII__1h` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 3122 | 6 | 33.3 | 0.82 | -0.002 | 0.690 | -0.74 | -3.1 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BREN__1h` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2984 | 4 | 50.0 | 1.86 | 0.398 | -1.450 | 1.09 | -0.7 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BYAN__1h` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 3132 | 6 | 50.0 | 1.81 | 0.014 | -0.964 | 1.20 | -1.6 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AMMN__1h` |
| IDX:ASII | PT Astra International Tbk | 3130 | 6 | 66.7 | 1.86 | 0.244 | -0.266 | 0.98 | -1.2 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASII__1h` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 3130 | 5 | 20.0 | 0.49 | -0.547 | -0.351 | -0.90 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TLKM__1h` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2169 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DNET__1h` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1855 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMMA__1h` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 3133 | 5 | 40.0 | 0.59 | -0.453 | -1.121 | -0.69 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBNI__1h` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2314 | 0 |  |  |  | 0.470 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SRAJ__1h` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1545 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MPRO__1h` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 3131 | 10 | 40.0 | 0.76 | -0.177 | 0.122 | -1.08 | -4.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TPIA__1h` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 3128 | 9 | 44.4 | 0.81 | -0.001 | -0.181 | -0.72 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DSSA__1h` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2785 | 1 | 0.0 | 0.00 | -1.183 | -0.287 | -0.63 | -0.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CASA__1h` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 3131 | 8 | 37.5 | 1.24 | 0.387 | -0.723 | 0.51 | -2.3 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ICBP__1h` |
| IDX:UNTR | PT United Tractors Tbk | 3128 | 7 | 42.9 | 0.48 | -0.746 | -1.236 | -1.76 | -2.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UNTR__1h` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 3128 | 7 | 85.7 | 4.82 | 1.006 | -0.799 | 3.53 | -1.6 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AADI__1h` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 3130 | 4 | 25.0 | 0.59 | -0.574 | -0.418 | -0.62 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HMSP__1h` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 1894 | 5 | 20.0 | 0.47 | -0.282 | 0.127 | -1.00 | -2.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-EMAS__1h` |
| IDX:BRPT | PT Barito Pacific Tbk | 3131 | 6 | 0.0 | 0.00 | -1.453 | 0.075 | -6.26 | -6.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BRPT__1h` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 3132 | 5 | 60.0 | 3.02 | 0.568 | -0.217 | 1.57 | -0.8 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ADRO__1h` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 3128 | 4 | 0.0 | 0.00 | -1.100 | -0.473 | -3.10 | -3.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PANI__1h` |
| IDX:ANTM | PT Antam (Persero) Tbk | 3133 | 3 | 0.0 | 0.00 | -0.945 | 0.557 | -2.11 | -2.1 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ANTM__1h` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 3128 | 6 | 33.3 | 0.62 | -0.408 | -0.311 | -0.84 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INDF__1h` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 3128 | 9 | 11.1 | 0.26 | -0.743 | -0.344 | -2.58 | -3.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UNVR__1h` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 3128 | 5 | 20.0 | 0.36 | -0.730 | -0.195 | -1.61 | -2.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BRIS__1h` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 2812 | 0 |  |  |  | 0.570 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MORA__1h` |
| IDX:BNLI | PT Bank Permata Tbk | 3022 | 0 |  |  |  | -0.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BNLI__1h` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 2209 | 6 | 33.3 | 0.56 | -0.355 | 0.448 | -1.40 | -2.7 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CDIA__1h` |
| IDX:BUMI | PT Bumi Resources Tbk | 3133 | 5 | 40.0 | 0.71 | -0.114 | -0.016 | -0.72 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BUMI__1h` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 2440 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PGUN__1h` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 3132 | 8 | 25.0 | 0.63 | -0.384 | -0.547 | -1.02 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ADMR__1h` |
| IDX:MEGA | PT Bank Mega Tbk | 2623 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MEGA__1h` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 3128 | 5 | 20.0 | 0.52 | -0.546 | -0.450 | -0.79 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BDMN__1h` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 3130 | 5 | 80.0 | 6.35 | 0.486 | -0.262 | 1.77 | -1.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AMRT__1h` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 3130 | 5 | 20.0 | 0.25 | -0.772 | -0.226 | -2.53 | -3.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NCKL__1h` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 3131 | 6 | 50.0 | 0.84 | -0.036 | 0.283 | -0.42 | -1.8 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CUAN__1h` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 3129 | 5 | 20.0 | 0.35 | -0.783 | -0.206 | -1.64 | -2.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MDKA__1h` |
| IDX:ISAT | PT Indosat Tbk | 3128 | 3 | 33.3 | 0.59 | -0.637 | 0.184 | -0.78 | -1.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ISAT__1h` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 3131 | 8 | 12.5 | 0.13 | -0.816 | 0.712 | -5.79 | -5.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BRMS__1h` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 3048 | 4 | 50.0 | 0.86 | -0.113 | 0.184 | -0.21 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IMPC__1h` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 3107 | 0 |  |  |  | -0.563 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GEMS__1h` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 3128 | 4 | 50.0 | 2.81 | 0.114 | -0.543 | 1.15 | -0.6 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BNGA__1h` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 3130 | 6 | 0.0 | 0.00 | -1.038 | -0.516 | -4.94 | -4.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MBMA__1h` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 3129 | 8 | 37.5 | 1.06 | 0.225 | -0.322 | 0.15 | -1.6 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CPIN__1h` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 3125 | 4 | 25.0 | 0.43 | -0.112 | 0.010 | -1.16 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PGEO__1h` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 3128 | 6 | 16.7 | 0.47 | -0.641 | 0.560 | -1.00 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PGAS__1h` |
| IDX:INCO | PT Vale Indonesia Tbk | 3131 | 5 | 0.0 | 0.00 | -0.987 | -0.516 | -3.10 | -3.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INCO__1h` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 3131 | 2 | 0.0 | 0.00 | -1.025 | -0.660 | -0.93 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INKP__1h` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 3130 | 6 | 66.7 | 0.82 | -0.323 | -0.655 | -0.69 | -3.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KLBF__1h` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 3127 | 7 | 28.6 | 1.02 | -0.050 | -0.380 | 0.04 | -1.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PTBA__1h` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 3129 | 9 | 55.6 | 1.35 | 0.269 | -0.337 | 0.95 | -1.5 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TAPG__1h` |
| IDX:MYOR | PT Mayora Indah Tbk | 3130 | 6 | 16.7 | 0.18 | -0.967 | -0.347 | -1.88 | -2.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MYOR__1h` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 3127 | 7 | 0.0 | 0.00 | -0.873 | -0.214 | -2.81 | -3.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CMRY__1h` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 3130 | 4 | 50.0 | 1.83 | 0.248 | -0.354 | 0.81 | -1.1 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-EXCL__1h` |
| IDX:GGRM | PT Gudang Garam Tbk | 3128 | 6 | 66.7 | 5.63 | 1.075 | -0.116 | 2.82 | -0.9 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GGRM__1h` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 3132 | 9 | 55.6 | 1.61 | 0.136 | -0.677 | 1.41 | -2.3 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MEDC__1h` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 3133 | 0 |  |  |  | 0.074 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GOTO__1h` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 3110 | 1 | 100.0 |  | 2.694 | -0.892 | 0.89 | -0.2 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TBIG__1h` |
| IDX:BELI | PT Global Digital Niaga Tbk | 3025 | 0 |  |  |  | -1.218 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BELI__1h` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 3127 | 6 | 33.3 | 0.20 | -0.539 | -0.701 | -1.21 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NISP__1h` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 3128 | 5 | 60.0 | 2.12 | 0.341 | -0.401 | 0.79 | -0.6 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ITMG__1h` |
| IDX:AKRA | PT AKR Corporindo Tbk | 3128 | 5 | 20.0 | 0.35 | -0.757 | -0.397 | -1.65 | -2.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AKRA__1h` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2590 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BTPN__1h` |
| IDX:PTRO | PT Petrosea Tbk | 3126 | 6 | 33.3 | 0.59 | -0.181 | 0.407 | -1.13 | -1.9 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PTRO__1h` |
| IDX:FAPA | PT FAP Agri Tbk | 1762 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FAPA__1h` |
| IDX:TINS | PT TIMAH Tbk | 3055 | 9 | 33.3 | 0.84 | -0.117 | 0.001 | -0.48 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TINS__1h` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2173 | 4 | 50.0 | 1.84 | 0.610 |  | 1.18 | -0.7 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BINA__1h` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 3127 | 5 | 60.0 | 2.39 | 0.415 | -0.343 | 1.56 | -1.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SRTG__1h` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 3129 | 8 | 62.5 | 1.66 | 0.325 | -0.488 | 1.64 | -1.5 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TOWR__1h` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 3129 | 6 | 83.3 | 3.97 | 0.813 | 0.113 | 3.35 | -1.1 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ENRG__1h` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 3122 | 4 | 25.0 | 0.29 | -0.595 | 0.219 | -1.53 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MTEL__1h` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 3029 | 6 | 66.7 | 2.18 | 0.351 | -0.137 | 1.83 | -1.1 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JARR__1h` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 3124 | 5 | 60.0 | 1.52 | -0.028 | -0.775 | 0.55 | -0.9 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ULTJ__1h` |
| IDX:ARCI | PT Archi Indonesia Tbk | 3079 | 3 | 0.0 | 0.00 | -1.158 | -0.169 | -2.14 | -2.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ARCI__1h` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 3123 | 2 | 50.0 | 0.95 | -0.051 | 0.597 | -0.03 | -0.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SILO__1h` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 3127 | 10 | 40.0 | 0.70 | 0.187 | -0.251 | -0.91 | -2.3 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INTP__1h` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 3127 | 8 | 62.5 | 2.45 | 0.423 | -0.591 | 2.14 | -1.1 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MIKA__1h` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LIFE__1h` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 3127 | 5 | 60.0 | 1.47 | 0.410 | -0.178 | 0.60 | -0.9 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JSMR__1h` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 3001 | 1 | 0.0 | 0.00 | -0.012 | -0.994 | -0.01 | -0.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MDIY__1h` |
| IDX:AVIA | PT Avia Avian Tbk | 3127 | 8 | 37.5 | 0.41 | -0.757 | -0.968 | -3.24 | -4.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AVIA__1h` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 3129 | 10 | 10.0 | 0.00 | -0.985 | 0.043 | -3.93 | -4.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AALI__1h` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 3124 | 6 | 16.7 | 0.15 | -0.885 | -0.119 | -1.73 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PNBN__1h` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2995 | 3 | 33.3 | 0.37 | -0.539 | 0.492 | -1.05 | -1.7 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMAR__1h` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 3054 | 6 | 66.7 | 1.42 | 0.146 | -0.484 | 0.78 | -2.4 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VKTR__1h` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 3128 | 6 | 0.0 | 0.00 | -0.869 | 0.024 | -2.53 | -2.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MAPI__1h` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 3129 | 8 | 50.0 | 1.20 | 0.078 | -0.364 | 0.64 | -2.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MAPA__1h` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 3124 | 3 | 33.3 | 0.74 | -0.293 | 0.205 | -0.31 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TKIM__1h` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2459 | 3 | 66.7 | 1.88 | 0.125 | -1.134 | 0.79 | -1.2 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GIAA__1h` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1434 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MKPI__1h` |
| IDX:ADES | PT Akasha Wira International Tbk | 2900 | 5 | 60.0 | 1.79 | 0.581 | -0.406 | 1.05 | -1.1 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ADES__1h` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 3131 | 5 | 20.0 | 0.32 | -0.455 | 0.210 | -2.13 | -2.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-EMTK__1h` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 3127 | 4 | 50.0 | 1.07 | 0.093 | -0.191 | 0.08 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JPFA__1h` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 2964 | 10 | 50.0 | 0.88 | -0.062 | -0.042 | -0.54 | -2.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NSSS__1h` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 291 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BSWD__1h` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BSIM__1h` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2882 | 2 | 50.0 | 0.82 | -0.040 |  | -0.20 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MLPT__1h` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 3126 | 5 | 20.0 | 0.52 | -0.157 | -0.532 | -0.82 | -1.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-POWR__1h` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JRPT__1h` |
| IDX:AUTO | PT Astra Otoparts Tbk | 3125 | 10 | 50.0 | 1.81 | 0.206 | -0.349 | 1.28 | -1.1 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AUTO__1h` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 3134 | 3 | 33.3 | 0.56 | -0.450 | -0.352 | -0.70 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBTN__1h` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 2979 | 8 | 37.5 | 0.74 | -0.325 | -0.180 | -0.88 | -2.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CBDK__1h` |
| IDX:PWON | PT Pakuwon Jati Tbk | 3130 | 8 | 25.0 | 0.50 | -0.487 | 0.515 | -1.75 | -3.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PWON__1h` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2907 | 3 | 0.0 | 0.00 | -2.162 | -0.878 | -1.79 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MLBI__1h` |
| IDX:SOHO | PT Soho Global Health Tbk | 2625 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SOHO__1h` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 3130 | 5 | 20.0 | 0.20 | -1.132 | -0.399 | -3.48 | -3.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DSNG__1h` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 3125 | 7 | 28.6 | 0.36 | -0.357 | -0.655 | -1.14 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BSSR__1h` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 2692 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MCOL__1h` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 2554 | 7 | 57.1 | 0.91 | -0.039 |  | -0.32 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MGLV__1h` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 3098 | 4 | 25.0 | 0.10 | -0.674 | -0.696 | -1.22 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CMNT__1h` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 3092 | 2 | 0.0 | 0.00 | -0.747 | -0.429 | -1.02 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBHI__1h` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 3118 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BNII__1h` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 3033 | 2 | 50.0 | 0.58 | -0.218 | 1.227 | -0.44 | -1.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CARE__1h` |
| IDX:SINI | PT Singaraja Putra Tbk | 2097 | 3 | 66.7 | 1.58 | 0.193 | -0.412 | 0.78 | -1.4 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SINI__1h` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 1522 | 1 | 0.0 | 0.00 | -1.016 | -0.491 | -0.60 | -0.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SUPA__1h` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 2774 | 5 | 60.0 | 1.25 | 0.111 | -0.334 | 0.53 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PACK__1h` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 3132 | 6 | 50.0 | 1.17 | 0.139 | 0.778 | 0.39 | -2.5 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BFIN__1h` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 3018 | 0 |  |  |  | -0.181 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ALII__1h` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2527 | 5 | 60.0 | 1.09 | -0.035 | 1.068 | 0.18 | -1.9 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BNBR__1h` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2991 | 1 | 0.0 | 0.00 | -1.112 | -0.064 | -0.96 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CITA__1h` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 3119 | 7 | 14.3 | 0.27 | -0.631 | 0.286 | -2.42 | -2.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-STAA__1h` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 3128 | 7 | 42.9 | 0.80 | -0.324 | -0.745 | -0.51 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LSIP__1h` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 3128 | 5 | 40.0 | 0.64 | -0.102 | -0.307 | -0.69 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMGR__1h` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1514 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBSI__1h` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2947 | 2 | 50.0 | 0.45 | -0.382 |  | -0.78 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FORU__1h` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 3128 | 7 | 42.9 | 0.68 | -0.243 | 0.003 | -1.15 | -4.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BUKA__1h` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2908 | 2 | 0.0 | 0.00 | -0.635 |  | -1.22 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AGII__1h` |
| IDX:STTP | PT Siantar Top Tbk | 1264 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-STTP__1h` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 3129 | 6 | 0.0 | 0.00 | -1.116 | 0.031 | -4.55 | -4.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PSAB__1h` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 2339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PRAY__1h` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 3128 | 7 | 28.6 | 0.54 | -0.472 | -0.243 | -1.04 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SIDO__1h` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 3123 | 6 | 33.3 | 0.70 | -0.202 | -0.372 | -0.43 | -1.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TSPC__1h` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 2491 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-YUPI__1h` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 3019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GOOD__1h` |
| IDX:DEWA | PT Darma Henwa Tbk | 3127 | 3 | 0.0 | 0.00 | -1.144 | -0.489 | -2.42 | -2.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DEWA__1h` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 3127 | 6 | 16.7 | 0.26 | -0.724 | 0.082 | -2.50 | -3.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BSDE__1h` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 3019 | 0 |  |  |  | -0.112 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ADMF__1h` |
| IDX:RAJA | PT Rukun Raharja Tbk | 3123 | 4 | 50.0 | 1.66 | 0.132 | 0.287 | 0.63 | -0.9 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RAJA__1h` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 3125 | 3 | 66.7 | 1.44 | 0.272 | -1.286 | 0.16 | -0.5 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMSM__1h` |
| IDX:SGER | PT Sumber Global Energy Tbk | 3126 | 8 | 87.5 | 5.56 | 0.705 | -0.061 | 4.92 | -1.6 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SGER__1h` |
| IDX:CTRA | PT Ciputra Development Tbk | 3124 | 5 | 40.0 | 0.68 | -0.471 | -0.086 | -0.83 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CTRA__1h` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2963 | 6 | 50.0 | 0.72 | -0.060 | 0.932 | -0.90 | -3.2 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BUVA__1h` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 3126 | 6 | 16.7 | 0.35 | -0.597 | -0.384 | -1.64 | -2.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SIMP__1h` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 3121 | 8 | 25.0 | 0.36 | -0.511 | -0.117 | -3.11 | -3.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SSMS__1h` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 3128 | 3 | 33.3 | 0.54 | -0.450 | 0.022 | -0.76 | -1.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ESSA__1h` |
| IDX:HRUM | PT Harum Energy Tbk | 3130 | 6 | 50.0 | 1.58 | 0.254 | -0.182 | 0.72 | -1.1 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HRUM__1h` |
| IDX:SCMA | PT Surya Citra Media Tbk | 3130 | 3 | 0.0 | 0.00 | -0.601 | 0.155 | -1.37 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SCMA__1h` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 3124 | 3 | 0.0 | 0.00 | -1.193 | -0.242 | -1.97 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MIDI__1h` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2934 | 0 |  |  |  | -0.225 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CMNP__1h` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2652 | 2 | 50.0 | 0.76 | -0.101 |  | -0.21 | -1.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMMT__1h` |
| IDX:INDY | PT. Indika Energy Tbk | 3130 | 4 | 0.0 | 0.00 | -1.128 | -0.029 | -3.44 | -3.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INDY__1h` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2880 | 6 | 66.7 | 2.73 | 0.430 | 0.586 | 2.16 | -0.8 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PKPK__1h` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 3126 | 5 | 80.0 | 4.26 | 0.821 | -0.501 | 1.61 | -0.7 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BTPS__1h` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 3129 | 10 | 50.0 | 1.26 | 0.067 | -0.159 | 0.91 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ERAA__1h` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1307 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DUTI__1h` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 931 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBMD__1h` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 3129 | 4 | 25.0 | 0.45 | -0.328 | -0.228 | -1.06 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DMAS__1h` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 1830 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BMAS__1h` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 3128 | 5 | 40.0 | 0.10 | -1.824 | -1.023 | -2.55 | -2.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BJBR__1h` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 2495 | 4 | 75.0 | 2.15 | 0.406 | 0.823 | 1.21 | -1.2 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NATO__1h` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 3128 | 3 | 0.0 | 0.00 | -0.961 | -0.470 | -1.07 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BJTM__1h` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 2066 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CLAY__1h` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2849 | 2 | 0.0 | 0.00 | -0.809 | -1.094 | -1.61 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RISE__1h` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 3124 | 5 | 20.0 | 0.29 | -0.920 | 0.052 | -2.56 | -2.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HEAL__1h` |
| IDX:ABMM | PT ABM Investama Tbk | 3121 | 5 | 60.0 | 5.85 | 0.691 | -0.079 | 2.24 | -1.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ABMM__1h` |
| IDX:ARTO | PT Bank Jago Tbk | 3128 | 7 | 28.6 | 0.37 | -0.522 | -0.539 | -2.63 | -2.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ARTO__1h` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 1470 | 4 | 25.0 | 0.40 | -0.484 | -0.578 | -0.98 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RLCO__1h` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1980 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INPP__1h` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2921 | 0 |  |  |  | 0.084 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SGRO__1h` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2438 | 1 | 100.0 |  | 0.561 |  | 0.56 | -0.4 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BOGA__1h` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2681 | 0 |  |  |  | -0.257 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SHIP__1h` |
| IDX:BKSL | PT Sentul City Tbk | 3025 | 7 | 28.6 | 0.35 | -0.475 | -0.473 | -3.39 | -5.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BKSL__1h` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 3120 | 1 | 0.0 | 0.00 | -0.307 | -1.189 | -0.28 | -0.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TLDN__1h` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 3126 | 8 | 37.5 | 0.46 | -0.416 | 0.067 | -1.72 | -3.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TCPI__1h` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-EPMT__1h` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TFCO__1h` |
| IDX:RMKE | PT RMK Energy Tbk | 2898 | 7 | 14.3 | 0.14 | -0.571 | 1.089 | -2.65 | -3.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RMKE__1h` |
| IDX:TMAS | PT Temas Tbk. | 3123 | 2 | 0.0 | 0.00 | -0.944 | -0.292 | -0.88 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TMAS__1h` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 3130 | 4 | 75.0 | 2.87 | 0.381 | -0.058 | 1.62 | -1.3 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBKP__1h` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 2818 | 3 | 66.7 | 1.48 | 0.234 | -1.037 | 0.53 | -1.1 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VICI__1h` |
| IDX:POLU | PT Golden Flower Tbk | 2128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-POLU__1h` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 3132 | 9 | 44.4 | 0.72 | -0.129 | -0.547 | -0.83 | -2.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ACES__1h` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 3129 | 4 | 25.0 | 0.36 | -0.548 | 0.208 | -1.40 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HRTA__1h` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 3087 | 3 | 33.3 | 0.35 | -0.475 | -0.122 | -1.40 | -2.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MSIN__1h` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 2955 | 5 | 40.0 | 0.57 | -0.130 | 0.096 | -1.18 | -1.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RATU__1h` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-YULE__1h` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 3127 | 4 | 25.0 | 0.04 | -0.550 | -0.202 | -2.13 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CNMA__1h` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 2169 | 4 | 50.0 | 0.89 | -0.042 | -1.093 | -0.22 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-COIN__1h` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 3063 | 6 | 33.3 | 0.36 | -0.468 | -0.678 | -2.81 | -4.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BIPI__1h` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2429 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MTLA__1h` |
| IDX:PNLF | PT Panin Financial Tbk | 3125 | 4 | 50.0 | 0.27 | -0.341 | -0.851 | -1.19 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PNLF__1h` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2134 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UNIC__1h` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 3117 | 2 | 0.0 | 0.00 | -1.460 | -0.395 | -2.01 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MTDL__1h` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 3125 | 3 | 33.3 | 1.32 | 0.086 | -0.128 | 0.22 | -0.6 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMDR__1h` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2987 | 5 | 60.0 | 0.82 | 0.066 | 0.018 | -0.51 | -1.9 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MBSS__1h` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2524 | 4 | 25.0 | 0.09 | -0.650 | 2.633 | -2.62 | -2.9 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GMFI__1h` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 2296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DMND__1h` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 2604 | 5 | 40.0 | 0.63 | -0.281 | -0.284 | -1.02 | -2.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FORE__1h` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 3128 | 3 | 33.3 | 0.76 | -0.438 | -0.056 | -0.28 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SSIA__1h` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 3094 | 4 | 25.0 | 0.22 | -0.696 | -0.257 | -1.86 | -1.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WIFI__1h` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 3015 | 3 | 100.0 |  | 1.014 | -0.622 | 2.72 | -0.5 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-APIC__1h` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 3099 | 4 | 50.0 | 3.35 | 1.459 | 1.171 | 3.64 | -2.3 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-OMED__1h` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 3123 | 7 | 42.9 | 1.26 | 0.090 | -0.578 | 0.27 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MPMX__1h` |
| IDX:SMRA | PT Summarecon Agung Tbk | 3127 | 9 | 66.7 | 2.45 | 0.422 | -0.605 | 2.63 | -1.6 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMRA__1h` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 3104 | 1 | 0.0 | 0.00 | -0.235 |  | -0.12 | -0.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PBID__1h` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2451 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BALI__1h` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ALDO__1h` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2895 | 0 |  |  |  | -0.332 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TRIM__1h` |
| IDX:CYBR | PT ITSEC Asia Tbk | 3126 | 3 | 33.3 | 0.36 | -0.545 | 0.243 | -1.11 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CYBR__1h` |
| IDX:ELSA | PT Elnusa Tbk | 3126 | 8 | 50.0 | 1.77 | 0.149 | 0.133 | 1.57 | -1.9 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ELSA__1h` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TGKA__1h` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 3111 | 4 | 25.0 | 0.09 | -0.671 | -1.155 | -1.02 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DRMA__1h` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 3125 | 4 | 50.0 | 1.82 | -0.053 | 0.012 | 0.80 | -1.4 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TUGU__1h` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 3012 | 0 |  |  |  | -0.763 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ANJT__1h` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 3123 | 5 | 60.0 | 8.51 | 0.636 | -0.221 | 2.40 | -0.9 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TOTL__1h` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 2948 | 5 | 80.0 | 3.28 | 0.468 | 0.496 | 2.29 | -1.1 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INET__1h` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 3106 | 0 |  |  |  | 0.363 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MAYA__1h` |
| IDX:SURE | PT Super Energy Tbk | 1989 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SURE__1h` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 3125 | 6 | 50.0 | 2.01 | 0.434 | -0.607 | 1.02 | -1.4 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GJTL__1h` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 1770 | 1 | 0.0 | 0.00 | -1.088 |  | -1.09 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UNSP__1h` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 1606 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BPII__1h` |
| IDX:DKFT | PT Central Omega Resources Tbk | 3127 | 2 | 0.0 | 0.00 | -1.188 | -0.042 | -1.23 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DKFT__1h` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CASS__1h` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 2112 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GGRP__1h` |
| IDX:WBSA | PT BSA Logistics Indonesia Tbk | 993 | 0 |  |  |  | 0.383 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WBSA__1h` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 3066 | 4 | 75.0 | 5.67 | 0.307 | -0.280 | 1.27 | -0.7 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ELPI__1h` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 3114 | 8 | 50.0 | 2.22 | 0.430 | -0.110 | 3.75 | -1.8 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HATM__1h` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 3129 | 5 | 40.0 | 0.53 | -0.331 | 0.106 | -1.40 | -2.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BULL__1h` |
| IDX:ARKO | PT Arkora Hydro Tbk | 2866 | 6 | 50.0 | 0.53 | -0.261 | 0.467 | -1.46 | -2.5 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ARKO__1h` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 3073 | 1 | 0.0 | 0.00 | -1.246 | 0.261 | -0.88 | -0.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SAME__1h` |
| IDX:LPPF | PT MDS Retailing Tbk | 3126 | 9 | 22.2 | 0.20 | -0.733 | -0.522 | -1.56 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LPPF__1h` |
| IDX:BIRD | PT Blue Bird Tbk | 3125 | 4 | 75.0 | 3.71 | 0.595 | -0.828 | 1.18 | -0.4 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BIRD__1h` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 2603 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MKAP__1h` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 3120 | 7 | 14.3 | 0.27 | -0.645 | 0.834 | -2.39 | -2.4 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMIL__1h` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 3124 | 10 | 40.0 | 0.28 | -0.342 | -0.855 | -1.81 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ARNA__1h` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 3111 | 4 | 25.0 | 0.77 | -0.090 | -0.758 | -0.26 | -0.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MSTI__1h` |
| IDX:ARGO | PT Argo Pantes Tbk | 2355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ARGO__1h` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MASB__1h` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 3125 | 7 | 28.6 | 0.83 | -0.087 | -0.456 | -0.38 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MARK__1h` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PALM__1h` |
| IDX:PSGO | PT Palma Serasih Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PSGO__1h` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 3059 | 2 | 50.0 | 0.70 | -0.161 | -0.354 | -0.20 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BEEF__1h` |
| IDX:ASGR | PT Astra Graphia Tbk | 3111 | 4 | 25.0 | 0.64 | -0.405 | -0.756 | -0.50 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASGR__1h` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 3029 | 1 | 0.0 | 0.00 | -0.815 | 0.164 | -0.59 | -0.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JTPE__1h` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 3075 | 0 |  |  |  | -1.127 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AMAR__1h` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 3116 | 1 | 100.0 |  | 0.505 | -0.519 | 0.50 | -0.1 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DAAZ__1h` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 2536 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CBUT__1h` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 3121 | 2 | 0.0 | 0.00 | -1.207 | 0.178 | -1.22 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TBLA__1h` |
| IDX:LPLI | PT Star Pacific Tbk | 2662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LPLI__1h` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 2999 | 0 |  |  |  | -0.661 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KEJU__1h` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 3059 | 2 | 50.0 | 2.95 | 0.338 | -0.194 | 0.60 | -0.9 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KRAS__1h` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 3129 | 7 | 28.6 | 0.68 | -0.106 | -0.201 | -0.83 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WIIM__1h` |
| IDX:FILM | PT.MD Entertainment Tbk | 2896 | 5 | 20.0 | 0.16 | -0.745 | -0.053 | -2.91 | -2.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FILM__1h` |
| IDX:JECX | PT Nitrasanata Dharma | 680 | 0 |  |  |  | 0.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JECX__1h` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 3128 | 6 | 33.3 | 0.44 | -0.346 | 0.008 | -1.61 | -2.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KPIG__1h` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ABDA__1h` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 3129 | 2 | 50.0 | 7.38 | 0.335 | -0.303 | 0.67 | -1.2 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LPKR__1h` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 3111 | 1 | 0.0 | 0.00 | -1.189 | -0.000 | -0.62 | -0.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NOBU__1h` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 3124 | 3 | 66.7 | 5.36 | 0.790 | -0.225 | 1.89 | -0.9 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KEEN__1h` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 3107 | 6 | 66.7 | 0.95 | 0.014 | -0.914 | -0.13 | -2.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PRDA__1h` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2516 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JSPT__1h` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 3121 | 3 | 66.7 | 2.30 | 0.271 | -0.176 | 1.01 | -1.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TOBA__1h` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ROCK__1h` |
| IDX:NIRO | PT City Retail Developments Tbk | 2340 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NIRO__1h` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DAYA__1h` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 3106 | 4 | 50.0 | 1.15 | 0.194 | 0.101 | 0.24 | -1.2 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ISSP__1h` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 3128 | 1 | 100.0 |  | 0.880 | -0.573 | 0.88 | -0.4 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AGRO__1h` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 3067 | 0 |  |  |  | -0.923 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IMAS__1h` |
| IDX:SOCI | PT Soechi Lines Tbk | 3060 | 8 | 37.5 | 0.60 | -0.201 | 0.112 | -1.77 | -2.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SOCI__1h` |
| IDX:MDLA | PT Medela Potentia Tbk | 2588 | 0 |  |  |  | -0.600 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MDLA__1h` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 2896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SAMF__1h` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 2600 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SFAN__1h` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 2195 | 0 |  |  |  | 0.857 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PNGO__1h` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 3119 | 2 | 50.0 | 14.15 | 0.654 | -0.713 | 0.83 | -0.4 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HEXA__1h` |
| IDX:ARII | PT Atlas Resources Tbk | 2902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ARII__1h` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 3108 | 0 |  |  |  | -1.093 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AGRS__1h` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 3040 | 6 | 50.0 | 0.70 | -0.142 | 0.079 | -0.96 | -2.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BWPT__1h` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 3099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TOTO__1h` |
| IDX:UANG | PT Pakuan Tbk | 2784 | 3 | 33.3 | 0.25 | -0.519 | -0.364 | -1.56 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UANG__1h` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2507 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PORT__1h` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2678 | 5 | 40.0 | 0.43 | -0.367 | -1.072 | -1.84 | -2.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IATA__1h` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2301 | 2 | 100.0 |  | 0.564 | 0.820 | 1.13 | 0.0 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MDIA__1h` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2993 | 0 |  |  |  | -1.046 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BNBA__1h` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2582 | 3 | 66.7 | 1.15 | -0.030 | -0.488 | 0.13 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PSKT__1h` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MAPB__1h` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 3116 | 0 |  |  |  | -0.714 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ROTI__1h` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 3075 | 1 | 100.0 |  | 0.891 | 0.303 | 0.89 | -0.4 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INPC__1h` |
| IDX:PNIN | PT Paninvest Tbk | 3077 | 0 |  |  |  | -1.132 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PNIN__1h` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 3134 | 10 | 40.0 | 0.68 | -0.230 | 0.126 | -1.59 | -2.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBYB__1h` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2941 | 1 | 0.0 | 0.00 | -1.074 | 0.431 | -1.07 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CENT__1h` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SDRA__1h` |
| IDX:MGRO | PT Mahkota Group Tbk | 2881 | 3 | 0.0 | 0.00 | -1.102 | -0.739 | -1.41 | -1.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MGRO__1h` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 3102 | 0 |  |  |  | -0.191 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GOLF__1h` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 3120 | 2 | 0.0 | 0.00 | -1.420 | -0.551 | -2.03 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BANK__1h` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 3014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MBAP__1h` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BESS__1h` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 3122 | 2 | 50.0 | 1.16 | -0.141 | 0.179 | 0.06 | -0.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RALS__1h` |
| IDX:NICL | PT PAM Mineral Tbk | 3068 | 7 | 42.9 | 0.76 | -0.210 | 0.161 | -0.69 | -3.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NICL__1h` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 3121 | 5 | 40.0 | 0.45 | -0.222 | -0.433 | -1.40 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WINS__1h` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 3130 | 7 | 42.9 | 0.84 | -0.066 | -0.640 | -0.49 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KIJA__1h` |
| IDX:LINK | PT Link Net Tbk | 2356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LINK__1h` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FISH__1h` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 357 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BLTZ__1h` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SKRN__1h` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 3113 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MCOR__1h` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2548 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ALKA__1h` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-OMRE__1h` |
| IDX:MYOH | PT Samindo Resources Tbk | 2567 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MYOH__1h` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1961 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BCIC__1h` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 3050 | 0 |  |  |  | -0.146 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LPCK__1h` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2991 | 3 | 0.0 | 0.00 | -0.958 | -0.011 | -2.75 | -2.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FPNI__1h` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2556 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BUKK__1h` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2690 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SCCO__1h` |
| IDX:VICO | PT Victoria Investama Tbk | 2882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VICO__1h` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 3122 | 0 |  |  |  | -1.066 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MAHA__1h` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 3049 | 10 | 60.0 | 2.09 | 0.411 | -0.198 | 2.80 | -1.5 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AYAM__1h` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1456 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BRAM__1h` |
| IDX:EURO | PT Estee Gold Feet Tbk | 2827 | 4 | 75.0 | 4.55 | 0.603 | -0.144 | 2.41 | -0.7 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-EURO__1h` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 3097 | 1 | 0.0 | 0.00 | -2.200 | -0.325 | -0.51 | -0.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CPRO__1h` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 2912 | 4 | 0.0 | 0.00 | -1.170 | 0.364 | -2.79 | -2.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MSJA__1h` |
| IDX:BGTG | PT Bank Ganesha Tbk | 3126 | 1 | 0.0 | 0.00 | -1.130 | 0.573 | -0.85 | -0.8 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BGTG__1h` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 3126 | 4 | 0.0 | 0.00 | -0.852 | -0.741 | -3.18 | -3.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-APLN__1h` |
| IDX:KAEF | PT Kimia Farma Tbk | 3055 | 1 | 0.0 | 0.00 | -0.657 | -0.422 | -0.39 | -0.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KAEF__1h` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2832 | 0 |  |  |  | -0.485 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMDM__1h` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2664 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AMAG__1h` |
| IDX:KINO | PT Kino Indonesia Tbk | 2376 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KINO__1h` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 3125 | 3 | 33.3 | 0.76 | -0.261 | -0.016 | -0.26 | -0.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASRI__1h` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 3125 | 0 |  |  |  | 0.147 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IPCC__1h` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 3126 | 6 | 33.3 | 0.79 | -0.335 | -0.060 | -0.48 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASSA__1h` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2462 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BOLT__1h` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 3053 | 1 | 100.0 |  | 0.366 | -0.386 | 0.37 | 0.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PBSA__1h` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 2933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IFII__1h` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DVLA__1h` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KMTR__1h` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 3061 | 0 |  |  |  | -0.282 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BACA__1h` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 2976 | 8 | 50.0 | 1.40 | 0.150 | -0.234 | 0.89 | -1.3 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DGWG__1h` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 3028 | 8 | 25.0 | 0.23 | -0.586 | -0.385 | -4.43 | -5.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TEBE__1h` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LPGI__1h` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 3101 | 2 | 50.0 | 0.62 | -0.205 | -0.247 | -0.42 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JAWA__1h` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 2658 | 2 | 0.0 | 0.00 | -1.131 | -0.271 | -1.72 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CBRE__1h` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 3107 | 0 |  |  |  | 0.066 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DNAR__1h` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 3031 | 0 |  |  |  | 0.076 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MMLP__1h` |
| IDX:BMHS | PT Bundamedik Tbk | 3081 | 0 |  |  |  | -0.086 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BMHS__1h` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PSSI__1h` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 2938 | 7 | 71.4 | 2.08 | 0.246 | 0.269 | 1.72 | -1.1 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DOOH__1h` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 3112 | 5 | 40.0 | 0.66 | -0.217 |  | -0.86 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BLES__1h` |
| IDX:BISI | PT BISI International Tbk | 3049 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BISI__1h` |
| IDX:VISI | PT Satu Visi Putra Tbk | 3000 | 2 | 50.0 | 1.27 | 0.009 | 0.140 | 0.19 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VISI__1h` |
| IDX:MTMH | PT Murni Sadar Tbk | 2443 | 0 |  |  |  | 0.004 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MTMH__1h` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CTBN__1h` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 3107 | 0 |  |  |  | -1.251 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SPTO__1h` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2614 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INDR__1h` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PMJS__1h` |
| IDX:NICK | PT Charnic Capital Tbk | 1941 | 0 |  |  |  | -1.079 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NICK__1h` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 3070 | 0 |  |  |  | -0.226 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UCID__1h` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 3012 | 8 | 75.0 | 2.35 | 0.597 | 0.316 | 2.18 | -1.1 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MMIX__1h` |
| IDX:IFSH | PT Ifishdeco Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IFSH__1h` |
| IDX:MERK | PT Merck Tbk | 2593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MERK__1h` |
| IDX:VOKS | PT Voksel Electric Tbk | 2866 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VOKS__1h` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 3113 | 1 | 0.0 | 0.00 | -1.000 | -0.006 | -0.75 | -0.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IMJS__1h` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 3124 | 6 | 33.3 | 0.60 | -0.506 | -0.487 | -1.10 | -2.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ERAL__1h` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 2987 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SUNI__1h` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 3127 | 1 | 0.0 | 0.00 | -0.897 | -0.105 | -0.52 | -0.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KKGI__1h` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 3089 | 0 |  |  |  | 0.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BKSW__1h` |
| IDX:KETR | PT Ketrosden Triasmitra | 3057 | 7 | 28.6 | 0.43 | -0.377 | -0.119 | -2.36 | -2.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KETR__1h` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 3025 | 11 | 27.3 | 0.27 | -0.557 | -0.212 | -5.38 | -7.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HUMI__1h` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 3098 | 1 | 0.0 | 0.00 | -0.755 | -0.433 | -0.75 | -0.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NICE__1h` |
| IDX:PYFA | PT Pyridam Farma Tbk | 3048 | 4 | 100.0 |  | 0.862 | 0.147 | 3.22 | -0.6 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PYFA__1h` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2808 | 8 | 25.0 | 0.27 | -0.578 | 0.419 | -4.14 | -4.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MINA__1h` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2719 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SONA__1h` |
| IDX:INDS | PT Indospring Tbk | 2955 | 0 |  |  |  | -1.083 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INDS__1h` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FMII__1h` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CSAP__1h` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2298 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BHIT__1h` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AMFG__1h` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2299 | 2 | 50.0 | 0.26 | -0.532 | 0.907 | -1.07 | -1.4 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BEKS__1h` |
| IDX:TRST | PT Trias Sentosa Tbk | 1904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TRST__1h` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 3008 | 0 |  |  |  | -0.146 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PNBS__1h` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2959 | 1 | 0.0 | 0.00 | -1.132 |  | -0.83 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DWGL__1h` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2749 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DLTA__1h` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 2644 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AGAR__1h` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 2949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MKTR__1h` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2975 | 4 | 50.0 | 0.78 | -0.188 | 0.057 | -0.40 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FAST__1h` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 2981 | 0 |  |  |  | -0.884 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CSRA__1h` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 2868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DEPO__1h` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RONY__1h` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 3122 | 0 |  |  |  | -1.200 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CFIN__1h` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 3104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IPCM__1h` |
| IDX:BVIC | PT Bank Victoria International Tbk | 3109 | 0 |  |  |  | -0.766 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BVIC__1h` |
| IDX:ACST | PT Acset Indonusa Tbk | 2649 | 0 |  |  |  | -0.366 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ACST__1h` |
| IDX:NEST | PT Esta Indonesia Tbk | 3108 | 5 | 40.0 | 0.51 | -0.451 | 0.303 | -0.91 | -2.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NEST__1h` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KBLI__1h` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-POLI__1h` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 3067 | 0 |  |  |  | -0.424 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CARS__1h` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2639 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CEKA__1h` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2214 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-STAR__1h` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HERO__1h` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 3123 | 1 | 0.0 | 0.00 | -1.076 | -0.874 | -1.08 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JKON__1h` |
| IDX:LTLS | PT Lautan Luas Tbk | 2655 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LTLS__1h` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 3126 | 3 | 66.7 | 6.69 | 0.773 | -0.324 | 1.52 | -0.7 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MAIN__1h` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 3127 | 2 | 0.0 | 0.00 | -1.135 | -0.195 | -1.63 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMBR__1h` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 3084 | 3 | 66.7 | 1.06 | 0.024 | 1.581 | 0.06 | -1.1 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PTSN__1h` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 2566 | 2 | 50.0 | 0.93 | -0.020 | -0.445 | -0.04 | -0.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASLI__1h` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 2484 | 3 | 66.7 | 1.64 | 0.236 | -0.470 | 0.69 | -1.1 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IRSX__1h` |
| IDX:DATA | PT Remala Abadi Tbk | 2995 | 3 | 0.0 | 0.00 | -1.131 | 0.920 | -2.52 | -2.5 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DATA__1h` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 2665 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TRGU__1h` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SIPD__1h` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 2960 | 4 | 0.0 | 0.00 | -1.172 | 0.560 | -3.07 | -3.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NETV__1h` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2615 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NFCX__1h` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2873 | 2 | 100.0 |  | 0.889 | -0.206 | 1.78 | -0.5 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GSMF__1h` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ATIC__1h` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MLIA__1h` |
| IDX:PANS | PT Panin Sekuritas Tbk | 3055 | 1 | 0.0 | 0.00 | -0.962 |  | -0.25 | -0.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PANS__1h` |
| IDX:DILD | PT Intiland Development Tbk | 3126 | 1 | 100.0 |  | 0.477 | -0.496 | 0.22 | -0.3 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DILD__1h` |
| IDX:GTSI | PT GTS Internasional Tbk | 2731 | 6 | 50.0 | 0.75 | -0.148 | 0.002 | -0.68 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GTSI__1h` |
| IDX:RANS | PT Rans Entertainmen Indonesia Tbk | 659 | 2 | 0.0 | 0.00 | -1.050 |  | -2.03 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RANS__1h` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 1927 | 1 | 0.0 | 0.00 | -1.097 |  | -1.09 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BKDP__1h` |
| IDX:SKLT | PT Sekar Laut Tbk | 2883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SKLT__1h` |
| IDX:BMTR | PT Global Mediacom Tbk | 3129 | 5 | 40.0 | 0.79 | -0.122 | -0.036 | -0.45 | -2.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BMTR__1h` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 2217 | 0 |  |  |  | 1.220 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BLOG__1h` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 3094 | 7 | 42.9 | 0.75 | -0.148 | 0.205 | -0.74 | -1.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-OASA__1h` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 2774 | 5 | 80.0 | 3.65 | 0.381 | 0.705 | 1.91 | -0.8 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-COCO__1h` |
| IDX:ARTA | PT Arthavest Tbk | 1883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ARTA__1h` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 2192 | 0 |  |  |  | -0.108 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PSAT__1h` |
| IDX:EKAD | PT Ekadharma International Tbk | 2977 | 1 | 0.0 | 0.00 | -1.092 |  | -1.09 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-EKAD__1h` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2957 | 10 | 40.0 | 0.66 | -0.102 | 0.311 | -1.77 | -3.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NRCA__1h` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 3058 | 1 | 0.0 | 0.00 | -0.825 | -1.089 | -0.83 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BABP__1h` |
| IDX:TPMA | PT Trans Power Marine Tbk | 3125 | 1 | 0.0 | 0.00 | -1.189 | -0.935 | -0.62 | -0.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TPMA__1h` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2870 | 1 | 0.0 | 0.00 | -1.123 |  | -0.88 | -0.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GWSA__1h` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TIFA__1h` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1662 | 1 | 0.0 | 0.00 | -1.090 |  | -1.09 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SQMI__1h` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1862 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TCID__1h` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2989 | 0 |  |  |  | 0.232 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ITMA__1h` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 3128 | 6 | 33.3 | 0.51 | -0.348 | -0.365 | -1.45 | -3.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MNCN__1h` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 3130 | 5 | 40.0 | 0.54 | -0.277 | -0.024 | -1.17 | -3.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BEST__1h` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 930 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RSGK__1h` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 3116 | 0 |  |  |  | -0.952 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WOOD__1h` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2845 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WOMF__1h` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 2711 | 0 |  |  |  | -1.100 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MINE__1h` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 3031 | 0 |  |  |  | -1.165 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PDPP__1h` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 2832 | 2 | 50.0 | 0.49 | -0.252 | 0.156 | -0.51 | -1.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-STRK__1h` |
| IDX:BBLD | PT Buana Finance Tbk | 1889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBLD__1h` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2720 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BUDI__1h` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 2918 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BUAH__1h` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 3128 | 0 |  |  |  | -0.806 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DOID__1h` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 2965 | 8 | 87.5 | 4.53 | 0.538 | 0.395 | 3.94 | -1.1 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TRIN__1h` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 3006 | 2 | 0.0 | 0.00 | -0.828 | 0.536 | -1.65 | -1.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GRIA__1h` |
| IDX:PTPW | PT Pratama Widya Tbk | 1446 | 0 |  |  |  | -1.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PTPW__1h` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LFLO__1h` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 3098 | 0 |  |  |  | -0.928 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DMMX__1h` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 3095 | 0 |  |  |  | 0.165 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BSBK__1h` |
| IDX:TALF | PT Tunas Alfin Tbk | 2575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TALF__1h` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 960 | 0 |  |  |  | 1.821 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PPRO__1h` |
| IDX:MLPL | PT Multipolar Tbk | 3122 | 4 | 50.0 | 1.56 | 0.116 | 0.206 | 0.56 | -1.6 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MLPL__1h` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 3090 | 0 |  |  |  | 0.652 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RAAM__1h` |
| IDX:HGII | PT Hero Global Investment Tbk | 2965 | 0 |  |  |  | 0.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HGII__1h` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 3074 | 1 | 0.0 | 0.00 | -1.125 | -0.685 | -0.87 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DGIK__1h` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2441 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GHON__1h` |
| IDX:BACH | PT Bach Multi Global Tbk. | 673 | 1 | 0.0 | 0.00 | -0.711 |  | -0.71 | -0.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BACH__1h` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1865 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RELI__1h` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2796 | 1 | 0.0 | 0.00 | -1.517 | -0.786 | -1.15 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MPPA__1h` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 3110 | 0 |  |  |  | -1.372 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AXIO__1h` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2294 | 4 | 75.0 | 2.27 | 0.934 | 4.201 | 1.70 | -1.4 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ELTY__1h` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TAMU__1h` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 2841 | 2 | 100.0 |  | 0.576 | -0.174 | 1.14 | -0.1 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BLUE__1h` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2320 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MGNA__1h` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 2993 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BOLA__1h` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 3037 | 0 |  |  |  | -0.073 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BCAP__1h` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2841 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SKBM__1h` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GDST__1h` |
| IDX:GULA | PT Aman Agrindo Tbk | 3102 | 9 | 22.2 | 0.27 | -0.567 | 0.181 | -3.92 | -4.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GULA__1h` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2540 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TBMS__1h` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 3113 | 1 | 0.0 | 0.00 | -1.084 | 1.130 | -1.08 | -1.1 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CAMP__1h` |
| IDX:SPMA | PT Suparma Tbk | 3009 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SPMA__1h` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 2252 | 0 |  |  |  | -1.118 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PGJO__1h` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2453 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RANC__1h` |
| IDX:MITI | PT Mitra Investindo Tbk | 3076 | 3 | 0.0 | 0.00 | -0.888 | -1.052 | -2.52 | -2.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MITI__1h` |
| IDX:FUTR | PT Futura Energi Global Tbk | 2949 | 3 | 0.0 | 0.00 | -1.082 | 0.939 | -3.18 | -3.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FUTR__1h` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 2794 | 0 |  |  |  | -1.112 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KSIX__1h` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 3095 | 0 |  |  |  | -1.080 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JIHD__1h` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2238 | 1 | 0.0 | 0.00 | -1.052 | -1.709 | -1.05 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BLTA__1h` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2117 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GMTD__1h` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2988 | 5 | 40.0 | 0.83 | -0.215 | -0.046 | -0.37 | -1.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MOLI__1h` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2969 | 0 |  |  |  | -1.076 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ADMG__1h` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 2906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AMOR__1h` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 2292 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IPTV__1h` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 2997 | 0 |  |  |  | 0.311 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AMAN__1h` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KDSI__1h` |
| IDX:EMMI | PT Esa Medika Mandiri Tbk | 673 | 0 |  |  |  | -1.072 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-EMMI__1h` |
| IDX:PPRE | PT PP Presisi Tbk | 3101 | 8 | 37.5 | 0.47 | -0.335 | 0.531 | -2.60 | -4.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PPRE__1h` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MTWI__1h` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 2587 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-URBN__1h` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2457 | 7 | 57.1 | 0.80 | -0.080 | 2.119 | -0.44 | -1.3 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JGLE__1h` |
| IDX:BRNA | PT Berlina Tbk | 1992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BRNA__1h` |
| IDX:GZCO | PT Gozco Plantations Tbk | 3129 | 4 | 75.0 | 1.92 | 0.399 | 0.370 | 1.01 | -1.1 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GZCO__1h` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2675 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IPOL__1h` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2838 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PJAA__1h` |
| IDX:KOTA | PT DMS Propertindo Tbk | 2558 | 5 | 80.0 | 2.12 | 0.244 | -0.299 | 1.21 | -1.5 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KOTA__1h` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 924 | 1 | 100.0 |  | 0.410 |  | 0.41 | 0.0 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WMPP__1h` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 2473 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SOTS__1h` |
| IDX:CITY | PT Natura City Developments Tbk | 3040 | 0 |  |  |  | 0.088 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CITY__1h` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 3060 | 10 | 80.0 | 3.78 | 0.709 | 0.383 | 5.29 | -1.8 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RSCH__1h` |
| IDX:MPXL | PT MPX Logistics International Tbk | 3101 | 2 | 0.0 | 0.00 | -1.404 | 0.438 | -2.79 | -3.1 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MPXL__1h` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2438 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SHID__1h` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1813 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SOSS__1h` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2366 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BPFI__1h` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 3119 | 3 | 0.0 | 0.00 | -0.900 | -0.050 | -1.27 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INDO__1h` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2647 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IKBI__1h` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 2633 | 2 | 100.0 |  | 0.798 |  | 1.43 | -0.0 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KING__1h` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 3119 | 1 | 0.0 | 0.00 | -0.097 | -0.221 | -0.10 | -0.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASLC__1h` |
| IDX:ASPR | PT Asia Pramulia Tbk | 2177 | 3 | 66.7 | 15.04 | 0.812 | -0.110 | 1.68 | -0.8 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASPR__1h` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 2834 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CBPE__1h` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 3007 | 0 |  |  |  | 0.457 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IBOS__1h` |
| IDX:ZONE | PT Mega Perintis Tbk | 2379 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ZONE__1h` |
| IDX:PEVE | PT. Penta Valent Tbk | 2945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PEVE__1h` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 3073 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IRRA__1h` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2918 | 5 | 20.0 | 0.28 | -0.450 | 0.036 | -1.83 | -2.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BELL__1h` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 3121 | 0 |  |  |  | -0.201 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WTON__1h` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 3099 | 4 | 50.0 | 0.89 | -0.048 | -0.971 | -0.22 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VERN__1h` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 2397 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ATAP__1h` |
| IDX:SAFE | PT Steady Safe Tbk | 2877 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SAFE__1h` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HDFA__1h` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 2990 | 0 |  |  |  | -0.329 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GUNA__1h` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 3123 | 3 | 33.3 | 0.50 | -0.428 | -0.042 | -0.89 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMGA__1h` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 2143 | 1 | 100.0 |  | 0.453 | -0.388 | 0.45 | 0.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WMUU__1h` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 3118 | 5 | 80.0 | 5.93 | 0.799 | -0.573 | 3.00 | -0.8 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-APEX__1h` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 3014 | 0 |  |  |  | 0.155 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AREA__1h` |
| IDX:PBRX | PT Pan Brothers Tbk | 1836 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PBRX__1h` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KONI__1h` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 3113 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LABS__1h` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PTSP__1h` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2811 | 2 | 100.0 |  | 0.734 | -0.024 | 1.47 | -0.2 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SRSN__1h` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2296 | 4 | 25.0 | 0.10 | -0.759 | 0.230 | -2.99 | -3.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BTEK__1h` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 3131 | 7 | 57.1 | 1.24 | 0.016 | -0.409 | 0.66 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BDKR__1h` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 3130 | 7 | 28.6 | 0.23 | -0.594 | 0.277 | -2.99 | -4.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DEWI__1h` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 2807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASPI__1h` |
| IDX:AWAN | PT Era Digital Media Tbk | 3076 | 2 | 0.0 | 0.00 | -1.168 | -0.126 | -1.36 | -1.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AWAN__1h` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2720 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JECC__1h` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 3012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CLPI__1h` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 2972 | 1 | 0.0 | 0.00 | -1.054 | -0.120 | -1.05 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SWID__1h` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 3031 | 0 |  |  |  | -0.051 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BAJA__1h` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 3049 | 0 |  |  |  | -1.082 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GTRA__1h` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 3124 | 8 | 62.5 | 1.15 | 0.142 | -0.693 | 0.57 | -2.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UNIQ__1h` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 3084 | 0 |  |  |  | 0.402 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PZZA__1h` |
| IDX:BABY | PT Multitrend Indo Tbk | 3038 | 1 | 0.0 | 0.00 | -1.072 | 0.202 | -1.07 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BABY__1h` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2553 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GTBO__1h` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1709 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-YPAS__1h` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 2225 | 1 | 0.0 | 0.00 | -0.466 | -0.295 | -0.47 | -0.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PMUI__1h` |
| IDX:WIRG | PT WIR ASIA Tbk | 3132 | 5 | 40.0 | 0.66 | -0.149 | -0.306 | -0.87 | -2.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WIRG__1h` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 2780 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMKL__1h` |
| IDX:SEMA | PT Semacom Integrated Tbk | 3025 | 1 | 100.0 |  | 0.726 |  | 0.73 | 0.0 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SEMA__1h` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 3068 | 0 |  |  |  | -0.074 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LIVE__1h` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MDKI__1h` |
| IDX:RODA | PT Pikko Land Development Tbk | 2318 | 3 | 33.3 | 0.27 | -0.517 | 0.382 | -1.55 | -2.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RODA__1h` |
| IDX:TRIS | PT Trisula International Tbk | 2872 | 0 |  |  |  | -0.105 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TRIS__1h` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2233 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BIPP__1h` |
| IDX:PRIM | PT Royal Prima Tbk | 3104 | 1 | 100.0 |  | 0.883 | -1.087 | 0.58 | -0.4 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PRIM__1h` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2166 | 1 | 100.0 |  | 0.477 |  | 0.48 | -0.0 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VIVA__1h` |
| IDX:GLVA | PT Galva Technologies Tbk | 2447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GLVA__1h` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 2685 | 3 | 66.7 | 1.00 | 0.001 | 0.705 | -0.00 | -1.4 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FOLK__1h` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 3076 | 6 | 33.3 | 0.62 | -0.233 | -1.034 | -1.06 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PEGE__1h` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 3124 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CHIP__1h` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2071 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GDYR__1h` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 2220 | 0 |  |  |  | 0.307 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CHEK__1h` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 2920 | 1 | 0.0 | 0.00 | -1.102 | -1.063 | -1.05 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IDEA__1h` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IDPR__1h` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2579 | 4 | 50.0 | 0.55 | -0.269 | 0.414 | -0.89 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PADI__1h` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 1199 | 1 | 100.0 |  | 0.778 |  | 0.78 | 0.0 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AKKU__1h` |
| IDX:MDLN | PT Modernland Realty Tbk | 2992 | 0 |  |  |  | -0.582 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MDLN__1h` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 2831 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KMDS__1h` |
| IDX:BAYU | PT Bayu Buana Tbk | 2876 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BAYU__1h` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 3102 | 0 |  |  |  | -0.420 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HAIS__1h` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HYGN__1h` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 3120 | 1 | 0.0 | 0.00 | -1.100 | -0.533 | -1.07 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UNTD__1h` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 3042 | 3 | 33.3 | 0.42 | -0.382 | 0.333 | -1.20 | -1.2 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LEAD__1h` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 2634 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CRAB__1h` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2979 | 0 |  |  |  | -0.161 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PANR__1h` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 3054 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NELY__1h` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 3033 | 0 |  |  |  | 0.246 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DGNS__1h` |
| IDX:SULI | PT SLJ Global Tbk | 3052 | 0 |  |  |  | -0.266 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SULI__1h` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 3127 | 3 | 33.3 | 0.37 | -0.447 | -0.040 | -1.35 | -2.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ELIT__1h` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 3052 | 0 |  |  |  | -0.332 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SURI__1h` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2739 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SSTM__1h` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 2906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CASH__1h` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2658 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VRNA__1h` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2816 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KBLM__1h` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 3124 | 3 | 33.3 | 0.54 | -0.512 | 0.084 | -0.67 | -0.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GPRA__1h` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 2691 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SCNP__1h` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2218 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TARA__1h` |
| IDX:EAST | PT Eastparc Hotel Tbk | 3111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-EAST__1h` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2739 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DART__1h` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 3102 | 1 | 0.0 | 0.00 | -0.554 | 0.260 | -0.51 | -0.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MUTU__1h` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 3127 | 1 | 0.0 | 0.00 | -0.172 | -0.500 | -0.12 | -0.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AISA__1h` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 2801 | 5 | 100.0 |  | 0.821 | -0.069 | 3.93 | -0.3 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FUJI__1h` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 3111 | 1 | 0.0 | 0.00 | -1.170 | 0.477 | -0.67 | -0.7 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NIKL__1h` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 2663 | 0 |  |  |  | -0.814 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FITT__1h` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 2768 | 8 | 37.5 | 0.43 | -0.311 | 0.147 | -2.51 | -4.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KOCI__1h` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 2869 | 2 | 50.0 | 0.91 | -0.036 | 0.729 | -0.08 | -0.8 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBSS__1h` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2581 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RIGS__1h` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 2798 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TYRE__1h` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2438 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AKPI__1h` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 2580 | 2 | 100.0 |  | 0.546 | 0.586 | 1.09 | -0.5 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ZATA__1h` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HRME__1h` |
| IDX:BOAT | PT Newport Marine Services TBK | 3120 | 0 |  |  |  | 0.052 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BOAT__1h` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 3117 | 0 |  |  |  | -0.616 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MHKI__1h` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 2927 | 4 | 50.0 | 0.57 | -0.217 |  | -0.88 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HBAT__1h` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2642 | 4 | 75.0 | 2.16 | 0.407 | -0.073 | 1.16 | -1.0 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DPUM__1h` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TGUK__1h` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2239 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-APLI__1h` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 2662 | 5 | 100.0 |  | 0.789 |  | 3.99 | -0.3 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UDNG__1h` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 3115 | 3 | 33.3 | 0.68 | -0.257 | -0.055 | -0.42 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BSML__1h` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 2998 | 1 | 0.0 | 0.00 | -1.043 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CCSI__1h` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 2734 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ENAK__1h` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 3048 | 6 | 50.0 | 0.83 | -0.115 | 0.299 | -0.54 | -3.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AHAP__1h` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 2597 | 7 | 71.4 | 1.64 | 0.189 | 0.538 | 1.31 | -1.5 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HOPE__1h` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 3098 | 7 | 71.4 | 1.78 | 0.265 | -0.160 | 1.36 | -1.8 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UVCR__1h` |
| IDX:KOKA | PT Koka Indonesia Tbk | 2918 | 2 | 50.0 | 0.74 | -0.295 | -0.229 | -0.20 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KOKA__1h` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 3022 | 2 | 50.0 | 0.85 | -0.076 | -0.340 | -0.16 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BBRM__1h` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 3089 | 4 | 0.0 | 0.00 | -1.030 | -0.514 | -3.78 | -3.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KOBX__1h` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 2938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-UFOE__1h` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 2863 | 0 |  |  |  | 4.383 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ESTA__1h` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 2036 | 2 | 50.0 | 0.30 | -0.361 |  | -0.73 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TRUE__1h` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2707 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GOLD__1h` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2221 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NASA__1h` |
| IDX:HALO | PT Haloni Jane Tbk | 3027 | 0 |  |  |  | -0.479 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HALO__1h` |
| IDX:POLA | PT Pool Advista Finance Tbk | 2404 | 1 | 100.0 |  | 0.582 |  | 0.58 | -0.5 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-POLA__1h` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2569 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BMSR__1h` |
| IDX:CRSN | PT Carsurin Tbk | 2997 | 0 |  |  |  | 0.832 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CRSN__1h` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 3127 | 0 |  |  |  | -0.515 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HOKI__1h` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 3116 | 4 | 50.0 | 0.68 | -0.205 | -0.347 | -0.64 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MSKY__1h` |
| IDX:DYAN | PT Dyandra Media International Tbk | 3095 | 1 | 0.0 | 0.00 | -0.822 |  | -0.82 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DYAN__1h` |
| IDX:VAST | PT Vastland Indonesia Tbk | 3047 | 2 | 50.0 | 0.92 | 0.034 | 0.567 | -0.08 | -1.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VAST__1h` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 3008 | 5 | 40.0 | 0.66 | -0.154 | -1.251 | -0.79 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMLE__1h` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 2991 | 1 | 100.0 |  | 0.551 | 0.458 | 0.55 | -0.6 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INOV__1h` |
| IDX:WINE | PT HATTEN BALI Tbk | 2998 | 0 |  |  |  | 0.601 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WINE__1h` |
| IDX:PADA | PT Personel Alih Daya Tbk | 2600 | 8 | 50.0 | 0.61 | -0.212 | 0.459 | -1.70 | -3.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PADA__1h` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 3096 | 1 | 0.0 | 0.00 | -1.100 | 0.284 | -1.06 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WEGE__1h` |
| IDX:PIPA | PT Oxala Energy International Tbk | 2693 | 5 | 0.0 | 0.00 | -1.039 | 0.122 | -4.83 | -4.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PIPA__1h` |
| IDX:BATR | PT Benteng Api Technic Tbk | 3077 | 0 |  |  |  | -0.213 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BATR__1h` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 2968 | 5 | 20.0 | 0.23 | -0.563 | 0.008 | -2.52 | -3.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RMKO__1h` |
| IDX:MICE | PT Multi Indocitra Tbk | 2105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MICE__1h` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 3117 | 0 |  |  |  | -0.085 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KLAS__1h` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 3002 | 2 | 50.0 | 0.79 | -0.136 | -0.518 | -0.22 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TOSK__1h` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 3001 | 1 | 100.0 |  | 0.611 | -0.410 | 0.61 | 0.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SOFA__1h` |
| IDX:ANDI | PT Andira Agro, Tbk | 2295 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ANDI__1h` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2616 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TRUS__1h` |
| IDX:SATU | PT Kota Satu Properti Tbk | 2906 | 0 |  |  |  | 0.081 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SATU__1h` |
| IDX:JELI | PT Niramas Utama Tbk. | 680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JELI__1h` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 2558 | 4 | 50.0 | 0.96 | -0.010 | 0.736 | -0.05 | -1.2 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KDTN__1h` |
| IDX:PTPS | PT Pulau Subur Tbk | 3122 | 0 |  |  |  | -0.811 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PTPS__1h` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2307 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASRM__1h` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 3117 | 6 | 100.0 |  | 0.681 | -0.810 | 4.15 | -0.5 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MPIX__1h` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 2973 | 3 | 33.3 | 0.27 | -0.544 | 0.142 | -1.47 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NAYZ__1h` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 3028 | 2 | 100.0 |  | 0.422 | 0.879 | 0.84 | -0.9 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TMPO__1h` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CSIS__1h` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SDPC__1h` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 2989 | 2 | 50.0 | 0.79 | -0.264 | 0.127 | -0.16 | -0.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NZIA__1h` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 2567 | 6 | 50.0 | 0.87 | -0.042 | -0.156 | -0.37 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MEJA__1h` |
| IDX:HOMI | PT Grand House Mulia Tbk | 2836 | 0 |  |  |  | 0.338 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HOMI__1h` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 3121 | 1 | 0.0 | 0.00 | -1.087 | -0.478 | -1.09 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-OKAS__1h` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2395 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PNSE__1h` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 1887 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BTON__1h` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2285 | 0 |  |  |  | 1.149 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IKAI__1h` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2425 | 3 | 33.3 | 0.27 | -0.420 | 0.082 | -1.26 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ESTI__1h` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2295 | 1 | 100.0 |  | 0.346 |  | 0.35 | 0.0 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KREN__1h` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 3087 | 2 | 0.0 | 0.00 | -0.773 | -0.312 | -1.42 | -1.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DOSS__1h` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 2896 | 3 | 33.3 | 0.63 | -0.176 | -0.863 | -0.53 | -1.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JATI__1h` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 2309 | 2 | 100.0 |  | 0.620 | -0.738 | 1.24 | 0.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CSMI__1h` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 3061 | 5 | 60.0 | 1.44 | 0.127 | 0.276 | 0.59 | -1.3 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TRON__1h` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2618 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AMIN__1h` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 2962 | 0 |  |  |  | -0.255 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-YOII__1h` |
| IDX:BINO | PT Perma Plasindo Tbk | 2986 | 0 |  |  |  | -1.134 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BINO__1h` |
| IDX:PEHA | PT Phapros Tbk | 2840 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PEHA__1h` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 3123 | 4 | 25.0 | 0.27 | -0.557 | 0.024 | -2.33 | -2.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PART__1h` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 2951 | 0 |  |  |  | 0.372 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SOLA__1h` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 2399 | 3 | 100.0 |  | 0.637 | 0.077 | 1.84 | -0.1 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DKHH__1h` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 1719 | 0 |  |  |  | -0.187 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PJHB__1h` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 3115 | 0 |  |  |  | 0.098 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NAIK__1h` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 3106 | 0 |  |  |  | -0.314 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HAJJ__1h` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 2994 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TFAS__1h` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 3121 | 2 | 0.0 | 0.00 | -1.077 | -0.402 | -2.14 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VTNY__1h` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 3094 | 0 |  |  |  | -0.033 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RELF__1h` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 3125 | 1 | 100.0 |  | 0.520 | -0.810 | 0.52 | -0.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IOTF__1h` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 3122 | 1 | 100.0 |  | 0.722 | 0.091 | 0.72 | -0.7 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CGAS__1h` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2918 | 1 | 100.0 |  | 0.611 |  | 0.61 | -0.4 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BPTR__1h` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 2293 | 0 |  |  |  | -2.508 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KBAG__1h` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 2517 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IKPM__1h` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2438 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASJT__1h` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 2760 | 2 | 50.0 | 0.36 | -0.346 | -0.272 | -0.70 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-REAL__1h` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 2974 | 4 | 50.0 | 0.95 | -0.096 | 0.070 | -0.08 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BAIK__1h` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 3047 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SAPX__1h` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LPIN__1h` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 3046 | 0 |  |  |  | -0.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WAPO__1h` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PDES__1h` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2206 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-APII__1h` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 2962 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BOBA__1h` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 3038 | 1 | 0.0 | 0.00 | -0.067 | 0.240 | -0.07 | -0.8 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BEER__1h` |
| IDX:MANG | PT Manggung Polahraya Tbk | 3114 | 0 |  |  |  | 0.373 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MANG__1h` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2164 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASMI__1h` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2704 | 0 |  |  |  | -0.670 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AIMS__1h` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 2954 | 3 | 33.3 | 0.27 | -0.515 |  | -1.55 | -2.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WGSH__1h` |
| IDX:PRDL | PT Prodia Diagnostic Line Tbk | 666 | 3 | 66.7 | 3.84 | 0.373 | -1.083 | 1.12 | -0.7 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PRDL__1h` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 3052 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AKSI__1h` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2327 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASDM__1h` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 2724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CAKK__1h` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 3083 | 2 | 0.0 | 0.00 | -0.618 | -1.138 | -0.96 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-EMDE__1h` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 2288 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PURA__1h` |
| IDX:CINT | PT Chitose Internasional Tbk | 2977 | 0 |  |  |  | -1.124 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CINT__1h` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 2676 | 1 | 0.0 | 0.00 | -1.107 | -0.194 | -1.00 | -1.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASHA__1h` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 2840 | 1 | 100.0 |  | 0.407 | -1.077 | 0.41 | -0.4 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MAXI__1h` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1163 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RDTX__1h` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 2167 | 3 | 33.3 | 0.09 | -0.651 |  | -1.94 | -2.9 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TAMA__1h` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 2380 | 1 | 100.0 |  | 0.796 | 0.192 | 0.80 | -0.3 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NTBK__1h` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 3049 | 0 |  |  |  | -1.131 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MCAS__1h` |
| IDX:VINS | PT Victoria Insurance Tbk | 2712 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-VINS__1h` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 2939 | 0 |  |  |  | 0.127 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-OBAT__1h` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2972 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HELI__1h` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2618 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INCI__1h` |
| IDX:ERTX | PT Eratex Djaja Tbk | 3094 | 0 |  |  |  | 0.227 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ERTX__1h` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 3124 | 1 | 0.0 | 0.00 | -0.373 | -0.067 | -0.37 | -0.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ACRO__1h` |
| IDX:LAPD | PT Leyand International Tbk | 2572 | 7 | 42.9 | 0.55 | -0.264 | -0.564 | -1.86 | -3.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LAPD__1h` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 3068 | 0 |  |  |  | 0.623 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ECII__1h` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2924 | 0 |  |  |  | 0.603 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MRAT__1h` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 3051 | 0 |  |  |  | -0.463 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ZYRX__1h` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 3009 | 0 |  |  |  | 0.119 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ITIC__1h` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 2287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SAGE__1h` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 2723 | 2 | 50.0 | 0.48 | -0.278 | -0.931 | -0.56 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NPGF__1h` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 2789 | 1 | 100.0 |  | 0.481 | 0.588 | 0.48 | -0.0 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AYLS__1h` |
| IDX:KBLV | PT First Media Tbk | 2697 | 6 | 16.7 | 0.18 | -0.565 | -0.591 | -3.36 | -3.5 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KBLV__1h` |
| IDX:TRJA | PT Transkon Jaya Tbk | 2952 | 0 |  |  |  | -1.111 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TRJA__1h` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 3030 | 0 |  |  |  | 1.426 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LPPS__1h` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 2439 | 2 | 100.0 |  | 0.476 |  | 0.95 | -0.7 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-EPAC__1h` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 2953 | 1 | 100.0 |  | 0.660 | -0.132 | 0.66 | -0.2 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SLIS__1h` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ASBI__1h` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 3118 | 0 |  |  |  | -0.514 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FWCT__1h` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 2992 | 2 | 0.0 | 0.00 | -1.093 |  | -1.98 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GRPM__1h` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 2692 | 0 |  |  |  | -1.090 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DADA__1h` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 3036 | 2 | 50.0 | 1.04 | -0.245 | -1.063 | 0.03 | -0.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PSDN__1h` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 3015 | 0 |  |  |  | 0.896 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RUIS__1h` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 3124 | 2 | 0.0 | 0.00 | -0.969 | 0.653 | -1.93 | -2.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DIVA__1h` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 3063 | 2 | 0.0 | 0.00 | -1.109 | 0.003 | -1.99 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DSFI__1h` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 3009 | 2 | 100.0 |  | 1.021 | 0.458 | 1.77 | -0.2 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GPSO__1h` |
| IDX:INTD | PT Inter Delta Tbk | 2710 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INTD__1h` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 3106 | 1 | 100.0 |  | 0.689 | 0.043 | 0.49 | -0.4 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WEHA__1h` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 3051 | 0 |  |  |  | 0.758 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ATLA__1h` |
| IDX:LION | PT Lion Metal Works Tbk | 2803 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LION__1h` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2892 | 0 |  |  |  | 0.945 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LMPI__1h` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 2369 | 0 |  |  |  | -1.062 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NINE__1h` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2549 | 0 |  |  |  | -0.419 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PUDP__1h` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 2679 | 2 | 100.0 |  | 0.579 |  | 1.16 | -0.4 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LUCY__1h` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 3050 | 4 | 75.0 | 2.09 | 0.302 | -0.576 | 1.20 | -1.8 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FIRE__1h` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 2836 | 0 |  |  |  | 0.595 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KLIN__1h` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 3082 | 1 | 0.0 | 0.00 | -0.714 | -0.166 | -0.71 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PAMG__1h` |
| IDX:TIRA | PT Tira Austenite Tbk | 2693 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TIRA__1h` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 2692 | 4 | 50.0 | 1.00 | -0.009 | -0.120 | -0.00 | -1.2 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KAQI__1h` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2509 | 4 | 50.0 | 0.87 | -0.053 | 0.250 | -0.23 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SDMU__1h` |
| IDX:PTMP | PT Mitra Pack Tbk | 3125 | 2 | 0.0 | 0.00 | -0.763 | -0.438 | -1.48 | -1.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PTMP__1h` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2938 | 0 |  |  |  | -1.261 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KOPI__1h` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 2290 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BAUT__1h` |
| IDX:OBMD | PT OBM Drilchem Tbk | 3016 | 0 |  |  |  | -0.448 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-OBMD__1h` |
| IDX:PTIS | PT Indo Straits Tbk | 2756 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PTIS__1h` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 3114 | 0 |  |  |  | -0.562 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NASI__1h` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2538 | 1 | 0.0 | 0.00 | -0.764 |  | -0.76 | -0.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LAND__1h` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 2538 | 4 | 75.0 | 2.21 | 0.337 | -0.557 | 1.33 | -1.1 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-YELO__1h` |
| IDX:MBTO | PT Martina Berto Tbk | 2961 | 4 | 75.0 | 2.40 | 0.432 | -0.286 | 1.48 | -1.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MBTO__1h` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2474 | 4 | 75.0 | 2.04 | 0.317 | -0.280 | 1.12 | -1.1 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DFAM__1h` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2212 | 3 | 0.0 | 0.00 | -1.241 | -1.059 | -3.62 | -3.6 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RBMS__1h` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 2768 | 1 | 0.0 | 0.00 | -0.562 | -0.292 | -0.56 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WOWS__1h` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 2969 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MSIE__1h` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 2703 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-FLMC__1h` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 3084 | 6 | 66.7 | 1.56 | 0.161 |  | 1.09 | -1.6 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-OILS__1h` |
| IDX:PURI | PT Puri Global Sukses Tbk | 2977 | 0 |  |  |  | 0.165 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PURI__1h` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 2808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AMMS__1h` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 3121 | 5 | 60.0 | 0.83 | -0.069 | 0.195 | -0.36 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-NANO__1h` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2965 | 0 |  |  |  | -0.437 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GEMA__1h` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2805 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PGLI__1h` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2295 | 0 |  |  |  | 4.622 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TAXI__1h` |
| IDX:LABA | PT Green Power Group Tbk | 2687 | 3 | 33.3 | 0.65 | -0.303 | -0.516 | -0.70 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LABA__1h` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 2576 | 3 | 66.7 | 1.42 | 0.307 | -0.225 | 0.46 | -1.1 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ESIP__1h` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 2335 | 2 | 50.0 | 1.72 | 0.208 |  | 0.37 | -0.7 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ENZO__1h` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 3082 | 1 | 0.0 | 0.00 | -0.766 | -0.045 | -0.64 | -0.7 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JAYA__1h` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 3058 | 1 | 0.0 | 0.00 | -1.051 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SBMA__1h` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 3102 | 1 | 0.0 | 0.00 | -1.113 | -0.623 | -0.96 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ISEA__1h` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 2562 | 6 | 66.7 | 2.22 | 0.294 | 0.186 | 1.77 | -1.9 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MEDS__1h` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 2295 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BAPI__1h` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 2863 | 6 | 50.0 | 0.67 | -0.127 | -0.073 | -1.04 | -3.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LAJU__1h` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 3042 | 2 | 100.0 |  | 0.505 | -0.133 | 1.01 | -0.7 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RGAS__1h` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 2573 | 1 | 100.0 |  | 0.429 | -0.276 | 0.43 | -0.3 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-GRPH__1h` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 2996 | 0 |  |  |  | -0.221 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SMKM__1h` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2520 | 6 | 50.0 | 0.58 | -0.222 | 0.020 | -1.35 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ICON__1h` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 3018 | 0 |  |  |  | 1.331 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-OLIV__1h` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 2222 | 2 | 50.0 | 5.22 | 0.226 | -0.158 | 0.51 | -0.5 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MERI__1h` |
| IDX:CTTH | PT Citatah Tbk | 2176 | 5 | 60.0 | 1.62 | 0.404 | 1.007 | 1.30 | -2.0 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CTTH__1h` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 3111 | 1 | 0.0 | 0.00 | -1.049 | -0.336 | -1.05 | -1.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PPRI__1h` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 3112 | 0 |  |  |  | -0.186 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SICO__1h` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 3010 | 3 | 100.0 |  | 0.678 | 0.286 | 2.05 | -0.5 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TOOL__1h` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 2294 | 0 |  |  |  | -2.270 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WINR__1h` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 3107 | 3 | 33.3 | 0.28 | -0.481 | -0.405 | -1.44 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CHEM__1h` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 2262 | 3 | 66.7 | 0.93 | -0.023 |  | -0.08 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KKES__1h` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 3121 | 2 | 50.0 | 0.93 | -0.084 | -0.046 | -0.07 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-JAST__1h` |
| IDX:KUAS | PT Ace Oldfields Tbk | 3045 | 5 | 20.0 | 0.74 | -0.186 | 0.144 | -1.02 | -4.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KUAS__1h` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 1965 | 1 | 100.0 |  | 0.510 |  | 0.51 | -0.0 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PCAR__1h` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 3034 | 2 | 0.0 | 0.00 | -1.147 | -1.014 | -1.52 | -2.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SNLK__1h` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 2844 | 3 | 33.3 | 0.33 | -0.510 | 0.306 | -1.34 | -2.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-OPMS__1h` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 3126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-ISAP__1h` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 3040 | 0 |  |  |  | -0.161 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BCIP__1h` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2774 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LRNA__1h` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2972 | 0 |  |  |  | -1.060 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-INAI__1h` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2648 | 7 | 42.9 | 0.78 | -0.176 | 0.102 | -0.88 | -3.3 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KIOS__1h` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 3016 | 4 | 100.0 |  | 0.624 | -0.276 | 2.52 | -0.7 | 4/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KRYA__1h` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 3057 | 1 | 0.0 | 0.00 | -1.093 | -0.326 | -1.09 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PICO__1h` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2283 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MIRA__1h` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 2947 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RUNS__1h` |
| IDX:MPOW | PT Megapower Makmur Tbk | 3120 | 4 | 75.0 | 3.86 | 0.580 | 0.469 | 2.56 | -0.9 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-MPOW__1h` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 3095 | 1 | 0.0 | 0.00 | -1.079 | 0.200 | -1.08 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LUCK__1h` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 2969 | 3 | 66.7 | 1.03 | 0.015 | -0.447 | 0.04 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KJEN__1h` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 3065 | 0 |  |  |  | -0.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-TNCA__1h` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2601 | 3 | 33.3 | 0.22 | -0.632 | -0.468 | -1.85 | -1.8 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BAPA__1h` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 2844 | 5 | 0.0 | 0.00 | -1.095 | -0.433 | -5.03 | -5.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-IKAN__1h` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 3041 | 0 |  |  |  | -1.186 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RCCC__1h` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 3008 | 2 | 50.0 | 1.58 | 0.121 |  | 0.22 | -1.0 | 3/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-KICI__1h` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1628 | 2 | 0.0 | 0.00 | -0.729 | -1.084 | -1.37 | -1.4 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-DEFI__1h` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 2631 | 0 |  |  |  | 0.872 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HDIT__1h` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 3018 | 0 |  |  |  | -0.452 | 0.00 | 0.0 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-SPRE__1h` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 3001 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LMAX__1h` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 2954 | 1 | 100.0 |  | 1.748 | 0.182 | 1.75 | -0.0 | 5/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BRRC__1h` |
| IDX:LOPI | PT Logisticsplus International Tbk | 3074 | 0 |  |  |  | 0.645 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-LOPI__1h` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2292 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-HADE__1h` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 2982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-PLAN__1h` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 3070 | 0 |  |  |  | 0.287 | 0.00 | 0.0 | 2/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-AEGS__1h` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2432 | 1 | 0.0 | 0.00 | -1.069 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-RICY__1h` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 3114 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-WIDI__1h` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 3078 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-BMBL__1h` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 3128 | 4 | 0.0 | 0.00 | -0.825 | -0.294 | -1.60 | -2.1 | 1/6 | iterate | `batch.76e67b4aed3a.idx-intraday-prior-day-high-break__IDX-CLEO__1h` |

## Caveats

- **Survivorship bias.** All IDX is today's list (Yahoo's Jakarta listing via the IDX Brief's cache). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 838 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1h bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
