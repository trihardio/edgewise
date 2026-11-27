---
type: backtest
strategy: "[[IDX Intraday Prior-Day Low Sweep]]"
symbols: [IDX All IDX]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday Prior-Day Low Sweep IDX All IDX intraday

**Pooled result: works on 134 of 452 stocks with trades (838 tested); pooled OOS expectancy -0.31R over 2309 trades: no edge**

Spec `strategies/idx-intraday-sweep-reclaim.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 838 / 452 / 134 |
| Positive share of stocks with trades | 29.6% |
| Median OOS expectancy (R) | -0.389 |
| Pooled OOS trades | 2309 |
| Pooled OOS expectancy (R) | -0.305 |
| Pooled OOS win rate | 31.2% |
| Pooled OOS profit factor (in R) | 0.60 |
| Average trade, % of the position (net) | -0.78 |
| Average winner, % of the position (net) | 4.66 |
| Trades reaching the 3% minimum | 17.0% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 130 / 924 / -0.331 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 2309 | ✅ |
| min_profit_factor | 1.30 | 0.60 | ❌ |
| max_drawdown_pct | 25 | 99.90 | ❌ |
| min_expectancy_r | 0.15 | -0.30 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.57 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **65,288,241** (-34.71%), max drawdown -37.3%, 517 trades taken, 1792 skipped for no room. Hit the 15.0% drawdown halt on 2026-06-04; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:CSMI | 3 | 100.0 |  | 2.384 |
| IDX:BANK | 3 | 100.0 |  | 1.538 |
| IDX:MMIX | 5 | 80.0 | 34.68 | 1.454 |
| IDX:BOGA | 5 | 80.0 | 3.45 | 1.347 |
| IDX:PMUI | 4 | 75.0 | 8.66 | 1.237 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:COCO | 3 | 0.0 | 0.00 | -1.552 |
| IDX:BMRI | 8 | 0.0 | 0.00 | -1.489 |
| IDX:TOTL | 7 | 0.0 | 0.00 | -1.454 |
| IDX:BRIS | 5 | 0.0 | 0.00 | -1.424 |
| IDX:UNTR | 4 | 0.0 | 0.00 | -1.419 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 3107 | 12 | 33.3 | 0.51 | -0.165 | -1.371 | -1.60 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBCA__1h` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 3106 | 9 | 33.3 | 0.82 | -0.006 | -0.569 | -0.32 | -1.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBRI__1h` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 3106 | 8 | 0.0 | 0.00 | -1.489 | -0.573 | -2.73 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BMRI__1h` |
| IDX:DCII | PT DCI Indonesia Tbk | 1782 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DCII__1h` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 3102 | 7 | 14.3 | 0.39 | -0.496 | -0.450 | -2.11 | -3.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BREN__1h` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2964 | 5 | 40.0 | 1.06 | -0.130 | -1.755 | 0.07 | -1.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BYAN__1h` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 3105 | 10 | 30.0 | 0.26 | -0.774 | -0.594 | -2.54 | -4.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AMMN__1h` |
| IDX:ASII | PT Astra International Tbk | 3104 | 8 | 12.5 | 0.19 | -1.159 | -0.716 | -2.60 | -3.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASII__1h` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 3105 | 5 | 20.0 | 0.08 | -1.103 | -0.528 | -1.20 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TLKM__1h` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2156 | 0 |  |  |  | 2.387 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DNET__1h` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1843 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMMA__1h` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 3105 | 7 | 28.6 | 0.29 | -0.605 | -0.574 | -1.47 | -1.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBNI__1h` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2295 | 1 | 100.0 |  | 2.018 | -0.045 | 0.42 | 0.0 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SRAJ__1h` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1539 | 0 |  |  |  | 0.350 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MPRO__1h` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 3107 | 5 | 60.0 | 1.16 | 0.379 | -0.628 | 0.29 | -3.4 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TPIA__1h` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 3104 | 8 | 37.5 | 0.57 | -0.258 | -0.742 | -1.33 | -2.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DSSA__1h` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2766 | 2 | 50.0 | 1.32 | 0.849 | -0.287 | 0.11 | -1.5 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CASA__1h` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 3105 | 8 | 50.0 | 1.13 | 0.079 | -0.467 | 0.12 | -0.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ICBP__1h` |
| IDX:UNTR | PT United Tractors Tbk | 3103 | 4 | 0.0 | 0.00 | -1.419 | -0.826 | -1.46 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UNTR__1h` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 3105 | 13 | 30.8 | 0.59 | -0.451 | -0.264 | -1.58 | -2.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AADI__1h` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 3105 | 7 | 42.9 | 0.67 | -0.143 | 0.060 | -0.62 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HMSP__1h` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 1865 | 7 | 28.6 | 0.31 | -0.417 | -0.284 | -2.98 | -3.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-EMAS__1h` |
| IDX:BRPT | PT Barito Pacific Tbk | 3105 | 9 | 44.4 | 1.11 | 0.162 | 0.256 | 0.33 | -2.3 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BRPT__1h` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 3106 | 10 | 20.0 | 0.50 | -0.823 | -0.753 | -1.56 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ADRO__1h` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 3104 | 1 | 0.0 | 0.00 | -0.559 | -0.255 | -0.43 | -0.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PANI__1h` |
| IDX:ANTM | PT Antam (Persero) Tbk | 3107 | 8 | 12.5 | 0.13 | -0.875 | -0.436 | -2.47 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ANTM__1h` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 3104 | 7 | 57.1 | 1.15 | 0.367 | -0.329 | 0.20 | -1.1 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INDF__1h` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 3105 | 7 | 28.6 | 0.33 | -0.423 | -0.306 | -0.79 | -1.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UNVR__1h` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 3105 | 5 | 0.0 | 0.00 | -1.424 | -0.590 | -2.59 | -3.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BRIS__1h` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 2791 | 9 | 33.3 | 1.47 | 0.025 | 2.364 | 1.34 | -1.5 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MORA__1h` |
| IDX:BNLI | PT Bank Permata Tbk | 3002 | 0 |  |  |  | 0.422 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BNLI__1h` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 2182 | 3 | 0.0 | 0.00 | -0.678 | -0.768 | -1.44 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CDIA__1h` |
| IDX:BUMI | PT Bumi Resources Tbk | 3108 | 9 | 44.4 | 0.56 | -0.240 | -0.444 | -1.66 | -2.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BUMI__1h` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 2417 | 3 | 0.0 | 0.00 | -0.932 | -1.725 | -0.99 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PGUN__1h` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 3105 | 7 | 28.6 | 0.42 | -0.484 | 0.079 | -1.52 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ADMR__1h` |
| IDX:MEGA | PT Bank Mega Tbk | 2602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MEGA__1h` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 3102 | 13 | 38.5 | 1.33 | -0.288 | -1.008 | 0.88 | -1.4 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BDMN__1h` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 3106 | 9 | 22.2 | 0.60 | -0.476 | -0.843 | -1.15 | -1.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AMRT__1h` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 3105 | 8 | 37.5 | 1.18 | 0.106 | -0.002 | 0.35 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NCKL__1h` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 3105 | 10 | 40.0 | 1.28 | 0.224 | -0.427 | 1.25 | -3.3 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CUAN__1h` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 3103 | 7 | 14.3 | 0.38 | -0.774 | -0.317 | -2.09 | -2.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MDKA__1h` |
| IDX:ISAT | PT Indosat Tbk | 3104 | 9 | 11.1 | 0.18 | -0.852 | -0.570 | -3.10 | -3.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ISAT__1h` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 3106 | 8 | 12.5 | 0.05 | -0.969 | 0.031 | -5.06 | -5.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BRMS__1h` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 3022 | 5 | 60.0 | 2.21 | 0.567 | 0.195 | 1.62 | -1.5 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IMPC__1h` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 3087 | 0 |  |  |  | -0.659 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GEMS__1h` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 3104 | 6 | 16.7 | 0.46 | -0.676 | -0.829 | -0.77 | -1.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BNGA__1h` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 3105 | 7 | 14.3 | 0.53 | -0.286 | -0.459 | -1.26 | -2.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MBMA__1h` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 3104 | 3 | 0.0 | 0.00 | -1.390 | -0.643 | -1.11 | -1.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CPIN__1h` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 3105 | 6 | 50.0 | 0.78 | -0.114 | -0.738 | -0.29 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PGEO__1h` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 3104 | 8 | 25.0 | 0.76 | -0.388 | -0.182 | -0.39 | -1.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PGAS__1h` |
| IDX:INCO | PT Vale Indonesia Tbk | 3102 | 6 | 50.0 | 1.05 | 0.176 | -0.247 | 0.09 | -1.6 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INCO__1h` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 3105 | 12 | 25.0 | 0.22 | -0.803 | -0.371 | -3.01 | -3.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INKP__1h` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 3108 | 4 | 50.0 | 1.32 | 0.392 | -0.804 | 0.24 | -1.4 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KLBF__1h` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 3105 | 11 | 27.3 | 0.51 | -0.494 | -0.814 | -1.88 | -2.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PTBA__1h` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 3104 | 7 | 28.6 | 0.23 | -0.442 | 0.608 | -2.07 | -2.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TAPG__1h` |
| IDX:MYOR | PT Mayora Indah Tbk | 3105 | 5 | 20.0 | 0.42 | -0.602 | -0.710 | -0.93 | -1.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MYOR__1h` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 3105 | 6 | 33.3 | 0.52 | -0.260 | -0.424 | -0.80 | -0.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CMRY__1h` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 3105 | 5 | 0.0 | 0.00 | -0.700 | -0.099 | -1.67 | -2.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-EXCL__1h` |
| IDX:GGRM | PT Gudang Garam Tbk | 3103 | 16 | 43.8 | 1.09 | -0.017 | -0.479 | 0.41 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GGRM__1h` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 3106 | 10 | 30.0 | 0.18 | -0.673 | 0.263 | -2.98 | -3.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MEDC__1h` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 3107 | 0 |  |  |  | -0.595 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GOTO__1h` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 3087 | 3 | 0.0 | 0.00 | -1.239 | -0.747 | -1.99 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TBIG__1h` |
| IDX:BELI | PT Global Digital Niaga Tbk | 3003 | 0 |  |  |  | -0.780 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BELI__1h` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 3105 | 6 | 50.0 | 0.99 | -0.223 | -0.900 | -0.01 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NISP__1h` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 3103 | 11 | 45.5 | 0.34 | -0.459 | -1.545 | -1.34 | -2.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ITMG__1h` |
| IDX:AKRA | PT AKR Corporindo Tbk | 3104 | 10 | 20.0 | 0.28 | -0.519 | -0.426 | -2.12 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AKRA__1h` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BTPN__1h` |
| IDX:PTRO | PT Petrosea Tbk | 3102 | 8 | 12.5 | 0.09 | -0.631 | -0.141 | -4.22 | -4.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PTRO__1h` |
| IDX:FAPA | PT FAP Agri Tbk | 1743 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FAPA__1h` |
| IDX:TINS | PT TIMAH Tbk | 3029 | 11 | 45.5 | 1.47 | 0.221 | -0.227 | 1.01 | -1.3 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TINS__1h` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2148 | 4 | 25.0 | 0.05 | -0.566 | -1.256 | -1.41 | -1.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BINA__1h` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 3104 | 11 | 36.4 | 1.07 | -0.043 | -0.480 | 0.17 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SRTG__1h` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 3104 | 10 | 30.0 | 0.46 | -0.418 | -0.414 | -2.61 | -3.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TOWR__1h` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 3104 | 5 | 40.0 | 1.21 | 0.019 | 0.383 | 0.25 | -1.4 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ENRG__1h` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 3102 | 3 | 0.0 | 0.00 | -1.357 | -0.883 | -1.22 | -1.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MTEL__1h` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 3005 | 8 | 37.5 | 1.20 | -0.043 | -0.423 | 0.70 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JARR__1h` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 3102 | 6 | 33.3 | 0.33 | -0.510 | -0.340 | -1.10 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ULTJ__1h` |
| IDX:ARCI | PT Archi Indonesia Tbk | 3053 | 8 | 25.0 | 0.51 | -0.160 | -0.464 | -2.00 | -3.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ARCI__1h` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 3102 | 4 | 0.0 | 0.00 | -1.015 | -0.124 | -2.73 | -2.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SILO__1h` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 3101 | 12 | 25.0 | 0.47 | -0.554 | -0.450 | -2.06 | -3.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INTP__1h` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 3104 | 11 | 36.4 | 0.46 | -0.188 | 0.928 | -1.78 | -2.3 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MIKA__1h` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1820 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LIFE__1h` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 3103 | 7 | 28.6 | 0.08 | -0.891 | 0.303 | -2.34 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JSMR__1h` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 2981 | 1 | 100.0 |  | 1.459 | -0.475 | 0.44 | -0.2 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MDIY__1h` |
| IDX:AVIA | PT Avia Avian Tbk | 3105 | 9 | 11.1 | 0.13 | -1.139 | -0.118 | -4.83 | -5.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AVIA__1h` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 3105 | 14 | 35.7 | 0.56 | -0.180 | -0.603 | -1.49 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AALI__1h` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 3102 | 2 | 0.0 | 0.00 | -1.256 | -0.789 | -1.20 | -1.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PNBN__1h` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2975 | 3 | 33.3 | 0.68 | 0.249 | -0.688 | -0.42 | -1.6 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMAR__1h` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 3028 | 9 | 44.4 | 1.05 | 0.138 | -0.656 | 0.20 | -3.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VKTR__1h` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 3103 | 7 | 28.6 | 0.38 | -0.638 | -0.724 | -1.34 | -1.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MAPI__1h` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 3104 | 9 | 44.4 | 0.84 | -0.126 | -0.200 | -0.47 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MAPA__1h` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 3104 | 5 | 60.0 | 2.25 | 0.526 | 0.015 | 1.14 | -1.2 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TKIM__1h` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2436 | 4 | 0.0 | 0.00 | -0.859 | -1.088 | -2.66 | -2.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GIAA__1h` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1418 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MKPI__1h` |
| IDX:ADES | PT Akasha Wira International Tbk | 2885 | 5 | 20.0 | 0.20 | -0.808 | -1.114 | -2.61 | -2.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ADES__1h` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 3106 | 1 | 0.0 | 0.00 | -1.096 | -0.313 | -1.10 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-EMTK__1h` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 3104 | 10 | 30.0 | 0.49 | -0.302 | -0.264 | -1.81 | -2.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JPFA__1h` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 2941 | 6 | 83.3 | 7.29 | 0.995 | -0.089 | 5.64 | -2.1 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NSSS__1h` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 289 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BSWD__1h` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2616 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BSIM__1h` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2863 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MLPT__1h` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 3101 | 10 | 50.0 | 0.51 | -0.212 | 0.087 | -1.47 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-POWR__1h` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2813 | 1 | 0.0 | 0.00 | -0.575 |  | -0.12 | -0.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JRPT__1h` |
| IDX:AUTO | PT Astra Otoparts Tbk | 3104 | 8 | 25.0 | 0.10 | -0.953 | -0.852 | -1.57 | -1.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AUTO__1h` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 3105 | 6 | 0.0 | 0.00 | -1.201 | -0.136 | -2.50 | -2.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBTN__1h` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 2955 | 6 | 33.3 | 0.91 | -0.321 | -0.096 | -0.14 | -1.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CBDK__1h` |
| IDX:PWON | PT Pakuwon Jati Tbk | 3106 | 5 | 80.0 | 4.33 | 0.662 | -0.155 | 1.66 | -0.6 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PWON__1h` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2888 | 4 | 25.0 | 0.06 | -0.796 | -0.505 | -0.64 | -0.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MLBI__1h` |
| IDX:SOHO | PT Soho Global Health Tbk | 2608 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SOHO__1h` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 3105 | 6 | 50.0 | 1.25 | 0.002 | -0.087 | 0.26 | -0.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DSNG__1h` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 3102 | 11 | 18.2 | 0.09 | -0.987 | -1.141 | -1.97 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BSSR__1h` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 2674 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MCOL__1h` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 2534 | 7 | 42.9 | 2.20 | 0.511 |  | 3.09 | -1.6 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MGLV__1h` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 3075 | 10 | 30.0 | 0.25 | -0.708 | -0.269 | -3.02 | -3.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CMNT__1h` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 3069 | 1 | 0.0 | 0.00 | -0.316 | -0.562 | -0.28 | -0.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBHI__1h` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 3096 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BNII__1h` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 3013 | 3 | 0.0 | 0.00 | -0.892 | 0.184 | -2.06 | -2.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CARE__1h` |
| IDX:SINI | PT Singaraja Putra Tbk | 2086 | 2 | 0.0 | 0.00 | -1.167 |  | -1.47 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SINI__1h` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 1496 | 2 | 100.0 |  | 0.161 | -0.988 | 0.31 | -0.4 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SUPA__1h` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 2751 | 1 | 0.0 | 0.00 | -1.105 | 0.465 | -1.02 | -1.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PACK__1h` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 3104 | 11 | 18.2 | 0.25 | -0.647 | -0.845 | -2.94 | -3.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BFIN__1h` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 2999 | 4 | 0.0 | 0.00 | -0.876 | -0.228 | -2.54 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ALII__1h` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2504 | 1 | 0.0 | 0.00 | -1.091 |  | -1.09 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BNBR__1h` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2974 | 2 | 50.0 | 1.11 | 0.306 | -0.534 | 0.04 | -0.5 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CITA__1h` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 3096 | 6 | 16.7 | 0.37 | -0.662 | -0.171 | -1.08 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-STAA__1h` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 3108 | 11 | 36.4 | 0.67 | -0.149 | -0.216 | -0.78 | -2.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LSIP__1h` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 3106 | 6 | 33.3 | 0.26 | -0.425 | -0.738 | -1.26 | -2.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMGR__1h` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1500 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBSI__1h` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2928 | 0 |  |  |  | -0.331 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FORU__1h` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 3104 | 3 | 0.0 | 0.00 | -1.182 | -0.459 | -1.92 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BUKA__1h` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2886 | 2 | 0.0 | 0.00 | -0.941 | -0.144 | -1.62 | -1.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AGII__1h` |
| IDX:STTP | PT Siantar Top Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-STTP__1h` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 3104 | 9 | 44.4 | 0.72 | -0.249 | 0.227 | -1.23 | -4.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PSAB__1h` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 2323 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PRAY__1h` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 3105 | 4 | 0.0 | 0.00 | -1.066 | -1.258 | -1.47 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SIDO__1h` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 3101 | 5 | 0.0 | 0.00 | -0.907 | -0.317 | -1.19 | -1.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TSPC__1h` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 2472 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-YUPI__1h` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 2998 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GOOD__1h` |
| IDX:DEWA | PT Darma Henwa Tbk | 3104 | 9 | 44.4 | 1.29 | 0.282 | 0.320 | 1.00 | -2.4 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DEWA__1h` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 3105 | 1 | 100.0 |  | 0.886 | -0.050 | 0.35 | -0.5 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BSDE__1h` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2997 | 1 | 0.0 | 0.00 | -1.656 | -1.939 | -0.25 | -0.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ADMF__1h` |
| IDX:RAJA | PT Rukun Raharja Tbk | 3096 | 6 | 33.3 | 0.74 | -0.232 | -0.300 | -0.74 | -2.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RAJA__1h` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 3102 | 5 | 40.0 | 0.67 | 0.182 | -0.871 | -0.16 | -0.6 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMSM__1h` |
| IDX:SGER | PT Sumber Global Energy Tbk | 3104 | 17 | 17.6 | 0.38 | -0.637 | -0.363 | -5.48 | -7.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SGER__1h` |
| IDX:CTRA | PT Ciputra Development Tbk | 3104 | 4 | 50.0 | 1.40 | 0.196 | -0.016 | 0.31 | -1.2 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CTRA__1h` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2937 | 7 | 28.6 | 0.56 | -0.473 | 0.284 | -1.55 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BUVA__1h` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 3103 | 7 | 57.1 | 1.00 | 0.002 | -0.337 | -0.00 | -1.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SIMP__1h` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 3097 | 7 | 14.3 | 0.04 | -0.614 | -0.424 | -2.18 | -2.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SSMS__1h` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 3105 | 5 | 0.0 | 0.00 | -1.204 | 0.317 | -3.04 | -3.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ESSA__1h` |
| IDX:HRUM | PT Harum Energy Tbk | 3105 | 7 | 71.4 | 3.08 | 0.651 | -0.688 | 2.06 | -0.7 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HRUM__1h` |
| IDX:SCMA | PT Surya Citra Media Tbk | 3105 | 3 | 0.0 | 0.00 | -0.580 | -0.457 | -0.73 | -0.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SCMA__1h` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 3105 | 2 | 0.0 | 0.00 | -1.174 | 0.212 | -1.50 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MIDI__1h` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2912 | 0 |  |  |  | -1.238 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CMNP__1h` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2638 | 5 | 40.0 | 0.42 | -0.274 | -0.336 | -3.12 | -4.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMMT__1h` |
| IDX:INDY | PT. Indika Energy Tbk | 3104 | 9 | 22.2 | 0.12 | -0.873 | -0.976 | -3.72 | -3.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INDY__1h` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2860 | 18 | 38.9 | 1.24 | -0.151 | 0.588 | 1.58 | -4.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PKPK__1h` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 3103 | 6 | 50.0 | 0.47 | -0.648 | -1.020 | -0.95 | -2.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BTPS__1h` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 3105 | 18 | 27.8 | 0.36 | -0.759 | -0.143 | -5.37 | -5.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ERAA__1h` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1302 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DUTI__1h` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 925 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBMD__1h` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 3105 | 12 | 25.0 | 0.61 | -0.649 | -1.965 | -1.78 | -3.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DMAS__1h` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 1819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BMAS__1h` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 3105 | 5 | 20.0 | 0.01 | -0.769 | -0.418 | -1.17 | -1.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BJBR__1h` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 2476 | 5 | 60.0 | 1.32 | 0.188 | 1.020 | 0.42 | -1.3 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NATO__1h` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 3103 | 1 | 100.0 |  | 0.167 | -0.020 | 0.08 | -0.2 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BJTM__1h` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 2057 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CLAY__1h` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2827 | 7 | 14.3 | 0.43 | -0.497 |  | -2.68 | -3.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RISE__1h` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 3104 | 6 | 0.0 | 0.00 | -1.133 | -0.794 | -2.80 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HEAL__1h` |
| IDX:ABMM | PT ABM Investama Tbk | 3100 | 11 | 18.2 | 0.36 | -0.483 | -1.208 | -2.04 | -2.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ABMM__1h` |
| IDX:ARTO | PT Bank Jago Tbk | 3102 | 7 | 28.6 | 1.17 | -0.357 | -1.115 | 0.49 | -3.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ARTO__1h` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 1446 | 2 | 0.0 | 0.00 | -0.796 | -0.055 | -0.65 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RLCO__1h` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1964 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INPP__1h` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2921 | 0 |  |  |  | -0.281 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SGRO__1h` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2438 | 5 | 80.0 | 3.45 | 1.347 | -1.073 | 3.82 | -2.1 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BOGA__1h` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2681 | 0 |  |  |  | 1.176 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SHIP__1h` |
| IDX:BKSL | PT Sentul City Tbk | 3025 | 3 | 33.3 | 0.83 | -0.173 | -0.176 | -0.14 | -1.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BKSL__1h` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 3120 | 2 | 0.0 | 0.00 | -0.973 | 1.342 | -0.79 | -1.1 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TLDN__1h` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 3126 | 1 | 100.0 |  | 2.326 | -0.472 | 1.39 | -1.3 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TCPI__1h` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-EPMT__1h` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TFCO__1h` |
| IDX:RMKE | PT RMK Energy Tbk | 2898 | 2 | 0.0 | 0.00 | -1.222 | -0.300 | -1.43 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RMKE__1h` |
| IDX:TMAS | PT Temas Tbk. | 3123 | 0 |  |  |  | -0.863 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TMAS__1h` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 3130 | 5 | 20.0 | 0.07 | -0.704 | -0.195 | -3.00 | -3.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBKP__1h` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 2818 | 6 | 66.7 | 2.68 | 0.222 | -0.853 | 1.72 | -1.2 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VICI__1h` |
| IDX:POLU | PT Golden Flower Tbk | 2128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-POLU__1h` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 3132 | 4 | 0.0 | 0.00 | -0.958 | 0.391 | -1.52 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ACES__1h` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 3129 | 7 | 14.3 | 0.05 | -0.999 | -0.088 | -3.08 | -3.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HRTA__1h` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 3087 | 0 |  |  |  | -0.118 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MSIN__1h` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 2955 | 6 | 33.3 | 0.46 | -0.252 | -0.466 | -1.59 | -1.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RATU__1h` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-YULE__1h` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 3127 | 3 | 66.7 | 2.20 | 0.424 | -0.314 | 0.72 | -0.7 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CNMA__1h` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 2169 | 2 | 50.0 | 3.78 | 0.405 | -0.744 | 1.67 | -2.2 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-COIN__1h` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 3063 | 5 | 40.0 | 1.63 | 0.221 | -0.422 | 1.23 | -2.1 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BIPI__1h` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2429 | 2 | 0.0 | 0.00 | -0.679 | 0.289 | -0.50 | -0.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MTLA__1h` |
| IDX:PNLF | PT Panin Financial Tbk | 3125 | 2 | 0.0 | 0.00 | -1.225 | -0.589 | -1.07 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PNLF__1h` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2134 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UNIC__1h` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 3117 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MTDL__1h` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 3125 | 8 | 12.5 | 0.19 | -0.710 | -0.371 | -2.53 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMDR__1h` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2987 | 19 | 15.8 | 0.25 | -0.600 | -0.566 | -7.87 | -7.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MBSS__1h` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2524 | 4 | 25.0 | 0.15 | -0.396 | -1.150 | -1.46 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GMFI__1h` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 2296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DMND__1h` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 2604 | 5 | 60.0 | 1.83 | 0.119 | 0.259 | 0.88 | -1.4 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FORE__1h` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 3128 | 12 | 25.0 | 0.44 | -0.680 | 0.765 | -2.41 | -4.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SSIA__1h` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 3094 | 1 | 100.0 |  | 1.526 | -0.632 | 1.47 | -0.4 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WIFI__1h` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 3015 | 2 | 50.0 | 0.62 | -0.187 | -0.571 | -0.41 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-APIC__1h` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 3099 | 6 | 16.7 | 0.06 | -1.091 | -0.104 | -3.77 | -4.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-OMED__1h` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 3123 | 5 | 40.0 | 0.18 | -0.482 | -0.830 | -0.72 | -0.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MPMX__1h` |
| IDX:SMRA | PT Summarecon Agung Tbk | 3127 | 9 | 22.2 | 0.35 | -0.509 | -0.185 | -2.03 | -2.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMRA__1h` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 3104 | 4 | 25.0 | 0.51 | -0.313 |  | -0.92 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PBID__1h` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2451 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BALI__1h` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ALDO__1h` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2895 | 0 |  |  |  | -0.422 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TRIM__1h` |
| IDX:CYBR | PT ITSEC Asia Tbk | 3126 | 2 | 0.0 | 0.00 | -1.249 | -0.093 | -1.47 | -1.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CYBR__1h` |
| IDX:ELSA | PT Elnusa Tbk | 3126 | 5 | 60.0 | 2.54 | 0.534 | -0.063 | 1.57 | -0.6 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ELSA__1h` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TGKA__1h` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 3111 | 0 |  |  |  | -1.117 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DRMA__1h` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 3125 | 15 | 20.0 | 0.45 | -0.589 | -0.327 | -2.34 | -2.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TUGU__1h` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 3012 | 0 |  |  |  | 7.708 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ANJT__1h` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 3123 | 7 | 0.0 | 0.00 | -1.454 | 0.147 | -2.42 | -2.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TOTL__1h` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 2948 | 7 | 14.3 | 0.17 | -0.702 | 0.585 | -3.03 | -4.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INET__1h` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 3106 | 0 |  |  |  | -0.569 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MAYA__1h` |
| IDX:SURE | PT Super Energy Tbk | 1989 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SURE__1h` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 3125 | 12 | 16.7 | 0.30 | -0.734 | -0.551 | -2.59 | -3.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GJTL__1h` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 1770 | 3 | 33.3 | 0.93 | 0.232 |  | -0.10 | -1.5 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UNSP__1h` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 1606 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BPII__1h` |
| IDX:DKFT | PT Central Omega Resources Tbk | 3127 | 7 | 28.6 | 0.65 | -0.068 | -0.982 | -1.29 | -3.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DKFT__1h` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2829 | 1 | 0.0 | 0.00 | -0.316 |  | -0.12 | -0.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CASS__1h` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 2112 | 0 |  |  |  | 0.533 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GGRP__1h` |
| IDX:WBSA | PT BSA Logistics Indonesia Tbk | 993 | 1 | 100.0 |  | 0.132 | 0.088 | 0.06 | -0.0 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WBSA__1h` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 3066 | 0 |  |  |  | -0.345 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ELPI__1h` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 3114 | 16 | 43.8 | 1.24 | 0.191 | -0.533 | 1.62 | -4.3 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HATM__1h` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 3129 | 7 | 57.1 | 1.85 | 0.443 | -0.440 | 1.51 | -1.9 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BULL__1h` |
| IDX:ARKO | PT Arkora Hydro Tbk | 2866 | 6 | 16.7 | 0.13 | -0.834 | -0.364 | -3.88 | -4.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ARKO__1h` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 3073 | 1 | 0.0 | 0.00 | -1.087 | -0.648 | -1.09 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SAME__1h` |
| IDX:LPPF | PT MDS Retailing Tbk | 3126 | 9 | 22.2 | 0.29 | -0.624 | -0.743 | -1.06 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LPPF__1h` |
| IDX:BIRD | PT Blue Bird Tbk | 3125 | 2 | 50.0 | 0.20 | -0.500 | -0.607 | -0.27 | -0.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BIRD__1h` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 2603 | 1 | 0.0 | 0.00 | -0.967 | 0.340 | -0.45 | -0.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MKAP__1h` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 3120 | 11 | 36.4 | 0.49 | -0.459 | 0.647 | -2.02 | -2.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMIL__1h` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 3124 | 13 | 23.1 | 0.11 | -0.620 | -0.885 | -2.79 | -3.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ARNA__1h` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 3111 | 1 | 0.0 | 0.00 | -1.370 | -0.127 | -0.37 | -0.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MSTI__1h` |
| IDX:ARGO | PT Argo Pantes Tbk | 2355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ARGO__1h` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MASB__1h` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 3125 | 12 | 25.0 | 0.61 | -0.289 | -0.379 | -1.48 | -4.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MARK__1h` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 3029 | 0 |  |  |  | 0.527 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PALM__1h` |
| IDX:PSGO | PT Palma Serasih Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PSGO__1h` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 3059 | 7 | 0.0 | 0.00 | -1.115 | -0.073 | -4.84 | -4.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BEEF__1h` |
| IDX:ASGR | PT Astra Graphia Tbk | 3111 | 10 | 30.0 | 0.30 | -0.635 | -0.020 | -2.31 | -3.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASGR__1h` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 3029 | 1 | 0.0 | 0.00 | -1.181 | 0.023 | -0.64 | -0.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JTPE__1h` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 3075 | 0 |  |  |  | -0.983 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AMAR__1h` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 3116 | 2 | 50.0 | 0.86 | -0.154 | -0.065 | -0.40 | -3.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DAAZ__1h` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 2536 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CBUT__1h` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 3121 | 0 |  |  |  | -0.683 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TBLA__1h` |
| IDX:LPLI | PT Star Pacific Tbk | 2662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LPLI__1h` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 2999 | 0 |  |  |  | -0.826 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KEJU__1h` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 3059 | 2 | 0.0 | 0.00 | -0.906 | 0.469 | -1.30 | -1.6 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KRAS__1h` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 3129 | 9 | 44.4 | 0.81 | -0.004 | -0.533 | -0.40 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WIIM__1h` |
| IDX:FILM | PT.MD Entertainment Tbk | 2896 | 1 | 0.0 | 0.00 | -1.198 | -0.151 | -0.59 | -0.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FILM__1h` |
| IDX:JECX | PT Nitrasanata Dharma | 680 | 1 | 0.0 | 0.00 | -3.952 | -0.725 | -2.80 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JECX__1h` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 3128 | 2 | 0.0 | 0.00 | -0.583 | 0.088 | -1.16 | -2.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KPIG__1h` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ABDA__1h` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 3129 | 2 | 50.0 | 0.62 | -0.230 | -0.766 | -0.31 | -1.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LPKR__1h` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 3111 | 0 |  |  |  | -0.581 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NOBU__1h` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 3124 | 9 | 33.3 | 0.60 | -0.314 | -0.570 | -1.05 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KEEN__1h` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 3107 | 12 | 41.7 | 1.15 | 0.075 | -0.927 | 0.43 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PRDA__1h` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2516 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JSPT__1h` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 3121 | 7 | 42.9 | 1.61 | 0.260 | 0.270 | 1.39 | -1.2 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TOBA__1h` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ROCK__1h` |
| IDX:NIRO | PT City Retail Developments Tbk | 2340 | 0 |  |  |  | -1.262 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NIRO__1h` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DAYA__1h` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 3106 | 3 | 0.0 | 0.00 | -1.330 | -0.324 | -1.23 | -1.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ISSP__1h` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 3128 | 0 |  |  |  | -0.282 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AGRO__1h` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 3067 | 1 | 100.0 |  | 2.222 | -0.807 | 0.82 | -0.0 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IMAS__1h` |
| IDX:SOCI | PT Soechi Lines Tbk | 3060 | 7 | 57.1 | 1.16 | -0.092 | 0.397 | 0.25 | -1.4 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SOCI__1h` |
| IDX:MDLA | PT Medela Potentia Tbk | 2588 | 0 |  |  |  | -0.632 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MDLA__1h` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 2896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SAMF__1h` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 2600 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SFAN__1h` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 2195 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PNGO__1h` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 3119 | 2 | 0.0 | 0.00 | -1.299 | -1.466 | -0.28 | -0.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HEXA__1h` |
| IDX:ARII | PT Atlas Resources Tbk | 2902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ARII__1h` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 3108 | 0 |  |  |  | -0.965 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AGRS__1h` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 3040 | 5 | 20.0 | 0.77 | -0.258 | -0.066 | -0.55 | -1.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BWPT__1h` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 3099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TOTO__1h` |
| IDX:UANG | PT Pakuan Tbk | 2784 | 4 | 25.0 | 1.01 | -0.171 | -0.425 | 0.01 | -0.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UANG__1h` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2507 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PORT__1h` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2678 | 3 | 0.0 | 0.00 | -0.459 | 0.108 | -0.94 | -1.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IATA__1h` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2301 | 1 | 0.0 | 0.00 | -1.090 |  | -1.09 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MDIA__1h` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2993 | 0 |  |  |  | -1.129 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BNBA__1h` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2582 | 8 | 12.5 | 0.22 | -0.743 | -0.832 | -3.80 | -3.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PSKT__1h` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MAPB__1h` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 3116 | 0 |  |  |  | -6.773 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ROTI__1h` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 3075 | 1 | 0.0 | 0.00 | -1.274 | 0.341 | -0.46 | -0.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INPC__1h` |
| IDX:PNIN | PT Paninvest Tbk | 3077 | 0 |  |  |  | 0.381 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PNIN__1h` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 3134 | 2 | 0.0 | 0.00 | -1.187 | 0.035 | -1.51 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBYB__1h` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2941 | 4 | 25.0 | 0.87 | -0.268 | -0.362 | -0.30 | -2.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CENT__1h` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SDRA__1h` |
| IDX:MGRO | PT Mahkota Group Tbk | 2881 | 9 | 55.6 | 0.70 | -0.150 | -0.478 | -0.61 | -1.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MGRO__1h` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 3102 | 0 |  |  |  | -0.767 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GOLF__1h` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 3120 | 3 | 100.0 |  | 1.538 | -0.814 | 2.54 | -0.4 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BANK__1h` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 3014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MBAP__1h` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BESS__1h` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 3122 | 2 | 100.0 |  | 0.313 | 0.412 | 0.15 | -0.4 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RALS__1h` |
| IDX:NICL | PT PAM Mineral Tbk | 3068 | 3 | 0.0 | 0.00 | -1.128 | -0.491 | -2.61 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NICL__1h` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 3121 | 4 | 0.0 | 0.00 | -0.954 | -0.568 | -1.73 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WINS__1h` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 3130 | 5 | 20.0 | 0.50 | -0.766 | -0.451 | -1.08 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KIJA__1h` |
| IDX:LINK | PT Link Net Tbk | 2356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LINK__1h` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FISH__1h` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 357 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BLTZ__1h` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SKRN__1h` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 3113 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MCOR__1h` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2548 | 2 | 0.0 | 0.00 | -0.541 |  | -0.99 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ALKA__1h` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-OMRE__1h` |
| IDX:MYOH | PT Samindo Resources Tbk | 2567 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MYOH__1h` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1961 | 0 |  |  |  | -1.184 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BCIC__1h` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 3050 | 0 |  |  |  | 0.014 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LPCK__1h` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2991 | 3 | 33.3 | 0.32 | -0.691 | -0.255 | -0.74 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FPNI__1h` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2556 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BUKK__1h` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2690 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SCCO__1h` |
| IDX:VICO | PT Victoria Investama Tbk | 2882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VICO__1h` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 3122 | 0 |  |  |  | -1.293 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MAHA__1h` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 3049 | 20 | 45.0 | 0.75 | -0.041 | -0.352 | -1.31 | -3.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AYAM__1h` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1456 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BRAM__1h` |
| IDX:EURO | PT Estee Gold Feet Tbk | 2827 | 6 | 33.3 | 0.55 | 0.175 | 0.542 | -1.14 | -3.0 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-EURO__1h` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 3097 | 0 |  |  |  | -0.474 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CPRO__1h` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 2912 | 8 | 37.5 | 0.45 | -0.211 | 0.793 | -1.29 | -1.4 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MSJA__1h` |
| IDX:BGTG | PT Bank Ganesha Tbk | 3126 | 2 | 50.0 | 0.35 | -0.118 | -0.631 | -0.08 | -1.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BGTG__1h` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 3126 | 2 | 50.0 | 0.17 | -0.409 | -0.166 | -0.89 | -1.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-APLN__1h` |
| IDX:KAEF | PT Kimia Farma Tbk | 3055 | 3 | 0.0 | 0.00 | -1.176 | -0.239 | -1.97 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KAEF__1h` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2832 | 0 |  |  |  | 0.644 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMDM__1h` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2664 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AMAG__1h` |
| IDX:KINO | PT Kino Indonesia Tbk | 2376 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KINO__1h` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 3125 | 0 |  |  |  | -0.531 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASRI__1h` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 3125 | 0 |  |  |  | -0.267 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IPCC__1h` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 3126 | 2 | 0.0 | 0.00 | -1.351 | -0.319 | -1.25 | -1.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASSA__1h` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2462 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BOLT__1h` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 3053 | 1 | 0.0 | 0.00 | -0.625 | -0.579 | -0.39 | -0.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PBSA__1h` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 2933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IFII__1h` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DVLA__1h` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KMTR__1h` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 3061 | 0 |  |  |  | 0.548 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BACA__1h` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 2976 | 5 | 60.0 | 2.90 | 0.304 | -0.392 | 1.33 | -0.7 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DGWG__1h` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 3028 | 7 | 28.6 | 0.73 | -0.066 | -0.748 | -1.19 | -3.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TEBE__1h` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LPGI__1h` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 3101 | 5 | 0.0 | 0.00 | -0.820 | -0.207 | -3.20 | -3.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JAWA__1h` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 2658 | 12 | 33.3 | 0.59 | -0.279 | -0.218 | -1.90 | -3.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CBRE__1h` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 3107 | 0 |  |  |  | 0.515 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DNAR__1h` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 3031 | 0 |  |  |  | -0.795 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MMLP__1h` |
| IDX:BMHS | PT Bundamedik Tbk | 3081 | 0 |  |  |  | 0.826 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BMHS__1h` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PSSI__1h` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 2938 | 3 | 33.3 | 0.32 | -0.566 | -0.322 | -0.94 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DOOH__1h` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 3112 | 3 | 0.0 | 0.00 | -0.866 | -0.763 | -1.85 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BLES__1h` |
| IDX:BISI | PT BISI International Tbk | 3049 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BISI__1h` |
| IDX:VISI | PT Satu Visi Putra Tbk | 3000 | 7 | 28.6 | 0.81 | -0.138 | -1.081 | -0.83 | -3.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VISI__1h` |
| IDX:MTMH | PT Murni Sadar Tbk | 2443 | 0 |  |  |  | -1.544 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MTMH__1h` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CTBN__1h` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 3107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SPTO__1h` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2614 | 0 |  |  |  | -0.192 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INDR__1h` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 2701 | 0 |  |  |  | -0.923 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PMJS__1h` |
| IDX:NICK | PT Charnic Capital Tbk | 1941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NICK__1h` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 3070 | 0 |  |  |  | -1.453 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UCID__1h` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 3012 | 5 | 80.0 | 34.68 | 1.454 | -0.226 | 4.21 | -0.5 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MMIX__1h` |
| IDX:IFSH | PT Ifishdeco Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IFSH__1h` |
| IDX:MERK | PT Merck Tbk | 2593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MERK__1h` |
| IDX:VOKS | PT Voksel Electric Tbk | 2866 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VOKS__1h` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 3113 | 3 | 0.0 | 0.00 | -0.954 | -0.420 | -1.35 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IMJS__1h` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 3124 | 6 | 33.3 | 0.27 | -0.968 | -0.280 | -2.89 | -4.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ERAL__1h` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 2987 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SUNI__1h` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 3127 | 0 |  |  |  | -0.097 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KKGI__1h` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 3089 | 0 |  |  |  | -0.519 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BKSW__1h` |
| IDX:KETR | PT Ketrosden Triasmitra | 3057 | 10 | 30.0 | 1.33 | -0.039 | -0.137 | 1.55 | -3.7 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KETR__1h` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 3025 | 3 | 33.3 | 1.69 | 0.308 | -0.173 | 0.50 | -0.8 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HUMI__1h` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 3098 | 4 | 25.0 | 1.12 | 0.082 | -0.365 | 0.18 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NICE__1h` |
| IDX:PYFA | PT Pyridam Farma Tbk | 3048 | 8 | 25.0 | 0.72 | -0.252 | -0.277 | -1.20 | -2.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PYFA__1h` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2808 | 3 | 33.3 | 0.77 | 0.018 | -0.708 | -0.40 | -1.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MINA__1h` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2719 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SONA__1h` |
| IDX:INDS | PT Indospring Tbk | 2955 | 1 | 0.0 | 0.00 | -1.174 | -1.237 | -0.66 | -0.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INDS__1h` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FMII__1h` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CSAP__1h` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2298 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BHIT__1h` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AMFG__1h` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2299 | 1 | 0.0 | 0.00 | -1.745 |  | -1.75 | -3.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BEKS__1h` |
| IDX:TRST | PT Trias Sentosa Tbk | 1904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TRST__1h` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 3008 | 0 |  |  |  | -0.624 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PNBS__1h` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2959 | 1 | 100.0 |  | 2.376 | -0.900 | 2.06 | -1.1 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DWGL__1h` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2749 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DLTA__1h` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 2644 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AGAR__1h` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 2949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MKTR__1h` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2975 | 3 | 0.0 | 0.00 | -0.778 | -0.227 | -1.58 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FAST__1h` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 2981 | 0 |  |  |  | -0.443 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CSRA__1h` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 2868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DEPO__1h` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RONY__1h` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 3122 | 0 |  |  |  | -0.012 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CFIN__1h` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 3104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IPCM__1h` |
| IDX:BVIC | PT Bank Victoria International Tbk | 3109 | 0 |  |  |  | -0.994 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BVIC__1h` |
| IDX:ACST | PT Acset Indonusa Tbk | 2649 | 0 |  |  |  | -1.154 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ACST__1h` |
| IDX:NEST | PT Esta Indonesia Tbk | 3108 | 15 | 53.3 | 0.37 | -0.825 | -0.118 | -4.17 | -4.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NEST__1h` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KBLI__1h` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-POLI__1h` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 3067 | 0 |  |  |  | -0.658 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CARS__1h` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2639 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CEKA__1h` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2214 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-STAR__1h` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HERO__1h` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 3123 | 3 | 0.0 | 0.00 | -0.576 | 0.272 | -0.92 | -1.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JKON__1h` |
| IDX:LTLS | PT Lautan Luas Tbk | 2655 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LTLS__1h` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 3126 | 2 | 0.0 | 0.00 | -1.187 | -0.548 | -1.54 | -1.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MAIN__1h` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 3127 | 1 | 0.0 | 0.00 | -1.450 | -0.133 | -0.46 | -0.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMBR__1h` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 3084 | 6 | 33.3 | 0.40 | -0.345 | -1.288 | -2.11 | -2.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PTSN__1h` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 2566 | 2 | 100.0 |  | 1.509 | -1.064 | 2.75 | -0.6 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASLI__1h` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 2484 | 7 | 42.9 | 1.09 | 0.282 | 0.623 | 0.25 | -1.5 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IRSX__1h` |
| IDX:DATA | PT Remala Abadi Tbk | 2995 | 4 | 25.0 | 0.43 | -0.689 | -0.851 | -1.12 | -2.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DATA__1h` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 2665 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TRGU__1h` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SIPD__1h` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 2960 | 2 | 50.0 | 0.30 | -0.337 | -0.742 | -0.62 | -0.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NETV__1h` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2615 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NFCX__1h` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2873 | 4 | 25.0 | 0.18 | -0.659 | 0.064 | -1.54 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GSMF__1h` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ATIC__1h` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MLIA__1h` |
| IDX:PANS | PT Panin Sekuritas Tbk | 3055 | 1 | 0.0 | 0.00 | -1.457 |  | -0.31 | -0.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PANS__1h` |
| IDX:DILD | PT Intiland Development Tbk | 3126 | 4 | 0.0 | 0.00 | -1.243 | -0.514 | -2.00 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DILD__1h` |
| IDX:GTSI | PT GTS Internasional Tbk | 2731 | 3 | 66.7 | 1.60 | 0.663 | 0.249 | 0.64 | -1.4 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GTSI__1h` |
| IDX:RANS | PT Rans Entertainmen Indonesia Tbk | 659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RANS__1h` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 1927 | 1 | 0.0 | 0.00 | -1.156 |  | -0.72 | -0.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BKDP__1h` |
| IDX:SKLT | PT Sekar Laut Tbk | 2883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SKLT__1h` |
| IDX:BMTR | PT Global Mediacom Tbk | 3129 | 1 | 100.0 |  | 0.683 | -0.796 | 0.51 | -0.3 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BMTR__1h` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 2217 | 0 |  |  |  | -1.156 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BLOG__1h` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 3094 | 8 | 25.0 | 0.52 | -0.316 | -0.692 | -2.25 | -3.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-OASA__1h` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 2774 | 3 | 0.0 | 0.00 | -1.552 | -1.219 | -3.27 | -3.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-COCO__1h` |
| IDX:ARTA | PT Arthavest Tbk | 1883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ARTA__1h` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 2192 | 0 |  |  |  | -1.067 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PSAT__1h` |
| IDX:EKAD | PT Ekadharma International Tbk | 2977 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-EKAD__1h` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2957 | 7 | 57.1 | 1.88 | 0.533 | 0.743 | 1.80 | -1.8 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NRCA__1h` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 3058 | 0 |  |  |  | -0.060 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BABP__1h` |
| IDX:TPMA | PT Trans Power Marine Tbk | 3125 | 5 | 20.0 | 0.21 | -0.625 | -2.022 | -0.91 | -1.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TPMA__1h` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2870 | 0 |  |  |  | 0.020 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GWSA__1h` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TIFA__1h` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1662 | 4 | 25.0 | 0.90 | -0.053 |  | -0.25 | -2.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SQMI__1h` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1862 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TCID__1h` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2989 | 0 |  |  |  | -0.253 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ITMA__1h` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 3128 | 1 | 0.0 | 0.00 | -1.253 | -0.474 | -0.71 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MNCN__1h` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 3130 | 3 | 66.7 | 3.60 | 0.394 | -0.008 | 1.38 | -1.2 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BEST__1h` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 930 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RSGK__1h` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 3116 | 1 | 0.0 | 0.00 | -0.648 | -0.485 | -0.65 | -0.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WOOD__1h` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2845 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WOMF__1h` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 2711 | 0 |  |  |  | -0.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MINE__1h` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 3031 | 0 |  |  |  | 0.716 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PDPP__1h` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 2832 | 6 | 66.7 | 6.43 | 0.856 | -0.303 | 5.04 | -1.4 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-STRK__1h` |
| IDX:BBLD | PT Buana Finance Tbk | 1889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBLD__1h` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2720 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BUDI__1h` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 2918 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BUAH__1h` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 3128 | 0 |  |  |  | -0.428 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DOID__1h` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 2965 | 5 | 20.0 | 0.32 | -0.281 | -1.149 | -1.92 | -3.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TRIN__1h` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 3006 | 2 | 50.0 | 2.90 | 0.661 | -0.479 | 1.59 | -1.0 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GRIA__1h` |
| IDX:PTPW | PT Pratama Widya Tbk | 1446 | 1 | 0.0 | 0.00 | -0.657 |  | -0.65 | -0.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PTPW__1h` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LFLO__1h` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 3098 | 4 | 25.0 | 0.10 | -0.574 | -0.127 | -1.78 | -1.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DMMX__1h` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 3095 | 3 | 33.3 | 0.43 | -0.135 | -0.378 | -0.35 | -1.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BSBK__1h` |
| IDX:TALF | PT Tunas Alfin Tbk | 2575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TALF__1h` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 960 | 2 | 50.0 | 0.76 | -0.056 |  | -0.11 | -1.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PPRO__1h` |
| IDX:MLPL | PT Multipolar Tbk | 3122 | 2 | 50.0 | 1.92 | 0.722 | 0.165 | 0.63 | -0.9 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MLPL__1h` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 3090 | 0 |  |  |  | -1.011 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RAAM__1h` |
| IDX:HGII | PT Hero Global Investment Tbk | 2965 | 0 |  |  |  | -0.722 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HGII__1h` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 3074 | 4 | 25.0 | 0.11 | -0.887 | 1.048 | -1.34 | -1.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DGIK__1h` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2441 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GHON__1h` |
| IDX:BACH | PT Bach Multi Global Tbk. | 673 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BACH__1h` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1865 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RELI__1h` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2796 | 0 |  |  |  | 0.054 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MPPA__1h` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 3110 | 0 |  |  |  | -1.247 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AXIO__1h` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2294 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ELTY__1h` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TAMU__1h` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 2841 | 8 | 37.5 | 1.20 | 0.307 | 0.839 | 0.73 | -2.7 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BLUE__1h` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2320 | 3 | 0.0 | 0.00 | -1.172 |  | -2.02 | -2.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MGNA__1h` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 2993 | 0 |  |  |  | 0.185 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BOLA__1h` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 3037 | 0 |  |  |  | 0.298 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BCAP__1h` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2841 | 0 |  |  |  | -0.428 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SKBM__1h` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2941 | 3 | 66.7 | 1.01 | -0.196 | 0.439 | 0.01 | -1.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GDST__1h` |
| IDX:GULA | PT Aman Agrindo Tbk | 3102 | 10 | 70.0 | 3.99 | 0.704 | 0.002 | 5.62 | -1.6 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GULA__1h` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2540 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TBMS__1h` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 3113 | 0 |  |  |  | -0.627 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CAMP__1h` |
| IDX:SPMA | PT Suparma Tbk | 3009 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SPMA__1h` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 2252 | 0 |  |  |  | -0.697 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PGJO__1h` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2453 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RANC__1h` |
| IDX:MITI | PT Mitra Investindo Tbk | 3076 | 6 | 16.7 | 0.02 | -1.254 | 0.145 | -5.58 | -5.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MITI__1h` |
| IDX:FUTR | PT Futura Energi Global Tbk | 2949 | 3 | 33.3 | 1.46 | 0.037 | 0.565 | 0.74 | -1.6 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FUTR__1h` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 2794 | 0 |  |  |  | -0.855 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KSIX__1h` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 3095 | 0 |  |  |  | -0.727 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JIHD__1h` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2238 | 1 | 0.0 | 0.00 | -1.284 |  | -1.28 | -1.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BLTA__1h` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2117 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GMTD__1h` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2988 | 9 | 33.3 | 1.20 | 0.043 | -0.581 | 0.74 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MOLI__1h` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2969 | 0 |  |  |  | 0.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ADMG__1h` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 2906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AMOR__1h` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 2292 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IPTV__1h` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 2997 | 0 |  |  |  | 0.664 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AMAN__1h` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KDSI__1h` |
| IDX:EMMI | PT Esa Medika Mandiri Tbk | 673 | 0 |  |  |  | -1.157 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-EMMI__1h` |
| IDX:PPRE | PT PP Presisi Tbk | 3101 | 7 | 0.0 | 0.00 | -1.027 | 0.208 | -5.08 | -5.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PPRE__1h` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MTWI__1h` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 2587 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-URBN__1h` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2457 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JGLE__1h` |
| IDX:BRNA | PT Berlina Tbk | 1992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BRNA__1h` |
| IDX:GZCO | PT Gozco Plantations Tbk | 3129 | 4 | 25.0 | 0.18 | -0.693 | -0.529 | -1.56 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GZCO__1h` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2675 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IPOL__1h` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2838 | 0 |  |  |  | -0.492 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PJAA__1h` |
| IDX:KOTA | PT DMS Propertindo Tbk | 2539 | 7 | 28.6 | 0.92 | -0.059 | -1.050 | -0.34 | -2.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KOTA__1h` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 910 | 1 | 0.0 | 0.00 | -1.330 |  | -1.33 | -1.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WMPP__1h` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 2456 | 0 |  |  |  | -1.007 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SOTS__1h` |
| IDX:CITY | PT Natura City Developments Tbk | 3016 | 0 |  |  |  | -0.401 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CITY__1h` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 3037 | 11 | 45.5 | 1.88 | 0.377 | -0.615 | 2.15 | -2.6 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RSCH__1h` |
| IDX:MPXL | PT MPX Logistics International Tbk | 3080 | 2 | 100.0 |  | 1.415 | -0.456 | 2.60 | -1.4 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MPXL__1h` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SHID__1h` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1803 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SOSS__1h` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2349 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BPFI__1h` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 3097 | 9 | 33.3 | 1.01 | 0.022 | -0.979 | 0.02 | -1.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INDO__1h` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2629 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IKBI__1h` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 2614 | 3 | 33.3 | 1.35 | 0.196 |  | 0.30 | -0.9 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KING__1h` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 3096 | 2 | 50.0 | 2.86 | 0.086 | -0.950 | 0.22 | -0.6 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASLC__1h` |
| IDX:ASPR | PT Asia Pramulia Tbk | 2157 | 5 | 20.0 | 1.30 | 0.115 | -0.188 | 0.41 | -1.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASPR__1h` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 2816 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CBPE__1h` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 2990 | 5 | 20.0 | 0.43 | -0.488 | -0.312 | -2.45 | -4.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IBOS__1h` |
| IDX:ZONE | PT Mega Perintis Tbk | 2356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ZONE__1h` |
| IDX:PEVE | PT. Penta Valent Tbk | 2924 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PEVE__1h` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 3051 | 0 |  |  |  | 0.116 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IRRA__1h` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2898 | 6 | 16.7 | 0.07 | -0.762 | -0.189 | -2.93 | -3.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BELL__1h` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 3103 | 0 |  |  |  | -0.509 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WTON__1h` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 3076 | 6 | 33.3 | 0.39 | -0.583 | -0.824 | -1.60 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VERN__1h` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 2375 | 0 |  |  |  | -0.286 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ATAP__1h` |
| IDX:SAFE | PT Steady Safe Tbk | 2864 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SAFE__1h` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2642 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HDFA__1h` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 2972 | 0 |  |  |  | -1.303 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GUNA__1h` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 3101 | 6 | 16.7 | 0.33 | -0.654 | -0.140 | -1.82 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMGA__1h` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 2122 | 4 | 50.0 | 1.70 | 0.371 | -0.994 | 1.12 | -1.1 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WMUU__1h` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 3091 | 5 | 60.0 | 1.92 | 0.416 | -0.483 | 0.84 | -1.0 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-APEX__1h` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 2991 | 0 |  |  |  | -0.366 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AREA__1h` |
| IDX:PBRX | PT Pan Brothers Tbk | 1820 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PBRX__1h` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KONI__1h` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 3092 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LABS__1h` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PTSP__1h` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2789 | 3 | 66.7 | 3.75 | 0.825 | -0.165 | 2.28 | -1.7 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SRSN__1h` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2281 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BTEK__1h` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 3104 | 11 | 27.3 | 0.50 | -0.301 | 0.005 | -2.42 | -3.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BDKR__1h` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 3103 | 17 | 41.2 | 1.30 | -0.006 | 0.462 | 1.36 | -3.5 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DEWI__1h` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 2781 | 1 | 100.0 |  | 2.413 |  | 2.41 | -0.9 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASPI__1h` |
| IDX:AWAN | PT Era Digital Media Tbk | 3055 | 1 | 100.0 |  | 0.189 | -0.456 | 0.19 | -0.3 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AWAN__1h` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2702 | 0 |  |  |  | -0.766 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JECC__1h` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CLPI__1h` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 2950 | 5 | 20.0 | 0.69 | -0.137 | -0.148 | -0.43 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SWID__1h` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 3007 | 3 | 33.3 | 0.60 | -0.311 | 0.208 | -0.83 | -3.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BAJA__1h` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 3030 | 0 |  |  |  | -0.844 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GTRA__1h` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 3102 | 3 | 0.0 | 0.00 | -0.811 | -0.755 | -1.79 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UNIQ__1h` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 3064 | 0 |  |  |  | -0.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PZZA__1h` |
| IDX:BABY | PT Multitrend Indo Tbk | 3014 | 3 | 66.7 | 5.15 | 0.717 | 0.526 | 2.48 | -0.6 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BABY__1h` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2552 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GTBO__1h` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-YPAS__1h` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 2204 | 4 | 75.0 | 8.66 | 1.237 | -0.329 | 2.71 | -0.5 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PMUI__1h` |
| IDX:WIRG | PT WIR ASIA Tbk | 3106 | 6 | 50.0 | 1.40 | 0.242 | 0.713 | 0.91 | -2.4 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WIRG__1h` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 2760 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMKL__1h` |
| IDX:SEMA | PT Semacom Integrated Tbk | 3004 | 1 | 0.0 | 0.00 | -0.139 | -0.677 | -0.12 | -0.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SEMA__1h` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 3048 | 0 |  |  |  | -0.390 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LIVE__1h` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2903 | 0 |  |  |  | 0.562 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MDKI__1h` |
| IDX:RODA | PT Pikko Land Development Tbk | 2292 | 4 | 25.0 | 1.34 | 0.029 |  | 0.38 | -2.2 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RODA__1h` |
| IDX:TRIS | PT Trisula International Tbk | 2852 | 0 |  |  |  | -0.379 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TRIS__1h` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2212 | 4 | 25.0 | 0.24 | -0.686 |  | -2.03 | -3.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BIPP__1h` |
| IDX:PRIM | PT Royal Prima Tbk | 3080 | 5 | 40.0 | 1.31 | 0.134 | 0.073 | 0.51 | -1.9 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PRIM__1h` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2149 | 1 | 0.0 | 0.00 | -1.074 |  | -1.07 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VIVA__1h` |
| IDX:GLVA | PT Galva Technologies Tbk | 2431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GLVA__1h` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 2659 | 7 | 28.6 | 1.14 | 0.158 | -0.965 | 0.58 | -2.4 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FOLK__1h` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 3054 | 8 | 25.0 | 0.44 | -0.390 | 0.613 | -2.10 | -3.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PEGE__1h` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 3099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CHIP__1h` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2059 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GDYR__1h` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 2199 | 1 | 100.0 |  | 1.547 | -0.573 | 1.00 | -0.4 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CHEK__1h` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 2894 | 0 |  |  |  | -0.937 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IDEA__1h` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IDPR__1h` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2558 | 3 | 0.0 | 0.00 | -1.226 | -1.153 | -2.80 | -2.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PADI__1h` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 1196 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AKKU__1h` |
| IDX:MDLN | PT Modernland Realty Tbk | 2971 | 0 |  |  |  | -0.558 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MDLN__1h` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 2815 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KMDS__1h` |
| IDX:BAYU | PT Bayu Buana Tbk | 2856 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BAYU__1h` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 3082 | 0 |  |  |  | -0.558 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HAIS__1h` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 3004 | 3 | 0.0 | 0.00 | -0.969 |  | -2.04 | -2.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HYGN__1h` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 3097 | 0 |  |  |  | -0.493 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UNTD__1h` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 3026 | 8 | 12.5 | 0.27 | -0.749 | -1.116 | -3.89 | -3.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LEAD__1h` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 2632 | 0 |  |  |  | 2.345 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CRAB__1h` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2960 | 0 |  |  |  | -0.458 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PANR__1h` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 3033 | 0 |  |  |  | -0.319 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NELY__1h` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 3014 | 0 |  |  |  | -0.089 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DGNS__1h` |
| IDX:SULI | PT SLJ Global Tbk | 3031 | 2 | 0.0 | 0.00 | -1.141 | -0.454 | -1.67 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SULI__1h` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 3104 | 4 | 25.0 | 0.98 | -0.084 | -0.519 | -0.04 | -2.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ELIT__1h` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 3029 | 2 | 50.0 | 0.08 | -0.670 | -0.562 | -1.38 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SURI__1h` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2719 | 0 |  |  |  | -1.078 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SSTM__1h` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 2885 | 1 | 0.0 | 0.00 | -1.069 | -1.308 | -1.07 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CASH__1h` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2643 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VRNA__1h` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2805 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KBLM__1h` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 3101 | 6 | 50.0 | 1.70 | 0.489 | -0.677 | 1.18 | -1.4 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GPRA__1h` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 2678 | 0 |  |  |  | -0.541 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SCNP__1h` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2203 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TARA__1h` |
| IDX:EAST | PT Eastparc Hotel Tbk | 3092 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-EAST__1h` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DART__1h` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 3082 | 5 | 20.0 | 0.17 | -0.666 | -0.176 | -2.02 | -2.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MUTU__1h` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 3101 | 2 | 50.0 | 9.18 | 1.042 | -0.583 | 0.98 | -0.5 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AISA__1h` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 2778 | 3 | 66.7 | 5.29 | 1.203 | 0.200 | 3.18 | -0.9 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FUJI__1h` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 3091 | 6 | 16.7 | 0.39 | -0.561 | -0.150 | -2.44 | -2.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NIKL__1h` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 2639 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FITT__1h` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 2744 | 9 | 33.3 | 0.58 | -0.212 | 0.784 | -1.76 | -2.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KOCI__1h` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 2844 | 1 | 0.0 | 0.00 | -1.074 | -1.113 | -1.07 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBSS__1h` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2563 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RIGS__1h` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TYRE__1h` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2416 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AKPI__1h` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 2573 | 4 | 25.0 | 0.09 | -0.532 | 0.050 | -1.63 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ZATA__1h` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 2126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HRME__1h` |
| IDX:BOAT | PT Newport Marine Services TBK | 3100 | 3 | 33.3 | 0.98 | -0.251 | -0.375 | -0.01 | -0.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BOAT__1h` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 3094 | 0 |  |  |  | 0.032 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MHKI__1h` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 2901 | 8 | 25.0 | 0.10 | -0.726 |  | -5.50 | -5.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HBAT__1h` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2626 | 7 | 14.3 | 0.16 | -0.806 | 0.187 | -3.99 | -4.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DPUM__1h` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TGUK__1h` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-APLI__1h` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 2638 | 1 | 0.0 | 0.00 | -0.752 | 0.143 | -0.75 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UDNG__1h` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 3091 | 12 | 41.7 | 0.60 | -0.132 | 0.544 | -1.43 | -2.4 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BSML__1h` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 2980 | 4 | 0.0 | 0.00 | -1.157 |  | -2.95 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CCSI__1h` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 2712 | 1 | 0.0 | 0.00 | -0.350 |  | -0.35 | -0.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ENAK__1h` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 3028 | 1 | 100.0 |  | 0.570 | -0.485 | 0.28 | -0.6 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AHAP__1h` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 2575 | 3 | 66.7 | 4.42 | 1.201 | 2.117 | 2.97 | -0.8 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HOPE__1h` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 3078 | 5 | 40.0 | 0.59 | -0.591 | -0.406 | -0.57 | -2.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UVCR__1h` |
| IDX:KOKA | PT Koka Indonesia Tbk | 2899 | 3 | 0.0 | 0.00 | -0.932 | 0.487 | -1.61 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KOKA__1h` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2997 | 2 | 0.0 | 0.00 | -0.848 | 0.949 | -1.00 | -1.1 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BBRM__1h` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 3070 | 7 | 28.6 | 1.25 | 0.077 | -0.199 | 0.44 | -1.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KOBX__1h` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 2920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-UFOE__1h` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 2839 | 1 | 0.0 | 0.00 | -1.174 | -1.080 | -0.66 | -0.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ESTA__1h` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 2032 | 2 | 50.0 | 1.37 | 0.581 | -1.162 | 0.31 | -0.8 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TRUE__1h` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2689 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GOLD__1h` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NASA__1h` |
| IDX:HALO | PT Haloni Jane Tbk | 3003 | 1 | 0.0 | 0.00 | -1.139 | -0.259 | -0.80 | -1.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HALO__1h` |
| IDX:POLA | PT Pool Advista Finance Tbk | 2384 | 5 | 0.0 | 0.00 | -1.106 | 1.222 | -5.38 | -5.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-POLA__1h` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BMSR__1h` |
| IDX:CRSN | PT Carsurin Tbk | 2980 | 0 |  |  |  | 0.285 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CRSN__1h` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 3104 | 3 | 33.3 | 0.51 | -0.266 | 0.247 | -0.95 | -2.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HOKI__1h` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 3093 | 5 | 40.0 | 1.99 | 0.388 | -0.920 | 2.15 | -1.9 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MSKY__1h` |
| IDX:DYAN | PT Dyandra Media International Tbk | 3075 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DYAN__1h` |
| IDX:VAST | PT Vastland Indonesia Tbk | 3026 | 0 |  |  |  | 1.206 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VAST__1h` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 2981 | 9 | 33.3 | 0.77 | -0.264 | -0.017 | -0.87 | -3.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMLE__1h` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 2967 | 3 | 66.7 | 5.62 | 0.904 | -0.511 | 1.15 | -0.4 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INOV__1h` |
| IDX:WINE | PT HATTEN BALI Tbk | 2982 | 0 |  |  |  | -0.870 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WINE__1h` |
| IDX:PADA | PT Personel Alih Daya Tbk | 2577 | 1 | 100.0 |  | 2.298 | 1.062 | 1.19 | -0.3 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PADA__1h` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 3073 | 1 | 0.0 | 0.00 | -0.132 | -0.768 | -0.12 | -0.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WEGE__1h` |
| IDX:PIPA | PT Oxala Energy International Tbk | 2667 | 10 | 20.0 | 0.45 | -0.235 | 0.755 | -3.13 | -4.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PIPA__1h` |
| IDX:BATR | PT Benteng Api Technic Tbk | 3054 | 0 |  |  |  | -0.750 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BATR__1h` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 2946 | 5 | 40.0 | 0.53 | 0.236 | -0.597 | -1.54 | -3.5 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RMKO__1h` |
| IDX:MICE | PT Multi Indocitra Tbk | 2090 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MICE__1h` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 3099 | 0 |  |  |  | -1.135 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KLAS__1h` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 2978 | 6 | 33.3 | 0.86 | 0.026 | -0.766 | -0.32 | -1.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TOSK__1h` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 2980 | 1 | 0.0 | 0.00 | -1.085 | -0.056 | -1.08 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SOFA__1h` |
| IDX:ANDI | PT Andira Agro, Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ANDI__1h` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TRUS__1h` |
| IDX:SATU | PT Kota Satu Properti Tbk | 2891 | 0 |  |  |  | -0.322 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SATU__1h` |
| IDX:JELI | PT Niramas Utama Tbk. | 660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JELI__1h` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 2540 | 4 | 0.0 | 0.00 | -1.205 | 0.068 | -2.63 | -2.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KDTN__1h` |
| IDX:PTPS | PT Pulau Subur Tbk | 3098 | 0 |  |  |  | -0.846 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PTPS__1h` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASRM__1h` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 3097 | 6 | 33.3 | 1.36 | 0.176 | -0.827 | 0.97 | -1.6 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MPIX__1h` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 2949 | 2 | 50.0 | 3.26 | 1.203 | -0.195 | 2.37 | -1.1 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NAYZ__1h` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 3005 | 2 | 50.0 | 2.32 | 0.539 | 0.509 | 0.70 | -0.9 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TMPO__1h` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2932 | 0 |  |  |  | 1.412 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CSIS__1h` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SDPC__1h` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 2969 | 4 | 25.0 | 0.99 | -0.237 | -0.185 | -0.03 | -2.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NZIA__1h` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 2543 | 9 | 11.1 | 0.16 | -0.743 | 0.246 | -7.11 | -8.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MEJA__1h` |
| IDX:HOMI | PT Grand House Mulia Tbk | 2818 | 0 |  |  |  | 0.638 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HOMI__1h` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 3095 | 1 | 100.0 |  | 0.599 | -0.771 | 0.39 | -0.7 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-OKAS__1h` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2383 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PNSE__1h` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 1873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BTON__1h` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2270 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IKAI__1h` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2400 | 5 | 0.0 | 0.00 | -1.164 | -0.752 | -4.53 | -4.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ESTI__1h` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KREN__1h` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 3066 | 3 | 33.3 | 1.46 | 0.564 | -0.298 | 0.22 | -0.6 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DOSS__1h` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 2875 | 5 | 60.0 | 3.69 | 0.376 | -0.527 | 1.43 | -1.3 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JATI__1h` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 2284 | 3 | 100.0 |  | 2.384 | -1.128 | 6.14 | -0.6 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CSMI__1h` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 3040 | 5 | 0.0 | 0.00 | -0.962 | -1.202 | -3.43 | -3.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TRON__1h` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AMIN__1h` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 2940 | 0 |  |  |  | 0.031 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-YOII__1h` |
| IDX:BINO | PT Perma Plasindo Tbk | 2961 | 0 |  |  |  | -0.952 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BINO__1h` |
| IDX:PEHA | PT Phapros Tbk | 2817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PEHA__1h` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 3101 | 6 | 16.7 | 0.19 | -0.915 | 0.451 | -3.65 | -3.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PART__1h` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 2925 | 0 |  |  |  | -0.252 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SOLA__1h` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 2376 | 6 | 50.0 | 2.31 | 0.400 | -0.181 | 2.60 | -2.3 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DKHH__1h` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 1693 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PJHB__1h` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 3092 | 1 | 100.0 |  | 2.300 | -0.527 | 1.21 | 0.0 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NAIK__1h` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 3084 | 0 |  |  |  | -0.452 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HAJJ__1h` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 2973 | 0 |  |  |  | 6.318 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TFAS__1h` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 3099 | 0 |  |  |  | -0.730 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VTNY__1h` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 3071 | 0 |  |  |  | -1.089 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RELF__1h` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 3102 | 2 | 50.0 | 2.07 | 0.623 | -0.936 | 0.96 | -1.3 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IOTF__1h` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 3101 | 0 |  |  |  | -0.151 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CGAS__1h` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BPTR__1h` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KBAG__1h` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 2501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IKPM__1h` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASJT__1h` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 2737 | 1 | 0.0 | 0.00 | -0.134 | -0.068 | -0.12 | -0.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-REAL__1h` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 2959 | 8 | 62.5 | 2.69 | 0.770 | -0.102 | 3.41 | -1.7 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BAIK__1h` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SAPX__1h` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LPIN__1h` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 3027 | 0 |  |  |  | -0.462 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WAPO__1h` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1905 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PDES__1h` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-APII__1h` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 2938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BOBA__1h` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 3012 | 2 | 0.0 | 0.00 | -1.151 | -0.487 | -1.48 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BEER__1h` |
| IDX:MANG | PT Manggung Polahraya Tbk | 3090 | 0 |  |  |  | 0.730 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MANG__1h` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASMI__1h` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2685 | 0 |  |  |  | -1.351 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AIMS__1h` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 2931 | 2 | 50.0 | 1.53 | 0.153 |  | 0.30 | -1.0 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WGSH__1h` |
| IDX:PRDL | PT Prodia Diagnostic Line Tbk | 646 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PRDL__1h` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 3031 | 1 | 0.0 | 0.00 | -1.157 | -0.543 | -0.72 | -0.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AKSI__1h` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASDM__1h` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CAKK__1h` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 3061 | 4 | 50.0 | 0.69 | -0.120 | -0.182 | -0.27 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-EMDE__1h` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 2273 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PURA__1h` |
| IDX:CINT | PT Chitose Internasional Tbk | 2956 | 0 |  |  |  | -0.504 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CINT__1h` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 2652 | 4 | 25.0 | 2.34 | 0.355 | -0.933 | 1.24 | -1.3 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASHA__1h` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 2818 | 0 |  |  |  | -0.280 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MAXI__1h` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RDTX__1h` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 2146 | 3 | 33.3 | 0.02 | -0.542 |  | -1.17 | -1.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TAMA__1h` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 2359 | 3 | 33.3 | 2.71 | 0.314 | 0.828 | 1.53 | -1.2 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NTBK__1h` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 3027 | 1 | 0.0 | 0.00 | -1.113 |  | -0.95 | -1.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MCAS__1h` |
| IDX:VINS | PT Victoria Insurance Tbk | 2694 | 0 |  |  |  | -1.100 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-VINS__1h` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 2920 | 0 |  |  |  | -0.742 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-OBAT__1h` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2952 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HELI__1h` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2604 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INCI__1h` |
| IDX:ERTX | PT Eratex Djaja Tbk | 3075 | 0 |  |  |  | -0.699 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ERTX__1h` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 3102 | 0 |  |  |  | -1.115 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ACRO__1h` |
| IDX:LAPD | PT Leyand International Tbk | 2551 | 4 | 100.0 |  | 0.861 | -1.208 | 3.26 | -1.0 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LAPD__1h` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 3047 | 2 | 0.0 | 0.00 | -0.882 | -0.494 | -1.08 | -1.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ECII__1h` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MRAT__1h` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 3027 | 0 |  |  |  | -0.903 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ZYRX__1h` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 2985 | 0 |  |  |  | -1.001 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ITIC__1h` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 2271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SAGE__1h` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 2700 | 2 | 0.0 | 0.00 | -1.123 | -0.241 | -1.76 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NPGF__1h` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 2767 | 7 | 42.9 | 1.11 | 0.336 | 0.357 | 0.47 | -2.6 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AYLS__1h` |
| IDX:KBLV | PT First Media Tbk | 2674 | 5 | 40.0 | 0.48 | -0.083 | -0.638 | -1.40 | -2.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KBLV__1h` |
| IDX:TRJA | PT Transkon Jaya Tbk | 2927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TRJA__1h` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 3011 | 0 |  |  |  | -0.215 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LPPS__1h` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 2417 | 6 | 33.3 | 0.92 | -0.052 |  | -0.28 | -3.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-EPAC__1h` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 2927 | 2 | 50.0 | 0.29 | -0.099 | -0.901 | -0.20 | -0.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SLIS__1h` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ASBI__1h` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 884 | 0 |  |  |  | -0.294 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FWCT__1h` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 2966 | 1 | 0.0 | 0.00 | -1.092 |  | -1.09 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GRPM__1h` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 2670 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DADA__1h` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 3014 | 6 | 16.7 | 0.63 | -0.445 | 0.117 | -1.01 | -1.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PSDN__1h` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2993 | 0 |  |  |  | -0.187 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RUIS__1h` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 3103 | 6 | 16.7 | 0.01 | -0.890 | -0.967 | -3.96 | -4.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DIVA__1h` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 884 | 0 |  |  |  | -0.193 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DSFI__1h` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 2988 | 5 | 20.0 | 0.24 | -0.325 | -0.598 | -2.42 | -3.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GPSO__1h` |
| IDX:INTD | PT Inter Delta Tbk | 2696 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INTD__1h` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 3088 | 1 | 100.0 |  | 2.441 | -0.191 | 2.44 | 0.0 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WEHA__1h` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 3023 | 1 | 0.0 | 0.00 | -0.460 | -0.302 | -0.46 | -0.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ATLA__1h` |
| IDX:LION | PT Lion Metal Works Tbk | 2790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LION__1h` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2883 | 0 |  |  |  | -0.742 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LMPI__1h` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 2343 | 1 | 0.0 | 0.00 | -1.089 | 0.784 | -1.09 | -1.1 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NINE__1h` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2530 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PUDP__1h` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 2663 | 2 | 50.0 | 0.63 | -0.321 |  | -0.26 | -0.8 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LUCY__1h` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 3027 | 7 | 28.6 | 0.39 | -0.391 | 0.171 | -2.07 | -2.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FIRE__1h` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 2819 | 0 |  |  |  | -0.587 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KLIN__1h` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 3062 | 0 |  |  |  | 0.019 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PAMG__1h` |
| IDX:TIRA | PT Tira Austenite Tbk | 2674 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TIRA__1h` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 2674 | 4 | 25.0 | 0.29 | -0.502 | -0.308 | -1.76 | -2.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KAQI__1h` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2489 | 5 | 20.0 | 0.03 | -0.832 | 0.199 | -3.48 | -3.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SDMU__1h` |
| IDX:PTMP | PT Mitra Pack Tbk | 3103 | 2 | 50.0 | 1.15 | 0.051 | 0.648 | 0.06 | -0.8 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PTMP__1h` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2918 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KOPI__1h` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 2272 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BAUT__1h` |
| IDX:OBMD | PT OBM Drilchem Tbk | 2994 | 0 |  |  |  | -1.178 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-OBMD__1h` |
| IDX:PTIS | PT Indo Straits Tbk | 769 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PTIS__1h` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 3092 | 4 | 75.0 | 5.68 | 1.104 | -0.053 | 2.34 | -0.6 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NASI__1h` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2518 | 3 | 66.7 | 2.58 | 0.599 |  | 1.32 | -0.9 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LAND__1h` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 2513 | 7 | 42.9 | 2.19 | 0.492 | 0.119 | 2.55 | -1.0 | 5/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-YELO__1h` |
| IDX:MBTO | PT Martina Berto Tbk | 2941 | 6 | 33.3 | 0.08 | -0.719 | 0.388 | -2.14 | -2.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MBTO__1h` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2454 | 1 | 0.0 | 0.00 | -1.118 | -0.192 | -0.92 | -0.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DFAM__1h` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2189 | 1 | 100.0 |  | 2.410 |  | 2.41 | -0.0 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RBMS__1h` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 2748 | 0 |  |  |  | -0.279 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WOWS__1h` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MSIE__1h` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-FLMC__1h` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 3062 | 6 | 33.3 | 0.89 | 0.134 | 0.418 | -0.36 | -2.7 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-OILS__1h` |
| IDX:PURI | PT Puri Global Sukses Tbk | 2957 | 2 | 50.0 | 0.01 | -0.645 | 0.887 | -0.61 | -1.1 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PURI__1h` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 2787 | 0 |  |  |  | -0.685 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AMMS__1h` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 3100 | 4 | 0.0 | 0.00 | -0.560 | 1.064 | -2.22 | -2.2 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-NANO__1h` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2944 | 0 |  |  |  | -0.642 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GEMA__1h` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PGLI__1h` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TAXI__1h` |
| IDX:LABA | PT Green Power Group Tbk | 2664 | 10 | 40.0 | 0.63 | -0.097 | -0.166 | -1.55 | -2.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LABA__1h` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 2555 | 3 | 33.3 | 0.16 | -0.657 | -1.123 | -1.72 | -1.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ESIP__1h` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 2318 | 3 | 0.0 | 0.00 | -1.127 | -0.220 | -2.61 | -3.3 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ENZO__1h` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 3061 | 2 | 50.0 | 0.22 | -0.516 | 0.260 | -0.44 | -1.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JAYA__1h` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 3033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SBMA__1h` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 3079 | 1 | 0.0 | 0.00 | -1.123 | -0.681 | -0.89 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ISEA__1h` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 2539 | 6 | 33.3 | 1.98 | 0.898 | -0.130 | 3.03 | -2.8 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MEDS__1h` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 2278 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BAPI__1h` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 2840 | 3 | 0.0 | 0.00 | -1.082 | -0.506 | -2.43 | -2.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LAJU__1h` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 3021 | 1 | 100.0 |  | 2.399 | -0.390 | 2.40 | -0.9 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RGAS__1h` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 2550 | 3 | 66.7 | 5.13 | 1.234 | -1.018 | 3.71 | -0.9 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-GRPH__1h` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 2971 | 0 |  |  |  | 1.251 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SMKM__1h` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2499 | 5 | 60.0 | 2.50 | 0.582 | -0.702 | 2.41 | -2.2 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ICON__1h` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 2996 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-OLIV__1h` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 2202 | 4 | 25.0 | 0.81 | -0.053 | -0.570 | -0.27 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MERI__1h` |
| IDX:CTTH | PT Citatah Tbk | 2150 | 3 | 33.3 | 0.39 | -0.444 |  | -0.66 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CTTH__1h` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 3087 | 3 | 0.0 | 0.00 | -1.103 | 0.257 | -2.82 | -3.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PPRI__1h` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 3090 | 2 | 50.0 | 0.78 | -0.224 | -1.035 | -0.12 | -0.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SICO__1h` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 2988 | 3 | 33.3 | 7.51 | 0.677 | -0.304 | 1.59 | -1.0 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TOOL__1h` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 2278 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WINR__1h` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 3086 | 2 | 50.0 | 3.15 | 0.912 | -0.739 | 1.16 | -0.6 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CHEM__1h` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 2245 | 3 | 33.3 | 0.22 | -0.709 |  | -2.12 | -3.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KKES__1h` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 3099 | 5 | 40.0 | 0.20 | -0.438 | -0.075 | -1.81 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-JAST__1h` |
| IDX:KUAS | PT Ace Oldfields Tbk | 889 | 0 |  |  |  | -0.769 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KUAS__1h` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 1951 | 1 | 100.0 |  | 2.406 |  | 2.41 | -0.9 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PCAR__1h` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 3017 | 4 | 25.0 | 1.03 | -0.144 | -0.273 | 0.04 | -1.4 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SNLK__1h` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 2817 | 7 | 28.6 | 0.60 | -0.472 | 0.035 | -1.54 | -3.2 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-OPMS__1h` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 3103 | 0 |  |  |  | 0.355 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-ISAP__1h` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 3009 | 0 |  |  |  | -1.039 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BCIP__1h` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2756 | 0 |  |  |  | -1.233 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LRNA__1h` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-INAI__1h` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2633 | 7 | 57.1 | 1.07 | 0.104 | 0.260 | 0.17 | -2.5 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KIOS__1h` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 2996 | 8 | 25.0 | 0.10 | -0.532 | -0.641 | -3.36 | -4.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KRYA__1h` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 3037 | 2 | 0.0 | 0.00 | -1.139 | -0.307 | -1.67 | -1.7 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PICO__1h` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2268 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MIRA__1h` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 2927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RUNS__1h` |
| IDX:MPOW | PT Megapower Makmur Tbk | 3099 | 2 | 0.0 | 0.00 | -0.314 | 0.097 | -0.48 | -1.1 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-MPOW__1h` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 3077 | 2 | 0.0 | 0.00 | -0.679 | 0.941 | -1.21 | -1.3 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LUCK__1h` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 2951 | 8 | 25.0 | 0.33 | -0.355 | -0.650 | -2.40 | -3.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KJEN__1h` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 3042 | 0 |  |  |  | -0.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-TNCA__1h` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2580 | 0 |  |  |  | 0.380 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BAPA__1h` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 2820 | 4 | 50.0 | 0.41 | -0.355 | -0.108 | -1.03 | -1.5 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-IKAN__1h` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RCCC__1h` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2988 | 4 | 50.0 | 0.98 | 0.014 | -1.135 | -0.03 | -1.6 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-KICI__1h` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1602 | 2 | 0.0 | 0.00 | -1.139 | -0.306 | -1.95 | -2.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-DEFI__1h` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 2609 | 0 |  |  |  | -0.944 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HDIT__1h` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 2999 | 0 |  |  |  | 0.428 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-SPRE__1h` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 2985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LMAX__1h` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 2933 | 5 | 40.0 | 0.67 | -0.131 | -0.135 | -1.00 | -2.9 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BRRC__1h` |
| IDX:LOPI | PT Logisticsplus International Tbk | 3057 | 0 |  |  |  | 0.611 | 0.00 | 0.0 | 2/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-LOPI__1h` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-HADE__1h` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 2959 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-PLAN__1h` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 3045 | 0 |  |  |  | -1.090 | 0.00 | 0.0 | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-AEGS__1h` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2410 | 1 | 100.0 |  | 2.349 |  | 1.64 | -0.8 | 4/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-RICY__1h` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 3087 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-WIDI__1h` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 3056 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-BMBL__1h` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 3105 | 6 | 66.7 | 2.14 | 0.611 | -0.402 | 1.21 | -0.7 | 3/6 | iterate | `batch.f6cc386276c9.idx-intraday-prior-day-low-sweep__IDX-CLEO__1h` |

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
