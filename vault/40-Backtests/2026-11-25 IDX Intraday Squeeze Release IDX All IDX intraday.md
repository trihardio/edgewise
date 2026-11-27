---
type: backtest
strategy: "[[IDX Intraday Squeeze Release]]"
symbols: [IDX All IDX]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday Squeeze Release IDX All IDX intraday

**Pooled result: works on 159 of 446 stocks with trades (838 tested); pooled OOS expectancy -0.22R over 1572 trades: no edge**

Spec `strategies/idx-intraday-squeeze-release.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 838 / 446 / 159 |
| Positive share of stocks with trades | 35.7% |
| Median OOS expectancy (R) | -0.299 |
| Pooled OOS trades | 1572 |
| Pooled OOS expectancy (R) | -0.219 |
| Pooled OOS win rate | 34.6% |
| Pooled OOS profit factor (in R) | 0.68 |
| Average trade, % of the position (net) | -0.86 |
| Average winner, % of the position (net) | 5.54 |
| Trades reaching the 3% minimum | 22.2% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 130 / 582 / -0.189 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 1572 | ✅ |
| min_profit_factor | 1.30 | 0.68 | ❌ |
| max_drawdown_pct | 25 | 97.30 | ❌ |
| min_expectancy_r | 0.15 | -0.22 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.38 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **54,016,464** (-45.98%), max drawdown -46.0%, 482 trades taken, 1090 skipped for no room. Hit the 15.0% drawdown halt on 2026-06-03; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ASGR | 3 | 66.7 | 7.57 | 2.616 |
| IDX:DATA | 3 | 100.0 |  | 2.187 |
| IDX:NTBK | 3 | 66.7 | 8.43 | 1.417 |
| IDX:CBDK | 5 | 80.0 | 12.91 | 1.332 |
| IDX:PACK | 4 | 75.0 | 10.67 | 1.299 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:WINS | 3 | 0.0 | 0.00 | -1.583 |
| IDX:TINS | 3 | 0.0 | 0.00 | -1.516 |
| IDX:BJBR | 7 | 28.6 | 0.08 | -1.422 |
| IDX:MEDC | 6 | 16.7 | 0.09 | -1.328 |
| IDX:REAL | 3 | 0.0 | 0.00 | -1.219 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 3136 | 5 | 60.0 | 0.98 | 0.196 | -0.401 | -0.02 | -1.3 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBCA__1h` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 3134 | 6 | 33.3 | 0.55 | -0.200 | 0.537 | -0.67 | -1.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBRI__1h` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 3133 | 4 | 75.0 | 1.90 | 0.209 | -0.374 | 0.34 | -0.6 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BMRI__1h` |
| IDX:DCII | PT DCI Indonesia Tbk | 1793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DCII__1h` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 3122 | 2 | 0.0 | 0.00 | -1.233 | -0.396 | -1.07 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BREN__1h` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2984 | 2 | 100.0 |  | 1.797 |  | 1.81 | -0.0 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BYAN__1h` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 3132 | 2 | 50.0 | 2.40 | 0.401 | -0.354 | 1.12 | -1.3 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AMMN__1h` |
| IDX:ASII | PT Astra International Tbk | 3130 | 4 | 50.0 | 0.95 | 0.240 | -1.402 | -0.05 | -1.7 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASII__1h` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 3130 | 5 | 40.0 | 0.46 | -0.530 | -0.527 | -0.75 | -1.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TLKM__1h` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2169 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DNET__1h` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1855 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMMA__1h` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 3133 | 4 | 50.0 | 1.75 | 0.176 | -0.098 | 0.34 | -0.5 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBNI__1h` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2314 | 1 | 0.0 | 0.00 | -1.178 | 0.224 | -0.62 | -0.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SRAJ__1h` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1545 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MPRO__1h` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 3131 | 5 | 0.0 | 0.00 | -1.153 | 0.718 | -3.80 | -4.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TPIA__1h` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 3128 | 2 | 0.0 | 0.00 | -1.127 | -0.791 | -1.75 | -1.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DSSA__1h` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2785 | 3 | 0.0 | 0.00 | -0.627 | -0.334 | -1.07 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CASA__1h` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 3131 | 9 | 33.3 | 0.09 | -0.716 | -0.609 | -2.35 | -2.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ICBP__1h` |
| IDX:UNTR | PT United Tractors Tbk | 3128 | 3 | 66.7 | 3.63 | 0.270 | -0.615 | 0.84 | -0.6 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UNTR__1h` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 3128 | 3 | 33.3 | 0.00 | -0.810 | 0.631 | -1.07 | -1.7 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AADI__1h` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 3130 | 6 | 16.7 | 0.28 | -0.593 | -0.529 | -1.83 | -2.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HMSP__1h` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 1894 | 4 | 50.0 | 1.51 | 0.309 | 0.343 | 0.65 | -1.3 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-EMAS__1h` |
| IDX:BRPT | PT Barito Pacific Tbk | 3131 | 4 | 50.0 | 1.25 | -0.020 | -0.106 | 0.29 | -1.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BRPT__1h` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 3132 | 6 | 33.3 | 0.81 | 0.044 | -0.907 | -0.24 | -0.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ADRO__1h` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 3128 | 5 | 40.0 | 0.36 | -0.346 | 0.257 | -1.23 | -2.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PANI__1h` |
| IDX:ANTM | PT Antam (Persero) Tbk | 3133 | 1 | 100.0 |  | 2.622 | 0.648 | 1.07 | -0.1 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ANTM__1h` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 3128 | 9 | 44.4 | 0.94 | -0.036 | -0.602 | -0.13 | -1.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INDF__1h` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 3128 | 8 | 50.0 | 1.28 | 0.286 | -0.820 | 0.48 | -1.4 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UNVR__1h` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 3128 | 4 | 75.0 | 4.54 | 0.640 | -1.166 | 1.38 | -1.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BRIS__1h` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 2812 | 2 | 0.0 | 0.00 | -1.164 | -0.855 | -1.37 | -1.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MORA__1h` |
| IDX:BNLI | PT Bank Permata Tbk | 3022 | 0 |  |  |  | 1.830 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BNLI__1h` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 2209 | 2 | 0.0 | 0.00 | -1.135 | -0.176 | -1.64 | -2.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CDIA__1h` |
| IDX:BUMI | PT Bumi Resources Tbk | 3133 | 1 | 100.0 |  | 1.842 | 0.833 | 1.22 | -0.3 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BUMI__1h` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 2440 | 0 |  |  |  | -0.652 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PGUN__1h` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 3132 | 3 | 0.0 | 0.00 | -1.202 | -0.127 | -1.75 | -1.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ADMR__1h` |
| IDX:MEGA | PT Bank Mega Tbk | 2623 | 0 |  |  |  | -1.826 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MEGA__1h` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 3128 | 2 | 50.0 | 1.12 | 0.276 | 0.003 | 0.08 | -0.6 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BDMN__1h` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 3130 | 7 | 14.3 | 0.31 | -0.664 | -0.821 | -2.66 | -4.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AMRT__1h` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 3130 | 2 | 50.0 | 1.81 | 0.458 | -0.267 | 0.56 | -1.4 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NCKL__1h` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 3131 | 7 | 28.6 | 0.58 | -0.302 | -0.073 | -2.16 | -3.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CUAN__1h` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 3129 | 5 | 40.0 | 0.81 | -0.143 | -0.598 | -0.30 | -1.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MDKA__1h` |
| IDX:ISAT | PT Indosat Tbk | 3128 | 6 | 16.7 | 0.35 | -0.546 | -0.686 | -1.96 | -2.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ISAT__1h` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 3131 | 4 | 25.0 | 0.51 | -0.425 | 0.104 | -1.50 | -3.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BRMS__1h` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 3048 | 2 | 100.0 |  | 1.127 | -0.019 | 1.51 | -0.6 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IMPC__1h` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 3107 | 1 | 100.0 |  | 0.054 | 0.103 | 0.02 | -0.6 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GEMS__1h` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 3128 | 8 | 75.0 | 3.04 | 0.537 | -0.492 | 1.43 | -0.5 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BNGA__1h` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 3130 | 2 | 0.0 | 0.00 | -1.081 | 0.485 | -2.15 | -2.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MBMA__1h` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 3129 | 8 | 37.5 | 0.68 | -0.244 | -1.032 | -0.89 | -2.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CPIN__1h` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 3125 | 5 | 40.0 | 0.98 | 0.009 | 0.610 | -0.04 | -1.9 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PGEO__1h` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 3128 | 5 | 0.0 | 0.00 | -1.059 | -0.186 | -2.05 | -2.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PGAS__1h` |
| IDX:INCO | PT Vale Indonesia Tbk | 3131 | 3 | 0.0 | 0.00 | -1.169 | -1.191 | -2.15 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INCO__1h` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 3131 | 3 | 33.3 | 0.67 | -0.206 | 0.018 | -0.35 | -0.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INKP__1h` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 3130 | 6 | 33.3 | 0.62 | -0.160 | -1.040 | -0.60 | -1.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KLBF__1h` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 3127 | 4 | 25.0 | 0.03 | -0.902 | -0.492 | -1.53 | -1.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PTBA__1h` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 3129 | 5 | 20.0 | 0.23 | -0.601 | -0.021 | -2.01 | -2.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TAPG__1h` |
| IDX:MYOR | PT Mayora Indah Tbk | 3130 | 5 | 20.0 | 0.27 | -1.149 | -0.906 | -2.33 | -2.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MYOR__1h` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 3127 | 10 | 20.0 | 0.28 | -0.687 | -0.889 | -2.77 | -2.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CMRY__1h` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 3130 | 1 | 100.0 |  | 1.768 | 0.052 | 0.78 | -0.2 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-EXCL__1h` |
| IDX:GGRM | PT Gudang Garam Tbk | 3128 | 7 | 71.4 | 2.89 | 0.670 | -0.259 | 1.91 | -1.0 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GGRM__1h` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 3132 | 6 | 16.7 | 0.09 | -1.328 | -0.231 | -4.59 | -4.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MEDC__1h` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 3133 | 1 | 0.0 | 0.00 | -0.492 | -0.673 | -0.49 | -0.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GOTO__1h` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 3110 | 2 | 0.0 | 0.00 | -1.268 | -1.211 | -1.16 | -1.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TBIG__1h` |
| IDX:BELI | PT Global Digital Niaga Tbk | 3025 | 0 |  |  |  | -1.627 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BELI__1h` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 3127 | 6 | 33.3 | 0.28 | -0.404 | -0.853 | -1.21 | -1.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NISP__1h` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 3128 | 11 | 27.3 | 0.32 | -0.676 | -1.029 | -2.05 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ITMG__1h` |
| IDX:AKRA | PT AKR Corporindo Tbk | 3128 | 7 | 42.9 | 0.94 | -0.059 | -0.205 | -0.11 | -1.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AKRA__1h` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2590 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BTPN__1h` |
| IDX:PTRO | PT Petrosea Tbk | 3126 | 4 | 25.0 | 1.34 | -0.120 | 0.313 | 0.64 | -1.9 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PTRO__1h` |
| IDX:FAPA | PT FAP Agri Tbk | 1762 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FAPA__1h` |
| IDX:TINS | PT TIMAH Tbk | 3055 | 3 | 0.0 | 0.00 | -1.516 | 0.582 | -2.26 | -2.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TINS__1h` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2173 | 4 | 50.0 | 2.86 | 0.685 | 1.738 | 0.98 | -0.7 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BINA__1h` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 3127 | 5 | 40.0 | 0.61 | -0.376 | 0.272 | -0.72 | -1.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SRTG__1h` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 3129 | 7 | 57.1 | 1.75 | 0.312 | -0.744 | 1.69 | -1.9 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TOWR__1h` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 3129 | 3 | 66.7 | 0.62 | -0.821 | 0.534 | -1.86 | -5.2 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ENRG__1h` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 3122 | 6 | 33.3 | 0.51 | -0.190 | -0.191 | -0.94 | -1.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MTEL__1h` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 3029 | 3 | 33.3 | 0.61 | -0.132 | 0.304 | -0.69 | -1.2 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JARR__1h` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 3124 | 5 | 40.0 | 0.38 | -0.598 | -0.066 | -0.92 | -1.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ULTJ__1h` |
| IDX:ARCI | PT Archi Indonesia Tbk | 3079 | 0 |  |  |  | 0.764 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ARCI__1h` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 3123 | 4 | 25.0 | 0.32 | -0.450 | -0.457 | -1.34 | -1.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SILO__1h` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 3127 | 6 | 50.0 | 1.00 | 0.161 | -0.986 | 0.00 | -1.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INTP__1h` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 3127 | 4 | 25.0 | 0.43 | -0.447 | -0.804 | -1.10 | -2.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MIKA__1h` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LIFE__1h` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 3127 | 3 | 66.7 | 6.68 | 0.727 | -1.010 | 0.68 | -0.5 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JSMR__1h` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 3001 | 1 | 100.0 |  | 0.753 | -1.089 | 0.45 | -0.8 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MDIY__1h` |
| IDX:AVIA | PT Avia Avian Tbk | 3127 | 1 | 100.0 |  | 0.255 | -0.129 | 0.11 | -0.3 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AVIA__1h` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 3129 | 9 | 33.3 | 0.67 | -0.204 | 0.083 | -0.97 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AALI__1h` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 3124 | 3 | 66.7 | 1.52 | 0.126 | -0.274 | 0.20 | -0.6 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PNBN__1h` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2995 | 1 | 0.0 | 0.00 | -1.765 | -1.120 | -0.91 | -0.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMAR__1h` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 3054 | 3 | 0.0 | 0.00 | -1.073 | -0.271 | -3.17 | -3.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VKTR__1h` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 3128 | 5 | 0.0 | 0.00 | -1.218 | -0.819 | -2.51 | -2.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MAPI__1h` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 3129 | 5 | 40.0 | 0.48 | -0.306 | -0.615 | -1.25 | -2.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MAPA__1h` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 3124 | 4 | 50.0 | 1.72 | 0.318 | 0.131 | 0.90 | -0.7 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TKIM__1h` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2459 | 4 | 0.0 | 0.00 | -1.095 |  | -4.14 | -4.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GIAA__1h` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1434 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MKPI__1h` |
| IDX:ADES | PT Akasha Wira International Tbk | 2900 | 2 | 0.0 | 0.00 | -2.319 | -0.570 | -0.73 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ADES__1h` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 3131 | 4 | 0.0 | 0.00 | -1.133 | 0.700 | -3.27 | -3.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-EMTK__1h` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 3127 | 8 | 50.0 | 0.68 | -0.063 | -0.257 | -0.93 | -3.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JPFA__1h` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 2964 | 5 | 40.0 | 1.35 | 0.187 | -0.128 | 0.95 | -2.4 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NSSS__1h` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 291 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BSWD__1h` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BSIM__1h` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2882 | 1 | 0.0 | 0.00 | -1.107 |  | -1.00 | -1.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MLPT__1h` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 3126 | 8 | 37.5 | 0.48 | -0.273 | -0.290 | -1.59 | -2.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-POWR__1h` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JRPT__1h` |
| IDX:AUTO | PT Astra Otoparts Tbk | 3125 | 7 | 28.6 | 0.34 | -0.434 | 0.263 | -1.47 | -1.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AUTO__1h` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 3134 | 5 | 40.0 | 1.30 | 0.095 | -0.258 | 0.47 | -1.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBTN__1h` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 2979 | 5 | 80.0 | 12.91 | 1.332 | -0.517 | 3.56 | -0.7 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CBDK__1h` |
| IDX:PWON | PT Pakuwon Jati Tbk | 3130 | 8 | 62.5 | 1.84 | 0.333 | 0.182 | 1.56 | -1.5 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PWON__1h` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2907 | 8 | 25.0 | 0.52 | -0.611 | -1.346 | -1.05 | -1.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MLBI__1h` |
| IDX:SOHO | PT Soho Global Health Tbk | 2625 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SOHO__1h` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 3130 | 5 | 40.0 | 0.30 | -0.385 | 0.469 | -1.61 | -2.4 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DSNG__1h` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 3125 | 6 | 33.3 | 0.25 | -0.488 | -0.862 | -1.17 | -1.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BSSR__1h` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 2692 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MCOL__1h` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 2554 | 5 | 40.0 | 1.33 | 0.300 | -1.090 | 0.73 | -2.7 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MGLV__1h` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 3098 | 5 | 20.0 | 0.00 | -0.836 | -0.104 | -1.56 | -1.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CMNT__1h` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 3092 | 0 |  |  |  | 1.028 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBHI__1h` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 3118 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BNII__1h` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 3033 | 2 | 0.0 | 0.00 | -1.157 | -0.400 | -1.55 | -1.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CARE__1h` |
| IDX:SINI | PT Singaraja Putra Tbk | 2097 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SINI__1h` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 1522 | 2 | 0.0 | 0.00 | -1.150 | -0.520 | -1.49 | -1.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SUPA__1h` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 2774 | 4 | 75.0 | 10.67 | 1.299 | 0.468 | 5.21 | -1.2 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PACK__1h` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 3132 | 2 | 0.0 | 0.00 | -0.696 | -0.102 | -1.04 | -1.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BFIN__1h` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 3018 | 2 | 50.0 | 1.44 | 0.397 | -0.382 | 0.48 | -1.9 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ALII__1h` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2527 | 4 | 25.0 | 0.08 | -0.721 |  | -2.50 | -5.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BNBR__1h` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2991 | 1 | 100.0 |  | 0.905 | -0.738 | 0.90 | -0.7 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CITA__1h` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 3119 | 3 | 33.3 | 0.51 | -0.239 | 0.203 | -0.55 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-STAA__1h` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 3128 | 4 | 25.0 | 0.33 | -0.639 | 0.313 | -1.34 | -1.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LSIP__1h` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 3128 | 3 | 33.3 | 0.35 | -0.508 | 0.160 | -0.77 | -1.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMGR__1h` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1514 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBSI__1h` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2947 | 2 | 0.0 | 0.00 | -0.906 | -0.860 | -1.80 | -2.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FORU__1h` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 3128 | 5 | 40.0 | 0.39 | -0.523 | 0.183 | -2.14 | -3.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BUKA__1h` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2908 | 0 |  |  |  | 0.447 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AGII__1h` |
| IDX:STTP | PT Siantar Top Tbk | 1264 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-STTP__1h` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 3129 | 5 | 60.0 | 1.42 | 0.303 | -0.617 | 0.72 | -1.7 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PSAB__1h` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 2339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PRAY__1h` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 3128 | 4 | 25.0 | 0.19 | -0.752 | -0.446 | -1.41 | -1.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SIDO__1h` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 3123 | 5 | 60.0 | 3.86 | 0.482 | 1.174 | 0.69 | -0.7 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TSPC__1h` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 2491 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-YUPI__1h` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 3019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GOOD__1h` |
| IDX:DEWA | PT Darma Henwa Tbk | 3127 | 2 | 100.0 |  | 1.290 | 0.034 | 2.11 | -0.9 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DEWA__1h` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 3127 | 5 | 20.0 | 0.07 | -0.809 | -0.721 | -2.78 | -2.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BSDE__1h` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 3019 | 1 | 0.0 | 0.00 | -1.370 | 0.783 | -0.36 | -0.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ADMF__1h` |
| IDX:RAJA | PT Rukun Raharja Tbk | 3123 | 4 | 0.0 | 0.00 | -1.125 | 0.157 | -3.42 | -4.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RAJA__1h` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 3125 | 6 | 16.7 | 0.17 | -0.997 | -1.028 | -1.54 | -1.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMSM__1h` |
| IDX:SGER | PT Sumber Global Energy Tbk | 3126 | 7 | 71.4 | 2.15 | 0.505 | 0.059 | 2.09 | -1.7 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SGER__1h` |
| IDX:CTRA | PT Ciputra Development Tbk | 3124 | 9 | 33.3 | 0.36 | -0.413 | -0.042 | -2.34 | -3.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CTRA__1h` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2963 | 5 | 40.0 | 1.85 | 0.407 | -0.618 | 1.39 | -1.8 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BUVA__1h` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 3126 | 6 | 66.7 | 1.08 | 0.076 | -0.271 | 0.11 | -1.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SIMP__1h` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 3121 | 5 | 40.0 | 1.47 | 0.030 | 1.723 | 1.04 | -2.3 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SSMS__1h` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 3128 | 6 | 50.0 | 3.46 | 0.684 | -0.018 | 2.64 | -1.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ESSA__1h` |
| IDX:HRUM | PT Harum Energy Tbk | 3130 | 4 | 25.0 | 0.33 | -0.610 | -0.113 | -1.35 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HRUM__1h` |
| IDX:SCMA | PT Surya Citra Media Tbk | 3130 | 7 | 42.9 | 1.15 | 0.069 | -0.191 | 0.36 | -2.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SCMA__1h` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 3124 | 6 | 50.0 | 1.17 | 0.112 | -0.957 | 0.36 | -1.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MIDI__1h` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2934 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CMNP__1h` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2652 | 3 | 33.3 | 0.09 | -0.428 |  | -1.09 | -2.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMMT__1h` |
| IDX:INDY | PT. Indika Energy Tbk | 3130 | 2 | 50.0 | 1.59 | 0.349 | 0.543 | 0.45 | -0.9 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INDY__1h` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2880 | 9 | 66.7 | 6.06 | 0.643 | 1.243 | 4.89 | -1.2 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PKPK__1h` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 3126 | 5 | 60.0 | 0.26 | -0.660 | -0.295 | -2.67 | -3.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BTPS__1h` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 3129 | 5 | 40.0 | 0.78 | -0.062 | -0.680 | -0.47 | -2.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ERAA__1h` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1307 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DUTI__1h` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 931 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBMD__1h` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 3129 | 7 | 14.3 | 0.26 | -0.444 | -0.318 | -2.02 | -2.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DMAS__1h` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 1830 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BMAS__1h` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 3128 | 7 | 28.6 | 0.08 | -1.422 | -0.221 | -3.09 | -3.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BJBR__1h` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 2495 | 3 | 0.0 | 0.00 | -1.170 |  | -2.85 | -2.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NATO__1h` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 3128 | 5 | 20.0 | 0.06 | -0.596 | -0.524 | -1.02 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BJTM__1h` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 2066 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CLAY__1h` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2849 | 2 | 0.0 | 0.00 | -1.107 | -1.139 | -1.98 | -2.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RISE__1h` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 3124 | 6 | 0.0 | 0.00 | -1.150 | -0.159 | -4.50 | -4.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HEAL__1h` |
| IDX:ABMM | PT ABM Investama Tbk | 3121 | 1 | 0.0 | 0.00 | -1.131 | -0.167 | -0.83 | -1.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ABMM__1h` |
| IDX:ARTO | PT Bank Jago Tbk | 3128 | 5 | 0.0 | 0.00 | -0.944 | -0.053 | -3.39 | -3.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ARTO__1h` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 1470 | 1 | 0.0 | 0.00 | -1.286 | 0.374 | -0.44 | -0.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RLCO__1h` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1980 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INPP__1h` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2921 | 0 |  |  |  | 0.317 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SGRO__1h` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2438 | 1 | 0.0 | 0.00 | -1.171 | 0.815 | -0.67 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BOGA__1h` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2681 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SHIP__1h` |
| IDX:BKSL | PT Sentul City Tbk | 3025 | 4 | 25.0 | 0.54 | -0.241 | 0.155 | -1.29 | -2.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BKSL__1h` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 3097 | 1 | 0.0 | 0.00 | -1.180 | -1.155 | -0.64 | -0.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TLDN__1h` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 3104 | 1 | 0.0 | 0.00 | -1.073 | -0.650 | -1.06 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TCPI__1h` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-EPMT__1h` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 476 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TFCO__1h` |
| IDX:RMKE | PT RMK Energy Tbk | 2871 | 5 | 0.0 | 0.00 | -1.037 | 0.388 | -3.37 | -3.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RMKE__1h` |
| IDX:TMAS | PT Temas Tbk. | 3103 | 1 | 0.0 | 0.00 | -1.186 | -0.140 | -0.63 | -0.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TMAS__1h` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 3103 | 2 | 50.0 | 0.22 | -0.407 | -0.469 | -0.85 | -1.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBKP__1h` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 2796 | 3 | 33.3 | 0.81 | 0.003 | -0.558 | -0.35 | -2.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VICI__1h` |
| IDX:POLU | PT Golden Flower Tbk | 2103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-POLU__1h` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 3106 | 3 | 66.7 | 0.37 | -0.269 | -0.889 | -0.35 | -0.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ACES__1h` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 3106 | 2 | 0.0 | 0.00 | -1.159 | 0.917 | -1.41 | -2.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HRTA__1h` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 3063 | 4 | 50.0 | 1.80 | 0.416 | -0.635 | 1.71 | -2.7 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MSIN__1h` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 2929 | 6 | 33.3 | 0.91 | -0.148 | -0.003 | -0.28 | -1.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RATU__1h` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1175 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-YULE__1h` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 3105 | 6 | 16.7 | 0.35 | -0.461 | -0.070 | -2.52 | -2.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CNMA__1h` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 2142 | 3 | 66.7 | 3.11 | 0.894 | 0.414 | 2.33 | -1.1 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-COIN__1h` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 3035 | 1 | 0.0 | 0.00 | -1.334 | -0.245 | -1.01 | -1.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BIPI__1h` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2413 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MTLA__1h` |
| IDX:PNLF | PT Panin Financial Tbk | 3102 | 7 | 57.1 | 1.84 | 0.388 | -0.387 | 1.42 | -1.4 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PNLF__1h` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2120 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UNIC__1h` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 3098 | 4 | 25.0 | 0.04 | -0.868 | -0.360 | -1.61 | -1.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MTDL__1h` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 3104 | 5 | 40.0 | 0.45 | -0.266 | 0.079 | -0.86 | -1.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMDR__1h` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2966 | 5 | 20.0 | 1.23 | -0.176 | 1.792 | 0.35 | -1.7 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MBSS__1h` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 881 | 1 | 0.0 | 0.00 | -0.414 | -0.354 | -0.41 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GMFI__1h` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DMND__1h` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 2582 | 1 | 100.0 |  | 1.865 | 0.314 | 1.46 | -0.6 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FORE__1h` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 3101 | 6 | 33.3 | 0.74 | -0.296 | 0.132 | -0.63 | -3.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SSIA__1h` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 3070 | 3 | 66.7 | 2.65 | 0.256 | -0.036 | 0.77 | -0.9 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WIFI__1h` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2997 | 1 | 0.0 | 0.00 | -1.068 | -0.263 | -1.06 | -1.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-APIC__1h` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 883 | 3 | 66.7 | 3.96 | 0.584 | -0.724 | 0.88 | -0.8 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-OMED__1h` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 3103 | 5 | 40.0 | 0.73 | -0.165 | -0.249 | -0.26 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MPMX__1h` |
| IDX:SMRA | PT Summarecon Agung Tbk | 3105 | 8 | 75.0 | 3.36 | 0.713 | -1.082 | 2.96 | -1.4 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMRA__1h` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 3084 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PBID__1h` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2439 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BALI__1h` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2591 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ALDO__1h` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2875 | 0 |  |  |  | -0.729 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TRIM__1h` |
| IDX:CYBR | PT ITSEC Asia Tbk | 3103 | 4 | 0.0 | 0.00 | -0.912 | 0.180 | -2.33 | -2.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CYBR__1h` |
| IDX:ELSA | PT Elnusa Tbk | 3104 | 6 | 16.7 | 0.13 | -0.768 | -0.072 | -2.65 | -3.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ELSA__1h` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1437 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TGKA__1h` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 3090 | 1 | 0.0 | 0.00 | -1.298 | 0.727 | -0.43 | -0.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DRMA__1h` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 3104 | 5 | 60.0 | 2.97 | 0.628 | -0.412 | 1.82 | -0.6 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TUGU__1h` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2990 | 0 |  |  |  | 2.523 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ANJT__1h` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 3101 | 3 | 33.3 | 0.63 | -0.179 | -0.058 | -0.51 | -1.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TOTL__1h` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 2921 | 4 | 0.0 | 0.00 | -0.682 | 0.624 | -2.51 | -2.9 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INET__1h` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 3085 | 0 |  |  |  | -0.151 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MAYA__1h` |
| IDX:SURE | PT Super Energy Tbk | 1974 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SURE__1h` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 3104 | 3 | 0.0 | 0.00 | -0.704 | -0.160 | -0.93 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GJTL__1h` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 1769 | 2 | 50.0 | 0.51 | -0.262 |  | -0.53 | -1.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UNSP__1h` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 1606 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BPII__1h` |
| IDX:DKFT | PT Central Omega Resources Tbk | 3127 | 6 | 66.7 | 1.34 | 0.231 | 0.527 | 0.50 | -1.6 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DKFT__1h` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CASS__1h` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 2112 | 0 |  |  |  | -0.162 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GGRP__1h` |
| IDX:WBSA | PT BSA Logistics Indonesia Tbk | 993 | 0 |  |  |  | -0.148 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WBSA__1h` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 3066 | 1 | 0.0 | 0.00 | -1.059 | -1.106 | -1.05 | -1.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ELPI__1h` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 3114 | 6 | 50.0 | 1.00 | -0.039 | -0.222 | 0.00 | -2.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HATM__1h` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 3129 | 5 | 40.0 | 0.99 | 0.085 | 0.294 | -0.04 | -2.9 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BULL__1h` |
| IDX:ARKO | PT Arkora Hydro Tbk | 2866 | 3 | 0.0 | 0.00 | -1.105 | 0.390 | -2.82 | -2.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ARKO__1h` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 3073 | 0 |  |  |  | 0.343 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SAME__1h` |
| IDX:LPPF | PT MDS Retailing Tbk | 3126 | 6 | 33.3 | 0.31 | -0.450 | 0.343 | -0.83 | -1.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LPPF__1h` |
| IDX:BIRD | PT Blue Bird Tbk | 3125 | 3 | 66.7 | 2.09 | 0.036 | -0.789 | 0.29 | -0.6 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BIRD__1h` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 2603 | 0 |  |  |  | 1.863 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MKAP__1h` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 3120 | 4 | 50.0 | 1.77 | 0.273 | 0.428 | 0.49 | -1.0 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMIL__1h` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 3124 | 6 | 66.7 | 0.90 | 0.090 | -0.653 | -0.10 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ARNA__1h` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 3111 | 5 | 20.0 | 0.36 | -0.672 | -0.132 | -1.22 | -2.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MSTI__1h` |
| IDX:ARGO | PT Argo Pantes Tbk | 2355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ARGO__1h` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MASB__1h` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 3125 | 7 | 42.9 | 0.93 | 0.020 | -0.059 | -0.13 | -2.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MARK__1h` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 3029 | 0 |  |  |  | -0.762 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PALM__1h` |
| IDX:PSGO | PT Palma Serasih Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PSGO__1h` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 3059 | 1 | 0.0 | 0.00 | -0.351 | 0.768 | -0.30 | -0.5 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BEEF__1h` |
| IDX:ASGR | PT Astra Graphia Tbk | 3111 | 3 | 66.7 | 7.57 | 2.616 | 0.180 | 3.90 | -0.6 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASGR__1h` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 3029 | 0 |  |  |  | -0.533 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JTPE__1h` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 3075 | 0 |  |  |  | -1.149 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AMAR__1h` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 3116 | 3 | 33.3 | 0.90 | -0.078 | -0.362 | -0.21 | -3.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DAAZ__1h` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 2536 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CBUT__1h` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 3121 | 2 | 50.0 | 0.38 | -0.365 | -0.098 | -0.32 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TBLA__1h` |
| IDX:LPLI | PT Star Pacific Tbk | 2662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LPLI__1h` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 2999 | 0 |  |  |  | 0.587 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KEJU__1h` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 3059 | 1 | 100.0 |  | 1.009 | -0.180 | 0.93 | -0.9 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KRAS__1h` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 3129 | 4 | 50.0 | 1.03 | 0.240 | -0.439 | 0.03 | -1.2 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WIIM__1h` |
| IDX:FILM | PT.MD Entertainment Tbk | 2896 | 4 | 25.0 | 0.72 | -0.373 | 0.438 | -0.71 | -2.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FILM__1h` |
| IDX:JECX | PT Nitrasanata Dharma | 680 | 0 |  |  |  | -0.711 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JECX__1h` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 3128 | 3 | 33.3 | 0.06 | -0.664 | 0.236 | -1.98 | -2.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KPIG__1h` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ABDA__1h` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 3129 | 6 | 16.7 | 0.10 | -0.740 | -0.397 | -4.34 | -4.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LPKR__1h` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 3111 | 1 | 100.0 |  | 0.663 | 0.021 | 0.62 | -0.7 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NOBU__1h` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 3124 | 1 | 0.0 | 0.00 | -1.170 | -0.097 | -0.67 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KEEN__1h` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 3107 | 4 | 0.0 | 0.00 | -1.125 | 0.602 | -3.60 | -3.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PRDA__1h` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2516 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JSPT__1h` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 3121 | 3 | 0.0 | 0.00 | -1.143 | 0.337 | -2.43 | -2.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TOBA__1h` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ROCK__1h` |
| IDX:NIRO | PT City Retail Developments Tbk | 2340 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NIRO__1h` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DAYA__1h` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 3106 | 1 | 0.0 | 0.00 | -0.038 | -0.434 | -0.02 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ISSP__1h` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 3128 | 1 | 0.0 | 0.00 | -1.168 | -0.336 | -0.68 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AGRO__1h` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 3067 | 0 |  |  |  | 0.084 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IMAS__1h` |
| IDX:SOCI | PT Soechi Lines Tbk | 3060 | 3 | 0.0 | 0.00 | -1.096 | 0.126 | -3.07 | -3.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SOCI__1h` |
| IDX:MDLA | PT Medela Potentia Tbk | 2588 | 0 |  |  |  | -0.341 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MDLA__1h` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 2896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SAMF__1h` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 2600 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SFAN__1h` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 2195 | 0 |  |  |  | 1.646 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PNGO__1h` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 3119 | 0 |  |  |  | -0.265 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HEXA__1h` |
| IDX:ARII | PT Atlas Resources Tbk | 2902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ARII__1h` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 3108 | 0 |  |  |  | -0.370 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AGRS__1h` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 3040 | 4 | 25.0 | 0.74 | -0.159 | -0.214 | -0.64 | -3.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BWPT__1h` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 3099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TOTO__1h` |
| IDX:UANG | PT Pakuan Tbk | 2784 | 2 | 50.0 | 0.51 | -0.262 | -0.107 | -0.53 | -1.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UANG__1h` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2507 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PORT__1h` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2678 | 6 | 33.3 | 1.03 | 0.017 | -0.538 | 0.07 | -2.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IATA__1h` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2301 | 1 | 100.0 |  | 1.907 | -1.160 | 1.91 | 0.0 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MDIA__1h` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2993 | 0 |  |  |  | 0.130 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BNBA__1h` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2582 | 3 | 0.0 | 0.00 | -1.123 | -1.070 | -2.71 | -3.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PSKT__1h` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MAPB__1h` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 3116 | 0 |  |  |  | -1.335 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ROTI__1h` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 3075 | 1 | 0.0 | 0.00 | -1.096 | -0.312 | -1.10 | -2.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INPC__1h` |
| IDX:PNIN | PT Paninvest Tbk | 3077 | 0 |  |  |  | -1.186 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PNIN__1h` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 3134 | 3 | 33.3 | 0.79 | -0.141 | -0.084 | -0.33 | -1.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBYB__1h` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2941 | 4 | 0.0 | 0.00 | -1.082 | -0.355 | -4.24 | -5.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CENT__1h` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SDRA__1h` |
| IDX:MGRO | PT Mahkota Group Tbk | 2881 | 4 | 50.0 | 0.58 | -0.032 | -0.667 | -0.63 | -1.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MGRO__1h` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 3102 | 0 |  |  |  | 1.159 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GOLF__1h` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 3120 | 2 | 100.0 |  | 1.023 | 0.071 | 1.36 | -1.2 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BANK__1h` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 3014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MBAP__1h` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BESS__1h` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 3122 | 2 | 0.0 | 0.00 | -0.788 | -0.369 | -0.77 | -1.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RALS__1h` |
| IDX:NICL | PT PAM Mineral Tbk | 3068 | 3 | 33.3 | 0.37 | -0.440 | -0.141 | -0.92 | -1.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NICL__1h` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 3121 | 3 | 0.0 | 0.00 | -1.583 | -0.462 | -2.56 | -2.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WINS__1h` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 3130 | 6 | 66.7 | 2.61 | 0.546 | -0.856 | 2.62 | -1.9 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KIJA__1h` |
| IDX:LINK | PT Link Net Tbk | 2356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LINK__1h` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FISH__1h` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 357 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BLTZ__1h` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 3024 | 0 |  |  |  | -1.097 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SKRN__1h` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 3113 | 0 |  |  |  | -1.098 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MCOR__1h` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2548 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ALKA__1h` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-OMRE__1h` |
| IDX:MYOH | PT Samindo Resources Tbk | 2567 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MYOH__1h` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1961 | 0 |  |  |  | -0.604 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BCIC__1h` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 3050 | 0 |  |  |  | -1.086 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LPCK__1h` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2991 | 0 |  |  |  | 0.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FPNI__1h` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2556 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BUKK__1h` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2690 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SCCO__1h` |
| IDX:VICO | PT Victoria Investama Tbk | 2882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VICO__1h` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 3122 | 3 | 0.0 | 0.00 | -1.165 | 0.418 | -2.13 | -2.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MAHA__1h` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 3049 | 8 | 37.5 | 1.23 | 0.096 | -0.157 | 0.56 | -1.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AYAM__1h` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1456 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BRAM__1h` |
| IDX:EURO | PT Estee Gold Feet Tbk | 2827 | 1 | 100.0 |  | 0.537 | 0.631 | 0.50 | -1.0 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-EURO__1h` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 3097 | 2 | 0.0 | 0.00 | -1.653 | 0.182 | -1.51 | -1.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CPRO__1h` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 2912 | 5 | 20.0 | 0.34 | -0.572 | 0.871 | -1.93 | -3.2 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MSJA__1h` |
| IDX:BGTG | PT Bank Ganesha Tbk | 3126 | 1 | 0.0 | 0.00 | -1.146 | 0.263 | -0.77 | -0.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BGTG__1h` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 3126 | 4 | 25.0 | 1.89 | 0.212 | -0.295 | 1.06 | -1.7 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-APLN__1h` |
| IDX:KAEF | PT Kimia Farma Tbk | 3055 | 0 |  |  |  | 0.000 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KAEF__1h` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2832 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMDM__1h` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2664 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AMAG__1h` |
| IDX:KINO | PT Kino Indonesia Tbk | 2376 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KINO__1h` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 3125 | 3 | 66.7 | 1.44 | 0.270 | -0.656 | 0.42 | -1.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASRI__1h` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 3125 | 0 |  |  |  | -0.963 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IPCC__1h` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 3126 | 3 | 33.3 | 1.12 | -0.090 | -0.601 | 0.14 | -1.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASSA__1h` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2462 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BOLT__1h` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 3053 | 1 | 100.0 |  | 0.268 | 0.621 | 0.15 | -0.7 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PBSA__1h` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 2933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IFII__1h` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DVLA__1h` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KMTR__1h` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 3061 | 0 |  |  |  | -0.849 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BACA__1h` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 2976 | 4 | 75.0 | 3.66 | 0.529 | 0.122 | 1.24 | -0.6 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DGWG__1h` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 3028 | 4 | 25.0 | 0.66 | -0.268 | -0.408 | -0.88 | -2.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TEBE__1h` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LPGI__1h` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 3101 | 2 | 100.0 |  | 1.176 | 1.020 | 2.31 | -1.4 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JAWA__1h` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 2658 | 5 | 40.0 | 1.04 | -0.053 | -0.446 | 0.07 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CBRE__1h` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 3107 | 0 |  |  |  | -1.186 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DNAR__1h` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 3031 | 0 |  |  |  | -0.492 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MMLP__1h` |
| IDX:BMHS | PT Bundamedik Tbk | 3081 | 0 |  |  |  | 0.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BMHS__1h` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PSSI__1h` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 2938 | 4 | 25.0 | 0.81 | -0.107 | 0.397 | -0.42 | -1.5 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DOOH__1h` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 3112 | 1 | 0.0 | 0.00 | -0.887 | 0.343 | -0.86 | -1.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BLES__1h` |
| IDX:BISI | PT BISI International Tbk | 3049 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BISI__1h` |
| IDX:VISI | PT Satu Visi Putra Tbk | 3000 | 3 | 0.0 | 0.00 | -1.095 | -0.430 | -2.95 | -3.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VISI__1h` |
| IDX:MTMH | PT Murni Sadar Tbk | 2443 | 0 |  |  |  | -0.214 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MTMH__1h` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CTBN__1h` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 3107 | 0 |  |  |  | -0.734 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SPTO__1h` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2614 | 0 |  |  |  | 0.164 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INDR__1h` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PMJS__1h` |
| IDX:NICK | PT Charnic Capital Tbk | 1941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NICK__1h` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 3070 | 0 |  |  |  | -1.217 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UCID__1h` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 3012 | 6 | 50.0 | 1.14 | 0.200 | 0.902 | 0.39 | -2.9 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MMIX__1h` |
| IDX:IFSH | PT Ifishdeco Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IFSH__1h` |
| IDX:MERK | PT Merck Tbk | 2593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MERK__1h` |
| IDX:VOKS | PT Voksel Electric Tbk | 2866 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VOKS__1h` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 3113 | 1 | 0.0 | 0.00 | -1.092 | 0.403 | -1.09 | -1.3 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IMJS__1h` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 3124 | 8 | 12.5 | 0.03 | -1.004 | -0.247 | -4.42 | -4.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ERAL__1h` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 2987 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SUNI__1h` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 3127 | 0 |  |  |  | -0.288 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KKGI__1h` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 3089 | 0 |  |  |  | 0.140 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BKSW__1h` |
| IDX:KETR | PT Ketrosden Triasmitra | 3057 | 8 | 37.5 | 0.90 | -0.023 | 1.289 | -0.40 | -3.7 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KETR__1h` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 3025 | 6 | 50.0 | 1.84 | 0.338 | -0.747 | 1.97 | -2.2 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HUMI__1h` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 3098 | 1 | 0.0 | 0.00 | -1.285 | -0.196 | -0.87 | -0.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NICE__1h` |
| IDX:PYFA | PT Pyridam Farma Tbk | 3048 | 6 | 50.0 | 2.26 | 0.432 | -0.061 | 3.12 | -2.5 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PYFA__1h` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2808 | 5 | 20.0 | 0.47 | -0.498 | -0.339 | -2.10 | -3.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MINA__1h` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2719 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SONA__1h` |
| IDX:INDS | PT Indospring Tbk | 2955 | 1 | 0.0 | 0.00 | -0.269 |  | -0.27 | -0.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INDS__1h` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FMII__1h` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CSAP__1h` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2298 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BHIT__1h` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AMFG__1h` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2299 | 1 | 0.0 | 0.00 | -1.440 |  | -1.44 | -1.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BEKS__1h` |
| IDX:TRST | PT Trias Sentosa Tbk | 1904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TRST__1h` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 3008 | 0 |  |  |  | -1.090 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PNBS__1h` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2959 | 1 | 0.0 | 0.00 | -1.132 | 1.900 | -0.84 | -1.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DWGL__1h` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2749 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DLTA__1h` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 2644 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AGAR__1h` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 2949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MKTR__1h` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2975 | 2 | 0.0 | 0.00 | -1.087 | 1.945 | -2.16 | -2.6 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FAST__1h` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 2981 | 0 |  |  |  | 0.183 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CSRA__1h` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 2868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DEPO__1h` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RONY__1h` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 3122 | 2 | 50.0 | 1.23 | -0.086 | -0.838 | 0.09 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CFIN__1h` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 3104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IPCM__1h` |
| IDX:BVIC | PT Bank Victoria International Tbk | 3109 | 0 |  |  |  | 0.366 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BVIC__1h` |
| IDX:ACST | PT Acset Indonusa Tbk | 2649 | 0 |  |  |  | -1.122 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ACST__1h` |
| IDX:NEST | PT Esta Indonesia Tbk | 3108 | 5 | 40.0 | 0.77 | 0.016 | 0.226 | -0.50 | -1.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NEST__1h` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KBLI__1h` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-POLI__1h` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 3067 | 1 | 100.0 |  | 1.838 | 0.066 | 1.18 | -0.5 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CARS__1h` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2639 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CEKA__1h` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2214 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-STAR__1h` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HERO__1h` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 3123 | 1 | 0.0 | 0.00 | -1.154 | -0.133 | -0.73 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JKON__1h` |
| IDX:LTLS | PT Lautan Luas Tbk | 2655 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LTLS__1h` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 3126 | 0 |  |  |  | -0.361 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MAIN__1h` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 3127 | 1 | 100.0 |  | 1.826 | -0.567 | 1.09 | 0.0 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMBR__1h` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 3084 | 1 | 0.0 | 0.00 | -1.132 | 1.932 | -0.83 | -0.8 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PTSN__1h` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 2566 | 0 |  |  |  | -0.611 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASLI__1h` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 2484 | 5 | 60.0 | 3.53 | 0.823 | -1.080 | 4.14 | -2.0 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IRSX__1h` |
| IDX:DATA | PT Remala Abadi Tbk | 2995 | 3 | 100.0 |  | 2.187 | 0.263 | 5.21 | -0.7 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DATA__1h` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 2665 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TRGU__1h` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SIPD__1h` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 2960 | 3 | 33.3 | 0.52 | -0.172 | 0.129 | -0.79 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NETV__1h` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2615 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NFCX__1h` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2873 | 2 | 50.0 | 0.64 | -0.188 | -0.868 | -0.38 | -1.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GSMF__1h` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ATIC__1h` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MLIA__1h` |
| IDX:PANS | PT Panin Sekuritas Tbk | 3055 | 1 | 100.0 |  | 1.644 |  | 0.47 | -0.1 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PANS__1h` |
| IDX:DILD | PT Intiland Development Tbk | 3126 | 2 | 0.0 | 0.00 | -1.164 | 0.069 | -1.47 | -1.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DILD__1h` |
| IDX:GTSI | PT GTS Internasional Tbk | 2731 | 4 | 50.0 | 1.42 | 0.163 | -0.813 | 0.80 | -2.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GTSI__1h` |
| IDX:RANS | PT Rans Entertainmen Indonesia Tbk | 659 | 0 |  |  |  | -1.161 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RANS__1h` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 1927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BKDP__1h` |
| IDX:SKLT | PT Sekar Laut Tbk | 2883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SKLT__1h` |
| IDX:BMTR | PT Global Mediacom Tbk | 3129 | 7 | 28.6 | 0.46 | -0.290 | -0.037 | -1.66 | -3.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BMTR__1h` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 2217 | 0 |  |  |  | 0.213 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BLOG__1h` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 3094 | 5 | 40.0 | 0.62 | -0.255 | -0.000 | -1.10 | -1.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-OASA__1h` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 2774 | 3 | 33.3 | 0.52 | -0.285 | 0.909 | -1.31 | -1.6 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-COCO__1h` |
| IDX:ARTA | PT Arthavest Tbk | 1883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ARTA__1h` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 2192 | 0 |  |  |  | -0.258 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PSAT__1h` |
| IDX:EKAD | PT Ekadharma International Tbk | 2977 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-EKAD__1h` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2957 | 7 | 28.6 | 0.30 | -0.513 | 0.207 | -3.22 | -3.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NRCA__1h` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 3058 | 0 |  |  |  | -0.452 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BABP__1h` |
| IDX:TPMA | PT Trans Power Marine Tbk | 3125 | 3 | 66.7 | 3.15 | 0.811 | -0.313 | 1.46 | -0.8 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TPMA__1h` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2870 | 0 |  |  |  | -1.083 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GWSA__1h` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TIFA__1h` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1662 | 3 | 33.3 | 0.14 | -0.624 |  | -1.87 | -2.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SQMI__1h` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1862 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TCID__1h` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2989 | 0 |  |  |  | -0.308 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ITMA__1h` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 3128 | 5 | 60.0 | 4.02 | 0.553 | 0.113 | 2.54 | -1.5 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MNCN__1h` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 3130 | 2 | 50.0 | 0.68 | -0.046 | -1.041 | -0.31 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BEST__1h` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 930 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RSGK__1h` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 3116 | 0 |  |  |  | 0.438 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WOOD__1h` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2845 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WOMF__1h` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 2711 | 0 |  |  |  | -0.375 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MINE__1h` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 3031 | 0 |  |  |  | -1.177 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PDPP__1h` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 2832 | 2 | 100.0 |  | 1.058 | 0.133 | 2.12 | -0.9 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-STRK__1h` |
| IDX:BBLD | PT Buana Finance Tbk | 1889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBLD__1h` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2720 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BUDI__1h` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 2918 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BUAH__1h` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 3128 | 1 | 0.0 | 0.00 | -1.106 | -0.345 | -1.01 | -1.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DOID__1h` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 2965 | 3 | 66.7 | 3.50 | 0.918 | -0.921 | 2.74 | -1.5 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TRIN__1h` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 3006 | 5 | 40.0 | 1.75 | 0.268 | -1.118 | 1.51 | -2.4 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GRIA__1h` |
| IDX:PTPW | PT Pratama Widya Tbk | 1446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PTPW__1h` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LFLO__1h` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 3098 | 1 | 100.0 |  | 1.903 | -0.821 | 1.90 | -0.0 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DMMX__1h` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 3095 | 3 | 0.0 | 0.00 | -1.091 | 0.180 | -3.21 | -3.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BSBK__1h` |
| IDX:TALF | PT Tunas Alfin Tbk | 2575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TALF__1h` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 960 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PPRO__1h` |
| IDX:MLPL | PT Multipolar Tbk | 3122 | 3 | 66.7 | 1.44 | 0.309 | -0.276 | 0.48 | -1.3 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MLPL__1h` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 3090 | 0 |  |  |  | -0.102 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RAAM__1h` |
| IDX:HGII | PT Hero Global Investment Tbk | 2965 | 0 |  |  |  | 0.269 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HGII__1h` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 3074 | 0 |  |  |  | -0.125 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DGIK__1h` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2441 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GHON__1h` |
| IDX:BACH | PT Bach Multi Global Tbk. | 673 | 0 |  |  |  | -1.127 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BACH__1h` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1865 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RELI__1h` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2796 | 1 | 0.0 | 0.00 | -0.533 | -0.736 | -0.53 | -1.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MPPA__1h` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 3110 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AXIO__1h` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2294 | 1 | 100.0 |  | 1.945 |  | 1.94 | -0.6 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ELTY__1h` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TAMU__1h` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 2841 | 2 | 100.0 |  | 1.886 |  | 3.30 | -0.9 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BLUE__1h` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2320 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MGNA__1h` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 2993 | 0 |  |  |  | -1.144 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BOLA__1h` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 3037 | 0 |  |  |  | 0.384 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BCAP__1h` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2841 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SKBM__1h` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2941 | 4 | 25.0 | 0.71 | -0.216 |  | -0.75 | -2.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GDST__1h` |
| IDX:GULA | PT Aman Agrindo Tbk | 3102 | 2 | 100.0 |  | 0.954 | -0.137 | 1.90 | -0.7 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GULA__1h` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2540 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TBMS__1h` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 3113 | 1 | 0.0 | 0.00 | -1.084 | 0.180 | -1.08 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CAMP__1h` |
| IDX:SPMA | PT Suparma Tbk | 3009 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SPMA__1h` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 2252 | 0 |  |  |  | -1.134 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PGJO__1h` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2453 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RANC__1h` |
| IDX:MITI | PT Mitra Investindo Tbk | 3076 | 0 |  |  |  | -0.664 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MITI__1h` |
| IDX:FUTR | PT Futura Energi Global Tbk | 2949 | 4 | 25.0 | 0.70 | -0.198 | -0.716 | -0.82 | -3.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FUTR__1h` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 2794 | 0 |  |  |  | 0.411 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KSIX__1h` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 3095 | 0 |  |  |  | -0.597 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JIHD__1h` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2238 | 3 | 33.3 | 0.91 | -0.051 |  | -0.18 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BLTA__1h` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2117 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GMTD__1h` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2988 | 3 | 33.3 | 0.83 | 0.114 | 0.191 | -0.23 | -2.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MOLI__1h` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2969 | 0 |  |  |  | -1.077 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ADMG__1h` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 2906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AMOR__1h` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 2292 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IPTV__1h` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 2997 | 0 |  |  |  | 1.237 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AMAN__1h` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KDSI__1h` |
| IDX:EMMI | PT Esa Medika Mandiri Tbk | 673 | 0 |  |  |  | -1.109 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-EMMI__1h` |
| IDX:PPRE | PT PP Presisi Tbk | 3101 | 5 | 20.0 | 0.33 | -0.520 | 0.021 | -2.60 | -4.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PPRE__1h` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MTWI__1h` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 2587 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-URBN__1h` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2457 | 2 | 0.0 | 0.00 | -0.713 | -1.063 | -0.43 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JGLE__1h` |
| IDX:BRNA | PT Berlina Tbk | 1992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BRNA__1h` |
| IDX:GZCO | PT Gozco Plantations Tbk | 3129 | 3 | 66.7 | 2.80 | 0.853 | 0.130 | 1.61 | -1.3 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GZCO__1h` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2675 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IPOL__1h` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2838 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PJAA__1h` |
| IDX:KOTA | PT DMS Propertindo Tbk | 2558 | 4 | 50.0 | 1.38 | 0.215 |  | 0.83 | -3.3 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KOTA__1h` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 924 | 2 | 0.0 | 0.00 | -1.039 |  | -2.07 | -2.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WMPP__1h` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 2473 | 0 |  |  |  | 1.914 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SOTS__1h` |
| IDX:CITY | PT Natura City Developments Tbk | 3040 | 0 |  |  |  | -0.332 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CITY__1h` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 3060 | 2 | 50.0 | 2.21 | 0.845 | -0.494 | 0.89 | -0.7 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RSCH__1h` |
| IDX:MPXL | PT MPX Logistics International Tbk | 3101 | 1 | 0.0 | 0.00 | -2.104 | -0.181 | -2.10 | -2.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MPXL__1h` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2438 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SHID__1h` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1813 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SOSS__1h` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2366 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BPFI__1h` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 3119 | 5 | 40.0 | 0.80 | -0.034 | 0.096 | -0.35 | -2.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INDO__1h` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2647 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IKBI__1h` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 2633 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KING__1h` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 3119 | 1 | 0.0 | 0.00 | -1.106 | -0.230 | -1.01 | -1.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASLC__1h` |
| IDX:ASPR | PT Asia Pramulia Tbk | 2177 | 4 | 25.0 | 0.56 | -0.216 | -0.424 | -1.11 | -2.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASPR__1h` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 2834 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CBPE__1h` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 3007 | 1 | 0.0 | 0.00 | -1.730 | 1.366 | -1.53 | -2.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IBOS__1h` |
| IDX:ZONE | PT Mega Perintis Tbk | 2379 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ZONE__1h` |
| IDX:PEVE | PT. Penta Valent Tbk | 2945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PEVE__1h` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 3073 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IRRA__1h` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2918 | 5 | 20.0 | 0.01 | -0.690 | -0.284 | -3.41 | -3.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BELL__1h` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 3121 | 0 |  |  |  | -0.184 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WTON__1h` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 3099 | 5 | 40.0 | 1.13 | 0.052 | -1.082 | 0.31 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VERN__1h` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 2397 | 1 | 0.0 | 0.00 | -0.513 | -0.091 | -0.51 | -0.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ATAP__1h` |
| IDX:SAFE | PT Steady Safe Tbk | 2877 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SAFE__1h` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HDFA__1h` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 2990 | 0 |  |  |  | -1.176 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GUNA__1h` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 3123 | 2 | 0.0 | 0.00 | -0.740 | -0.440 | -1.01 | -1.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMGA__1h` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 2143 | 2 | 0.0 | 0.00 | -1.166 | -0.398 | -1.54 | -1.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WMUU__1h` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 3118 | 2 | 50.0 | 5.82 | 0.815 | 0.070 | 1.03 | -0.8 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-APEX__1h` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 3014 | 0 |  |  |  | 1.808 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AREA__1h` |
| IDX:PBRX | PT Pan Brothers Tbk | 1836 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PBRX__1h` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KONI__1h` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 3113 | 3 | 0.0 | 0.00 | -0.800 |  | -1.62 | -1.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LABS__1h` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PTSP__1h` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2811 | 7 | 28.6 | 0.92 | 0.008 | -1.108 | -0.29 | -3.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SRSN__1h` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2296 | 1 | 100.0 |  | 0.468 |  | 0.47 | -1.0 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BTEK__1h` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 3131 | 9 | 55.6 | 0.86 | -0.004 | -0.668 | -0.48 | -2.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BDKR__1h` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 3130 | 8 | 37.5 | 0.66 | -0.010 | -0.139 | -1.72 | -3.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DEWI__1h` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 2807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASPI__1h` |
| IDX:AWAN | PT Era Digital Media Tbk | 3076 | 1 | 0.0 | 0.00 | -1.178 | -0.766 | -0.65 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AWAN__1h` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2720 | 0 |  |  |  | -1.139 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JECC__1h` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 3012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CLPI__1h` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 2972 | 1 | 100.0 |  | 0.357 | -1.076 | 0.36 | -0.6 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SWID__1h` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 3031 | 0 |  |  |  | -0.537 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BAJA__1h` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 3049 | 0 |  |  |  | -0.396 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GTRA__1h` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 3124 | 4 | 75.0 | 3.12 | 0.772 | 0.033 | 2.30 | -1.1 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UNIQ__1h` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 3084 | 0 |  |  |  | 1.136 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PZZA__1h` |
| IDX:BABY | PT Multitrend Indo Tbk | 3038 | 1 | 0.0 | 0.00 | -1.077 | -0.106 | -1.08 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BABY__1h` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2553 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GTBO__1h` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1709 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-YPAS__1h` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 2225 | 1 | 100.0 |  | 1.864 | 0.537 | 1.44 | -0.4 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PMUI__1h` |
| IDX:WIRG | PT WIR ASIA Tbk | 3132 | 7 | 57.1 | 1.73 | 0.379 | -0.118 | 2.45 | -2.2 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WIRG__1h` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 2780 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMKL__1h` |
| IDX:SEMA | PT Semacom Integrated Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SEMA__1h` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 3068 | 1 | 0.0 | 0.00 | -1.186 | -0.591 | -0.62 | -0.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LIVE__1h` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2919 | 0 |  |  |  | -0.378 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MDKI__1h` |
| IDX:RODA | PT Pikko Land Development Tbk | 2318 | 3 | 33.3 | 0.15 | -0.423 | 0.439 | -1.27 | -2.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RODA__1h` |
| IDX:TRIS | PT Trisula International Tbk | 2872 | 0 |  |  |  | 0.918 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TRIS__1h` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2233 | 5 | 20.0 | 1.03 | 0.010 |  | 0.11 | -3.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BIPP__1h` |
| IDX:PRIM | PT Royal Prima Tbk | 3104 | 4 | 75.0 | 4.99 | 0.860 | -1.114 | 3.98 | -0.9 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PRIM__1h` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2166 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VIVA__1h` |
| IDX:GLVA | PT Galva Technologies Tbk | 2447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GLVA__1h` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 2685 | 2 | 50.0 | 1.85 | 0.452 | 1.909 | 0.88 | -2.7 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FOLK__1h` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 3076 | 5 | 40.0 | 0.17 | -0.537 | -0.339 | -2.58 | -3.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PEGE__1h` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 3124 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CHIP__1h` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2071 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GDYR__1h` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 2220 | 1 | 100.0 |  | 0.280 |  | 0.19 | -0.8 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CHEK__1h` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 2920 | 1 | 0.0 | 0.00 | -1.099 | 1.242 | -1.07 | -1.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IDEA__1h` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IDPR__1h` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2579 | 5 | 20.0 | 0.45 | -0.472 | 0.556 | -2.29 | -4.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PADI__1h` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 1199 | 2 | 0.0 | 0.00 | -0.733 |  | -1.46 | -1.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AKKU__1h` |
| IDX:MDLN | PT Modernland Realty Tbk | 2992 | 0 |  |  |  | -0.573 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MDLN__1h` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 2831 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KMDS__1h` |
| IDX:BAYU | PT Bayu Buana Tbk | 2876 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BAYU__1h` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 3102 | 0 |  |  |  | 0.519 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HAIS__1h` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HYGN__1h` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 3120 | 1 | 100.0 |  | 0.132 | -1.394 | 0.13 | -0.8 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UNTD__1h` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 3042 | 4 | 0.0 | 0.00 | -1.100 | -0.382 | -4.03 | -4.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LEAD__1h` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 2634 | 0 |  |  |  | -0.868 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CRAB__1h` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2979 | 0 |  |  |  | -0.194 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PANR__1h` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 3054 | 0 |  |  |  | 0.416 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NELY__1h` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 3033 | 0 |  |  |  | -0.650 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DGNS__1h` |
| IDX:SULI | PT SLJ Global Tbk | 3052 | 2 | 0.0 | 0.00 | -1.095 | -0.118 | -2.10 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SULI__1h` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 3127 | 3 | 66.7 | 4.51 | 1.050 | 0.116 | 2.60 | -1.4 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ELIT__1h` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 3052 | 2 | 0.0 | 0.00 | -0.335 | -0.587 | -0.67 | -1.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SURI__1h` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2739 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SSTM__1h` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 2906 | 0 |  |  |  | -1.078 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CASH__1h` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2658 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VRNA__1h` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2805 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KBLM__1h` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 3101 | 10 | 20.0 | 0.08 | -0.704 | 0.144 | -5.33 | -5.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GPRA__1h` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 2678 | 0 |  |  |  | -1.107 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SCNP__1h` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2203 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TARA__1h` |
| IDX:EAST | PT Eastparc Hotel Tbk | 3092 | 0 |  |  |  | -1.730 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-EAST__1h` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DART__1h` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 3082 | 4 | 75.0 | 2.11 | 0.348 | 0.273 | 1.21 | -1.6 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MUTU__1h` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 3101 | 2 | 0.0 | 0.00 | -0.791 | -0.340 | -0.95 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AISA__1h` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 2778 | 5 | 40.0 | 1.21 | 0.116 | -0.090 | 0.65 | -2.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FUJI__1h` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 3091 | 3 | 33.3 | 0.07 | -0.419 | 0.849 | -0.74 | -1.8 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NIKL__1h` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 2639 | 0 |  |  |  | 1.921 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FITT__1h` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 2744 | 4 | 25.0 | 0.92 | -0.089 | -0.056 | -0.15 | -3.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KOCI__1h` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 2844 | 2 | 0.0 | 0.00 | -0.571 | -0.635 | -1.14 | -1.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBSS__1h` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2563 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RIGS__1h` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TYRE__1h` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2416 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AKPI__1h` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 2573 | 5 | 40.0 | 1.96 | 0.415 | 1.917 | 2.33 | -2.6 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ZATA__1h` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 2126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HRME__1h` |
| IDX:BOAT | PT Newport Marine Services TBK | 3100 | 0 |  |  |  | -0.003 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BOAT__1h` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 3094 | 0 |  |  |  | 0.407 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MHKI__1h` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 2901 | 1 | 100.0 |  | 1.924 |  | 1.92 | -0.6 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HBAT__1h` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2626 | 5 | 0.0 | 0.00 | -0.748 | 0.138 | -3.59 | -3.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DPUM__1h` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 945 | 1 | 100.0 |  | 1.932 |  | 1.93 | 0.0 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TGUK__1h` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-APLI__1h` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 2638 | 2 | 50.0 | 1.46 | 0.372 |  | 0.70 | -1.5 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UDNG__1h` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 3091 | 9 | 22.2 | 0.36 | -0.433 | -0.429 | -2.63 | -4.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BSML__1h` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 2980 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CCSI__1h` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 2712 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ENAK__1h` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 3028 | 7 | 57.1 | 3.47 | 0.793 | 0.560 | 5.41 | -1.6 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AHAP__1h` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 2575 | 1 | 100.0 |  | 1.919 | 1.039 | 1.92 | -0.3 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HOPE__1h` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 3078 | 4 | 75.0 | 1.81 | 0.383 | -0.471 | 0.88 | -1.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UVCR__1h` |
| IDX:KOKA | PT Koka Indonesia Tbk | 2899 | 3 | 66.7 | 1.68 | 0.422 | -0.940 | 0.73 | -1.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KOKA__1h` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2997 | 2 | 50.0 | 0.57 | -0.275 | -0.503 | -0.42 | -1.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BBRM__1h` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 3070 | 2 | 0.0 | 0.00 | -1.077 | -0.334 | -2.14 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KOBX__1h` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 2920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-UFOE__1h` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 2839 | 0 |  |  |  | -1.064 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ESTA__1h` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 2032 | 1 | 0.0 | 0.00 | -1.045 | 1.911 | -1.04 | -1.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TRUE__1h` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2689 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GOLD__1h` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NASA__1h` |
| IDX:HALO | PT Haloni Jane Tbk | 3003 | 3 | 0.0 | 0.00 | -0.737 | -0.011 | -2.20 | -2.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HALO__1h` |
| IDX:POLA | PT Pool Advista Finance Tbk | 2384 | 2 | 50.0 | 1.78 | 0.430 | -1.050 | 0.84 | -1.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-POLA__1h` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BMSR__1h` |
| IDX:CRSN | PT Carsurin Tbk | 2980 | 0 |  |  |  | 0.964 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CRSN__1h` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 3104 | 2 | 0.0 | 0.00 | -0.708 | -0.980 | -1.41 | -1.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HOKI__1h` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 3093 | 5 | 20.0 | 0.72 | -0.141 | 0.163 | -0.73 | -3.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MSKY__1h` |
| IDX:DYAN | PT Dyandra Media International Tbk | 3075 | 1 | 100.0 |  | 1.898 |  | 1.90 | 0.0 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DYAN__1h` |
| IDX:VAST | PT Vastland Indonesia Tbk | 3026 | 0 |  |  |  | 0.074 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VAST__1h` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 2981 | 4 | 50.0 | 1.47 | 0.198 | -0.964 | 0.98 | -2.9 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMLE__1h` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 2967 | 2 | 0.0 | 0.00 | -1.104 | 0.717 | -1.83 | -1.8 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INOV__1h` |
| IDX:WINE | PT HATTEN BALI Tbk | 2982 | 0 |  |  |  | 0.935 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WINE__1h` |
| IDX:PADA | PT Personel Alih Daya Tbk | 2577 | 4 | 50.0 | 1.72 | 0.414 | 1.073 | 1.62 | -2.3 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PADA__1h` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 3073 | 0 |  |  |  | -0.808 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WEGE__1h` |
| IDX:PIPA | PT Oxala Energy International Tbk | 2667 | 3 | 33.3 | 0.76 | -0.100 | -0.076 | -0.49 | -1.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PIPA__1h` |
| IDX:BATR | PT Benteng Api Technic Tbk | 3054 | 0 |  |  |  | -0.963 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BATR__1h` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 2946 | 1 | 0.0 | 0.00 | -1.097 | 0.421 | -1.09 | -1.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RMKO__1h` |
| IDX:MICE | PT Multi Indocitra Tbk | 2090 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MICE__1h` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 3099 | 1 | 0.0 | 0.00 | -1.083 | -0.581 | -1.08 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KLAS__1h` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 2978 | 3 | 66.7 | 1.84 | 0.311 | -0.542 | 0.91 | -1.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TOSK__1h` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 2980 | 2 | 0.0 | 0.00 | -1.076 | -1.097 | -2.14 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SOFA__1h` |
| IDX:ANDI | PT Andira Agro, Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ANDI__1h` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TRUS__1h` |
| IDX:SATU | PT Kota Satu Properti Tbk | 2891 | 0 |  |  |  | -0.451 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SATU__1h` |
| IDX:JELI | PT Niramas Utama Tbk. | 660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JELI__1h` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 2540 | 2 | 50.0 | 1.84 | 0.413 | -1.069 | 0.88 | -1.0 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KDTN__1h` |
| IDX:PTPS | PT Pulau Subur Tbk | 3098 | 0 |  |  |  | -0.058 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PTPS__1h` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASRM__1h` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 3097 | 2 | 50.0 | 1.77 | 0.424 | 1.151 | 0.83 | -1.1 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MPIX__1h` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 2949 | 2 | 0.0 | 0.00 | -0.848 |  | -1.57 | -1.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NAYZ__1h` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 3005 | 3 | 66.7 | 3.48 | 0.931 | -0.116 | 2.79 | -1.1 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TMPO__1h` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2932 | 0 |  |  |  | -1.087 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CSIS__1h` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SDPC__1h` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 2969 | 3 | 66.7 | 4.93 | 0.905 | -1.085 | 3.08 | -1.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NZIA__1h` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 2543 | 4 | 25.0 | 0.60 | -0.223 | -0.385 | -1.09 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MEJA__1h` |
| IDX:HOMI | PT Grand House Mulia Tbk | 2818 | 0 |  |  |  | 0.120 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HOMI__1h` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 3095 | 1 | 0.0 | 0.00 | -1.087 | 0.636 | -1.09 | -1.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-OKAS__1h` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2383 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PNSE__1h` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 1873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BTON__1h` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2270 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IKAI__1h` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2400 | 6 | 33.3 | 1.10 | 0.010 | -1.086 | 0.42 | -4.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ESTI__1h` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2280 | 1 | 0.0 | 0.00 | -1.083 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KREN__1h` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 3066 | 1 | 0.0 | 0.00 | -1.108 | -1.093 | -0.99 | -1.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DOSS__1h` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 2875 | 3 | 33.3 | 0.06 | -0.647 | -0.063 | -1.42 | -2.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JATI__1h` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 2284 | 4 | 50.0 | 1.46 | 0.186 | -0.090 | 0.72 | -3.1 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CSMI__1h` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 3040 | 4 | 25.0 | 0.82 | -0.188 | 0.915 | -0.55 | -3.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TRON__1h` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AMIN__1h` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 2940 | 1 | 0.0 | 0.00 | -1.097 | -0.859 | -1.09 | -2.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-YOII__1h` |
| IDX:BINO | PT Perma Plasindo Tbk | 2961 | 0 |  |  |  | -0.185 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BINO__1h` |
| IDX:PEHA | PT Phapros Tbk | 2817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PEHA__1h` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 3101 | 4 | 0.0 | 0.00 | -1.033 | -0.295 | -4.07 | -4.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PART__1h` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 2925 | 3 | 0.0 | 0.00 | -1.191 | 0.217 | -3.13 | -3.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SOLA__1h` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 2376 | 4 | 25.0 | 0.52 | -0.340 | -0.174 | -1.49 | -3.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DKHH__1h` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 1693 | 0 |  |  |  | -1.107 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PJHB__1h` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 3092 | 0 |  |  |  | 0.383 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NAIK__1h` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 3084 | 0 |  |  |  | -0.185 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HAJJ__1h` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TFAS__1h` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 3099 | 0 |  |  |  | -1.150 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VTNY__1h` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 3071 | 0 |  |  |  | 0.439 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RELF__1h` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 3102 | 2 | 0.0 | 0.00 | -1.073 | -0.183 | -2.13 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IOTF__1h` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 3101 | 1 | 0.0 | 0.00 | -1.107 | -0.136 | -1.00 | -1.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CGAS__1h` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BPTR__1h` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KBAG__1h` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 2501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IKPM__1h` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASJT__1h` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 2737 | 3 | 0.0 | 0.00 | -1.219 | -0.599 | -2.47 | -2.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-REAL__1h` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 2959 | 3 | 33.3 | 0.38 | -0.141 | -0.128 | -1.31 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BAIK__1h` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SAPX__1h` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LPIN__1h` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 3027 | 0 |  |  |  | -1.078 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WAPO__1h` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1905 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PDES__1h` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-APII__1h` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 2938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BOBA__1h` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 3012 | 1 | 0.0 | 0.00 | -1.056 | 0.416 | -1.06 | -1.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BEER__1h` |
| IDX:MANG | PT Manggung Polahraya Tbk | 3090 | 0 |  |  |  | -0.332 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MANG__1h` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASMI__1h` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2685 | 0 |  |  |  | -1.902 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AIMS__1h` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 2931 | 3 | 33.3 | 1.68 | 0.277 |  | 0.81 | -1.7 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WGSH__1h` |
| IDX:PRDL | PT Prodia Diagnostic Line Tbk | 646 | 0 |  |  |  | -1.118 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PRDL__1h` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 3031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AKSI__1h` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASDM__1h` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CAKK__1h` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 3061 | 0 |  |  |  | 0.430 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-EMDE__1h` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 2273 | 1 | 0.0 | 0.00 | -1.051 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PURA__1h` |
| IDX:CINT | PT Chitose Internasional Tbk | 2956 | 0 |  |  |  | -1.121 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CINT__1h` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 2652 | 1 | 100.0 |  | 0.557 | 0.078 | 0.56 | -0.8 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASHA__1h` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 2818 | 0 |  |  |  | -1.103 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MAXI__1h` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RDTX__1h` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 2146 | 3 | 0.0 | 0.00 | -0.806 |  | -2.40 | -2.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TAMA__1h` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 2359 | 3 | 66.7 | 8.43 | 1.417 | 1.542 | 4.38 | -0.8 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NTBK__1h` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MCAS__1h` |
| IDX:VINS | PT Victoria Insurance Tbk | 2694 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-VINS__1h` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 2920 | 0 |  |  |  | 0.102 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-OBAT__1h` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2952 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HELI__1h` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2604 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INCI__1h` |
| IDX:ERTX | PT Eratex Djaja Tbk | 3075 | 0 |  |  |  | 0.130 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ERTX__1h` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 3102 | 1 | 0.0 | 0.00 | -1.060 | 0.642 | -1.06 | -1.7 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ACRO__1h` |
| IDX:LAPD | PT Leyand International Tbk | 2551 | 3 | 0.0 | 0.00 | -1.084 | -1.062 | -3.22 | -3.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LAPD__1h` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 3047 | 0 |  |  |  | 0.004 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ECII__1h` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MRAT__1h` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 3027 | 0 |  |  |  | -1.072 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ZYRX__1h` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 2985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ITIC__1h` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 2271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SAGE__1h` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 2700 | 1 | 0.0 | 0.00 | -1.114 | -0.576 | -0.95 | -1.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NPGF__1h` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 2767 | 1 | 0.0 | 0.00 | -1.068 | -1.079 | -1.07 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AYLS__1h` |
| IDX:KBLV | PT First Media Tbk | 2674 | 2 | 100.0 |  | 1.896 | 1.893 | 3.58 | 0.0 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KBLV__1h` |
| IDX:TRJA | PT Transkon Jaya Tbk | 2927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TRJA__1h` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 3011 | 0 |  |  |  | 13.588 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LPPS__1h` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 2417 | 3 | 0.0 | 0.00 | -0.935 |  | -2.78 | -3.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-EPAC__1h` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 2927 | 4 | 25.0 | 0.17 | -0.620 | -0.381 | -2.47 | -2.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SLIS__1h` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ASBI__1h` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 884 | 0 |  |  |  | -1.100 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FWCT__1h` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 2966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GRPM__1h` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 2670 | 1 | 0.0 | 0.00 | -1.088 | -1.135 | -1.09 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DADA__1h` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 3014 | 4 | 0.0 | 0.00 | -0.768 | -0.442 | -3.04 | -3.6 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PSDN__1h` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2993 | 0 |  |  |  | 1.837 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RUIS__1h` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 3103 | 3 | 66.7 | 0.77 | -0.173 | 1.762 | -0.18 | -1.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DIVA__1h` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 884 | 1 | 0.0 | 0.00 | -1.097 | -0.585 | -1.09 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DSFI__1h` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 2988 | 7 | 28.6 | 0.31 | -0.474 | -0.974 | -2.54 | -4.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GPSO__1h` |
| IDX:INTD | PT Inter Delta Tbk | 2696 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INTD__1h` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 3088 | 1 | 100.0 |  | 0.369 | 0.564 | 0.26 | -0.4 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WEHA__1h` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 3023 | 1 | 100.0 |  | 1.146 | 0.202 | 0.14 | 0.0 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ATLA__1h` |
| IDX:LION | PT Lion Metal Works Tbk | 2790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LION__1h` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2883 | 0 |  |  |  | -1.102 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LMPI__1h` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 2343 | 0 |  |  |  | 1.189 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NINE__1h` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2530 | 0 |  |  |  | -1.092 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PUDP__1h` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 2663 | 2 | 100.0 |  | 1.897 |  | 3.77 | -1.6 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LUCY__1h` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 3027 | 5 | 20.0 | 0.01 | -0.853 | -0.102 | -4.20 | -4.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FIRE__1h` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 2819 | 0 |  |  |  | -1.142 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KLIN__1h` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 3062 | 3 | 0.0 | 0.00 | -0.848 | -0.285 | -2.52 | -2.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PAMG__1h` |
| IDX:TIRA | PT Tira Austenite Tbk | 2674 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TIRA__1h` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 2674 | 5 | 20.0 | 0.11 | -0.571 | 0.187 | -2.58 | -3.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KAQI__1h` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2489 | 3 | 0.0 | 0.00 | -0.896 | -0.068 | -2.29 | -2.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SDMU__1h` |
| IDX:PTMP | PT Mitra Pack Tbk | 3103 | 4 | 25.0 | 0.20 | -0.589 | -0.980 | -2.28 | -2.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PTMP__1h` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2918 | 0 |  |  |  | -0.127 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KOPI__1h` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 2272 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BAUT__1h` |
| IDX:OBMD | PT OBM Drilchem Tbk | 2994 | 0 |  |  |  | -1.113 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-OBMD__1h` |
| IDX:PTIS | PT Indo Straits Tbk | 769 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PTIS__1h` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 3092 | 1 | 100.0 |  | 1.906 | -0.581 | 1.91 | -0.2 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NASI__1h` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2518 | 3 | 33.3 | 0.08 | -0.653 |  | -1.95 | -2.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LAND__1h` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 2513 | 3 | 0.0 | 0.00 | -1.072 | 0.065 | -3.18 | -3.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-YELO__1h` |
| IDX:MBTO | PT Martina Berto Tbk | 2941 | 1 | 100.0 |  | 1.900 | 0.097 | 1.90 | 0.0 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MBTO__1h` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2454 | 6 | 16.7 | 0.40 | -0.464 | -0.479 | -2.79 | -3.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DFAM__1h` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2189 | 2 | 0.0 | 0.00 | -1.088 | -1.058 | -2.17 | -2.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RBMS__1h` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 2748 | 0 |  |  |  | -0.591 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WOWS__1h` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MSIE__1h` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-FLMC__1h` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 3062 | 5 | 40.0 | 1.35 | 0.363 | 0.097 | 1.16 | -1.6 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-OILS__1h` |
| IDX:PURI | PT Puri Global Sukses Tbk | 2957 | 0 |  |  |  | 0.102 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PURI__1h` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 2787 | 0 |  |  |  | -1.063 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AMMS__1h` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 3100 | 3 | 66.7 | 2.07 | 0.394 | -0.056 | 1.16 | -1.5 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-NANO__1h` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2944 | 0 |  |  |  | 0.235 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GEMA__1h` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PGLI__1h` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2280 | 1 | 0.0 | 0.00 | -1.028 |  | -1.03 | -1.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TAXI__1h` |
| IDX:LABA | PT Green Power Group Tbk | 2664 | 5 | 0.0 | 0.00 | -1.095 | -0.562 | -5.13 | -5.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LABA__1h` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 2555 | 5 | 40.0 | 0.82 | -0.118 | -0.743 | -0.42 | -2.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ESIP__1h` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 2318 | 5 | 40.0 | 0.75 | -0.151 |  | -0.75 | -3.5 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ENZO__1h` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 3061 | 1 | 0.0 | 0.00 | -1.152 | 0.420 | -0.74 | -0.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JAYA__1h` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 3033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SBMA__1h` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 3079 | 2 | 0.0 | 0.00 | -1.088 | 0.023 | -2.12 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ISEA__1h` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 2539 | 4 | 75.0 | 3.69 | 0.742 | 0.117 | 2.96 | -1.4 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MEDS__1h` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 2278 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BAPI__1h` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 2840 | 6 | 33.3 | 0.96 | 0.026 | -0.303 | -0.16 | -3.4 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LAJU__1h` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 3021 | 2 | 50.0 | 1.47 | 0.130 | -0.712 | 0.44 | -1.6 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RGAS__1h` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 2550 | 1 | 0.0 | 0.00 | -1.060 | 0.443 | -1.06 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-GRPH__1h` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 2971 | 0 |  |  |  | -0.072 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SMKM__1h` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2499 | 2 | 50.0 | 1.78 | 0.429 | -1.058 | 0.84 | -1.3 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ICON__1h` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 2996 | 0 |  |  |  | -1.095 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-OLIV__1h` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 2202 | 1 | 0.0 | 0.00 | -1.080 | -0.117 | -1.08 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MERI__1h` |
| IDX:CTTH | PT Citatah Tbk | 2150 | 4 | 25.0 | 0.51 | -0.271 | 0.975 | -1.30 | -2.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CTTH__1h` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 3087 | 2 | 0.0 | 0.00 | -1.068 | -0.299 | -2.12 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PPRI__1h` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 3090 | 1 | 0.0 | 0.00 | -1.170 | -0.898 | -0.67 | -0.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SICO__1h` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 2988 | 7 | 14.3 | 0.32 | -0.591 | -0.124 | -3.92 | -4.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TOOL__1h` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 2278 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WINR__1h` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 3086 | 2 | 50.0 | 1.73 | 0.408 | 0.385 | 0.79 | -1.7 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CHEM__1h` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 2245 | 2 | 0.0 | 0.00 | -1.061 |  | -2.11 | -2.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KKES__1h` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 3099 | 1 | 0.0 | 0.00 | -1.095 | -1.052 | -1.09 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-JAST__1h` |
| IDX:KUAS | PT Ace Oldfields Tbk | 889 | 0 |  |  |  | 0.127 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KUAS__1h` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 1951 | 1 | 100.0 |  | 1.950 |  | 1.95 | -0.5 | 4/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PCAR__1h` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 3017 | 8 | 12.5 | 0.14 | -0.851 | -1.171 | -5.21 | -5.3 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SNLK__1h` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 2817 | 2 | 50.0 | 3.85 | 0.650 | -0.257 | 1.43 | -0.5 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-OPMS__1h` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 3103 | 1 | 0.0 | 0.00 | -1.069 | 2.693 | -1.07 | -1.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-ISAP__1h` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 3009 | 0 |  |  |  | -0.243 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BCIP__1h` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2756 | 0 |  |  |  | -0.225 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LRNA__1h` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2956 | 0 |  |  |  | 0.219 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-INAI__1h` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2633 | 5 | 0.0 | 0.00 | -0.902 | 0.011 | -4.32 | -4.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KIOS__1h` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 2996 | 6 | 50.0 | 2.15 | 0.245 | 0.382 | 1.46 | -1.6 | 5/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KRYA__1h` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 3037 | 1 | 0.0 | 0.00 | -1.093 | -1.102 | -1.09 | -1.1 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PICO__1h` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2268 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MIRA__1h` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 2927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RUNS__1h` |
| IDX:MPOW | PT Megapower Makmur Tbk | 3099 | 3 | 33.3 | 0.03 | -0.730 | 0.457 | -1.69 | -1.7 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-MPOW__1h` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 3077 | 0 |  |  |  | 0.058 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LUCK__1h` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 2951 | 9 | 33.3 | 1.09 | 0.063 | -0.079 | 0.44 | -4.8 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KJEN__1h` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 3042 | 0 |  |  |  | 1.879 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-TNCA__1h` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2580 | 1 | 0.0 | 0.00 | -1.079 | 0.411 | -1.08 | -1.1 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BAPA__1h` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 2820 | 5 | 0.0 | 0.00 | -0.777 | 0.581 | -3.78 | -3.8 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-IKAN__1h` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RCCC__1h` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2988 | 3 | 33.3 | 0.70 | -0.103 |  | -0.63 | -1.9 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-KICI__1h` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1602 | 5 | 20.0 | 0.44 | -0.472 | -1.093 | -2.37 | -3.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-DEFI__1h` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 2609 | 0 |  |  |  | 0.412 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HDIT__1h` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 2999 | 0 |  |  |  | -0.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-SPRE__1h` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 2985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LMAX__1h` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 2933 | 2 | 50.0 | 1.81 | 0.438 | -0.423 | 0.86 | -1.3 | 3/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BRRC__1h` |
| IDX:LOPI | PT Logisticsplus International Tbk | 3057 | 0 |  |  |  | 1.860 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-LOPI__1h` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-HADE__1h` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 2959 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-PLAN__1h` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 3045 | 0 |  |  |  | 1.146 | 0.00 | 0.0 | 2/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-AEGS__1h` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-RICY__1h` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 3087 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-WIDI__1h` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 3056 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-BMBL__1h` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 3105 | 6 | 16.7 | 0.26 | -0.591 | -0.992 | -1.66 | -2.2 | 1/6 | iterate | `batch.db85f78aba83.idx-intraday-squeeze-release__IDX-CLEO__1h` |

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
