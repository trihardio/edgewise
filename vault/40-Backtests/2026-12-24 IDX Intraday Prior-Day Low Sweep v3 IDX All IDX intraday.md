---
type: backtest
strategy: "[[IDX Intraday Prior-Day Low Sweep v3]]"
symbols: [IDX All IDX]
timeframe: 1h
period: 2025-01-04 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: lemma
updated: 2026-12-24
---
# 2026-12-24 IDX Intraday Prior-Day Low Sweep v3 IDX All IDX intraday

**Pooled result: works on 17 of 61 stocks with trades (839 tested); pooled OOS expectancy -0.14R over 82 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `strategies/idx-intraday-sweep-reclaim-v3.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading it exits on the first close in profit) · universe All IDX, 842 stocks · data from 2025-01-04 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 1 tick · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 839 / 61 / 17 |
| Positive share of stocks with trades | 27.9% |
| Median OOS expectancy (R) | -0.357 |
| Pooled OOS trades | 82 |
| Pooled OOS expectancy (R) | -0.141 |
| Pooled OOS win rate | 25.6% |
| Pooled OOS profit factor (in R) | 0.70 |
| Average trade, % of the position (net) | -0.84 |
| Average winner, % of the position (net) | 8.97 |
| Trades reaching the 3% minimum | 22.0% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 128 / 47 / -0.008 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 82 | ❌ |
| min_profit_factor | 1.30 | 0.70 | ❌ |
| max_drawdown_pct | 25 | 15.60 | ✅ |
| min_expectancy_r | 0.15 | -0.14 | ❌ |
| min_oos_to_is_ratio | 0.50 | -3.13 | ❌ |
| must_survive_2x_costs | True | -0.37 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **92,595,298** (-7.40%), max drawdown -9.7%, 60 trades taken, 22 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:GGRM | 3 | 33.3 | 6.17 | 0.750 |
| IDX:KOTA | 4 | 25.0 | 1.65 | 0.174 |
| IDX:TAMA | 3 | 66.7 | 1.96 | 0.128 |
| IDX:CUAN | 3 | 0.0 | 0.00 | -0.483 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 3035 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBCA__1h` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 3033 | 0 |  |  |  | -0.977 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBRI__1h` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 3032 | 0 |  |  |  | -0.075 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BMRI__1h` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 3021 | 0 |  |  |  | -0.783 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BREN__1h` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BYAN__1h` |
| IDX:DCII | PT DCI Indonesia Tbk | 1773 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DCII__1h` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 3031 | 1 | 100.0 |  | 0.218 | -0.851 | 0.21 | -1.3 | 4/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AMMN__1h` |
| IDX:ASII | PT Astra International Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASII__1h` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 3029 | 0 |  |  |  | -0.996 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TLKM__1h` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DNET__1h` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMMA__1h` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2222 | 0 |  |  |  | 0.061 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SRAJ__1h` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 3032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBNI__1h` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1480 | 0 |  |  |  | 0.497 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MPRO__1h` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 3030 | 0 |  |  |  | -0.710 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TPIA__1h` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2692 | 0 |  |  |  | -0.240 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CASA__1h` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 3027 | 2 | 50.0 | 9.27 | 0.637 | 0.109 | 1.27 | -0.6 | 5/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DSSA__1h` |
| IDX:UNTR | PT United Tractors Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UNTR__1h` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 3030 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ICBP__1h` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HMSP__1h` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 3027 | 1 | 0.0 | 0.00 | -1.231 |  | -0.63 | -0.7 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AADI__1h` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 3031 | 0 |  |  |  | -0.975 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ADRO__1h` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 1907 | 1 | 100.0 |  | 0.528 |  | 0.50 | -0.8 | 4/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-EMAS__1h` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INDF__1h` |
| IDX:BRPT | PT Barito Pacific Tbk | 3030 | 0 |  |  |  | -0.757 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BRPT__1h` |
| IDX:ANTM | PT Antam (Persero) Tbk | 3032 | 0 |  |  |  | 0.107 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ANTM__1h` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 3027 | 0 |  |  |  | -0.273 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UNVR__1h` |
| IDX:BNLI | PT Bank Permata Tbk | 2920 | 0 |  |  |  | -0.733 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BNLI__1h` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 3027 | 0 |  |  |  | 0.214 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BRIS__1h` |
| IDX:BUMI | PT Bumi Resources Tbk | 3032 | 0 |  |  |  | -0.353 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BUMI__1h` |
| IDX:MEGA | PT Bank Mega Tbk | 2544 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MEGA__1h` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 3028 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AMRT__1h` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 3028 | 0 |  |  |  | -0.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MDKA__1h` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BDMN__1h` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 3027 | 0 |  |  |  | 0.765 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PANI__1h` |
| IDX:ISAT | PT Indosat Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ISAT__1h` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 3031 | 0 |  |  |  | 0.415 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ADMR__1h` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 3029 | 0 |  |  |  | -0.175 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NCKL__1h` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2950 | 0 |  |  |  | 0.325 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IMPC__1h` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 2222 | 0 |  |  |  | -0.642 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CDIA__1h` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 3029 | 1 | 0.0 | 0.00 | -0.592 | 0.956 | -0.59 | -0.7 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MBMA__1h` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 3005 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GEMS__1h` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 2448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PGUN__1h` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 3030 | 3 | 0.0 | 0.00 | -0.483 | -0.428 | -1.44 | -1.5 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CUAN__1h` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PGAS__1h` |
| IDX:INCO | PT Vale Indonesia Tbk | 3030 | 0 |  |  |  | -0.450 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INCO__1h` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 2726 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MORA__1h` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BNGA__1h` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 3029 | 0 |  |  |  | -0.090 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KLBF__1h` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 3028 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CPIN__1h` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CMRY__1h` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 3028 | 2 | 50.0 | 2.54 | 0.824 | 0.814 | 1.17 | -1.1 | 5/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TAPG__1h` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 3023 | 0 |  |  |  | 0.594 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PGEO__1h` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 3026 | 1 | 0.0 | 0.00 | -0.292 |  | -0.21 | -0.9 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PTBA__1h` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 3029 | 0 |  |  |  | 0.069 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-EXCL__1h` |
| IDX:MYOR | PT Mayora Indah Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MYOR__1h` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 3030 | 1 | 0.0 | 0.00 | -0.701 | 0.484 | -0.70 | -1.2 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BRMS__1h` |
| IDX:GGRM | PT Gudang Garam Tbk | 3027 | 3 | 33.3 | 6.17 | 0.750 | -0.488 | 2.21 | -0.5 | 4/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GGRM__1h` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 3030 | 0 |  |  |  | -0.968 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INKP__1h` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 3009 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TBIG__1h` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 3031 | 0 |  |  |  | 2.983 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MEDC__1h` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 3032 | 0 |  |  |  | -0.572 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GOTO__1h` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ITMG__1h` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NISP__1h` |
| IDX:PTRO | PT Petrosea Tbk | 3025 | 0 |  |  |  | 0.678 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PTRO__1h` |
| IDX:FAPA | PT FAP Agri Tbk | 1704 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FAPA__1h` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2132 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BINA__1h` |
| IDX:AKRA | PT AKR Corporindo Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AKRA__1h` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SRTG__1h` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 3028 | 0 |  |  |  | 1.987 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ENRG__1h` |
| IDX:BELI | PT Global Digital Niaga Tbk | 2927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BELI__1h` |
| IDX:TINS | PT TIMAH Tbk | 2954 | 1 | 0.0 | 0.00 | -0.322 | -0.275 | -0.25 | -1.4 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TINS__1h` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 3028 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TOWR__1h` |
| IDX:ARCI | PT Archi Indonesia Tbk | 2979 | 1 | 0.0 | 0.00 | -1.124 | 0.419 | -1.12 | -1.7 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ARCI__1h` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 3023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ULTJ__1h` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JSMR__1h` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 2928 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JARR__1h` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 2959 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MDIY__1h` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 3026 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INTP__1h` |
| IDX:AVIA | PT Avia Avian Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AVIA__1h` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MIKA__1h` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 3028 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AALI__1h` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 3022 | 0 |  |  |  | -0.887 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SILO__1h` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 3023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PNBN__1h` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 3021 | 0 |  |  |  | -1.256 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MTEL__1h` |
| IDX:ADES | PT Akasha Wira International Tbk | 2810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ADES__1h` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1394 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MKPI__1h` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 1535 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SUPA__1h` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMAR__1h` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 3028 | 0 |  |  |  | -0.556 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MAPA__1h` |
| IDX:PWON | PT Pakuwon Jati Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PWON__1h` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 3026 | 0 |  |  |  | -0.804 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JPFA__1h` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 3027 | 0 |  |  |  | -0.160 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MAPI__1h` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2725 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JRPT__1h` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 3023 | 1 | 0.0 | 0.00 | -0.019 |  | -0.02 | -0.8 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TKIM__1h` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 3030 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-EMTK__1h` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 2461 | 2 | 50.0 | 1.94 | 0.263 |  | 0.45 | -1.2 | 4/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MGLV__1h` |
| IDX:SOHO | PT Soho Global Health Tbk | 2542 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SOHO__1h` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 299 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BSWD__1h` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GIAA__1h` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-POWR__1h` |
| IDX:AUTO | PT Astra Otoparts Tbk | 3024 | 1 | 0.0 | 0.00 | -0.681 | 0.185 | -0.32 | -0.3 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AUTO__1h` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BSSR__1h` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2570 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BSIM__1h` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 3029 | 0 |  |  |  | 1.814 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DSNG__1h` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 2931 | 0 |  |  |  | -1.254 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CARE__1h` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 2964 | 0 |  |  |  | -0.710 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NSSS__1h` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2818 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MLBI__1h` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 2992 | 0 |  |  |  | -0.389 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CBDK__1h` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 2953 | 2 | 0.0 | 0.00 | -0.306 |  | -0.61 | -1.3 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-VKTR__1h` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2782 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MLPT__1h` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 3033 | 0 |  |  |  | -0.506 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBTN__1h` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 2997 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CMNT__1h` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 3019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BNII__1h` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 2603 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MCOL__1h` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LIFE__1h` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2991 | 0 |  |  |  | 0.087 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBHI__1h` |
| IDX:SINI | PT Singaraja Putra Tbk | 2039 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SINI__1h` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CITA__1h` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 3031 | 1 | 0.0 | 0.00 | -0.749 |  | -0.67 | -0.7 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BFIN__1h` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2812 | 0 |  |  |  | 1.413 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AGII__1h` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2460 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BNBR__1h` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1511 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBSI__1h` |
| IDX:STTP | PT Siantar Top Tbk | 1240 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-STTP__1h` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 3022 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TSPC__1h` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 2968 | 0 |  |  |  | -0.268 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RATU__1h` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-STAA__1h` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 3027 | 0 |  |  |  | -1.141 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SIDO__1h` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 2259 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PRAY__1h` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMSM__1h` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 3028 | 1 | 100.0 |  | 4.197 | 4.762 | 4.19 | -0.6 | 5/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PSAB__1h` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 2920 | 0 |  |  |  | -1.229 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ALII__1h` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2863 | 0 |  |  |  | -0.548 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BUVA__1h` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ADMF__1h` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 2504 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-YUPI__1h` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 3027 | 1 | 0.0 | 0.00 | -1.202 |  | -0.81 | -1.4 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LSIP__1h` |
| IDX:RAJA | PT Rukun Raharja Tbk | 3022 | 0 |  |  |  | -0.409 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RAJA__1h` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 3027 | 0 |  |  |  | -1.350 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMGR__1h` |
| IDX:DEWA | PT Darma Henwa Tbk | 3026 | 1 | 100.0 |  | 0.585 | 0.594 | 0.58 | -0.6 | 5/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DEWA__1h` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 3020 | 0 |  |  |  | -0.617 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SSMS__1h` |
| IDX:SGER | PT Sumber Global Energy Tbk | 3025 | 1 | 0.0 | 0.00 | -1.211 |  | -1.21 | -1.2 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SGER__1h` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GOOD__1h` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1249 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DUTI__1h` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BUKA__1h` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2794 | 0 |  |  |  | 3.707 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PKPK__1h` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 3025 | 0 |  |  |  | -0.763 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BTPS__1h` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CMNP__1h` |
| IDX:CTRA | PT Ciputra Development Tbk | 3023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CTRA__1h` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 2742 | 0 |  |  |  | 1.964 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PACK__1h` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 874 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBMD__1h` |
| IDX:SCMA | PT Surya Citra Media Tbk | 3029 | 0 |  |  |  | -0.620 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SCMA__1h` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SIMP__1h` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ESSA__1h` |
| IDX:HRUM | PT Harum Energy Tbk | 3029 | 0 |  |  |  | -0.674 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HRUM__1h` |
| IDX:ABMM | PT ABM Investama Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ABMM__1h` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BSDE__1h` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1929 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INPP__1h` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 2421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NATO__1h` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 2739 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-VICI__1h` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2764 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RISE__1h` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2617 | 1 | 100.0 |  | 1.388 |  | 1.37 | -1.3 | 4/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMMT__1h` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 3023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MIDI__1h` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FORU__1h` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BJTM__1h` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BJBR__1h` |
| IDX:INDY | PT. Indika Energy Tbk | 3029 | 0 |  |  |  | -0.697 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INDY__1h` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 2070 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CLAY__1h` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 3028 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DMAS__1h` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-EPMT__1h` |
| IDX:ARTO | PT Bank Jago Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ARTO__1h` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 3028 | 1 | 100.0 |  | 2.408 |  | 1.85 | -0.6 | 4/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ERAA__1h` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 3023 | 0 |  |  |  | -1.249 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HEAL__1h` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2843 | 0 |  |  |  | 4.609 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SGRO__1h` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2354 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BOGA__1h` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 3025 | 0 |  |  |  | -0.526 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TCPI__1h` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TLDN__1h` |
| IDX:RMKE | PT RMK Energy Tbk | 2801 | 0 |  |  |  | 3.881 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RMKE__1h` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 3030 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ACES__1h` |
| IDX:TMAS | PT Temas Tbk. | 3022 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TMAS__1h` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 3028 | 0 |  |  |  | 0.850 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HRTA__1h` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 3029 | 0 |  |  |  | -0.837 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBKP__1h` |
| IDX:BIKE | PT Bhineka Inovasi Ketahanan Energi Tbk | 2226 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BIKE__1h` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2986 | 0 |  |  |  | -0.366 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MSIN__1h` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 1800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BMAS__1h` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1165 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-YULE__1h` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CNMA__1h` |
| IDX:BKSL | PT Sentul City Tbk | 2958 | 0 |  |  |  | -0.933 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BKSL__1h` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 1482 | 1 | 0.0 | 0.00 | -0.815 |  | -0.81 | -1.6 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RLCO__1h` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2108 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UNIC__1h` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2345 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MTLA__1h` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 495 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TFCO__1h` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 2286 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DMND__1h` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-APIC__1h` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 3027 | 0 |  |  |  | 5.973 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SSIA__1h` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 3016 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MTDL__1h` |
| IDX:CYBR | PT ITSEC Asia Tbk | 3025 | 0 |  |  |  | -0.141 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CYBR__1h` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMDR__1h` |
| IDX:PNLF | PT Panin Financial Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PNLF__1h` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 2617 | 1 | 0.0 | 0.00 | -1.162 | -0.781 | -1.16 | -1.2 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FORE__1h` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2512 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ALDO__1h` |
| IDX:POLU | PT Golden Flower Tbk | 2027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-POLU__1h` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2962 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BIPI__1h` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 3022 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MPMX__1h` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 3005 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PBID__1h` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 2998 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-OMED__1h` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2609 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SHIP__1h` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2354 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BALI__1h` |
| IDX:ELSA | PT Elnusa Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ELSA__1h` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 3010 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DRMA__1h` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TUGU__1h` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1434 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TGKA__1h` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2911 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ANJT__1h` |
| IDX:SMRA | PT Summarecon Agung Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMRA__1h` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 3004 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MAYA__1h` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TRIM__1h` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 2182 | 0 |  |  |  | -0.149 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-COIN__1h` |
| IDX:SURE | PT Super Energy Tbk | 1954 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SURE__1h` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 2965 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ELPI__1h` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 1589 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BPII__1h` |
| IDX:DKFT | PT Central Omega Resources Tbk | 3026 | 0 |  |  |  | -0.503 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DKFT__1h` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 2993 | 0 |  |  |  | -0.231 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WIFI__1h` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 3024 | 0 |  |  |  | -0.361 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MARK__1h` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GJTL__1h` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 2498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MKAP__1h` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 2069 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GGRP__1h` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2458 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GMFI__1h` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 3013 | 1 | 0.0 | 0.00 | -0.857 | 0.027 | -0.85 | -1.3 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HATM__1h` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 3022 | 0 |  |  |  | 2.156 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TOTL__1h` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2727 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CASS__1h` |
| IDX:WBSA | PT BSA Logistics Indonesia Tbk | 1006 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WBSA__1h` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MBSS__1h` |
| IDX:LPPF | PT MDS Retailing Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LPPF__1h` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 1729 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UNSP__1h` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SAME__1h` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 3023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ARNA__1h` |
| IDX:BIRD | PT Blue Bird Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BIRD__1h` |
| IDX:ARKO | PT Arkora Hydro Tbk | 2770 | 1 | 0.0 | 0.00 | -0.618 | 0.281 | -0.59 | -1.4 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ARKO__1h` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 3028 | 0 |  |  |  | -0.256 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WIIM__1h` |
| IDX:PSGO | PT Palma Serasih Tbk | 2933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PSGO__1h` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2929 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JTPE__1h` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2958 | 0 |  |  |  | -0.765 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KRAS__1h` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 2896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KEJU__1h` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 3011 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MSTI__1h` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 3028 | 1 | 0.0 | 0.00 | -0.285 | 0.651 | -0.28 | -1.2 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BULL__1h` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 2847 | 1 | 0.0 | 0.00 | -0.199 | 3.492 | -0.20 | -0.2 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INET__1h` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2928 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PALM__1h` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 3021 | 0 |  |  |  | -0.905 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KPIG__1h` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1017 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MASB__1h` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TBLA__1h` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KEEN__1h` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1132 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RDTX__1h` |
| IDX:ASGR | PT Astra Graphia Tbk | 3011 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASGR__1h` |
| IDX:JECX | PT Nitrasanata Dharma | 693 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JECX__1h` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 3013 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NOBU__1h` |
| IDX:FILM | PT.MD Entertainment Tbk | 2795 | 0 |  |  |  | 0.704 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FILM__1h` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2207 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DAYA__1h` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 2975 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AMAR__1h` |
| IDX:LPLI | PT Star Pacific Tbk | 2611 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LPLI__1h` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 3020 | 0 |  |  |  | 4.095 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TOBA__1h` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 775 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ABDA__1h` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PNGO__1h` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 3028 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LPKR__1h` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 2518 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SFAN__1h` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BANK__1h` |
| IDX:TRUK | PT Guna Timur Raya Tbk | 2550 | 0 |  |  |  | -1.218 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TRUK__1h` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 3007 | 0 |  |  |  | 0.388 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ISSP__1h` |
| IDX:NIRO | PT City Retail Developments Tbk | 2300 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NIRO__1h` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2499 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JSPT__1h` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2611 | 0 |  |  |  | -0.036 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IATA__1h` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 3015 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DAAZ__1h` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2965 | 0 |  |  |  | -1.191 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IMAS__1h` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 3007 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AGRS__1h` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AGRO__1h` |
| IDX:MDLA | PT Medela Potentia Tbk | 2601 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MDLA__1h` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 2815 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SAMF__1h` |
| IDX:EURO | PT Estee Gold Feet Tbk | 2727 | 0 |  |  |  | -0.307 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-EURO__1h` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 2485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CBUT__1h` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1669 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ROCK__1h` |
| IDX:SOCI | PT Soechi Lines Tbk | 2959 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SOCI__1h` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2519 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PSKT__1h` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 3018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HEXA__1h` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 2960 | 0 |  |  |  | -1.149 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BEEF__1h` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1435 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MAPB__1h` |
| IDX:MGRO | PT Mahkota Group Tbk | 2793 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MGRO__1h` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 3005 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PRDA__1h` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 3001 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TOTO__1h` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 3022 | 0 |  |  |  | -0.660 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INPC__1h` |
| IDX:PNIN | PT Paninvest Tbk | 2976 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PNIN__1h` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2939 | 0 |  |  |  | -0.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BWPT__1h` |
| IDX:ARGO | PT Argo Pantes Tbk | 2278 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ARGO__1h` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WINS__1h` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2415 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PORT__1h` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 3019 | 2 | 50.0 | 1.21 | 0.004 | 0.407 | 0.21 | -1.2 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMIL__1h` |
| IDX:UANG | PT Pakuan Tbk | 2797 | 1 | 0.0 | 0.00 | -0.166 |  | -0.16 | -0.7 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UANG__1h` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LPCK__1h` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 3021 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RALS__1h` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 3015 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ROTI__1h` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 2947 | 1 | 100.0 |  | 0.994 |  | 0.88 | -0.5 | 4/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AYAM__1h` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2913 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MBAP__1h` |
| IDX:NICL | PT PAM Mineral Tbk | 2967 | 0 |  |  |  | -0.410 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NICL__1h` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KIJA__1h` |
| IDX:ARII | PT Atlas Resources Tbk | 2819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ARII__1h` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2622 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SCCO__1h` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2894 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BNBA__1h` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 955 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-OMRE__1h` |
| IDX:MYOH | PT Samindo Resources Tbk | 2469 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MYOH__1h` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2838 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SDRA__1h` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 3013 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MCOR__1h` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1388 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BRAM__1h` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 2924 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SKRN__1h` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2887 | 0 |  |  |  | -0.305 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CENT__1h` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2476 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BUKK__1h` |
| IDX:LINK | PT Link Net Tbk | 2285 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LINK__1h` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1788 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FISH__1h` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FPNI__1h` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 3001 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GOLF__1h` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 3021 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MAHA__1h` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 3033 | 0 |  |  |  | 0.230 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBYB__1h` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 2676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BESS__1h` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1861 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BCIC__1h` |
| IDX:KAEF | PT Kimia Farma Tbk | 2953 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KAEF__1h` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AMAG__1h` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 2928 | 0 |  |  |  | 3.224 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TEBE__1h` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 2818 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MSJA__1h` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2314 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MDIA__1h` |
| IDX:VICO | PT Victoria Investama Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-VICO__1h` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-APLN__1h` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 2953 | 0 |  |  |  | -0.635 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PBSA__1h` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 3024 | 0 |  |  |  | -0.278 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IPCC__1h` |
| IDX:MTMH | PT Murni Sadar Tbk | 2341 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MTMH__1h` |
| IDX:KINO | PT Kino Indonesia Tbk | 2316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KINO__1h` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2241 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LPGI__1h` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASRI__1h` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 2859 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IFII__1h` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2734 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMDM__1h` |
| IDX:ACST | PT Acset Indonusa Tbk | 2546 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ACST__1h` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 3007 | 0 |  |  |  | -1.218 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CPRO__1h` |
| IDX:BISI | PT BISI International Tbk | 2955 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BISI__1h` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2564 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DVLA__1h` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 3011 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BLES__1h` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 360 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BLTZ__1h` |
| IDX:BMHS | PT Bundamedik Tbk | 2979 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BMHS__1h` |
| IDX:BGTG | PT Bank Ganesha Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BGTG__1h` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BOLT__1h` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 3025 | 0 |  |  |  | 0.313 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASSA__1h` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2609 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KMTR__1h` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KKGI__1h` |
| IDX:NICK | PT Charnic Capital Tbk | 1898 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NICK__1h` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CTBN__1h` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INDR__1h` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2962 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BACA__1h` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 2623 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PMJS__1h` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 2989 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DGWG__1h` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 3008 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SPTO__1h` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2741 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MINA__1h` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2869 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PSSI__1h` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 3001 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JAWA__1h` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 2971 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UCID__1h` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2232 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BEKS__1h` |
| IDX:MERK | PT Merck Tbk | 2522 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MERK__1h` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 3023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ERAL__1h` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 3005 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DNAR__1h` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 2417 | 2 | 0.0 | 0.00 | -0.765 |  | -1.52 | -1.5 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IRSX__1h` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 2893 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SUNI__1h` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MMLP__1h` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2987 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BKSW__1h` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2124 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AMFG__1h` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2646 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HERO__1h` |
| IDX:TRST | PT Trias Sentosa Tbk | 1876 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TRST__1h` |
| IDX:IFSH | PT Ifishdeco Tbk | 2229 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IFSH__1h` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2657 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DLTA__1h` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RONY__1h` |
| IDX:VISI | PT Satu Visi Putra Tbk | 2906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-VISI__1h` |
| IDX:KETR | PT Ketrosden Triasmitra | 2962 | 1 | 0.0 | 0.00 | -1.103 |  | -1.10 | -1.1 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KETR__1h` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 3013 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IMJS__1h` |
| IDX:INDS | PT Indospring Tbk | 2863 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INDS__1h` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 3003 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IPCM__1h` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2424 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CSAP__1h` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2482 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ALKA__1h` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2947 | 1 | 100.0 |  | 0.895 |  | 0.89 | -1.2 | 4/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PYFA__1h` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 2857 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MKTR__1h` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2830 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KBLI__1h` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2908 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PNBS__1h` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 2925 | 0 |  |  |  | -1.119 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HUMI__1h` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 3021 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CFIN__1h` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DOID__1h` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 2786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DEPO__1h` |
| IDX:BVIC | PT Bank Victoria International Tbk | 3008 | 0 |  |  |  | -1.212 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BVIC__1h` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1429 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-POLI__1h` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 2890 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CSRA__1h` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2231 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BHIT__1h` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2971 | 0 |  |  |  | -0.148 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CARS__1h` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2554 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CEKA__1h` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2957 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DWGL__1h` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FMII__1h` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 2998 | 0 |  |  |  | -1.145 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NICE__1h` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 2837 | 0 |  |  |  | -0.902 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DOOH__1h` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SONA__1h` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 3022 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JKON__1h` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2823 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ATIC__1h` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FAST__1h` |
| IDX:ARTA | PT Arthavest Tbk | 1892 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ARTA__1h` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MAIN__1h` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2994 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PTSN__1h` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2637 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BUDI__1h` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 3026 | 0 |  |  |  | -1.049 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMBR__1h` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2963 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PANS__1h` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 2471 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASLI__1h` |
| IDX:LTLS | PT Lautan Luas Tbk | 2571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LTLS__1h` |
| IDX:NEST | PT Esta Indonesia Tbk | 3007 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NEST__1h` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 1632 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SIPD__1h` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2200 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-STAR__1h` |
| IDX:SKLT | PT Sekar Laut Tbk | 2781 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SKLT__1h` |
| IDX:DILD | PT Intiland Development Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DILD__1h` |
| IDX:BMTR | PT Global Mediacom Tbk | 3028 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BMTR__1h` |
| IDX:FUTR | PT Futura Energi Global Tbk | 2939 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FUTR__1h` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2521 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NFCX__1h` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 2893 | 0 |  |  |  | -0.323 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NETV__1h` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2993 | 0 |  |  |  | -0.201 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-OASA__1h` |
| IDX:EKAD | PT Ekadharma International Tbk | 2879 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-EKAD__1h` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2684 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MLIA__1h` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 2554 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AGAR__1h` |
| IDX:RANS | PT Rans Entertainmen Indonesia Tbk | 672 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RANS__1h` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 2229 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BLOG__1h` |
| IDX:TPMA | PT Trans Power Marine Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TPMA__1h` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TIFA__1h` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 2589 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CBRE__1h` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MNCN__1h` |
| IDX:DATA | PT Remala Abadi Tbk | 2893 | 0 |  |  |  | -0.273 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DATA__1h` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2888 | 0 |  |  |  | 0.249 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ITMA__1h` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 2589 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TRGU__1h` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TCID__1h` |
| IDX:GTSI | PT GTS Internasional Tbk | 2668 | 1 | 0.0 | 0.00 | -1.137 | -0.731 | -1.14 | -1.8 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GTSI__1h` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2856 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NRCA__1h` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2793 | 0 |  |  |  | -0.286 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GSMF__1h` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2756 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WOMF__1h` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 2679 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-COCO__1h` |
| IDX:PTPW | PT Pratama Widya Tbk | 1399 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PTPW__1h` |
| IDX:GULA | PT Aman Agrindo Tbk | 3001 | 0 |  |  |  | -0.913 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GULA__1h` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 3028 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BEST__1h` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 2819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BUAH__1h` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 1895 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BKDP__1h` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 2928 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PDPP__1h` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2957 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BABP__1h` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 2225 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LFLO__1h` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1815 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RELI__1h` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GWSA__1h` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 2996 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BSBK__1h` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 3015 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WOOD__1h` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 3009 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AXIO__1h` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 2912 | 1 | 0.0 | 0.00 | -0.385 | -0.420 | -0.34 | -0.3 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MMIX__1h` |
| IDX:HGII | PT Hero Global Investment Tbk | 2977 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HGII__1h` |
| IDX:INPS | PT Indah Prakasa Sentosa Tbk | 2102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INPS__1h` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2382 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GHON__1h` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 2203 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PSAT__1h` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 2996 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DMMX__1h` |
| IDX:BACH | PT Bach Multi Global Tbk. | 686 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BACH__1h` |
| IDX:BBLD | PT Buana Finance Tbk | 1871 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBLD__1h` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 2724 | 0 |  |  |  | -0.657 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MINE__1h` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2402 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RANC__1h` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 861 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RSGK__1h` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 2760 | 0 |  |  |  | 0.015 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-STRK__1h` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2840 | 2 | 0.0 | 0.00 | -0.489 |  | -0.97 | -1.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GDST__1h` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2754 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SKBM__1h` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2936 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BCAP__1h` |
| IDX:TALF | PT Tunas Alfin Tbk | 2517 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TALF__1h` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1770 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SOSS__1h` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 3012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CAMP__1h` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2010 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KDSI__1h` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 2906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GRIA__1h` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2984 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DGIK__1h` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PPRO__1h` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 2899 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BOLA__1h` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 2819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AMOR__1h` |
| IDX:CITY | PT Natura City Developments Tbk | 2939 | 0 |  |  |  | -0.916 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CITY__1h` |
| IDX:MLPL | PT Multipolar Tbk | 3021 | 0 |  |  |  | 5.144 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MLPL__1h` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 2993 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JIHD__1h` |
| IDX:SPMA | PT Suparma Tbk | 2918 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SPMA__1h` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2695 | 0 |  |  |  | -1.121 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MPPA__1h` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2464 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TBMS__1h` |
| IDX:MITI | PT Mitra Investindo Tbk | 2977 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MITI__1h` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2227 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ELTY__1h` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1596 | 2 | 50.0 | 0.26 | -0.363 |  | -0.73 | -1.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SQMI__1h` |
| IDX:EMMI | PT Esa Medika Mandiri Tbk | 686 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-EMMI__1h` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 2769 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BLUE__1h` |
| IDX:BRNA | PT Berlina Tbk | 1954 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BRNA__1h` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2375 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SHID__1h` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 2737 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CBPE__1h` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2341 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MTWI__1h` |
| IDX:ASPR | PT Asia Pramulia Tbk | 2190 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASPR__1h` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 2901 | 0 |  |  |  | 0.276 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AMAN__1h` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 3019 | 0 |  |  |  | -1.140 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INDO__1h` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ADMG__1h` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2220 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TAMU__1h` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2748 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PJAA__1h` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 2159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PGJO__1h` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 2225 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IPTV__1h` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 2840 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IDEA__1h` |
| IDX:GZCO | PT Gozco Plantations Tbk | 3028 | 0 |  |  |  | -0.375 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GZCO__1h` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2891 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MOLI__1h` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2580 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IKBI__1h` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 3023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CHIP__1h` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 2989 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RAAM__1h` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2622 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IPOL__1h` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 3012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LABS__1h` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 3030 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BDKR__1h` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 2964 | 1 | 0.0 | 0.00 | -0.655 |  | -0.65 | -0.7 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RSCH__1h` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 2503 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-URBN__1h` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2174 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BLTA__1h` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 2804 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KSIX__1h` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DEWI__1h` |
| IDX:POLA | PT Pool Advista Finance Tbk | 2347 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-POLA__1h` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2292 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BPFI__1h` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 2948 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GTRA__1h` |
| IDX:KOTA | PT DMS Propertindo Tbk | 2492 | 4 | 25.0 | 1.65 | 0.174 |  | 0.68 | -2.4 | 3/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KOTA__1h` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 2872 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TRIN__1h` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 3023 | 0 |  |  |  | -1.210 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UNIQ__1h` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 2407 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SOTS__1h` |
| IDX:PPRE | PT PP Presisi Tbk | 3000 | 0 |  |  |  | 2.861 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PPRE__1h` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 2998 | 2 | 50.0 | 0.58 | -0.245 | -1.128 | -0.50 | -1.7 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-VERN__1h` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 3018 | 0 |  |  |  | -1.161 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASLC__1h` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IRRA__1h` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WTON__1h` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2390 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JGLE__1h` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 2889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GUNA__1h` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2332 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KONI__1h` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 2342 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ATAP__1h` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2379 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PTSP__1h` |
| IDX:ZONE | PT Mega Perintis Tbk | 2316 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ZONE__1h` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2038 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GMTD__1h` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 2233 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CHEK__1h` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 2077 | 1 | 0.0 | 0.00 | -0.464 |  | -0.46 | -0.5 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WMUU__1h` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2909 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CLPI__1h` |
| IDX:TRIS | PT Trisula International Tbk | 2800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TRIS__1h` |
| IDX:PEVE | PT. Penta Valent Tbk | 2843 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PEVE__1h` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2821 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BELL__1h` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2667 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JECC__1h` |
| IDX:PBRX | PT Pan Brothers Tbk | 1848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PBRX__1h` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WMPP__1h` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 3017 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-APEX__1h` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 2933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DGNS__1h` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2456 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GTBO__1h` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2821 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MDKI__1h` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PZZA__1h` |
| IDX:AWAN | PT Era Digital Media Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AWAN__1h` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 3022 | 0 |  |  |  | -0.553 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMGA__1h` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 2702 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMKL__1h` |
| IDX:MPXL | PT MPX Logistics International Tbk | 2999 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MPXL__1h` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2739 | 0 |  |  |  | -0.737 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SRSN__1h` |
| IDX:GLVA | PT Galva Technologies Tbk | 2367 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GLVA__1h` |
| IDX:BABY | PT Multitrend Indo Tbk | 2937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BABY__1h` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2926 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BAJA__1h` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 2929 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HYGN__1h` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2394 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IDPR__1h` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2289 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MGNA__1h` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 2977 | 1 | 0.0 | 0.00 | -0.602 | 1.039 | -0.60 | -1.3 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PEGE__1h` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 3000 | 0 |  |  |  | -1.192 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HAIS__1h` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2229 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BTEK__1h` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 2701 | 0 |  |  |  | -0.345 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FUJI__1h` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2623 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GOLD__1h` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 2238 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PMUI__1h` |
| IDX:BAYU | PT Bayu Buana Tbk | 2784 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BAYU__1h` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 2709 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASPI__1h` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2883 | 0 |  |  |  | -1.103 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PANR__1h` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 2904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SWID__1h` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2179 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-VIVA__1h` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 2915 | 0 |  |  |  | -1.185 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AREA__1h` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2580 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HDFA__1h` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 2552 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KING__1h` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 2970 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LIVE__1h` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 2739 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KMDS__1h` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2954 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NELY__1h` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 3023 | 0 |  |  |  | -1.871 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GPRA__1h` |
| IDX:SEMA | PT Semacom Integrated Tbk | 2929 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SEMA__1h` |
| IDX:MDLN | PT Modernland Realty Tbk | 2892 | 0 |  |  |  | -0.959 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MDLN__1h` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 2530 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CRAB__1h` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 3019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UNTD__1h` |
| IDX:SAFE | PT Steady Safe Tbk | 2783 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SAFE__1h` |
| IDX:SULI | PT SLJ Global Tbk | 2963 | 0 |  |  |  | -0.424 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SULI__1h` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2734 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KBLM__1h` |
| IDX:EAST | PT Eastparc Hotel Tbk | 3011 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-EAST__1h` |
| IDX:WIRG | PT WIR ASIA Tbk | 3031 | 0 |  |  |  | -0.275 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WIRG__1h` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2606 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-VRNA__1h` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2002 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GDYR__1h` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 2951 | 0 |  |  |  | -0.206 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SURI__1h` |
| IDX:RODA | PT Pikko Land Development Tbk | 2269 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RODA__1h` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2520 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PADI__1h` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 2906 | 1 | 0.0 | 0.00 | -0.290 | -0.040 | -0.29 | -0.3 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IBOS__1h` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 3017 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MHKI__1h` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 2898 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CCSI__1h` |
| IDX:PRIM | PT Royal Prima Tbk | 3004 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PRIM__1h` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 2481 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KDTN__1h` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 2847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CASH__1h` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LEAD__1h` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 2606 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SCNP__1h` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AISA__1h` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2648 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DART__1h` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2161 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TARA__1h` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ELIT__1h` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2214 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-APLI__1h` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SSTM__1h` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2472 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RIGS__1h` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 3004 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MUTU__1h` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 3010 | 0 |  |  |  | -0.481 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NIKL__1h` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 2843 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UFOE__1h` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 2769 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ESTA__1h` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 2614 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FOLK__1h` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 1151 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AKKU__1h` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-YPAS__1h` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 2901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TOSK__1h` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 2514 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ZATA__1h` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2203 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BIPP__1h` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2385 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AKPI__1h` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 2710 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TYRE__1h` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2990 | 1 | 0.0 | 0.00 | -1.128 |  | -1.13 | -1.1 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KOBX__1h` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 2903 | 0 |  |  |  | -0.847 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INOV__1h` |
| IDX:KOKA | PT Koka Indonesia Tbk | 2817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KOKA__1h` |
| IDX:SATU | PT Kota Satu Properti Tbk | 2800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SATU__1h` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KOCI__1h` |
| IDX:MICE | PT Multi Indocitra Tbk | 2041 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MICE__1h` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 3026 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HOKI__1h` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 886 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TGUK__1h` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 3015 | 1 | 0.0 | 0.00 | -0.834 |  | -0.83 | -0.8 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MSKY__1h` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 2601 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FITT__1h` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2930 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBRM__1h` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BMSR__1h` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2523 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TRUS__1h` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 2637 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ENAK__1h` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2998 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DYAN__1h` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 2566 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UDNG__1h` |
| IDX:ANDI | PT Andira Agro, Tbk | 2228 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ANDI__1h` |
| IDX:BOAT | PT Newport Marine Services TBK | 3019 | 0 |  |  |  | -1.086 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BOAT__1h` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 3020 | 0 |  |  |  | -0.861 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-OKAS__1h` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2173 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NASA__1h` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 2873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RMKO__1h` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2947 | 0 |  |  |  | -1.171 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AHAP__1h` |
| IDX:VAST | PT Vastland Indonesia Tbk | 2960 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-VAST__1h` |
| IDX:BATR | PT Benteng Api Technic Tbk | 2978 | 0 |  |  |  | -1.163 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BATR__1h` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 2788 | 0 |  |  |  | -1.122 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BBSS__1h` |
| IDX:JELI | PT Niramas Utama Tbk. | 693 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JELI__1h` |
| IDX:CRSN | PT Carsurin Tbk | 2896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CRSN__1h` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 3003 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HAJJ__1h` |
| IDX:PIPA | PT Oxala Energy International Tbk | 2626 | 1 | 0.0 | 0.00 | -0.357 |  | -0.36 | -0.4 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PIPA__1h` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2541 | 0 |  |  |  | 6.429 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DPUM__1h` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2860 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LPIN__1h` |
| IDX:PTPS | PT Pulau Subur Tbk | 3021 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PTPS__1h` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 2544 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HOPE__1h` |
| IDX:HALO | PT Haloni Jane Tbk | 2926 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HALO__1h` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 2903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SOFA__1h` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 2907 | 2 | 100.0 |  | 1.303 |  | 2.61 | -0.9 | 4/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMLE__1h` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2227 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASRM__1h` |
| IDX:WINE | PT HATTEN BALI Tbk | 2904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WINE__1h` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 2885 | 1 | 100.0 |  | 0.895 |  | 0.89 | -0.4 | 4/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WGSH__1h` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 2974 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-YOII__1h` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2995 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WEGE__1h` |
| IDX:HOMI | PT Grand House Mulia Tbk | 2803 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HOMI__1h` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2572 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SDPC__1h` |
| IDX:PEHA | PT Phapros Tbk | 2763 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PEHA__1h` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 2086 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HRME__1h` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2890 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CSIS__1h` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 2839 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HBAT__1h` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 3018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MPIX__1h` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 2412 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DKHH__1h` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 3022 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PART__1h` |
| IDX:PADA | PT Personel Alih Daya Tbk | 2537 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PADA__1h` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 3014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NAIK__1h` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2224 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IKAI__1h` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2307 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PNSE__1h` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 3001 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-UVCR__1h` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 2953 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SAPX__1h` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2554 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AMIN__1h` |
| IDX:BINO | PT Perma Plasindo Tbk | 2880 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BINO__1h` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 3014 | 0 |  |  |  | -0.404 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BSML__1h` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 2982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DOSS__1h` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 2466 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MEJA__1h` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2844 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BPTR__1h` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 1835 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BTON__1h` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 2819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JATI__1h` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 2876 | 1 | 0.0 | 0.00 | -1.313 | 1.399 | -0.87 | -0.9 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BAIK__1h` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2384 | 1 | 0.0 | 0.00 | -0.304 |  | -0.30 | -0.3 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ESTI__1h` |
| IDX:MANG | PT Manggung Polahraya Tbk | 3013 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MANG__1h` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 2226 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KBAG__1h` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2371 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASJT__1h` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 3021 | 0 |  |  |  | 1.156 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CGAS__1h` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TMPO__1h` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2967 | 0 |  |  |  | -1.144 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ECII__1h` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 1732 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PJHB__1h` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 2960 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TRON__1h` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 2894 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TFAS__1h` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 2890 | 1 | 0.0 | 0.00 | -0.459 |  | -0.46 | -1.4 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NZIA__1h` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 2883 | 0 |  |  |  | 0.303 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SOLA__1h` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2175 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-APII__1h` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2272 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASDM__1h` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-VTNY__1h` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1870 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PDES__1h` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1979 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TRUE__1h` |
| IDX:PRDL | PT Prodia Diagnostic Line Tbk | 679 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PRDL__1h` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 2994 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RELF__1h` |
| IDX:CINT | PT Chitose Internasional Tbk | 2878 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CINT__1h` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 2623 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CAKK__1h` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IOTF__1h` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2945 | 0 |  |  |  | -0.642 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WAPO__1h` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 2867 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BOBA__1h` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2540 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INCI__1h` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 2443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IKPM__1h` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 3016 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KLAS__1h` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 2127 | 3 | 66.7 | 1.96 | 0.128 |  | 0.38 | -1.0 | 2/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TAMA__1h` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2228 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KREN__1h` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2871 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HELI__1h` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 2950 | 0 |  |  |  | 1.262 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-OBAT__1h` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASMI__1h` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 2983 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-EMDE__1h` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 2755 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MAXI__1h` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 3023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ACRO__1h` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 2959 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BEER__1h` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2951 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AKSI__1h` |
| IDX:VINS | PT Victoria Insurance Tbk | 2634 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-VINS__1h` |
| IDX:OBMD | PT OBM Drilchem Tbk | 2923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-OBMD__1h` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 2912 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ITIC__1h` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 2694 | 0 |  |  |  | -0.423 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-REAL__1h` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PSDN__1h` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 2294 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CSMI__1h` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 2609 | 0 |  |  |  | -0.296 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASHA__1h` |
| IDX:TRJA | PT Transkon Jaya Tbk | 2861 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TRJA__1h` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 3013 | 1 | 0.0 | 0.00 | -1.215 |  | -1.12 | -1.1 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NASI__1h` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 2954 | 0 |  |  |  | -0.902 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ZYRX__1h` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2077 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ASBI__1h` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2955 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MCAS__1h` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PUDP__1h` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LMPI__1h` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2994 | 0 |  |  |  | -0.426 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ERTX__1h` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LPPS__1h` |
| IDX:LION | PT Lion Metal Works Tbk | 2744 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LION__1h` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 2694 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AYLS__1h` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2915 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RUIS__1h` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 2876 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NAYZ__1h` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 2671 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NPGF__1h` |
| IDX:KBLV | PT First Media Tbk | 2670 | 2 | 0.0 | 0.00 | -0.326 | -0.248 | -0.65 | -0.7 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KBLV__1h` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 2220 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SAGE__1h` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 3006 | 0 |  |  |  | -0.426 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WEHA__1h` |
| IDX:INTD | PT Inter Delta Tbk | 2613 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INTD__1h` |
| IDX:TIRA | PT Tira Austenite Tbk | 2617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TIRA__1h` |
| IDX:LAPD | PT Leyand International Tbk | 2509 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LAPD__1h` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2826 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MRAT__1h` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 2377 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-EPAC__1h` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 2733 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KLIN__1h` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 2271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NINE__1h` |
| IDX:PTIS | PT Indo Straits Tbk | 2656 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PTIS__1h` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 2869 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MSIE__1h` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2970 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DSFI__1h` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 3019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FWCT__1h` |
| IDX:MBTO | PT Martina Berto Tbk | 2888 | 1 | 0.0 | 0.00 | -1.193 | -1.073 | -1.19 | -1.2 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MBTO__1h` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 2221 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PURA__1h` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 3023 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DIVA__1h` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 2859 | 2 | 0.0 | 0.00 | -0.256 |  | -0.51 | -0.5 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SLIS__1h` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2875 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KOPI__1h` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 2707 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AMMS__1h` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 2625 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DADA__1h` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 2909 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GRPM__1h` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 2351 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NTBK__1h` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 2966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GPSO__1h` |
| IDX:PTMP | PT Mitra Pack Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PTMP__1h` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 2988 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PAMG__1h` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2943 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FIRE__1h` |
| IDX:PPGL | PT Prima Globalindo Logistik Tbk | 2362 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PPGL__1h` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 2224 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BAUT__1h` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GEMA__1h` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 2705 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KAQI__1h` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2723 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PGLI__1h` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 2984 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JAYA__1h` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 2703 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WOWS__1h` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 2922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-OLIV__1h` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2420 | 0 |  |  |  | -0.904 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DFAM__1h` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2461 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SDMU__1h` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2473 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LAND__1h` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2228 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TAXI__1h` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 2941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RGAS__1h` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 2595 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LUCY__1h` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 2293 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ENZO__1h` |
| IDX:LABA | PT Green Power Group Tbk | 2586 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LABA__1h` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 2984 | 1 | 0.0 | 0.00 | -1.231 | -0.349 | -1.23 | -1.3 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-OILS__1h` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 2228 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BAPI__1h` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 2522 | 0 |  |  |  | -1.136 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MEDS__1h` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 2961 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SBMA__1h` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 2956 | 0 |  |  |  | -0.431 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ATLA__1h` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2608 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AIMS__1h` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 2903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SMKM__1h` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PICO__1h` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 3021 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-NANO__1h` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2466 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ICON__1h` |
| IDX:PURI | PT Puri Global Sukses Tbk | 2886 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PURI__1h` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2172 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RBMS__1h` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 3002 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ISEA__1h` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 2518 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ESIP__1h` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 3012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SICO__1h` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 1952 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PCAR__1h` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 2235 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MERI__1h` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 2472 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-YELO__1h` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 2789 | 0 |  |  |  | -0.382 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LAJU__1h` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 2650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-FLMC__1h` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 2503 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-GRPH__1h` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 2987 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CHEM__1h` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 2986 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PPRI__1h` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2909 | 0 |  |  |  | -1.234 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BCIP__1h` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 2909 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TOOL__1h` |
| IDX:KUAS | PT Ace Oldfields Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KUAS__1h` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 3002 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-ISAP__1h` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2675 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LRNA__1h` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 2998 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-JAST__1h` |
| IDX:CTTH | PT Citatah Tbk | 2139 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CTTH__1h` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 2847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RUNS__1h` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2878 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-INAI__1h` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 2908 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KRYA__1h` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 2898 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SPRE__1h` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 2754 | 1 | 0.0 | 0.00 | -1.166 | -0.245 | -1.16 | -1.2 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-OPMS__1h` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2202 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MIRA__1h` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 2877 | 1 | 0.0 | 0.00 | -0.052 | -1.120 | -0.05 | -2.1 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KJEN__1h` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 2211 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-WINR__1h` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 2920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RCCC__1h` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 2941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-TNCA__1h` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 2916 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-SNLK__1h` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2999 | 0 |  |  |  | -1.131 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-MPOW__1h` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 2191 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KKES__1h` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2892 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KICI__1h` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2580 | 0 |  |  |  | -1.210 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-KIOS__1h` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 2866 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-PLAN__1h` |
| IDX:LOPI | PT Logisticsplus International Tbk | 2962 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LOPI__1h` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 2767 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-IKAN__1h` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 2976 | 0 |  |  |  | -1.170 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LUCK__1h` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 2885 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-LMAX__1h` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1615 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-DEFI__1h` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2486 | 0 |  |  |  | -0.622 | 0.00 | 0.0 | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BAPA__1h` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 2543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HDIT__1h` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 2950 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-AEGS__1h` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2325 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-RICY__1h` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 2946 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BRRC__1h` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2209 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-HADE__1h` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 2960 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-BMBL__1h` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 3004 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.06ae6665a462.idx-intraday-prior-day-low-sweep-v3__IDX-CLEO__1h` |

## Not tested

- IDX:WSKT: no data from yfinance for WSKT.JK 1h (possibly delisted; no price data found  (60m 2025-01-04 -> 2026-11-28)). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BUAT: no data from yfinance for BUAT.JK 1h (Data doesn't exist for startDate = 1735923600, endDate = 1795798800). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ANDA: no data from yfinance for ANDA.JK 1h (Data doesn't exist for startDate = 1735923600, endDate = 1795798800). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)

## Caveats

- **Survivorship bias.** All IDX is today's list (Yahoo's Jakarta listing via the IDX Brief's cache). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 842 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Slippage is 1 tick (fraksi harga) a fill**, the tick of the price's band (a median 48-61 bps of price on 2018-2026 entries). Yahoo's dividend-adjusted prices are not tick-aligned, so fills are not rounded to the tick.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1h bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
