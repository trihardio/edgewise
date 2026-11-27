---
type: backtest
strategy: "[[IDX Intraday Prior-Day High Break v2]]"
symbols: [IDX All IDX]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday Prior-Day High Break v2 IDX All IDX intraday

**Pooled result: works on 66 of 217 stocks with trades (838 tested); pooled OOS expectancy -0.17R over 303 trades: no edge**

Spec `strategies/idx-intraday-prior-day-high-break-v2.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 838 / 217 / 66 |
| Positive share of stocks with trades | 30.4% |
| Median OOS expectancy (R) | -0.783 |
| Pooled OOS trades | 303 |
| Pooled OOS expectancy (R) | -0.169 |
| Pooled OOS win rate | 32.0% |
| Pooled OOS profit factor (in R) | 0.74 |
| Average trade, % of the position (net) | -0.79 |
| Average winner, % of the position (net) | 11.62 |
| Trades reaching the 3% minimum | 22.4% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 130 / 143 / -0.095 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 303 | ✅ |
| min_profit_factor | 1.30 | 0.74 | ❌ |
| max_drawdown_pct | 25 | 56.60 | ❌ |
| min_expectancy_r | 0.15 | -0.17 | ❌ |
| min_oos_to_is_ratio | 0.50 | -2.01 | ❌ |
| must_survive_2x_costs | True | -0.08 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **99,488,168** (-0.51%), max drawdown -8.0%, 106 trades taken, 197 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:SGER | 3 | 66.7 | 33.76 | 0.920 |
| IDX:AUTO | 3 | 33.3 | 3.61 | 0.805 |
| IDX:DSSA | 3 | 100.0 |  | 0.279 |
| IDX:AALI | 3 | 33.3 | 5.12 | 0.237 |
| IDX:AYAM | 4 | 50.0 | 1.49 | 0.221 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:TAPG | 3 | 0.0 | 0.00 | -1.131 |
| IDX:VKTR | 3 | 0.0 | 0.00 | -1.033 |
| IDX:TINS | 4 | 25.0 | 0.25 | -0.733 |
| IDX:MARK | 3 | 33.3 | 0.09 | -0.696 |
| IDX:FORE | 3 | 33.3 | 0.09 | -0.618 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 3107 | 1 | 0.0 | 0.00 | -1.338 | -1.207 | -0.63 | -0.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBCA__1h` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 3106 | 1 | 0.0 | 0.00 | -1.233 | -0.366 | -0.51 | -0.6 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBRI__1h` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 3106 | 0 |  |  |  | 0.079 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BMRI__1h` |
| IDX:DCII | PT DCI Indonesia Tbk | 1782 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DCII__1h` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 3102 | 0 |  |  |  | -0.600 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BREN__1h` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2964 | 1 | 100.0 |  | 0.678 |  | 0.67 | -2.4 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BYAN__1h` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 3105 | 1 | 100.0 |  | 1.184 | -1.105 | 1.00 | -0.5 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AMMN__1h` |
| IDX:ASII | PT Astra International Tbk | 3104 | 0 |  |  |  | -0.881 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASII__1h` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 3105 | 0 |  |  |  | -0.512 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TLKM__1h` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2156 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DNET__1h` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1843 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMMA__1h` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 3105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBNI__1h` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2295 | 0 |  |  |  | 2.861 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SRAJ__1h` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1539 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MPRO__1h` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 3107 | 2 | 0.0 | 0.00 | -1.114 | -0.964 | -1.81 | -3.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TPIA__1h` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 3104 | 3 | 100.0 |  | 0.279 | -0.532 | 0.83 | -2.9 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DSSA__1h` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2766 | 0 |  |  |  | -0.269 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CASA__1h` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 3105 | 1 | 0.0 | 0.00 | -1.210 | -1.177 | -0.55 | -0.5 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ICBP__1h` |
| IDX:UNTR | PT United Tractors Tbk | 3103 | 1 | 0.0 | 0.00 | -0.209 | -0.702 | -0.09 | -0.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UNTR__1h` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 3105 | 2 | 100.0 |  | 1.933 | -1.135 | 2.33 | -1.1 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AADI__1h` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 3105 | 1 | 0.0 | 0.00 | -1.140 | 0.009 | -0.79 | -0.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HMSP__1h` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 1865 | 1 | 100.0 |  | 2.961 | 1.127 | 2.46 | -0.7 | 5/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-EMAS__1h` |
| IDX:BRPT | PT Barito Pacific Tbk | 3105 | 2 | 0.0 | 0.00 | -1.105 | 0.938 | -2.02 | -2.3 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BRPT__1h` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 3106 | 0 |  |  |  | -0.463 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ADRO__1h` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 3104 | 1 | 0.0 | 0.00 | -1.088 | -1.221 | -1.05 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PANI__1h` |
| IDX:ANTM | PT Antam (Persero) Tbk | 3107 | 1 | 0.0 | 0.00 | -1.126 | 4.511 | -0.86 | -1.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ANTM__1h` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 3104 | 0 |  |  |  | -1.239 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INDF__1h` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 3105 | 1 | 0.0 | 0.00 | -1.156 | 0.185 | -0.72 | -0.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UNVR__1h` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 3105 | 1 | 0.0 | 0.00 | -1.176 |  | -0.65 | -0.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BRIS__1h` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 2791 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MORA__1h` |
| IDX:BNLI | PT Bank Permata Tbk | 3002 | 0 |  |  |  | -0.793 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BNLI__1h` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 2182 | 1 | 0.0 | 0.00 | -1.069 | -1.049 | -1.07 | -1.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CDIA__1h` |
| IDX:BUMI | PT Bumi Resources Tbk | 3108 | 2 | 50.0 | 0.28 | -0.393 | -0.010 | -0.79 | -1.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BUMI__1h` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 2417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PGUN__1h` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 3105 | 2 | 0.0 | 0.00 | -1.019 | 0.439 | -1.69 | -1.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ADMR__1h` |
| IDX:MEGA | PT Bank Mega Tbk | 2602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MEGA__1h` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 3102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BDMN__1h` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 3106 | 0 |  |  |  | -0.205 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AMRT__1h` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 3105 | 1 | 0.0 | 0.00 | -1.104 | -0.086 | -1.02 | -1.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NCKL__1h` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 3105 | 2 | 50.0 | 1.32 | 0.180 | 0.726 | 0.34 | -1.6 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CUAN__1h` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 3103 | 1 | 0.0 | 0.00 | -1.130 | -0.367 | -0.84 | -0.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MDKA__1h` |
| IDX:ISAT | PT Indosat Tbk | 3104 | 0 |  |  |  | -0.134 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ISAT__1h` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 3106 | 2 | 50.0 | 0.43 | -0.302 | 3.650 | -0.61 | -1.3 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BRMS__1h` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 3022 | 0 |  |  |  | 3.668 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IMPC__1h` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 3087 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GEMS__1h` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 3104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BNGA__1h` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 3105 | 1 | 0.0 | 0.00 | -1.088 | -0.778 | -1.09 | -1.2 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MBMA__1h` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 3104 | 0 |  |  |  | -0.586 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CPIN__1h` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 3105 | 0 |  |  |  | -0.950 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PGEO__1h` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 3104 | 1 | 0.0 | 0.00 | -1.200 | -0.314 | -0.59 | -0.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PGAS__1h` |
| IDX:INCO | PT Vale Indonesia Tbk | 3102 | 2 | 0.0 | 0.00 | -1.124 | -0.664 | -1.78 | -2.6 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INCO__1h` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 3105 | 1 | 0.0 | 0.00 | -1.128 | -0.247 | -0.86 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INKP__1h` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 3108 | 0 |  |  |  | 0.251 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KLBF__1h` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 3105 | 0 |  |  |  | -1.193 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PTBA__1h` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 3104 | 3 | 0.0 | 0.00 | -1.131 | -0.338 | -2.54 | -3.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TAPG__1h` |
| IDX:MYOR | PT Mayora Indah Tbk | 3105 | 0 |  |  |  | -0.502 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MYOR__1h` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 3105 | 0 |  |  |  | -0.910 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CMRY__1h` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 3105 | 0 |  |  |  | 0.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-EXCL__1h` |
| IDX:GGRM | PT Gudang Garam Tbk | 3103 | 2 | 100.0 |  | 1.630 | -0.751 | 1.84 | -1.2 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GGRM__1h` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 3106 | 2 | 0.0 | 0.00 | -0.920 | -1.137 | -1.53 | -1.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MEDC__1h` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 3107 | 0 |  |  |  | 0.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GOTO__1h` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 3087 | 0 |  |  |  | 1.619 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TBIG__1h` |
| IDX:BELI | PT Global Digital Niaga Tbk | 3003 | 0 |  |  |  | -1.092 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BELI__1h` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 3105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NISP__1h` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 3103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ITMG__1h` |
| IDX:AKRA | PT AKR Corporindo Tbk | 3104 | 1 | 0.0 | 0.00 | -1.143 | -0.564 | -0.78 | -0.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AKRA__1h` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2571 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BTPN__1h` |
| IDX:PTRO | PT Petrosea Tbk | 3102 | 1 | 0.0 | 0.00 | -1.096 | 3.038 | -1.07 | -1.1 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PTRO__1h` |
| IDX:FAPA | PT FAP Agri Tbk | 1743 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FAPA__1h` |
| IDX:TINS | PT TIMAH Tbk | 3029 | 4 | 25.0 | 0.25 | -0.733 | 3.686 | -2.39 | -2.4 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TINS__1h` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2148 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BINA__1h` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 3104 | 0 |  |  |  | 0.812 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SRTG__1h` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 3104 | 2 | 50.0 | 1.80 | 0.314 | -1.069 | 0.77 | -1.5 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TOWR__1h` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 3104 | 2 | 50.0 | 1.50 | 0.360 | 0.855 | 0.54 | -1.9 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ENRG__1h` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 3102 | 0 |  |  |  | -0.085 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MTEL__1h` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 3005 | 2 | 100.0 |  | 3.937 | -1.084 | 7.87 | -1.1 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JARR__1h` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 3102 | 0 |  |  |  | -0.851 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ULTJ__1h` |
| IDX:ARCI | PT Archi Indonesia Tbk | 3053 | 1 | 0.0 | 0.00 | -1.101 | -0.284 | -1.05 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ARCI__1h` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 3102 | 0 |  |  |  | 0.092 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SILO__1h` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 3101 | 1 | 100.0 |  | 0.715 | -0.567 | 0.46 | -0.7 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INTP__1h` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 3104 | 0 |  |  |  | -0.790 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MIKA__1h` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1820 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LIFE__1h` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 3103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JSMR__1h` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 2981 | 0 |  |  |  | -1.455 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MDIY__1h` |
| IDX:AVIA | PT Avia Avian Tbk | 3105 | 0 |  |  |  | -1.149 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AVIA__1h` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 3105 | 3 | 33.3 | 5.12 | 0.237 | -0.488 | 0.46 | -0.7 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AALI__1h` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 3102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PNBN__1h` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2975 | 0 |  |  |  | -0.053 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMAR__1h` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 3028 | 3 | 0.0 | 0.00 | -1.033 | 2.970 | -3.06 | -4.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VKTR__1h` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 3103 | 1 | 100.0 |  | 0.072 | -0.236 | 0.07 | -0.7 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MAPI__1h` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 3104 | 1 | 0.0 | 0.00 | -1.089 | 0.505 | -1.09 | -1.1 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MAPA__1h` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 3104 | 2 | 50.0 | 1.01 | 0.010 | 0.331 | 0.01 | -1.5 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TKIM__1h` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2436 | 0 |  |  |  | -0.675 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GIAA__1h` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1418 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MKPI__1h` |
| IDX:ADES | PT Akasha Wira International Tbk | 2885 | 1 | 0.0 | 0.00 | -1.612 | -0.706 | -1.17 | -2.5 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ADES__1h` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 3106 | 1 | 0.0 | 0.00 | -1.083 | 0.579 | -1.08 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-EMTK__1h` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 3104 | 1 | 0.0 | 0.00 | -1.114 | 0.098 | -0.95 | -0.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JPFA__1h` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 2941 | 0 |  |  |  | 1.851 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NSSS__1h` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 289 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BSWD__1h` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2616 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BSIM__1h` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2863 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MLPT__1h` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 3101 | 1 | 100.0 |  | 0.940 |  | 0.75 | -0.7 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-POWR__1h` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2813 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JRPT__1h` |
| IDX:AUTO | PT Astra Otoparts Tbk | 3104 | 3 | 33.3 | 3.61 | 0.805 | -1.140 | 1.56 | -0.7 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AUTO__1h` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 3105 | 0 |  |  |  | -1.084 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBTN__1h` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 2955 | 1 | 0.0 | 0.00 | -1.091 | 2.750 | -1.08 | -1.2 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CBDK__1h` |
| IDX:PWON | PT Pakuwon Jati Tbk | 3106 | 0 |  |  |  | -0.827 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PWON__1h` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2888 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MLBI__1h` |
| IDX:SOHO | PT Soho Global Health Tbk | 2608 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SOHO__1h` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 3105 | 1 | 100.0 |  | 2.198 | -0.212 | 1.58 | -0.9 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DSNG__1h` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 3102 | 1 | 100.0 |  | 0.188 |  | 0.08 | -0.4 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BSSR__1h` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 2674 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MCOL__1h` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 2534 | 2 | 50.0 | 0.64 | -0.157 |  | -0.37 | -1.5 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MGLV__1h` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 3075 | 0 |  |  |  | -0.929 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CMNT__1h` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 3069 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBHI__1h` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 3096 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BNII__1h` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 3013 | 0 |  |  |  | 0.313 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CARE__1h` |
| IDX:SINI | PT Singaraja Putra Tbk | 2086 | 2 | 50.0 | 1.30 | 0.214 |  | 0.31 | -1.1 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SINI__1h` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 1496 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SUPA__1h` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 2751 | 2 | 100.0 |  | 3.137 | 1.638 | 6.26 | -1.0 | 5/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PACK__1h` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 3104 | 0 |  |  |  | 0.241 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BFIN__1h` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 2999 | 0 |  |  |  | 1.136 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ALII__1h` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2504 | 1 | 0.0 | 0.00 | -0.059 | 6.793 | -0.06 | -1.6 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BNBR__1h` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2974 | 0 |  |  |  | -1.046 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CITA__1h` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 3096 | 1 | 0.0 | 0.00 | -0.070 | 2.616 | -0.04 | -0.9 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-STAA__1h` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 3108 | 1 | 100.0 |  | 0.521 | -0.795 | 0.42 | -0.7 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LSIP__1h` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 3106 | 0 |  |  |  | 0.032 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMGR__1h` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1500 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBSI__1h` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2928 | 1 | 100.0 |  | 1.486 |  | 1.44 | -1.7 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FORU__1h` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 3104 | 1 | 100.0 |  | 0.181 | 0.111 | 0.18 | -1.1 | 5/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BUKA__1h` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2886 | 1 | 0.0 | 0.00 | -1.066 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AGII__1h` |
| IDX:STTP | PT Siantar Top Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-STTP__1h` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 3104 | 2 | 50.0 | 1.56 | 0.546 | -0.114 | 0.61 | -1.8 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PSAB__1h` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 2323 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PRAY__1h` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 3105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SIDO__1h` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 3101 | 0 |  |  |  | 0.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TSPC__1h` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 2472 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-YUPI__1h` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 2998 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GOOD__1h` |
| IDX:DEWA | PT Darma Henwa Tbk | 3104 | 1 | 0.0 | 0.00 | -1.101 | -0.487 | -1.05 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DEWA__1h` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 3105 | 0 |  |  |  | 0.392 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BSDE__1h` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2997 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ADMF__1h` |
| IDX:RAJA | PT Rukun Raharja Tbk | 3096 | 1 | 0.0 | 0.00 | -1.073 | 0.128 | -1.07 | -1.4 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RAJA__1h` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 3102 | 0 |  |  |  | -1.135 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMSM__1h` |
| IDX:SGER | PT Sumber Global Energy Tbk | 3104 | 3 | 66.7 | 33.76 | 0.920 | -1.040 | 2.77 | -1.3 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SGER__1h` |
| IDX:CTRA | PT Ciputra Development Tbk | 3104 | 0 |  |  |  | -0.702 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CTRA__1h` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2937 | 1 | 0.0 | 0.00 | -1.064 | 3.376 | -1.06 | -1.1 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BUVA__1h` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 3103 | 0 |  |  |  | -1.092 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SIMP__1h` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 3097 | 1 | 0.0 | 0.00 | -1.084 | 0.342 | -1.08 | -1.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SSMS__1h` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 3105 | 1 | 0.0 | 0.00 | -0.994 | -0.894 | -0.99 | -1.2 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ESSA__1h` |
| IDX:HRUM | PT Harum Energy Tbk | 3105 | 2 | 0.0 | 0.00 | -0.941 | -0.997 | -1.52 | -1.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HRUM__1h` |
| IDX:SCMA | PT Surya Citra Media Tbk | 3105 | 1 | 0.0 | 0.00 | -1.085 | 0.612 | -1.08 | -1.1 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SCMA__1h` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 3105 | 0 |  |  |  | -0.229 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MIDI__1h` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2912 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CMNP__1h` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMMT__1h` |
| IDX:INDY | PT. Indika Energy Tbk | 3104 | 1 | 0.0 | 0.00 | -1.090 | -0.193 | -1.08 | -1.2 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INDY__1h` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2860 | 2 | 50.0 | 1.55 | 0.292 | 0.851 | 0.58 | -1.9 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PKPK__1h` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 3103 | 0 |  |  |  | -0.046 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BTPS__1h` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 3105 | 2 | 50.0 | 49.13 | 0.867 | 0.045 | 1.74 | -1.4 | 5/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ERAA__1h` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1302 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DUTI__1h` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 925 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBMD__1h` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 3105 | 0 |  |  |  | -1.087 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DMAS__1h` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 1819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BMAS__1h` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 3105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BJBR__1h` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 2476 | 0 |  |  |  | 2.063 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NATO__1h` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 3103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BJTM__1h` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 2057 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CLAY__1h` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2827 | 0 |  |  |  | -1.057 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RISE__1h` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 3104 | 0 |  |  |  | 0.105 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HEAL__1h` |
| IDX:ABMM | PT ABM Investama Tbk | 3100 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ABMM__1h` |
| IDX:ARTO | PT Bank Jago Tbk | 3102 | 1 | 0.0 | 0.00 | -1.095 | -1.124 | -1.09 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ARTO__1h` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 1446 | 0 |  |  |  | 4.815 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RLCO__1h` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1964 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INPP__1h` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2903 | 0 |  |  |  | 0.604 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SGRO__1h` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BOGA__1h` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2669 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SHIP__1h` |
| IDX:BKSL | PT Sentul City Tbk | 2997 | 1 | 0.0 | 0.00 | -0.805 | -0.982 | -0.81 | -1.5 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BKSL__1h` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 3097 | 1 | 0.0 | 0.00 | -0.783 |  | -0.78 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TLDN__1h` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 3104 | 0 |  |  |  | 0.178 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TCPI__1h` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-EPMT__1h` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 476 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TFCO__1h` |
| IDX:RMKE | PT RMK Energy Tbk | 2871 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RMKE__1h` |
| IDX:TMAS | PT Temas Tbk. | 3103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TMAS__1h` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 3103 | 1 | 0.0 | 0.00 | -0.323 |  | -0.32 | -1.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBKP__1h` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 2796 | 2 | 100.0 |  | 2.632 | -1.024 | 5.31 | -1.4 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VICI__1h` |
| IDX:POLU | PT Golden Flower Tbk | 2103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-POLU__1h` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 3106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ACES__1h` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 3106 | 1 | 0.0 | 0.00 | -1.108 | 0.379 | -0.99 | -1.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HRTA__1h` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 3063 | 0 |  |  |  | 0.485 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MSIN__1h` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 2929 | 0 |  |  |  | 1.634 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RATU__1h` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1175 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-YULE__1h` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 3105 | 1 | 0.0 | 0.00 | -0.379 | -1.066 | -0.38 | -0.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CNMA__1h` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 2142 | 1 | 0.0 | 0.00 | -1.065 | -1.058 | -1.06 | -1.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-COIN__1h` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 3035 | 2 | 0.0 | 0.00 | -0.864 | -0.979 | -1.72 | -1.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BIPI__1h` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2413 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MTLA__1h` |
| IDX:PNLF | PT Panin Financial Tbk | 3102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PNLF__1h` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2120 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UNIC__1h` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 3098 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MTDL__1h` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 3104 | 1 | 0.0 | 0.00 | -1.106 | -1.063 | -0.76 | -0.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMDR__1h` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2966 | 0 |  |  |  | -1.155 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MBSS__1h` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 881 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GMFI__1h` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DMND__1h` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 2582 | 3 | 33.3 | 0.09 | -0.618 |  | -1.85 | -2.4 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FORE__1h` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 3101 | 0 |  |  |  | 1.154 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SSIA__1h` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 3070 | 1 | 0.0 | 0.00 | -1.087 | -0.791 | -1.08 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WIFI__1h` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2997 | 0 |  |  |  | -1.129 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-APIC__1h` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-OMED__1h` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 3123 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MPMX__1h` |
| IDX:SMRA | PT Summarecon Agung Tbk | 3127 | 1 | 100.0 |  | 0.002 | -1.114 | 0.00 | -1.4 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMRA__1h` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 3104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PBID__1h` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2451 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BALI__1h` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2610 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ALDO__1h` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2895 | 0 |  |  |  | -0.673 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TRIM__1h` |
| IDX:CYBR | PT ITSEC Asia Tbk | 3126 | 0 |  |  |  | -0.500 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CYBR__1h` |
| IDX:ELSA | PT Elnusa Tbk | 3126 | 1 | 0.0 | 0.00 | -1.112 | -1.015 | -0.96 | -1.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ELSA__1h` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TGKA__1h` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 3111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DRMA__1h` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 3125 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TUGU__1h` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 3012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ANJT__1h` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 3123 | 1 | 0.0 | 0.00 | -1.091 | -1.102 | -1.09 | -1.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TOTL__1h` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 2948 | 2 | 50.0 | 0.66 | -0.180 | 0.094 | -0.37 | -1.4 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INET__1h` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 3106 | 0 |  |  |  | 3.739 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MAYA__1h` |
| IDX:SURE | PT Super Energy Tbk | 1989 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SURE__1h` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 3125 | 1 | 100.0 |  | 0.927 | -1.125 | 0.53 | -0.6 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GJTL__1h` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 1770 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UNSP__1h` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 1606 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BPII__1h` |
| IDX:DKFT | PT Central Omega Resources Tbk | 3127 | 0 |  |  |  | 0.918 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DKFT__1h` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2829 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CASS__1h` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 2112 | 0 |  |  |  | -1.065 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GGRP__1h` |
| IDX:WBSA | PT BSA Logistics Indonesia Tbk | 993 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WBSA__1h` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 3066 | 0 |  |  |  | 0.504 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ELPI__1h` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 3114 | 1 | 100.0 |  | 0.372 | 0.154 | 0.37 | -1.2 | 5/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HATM__1h` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 3129 | 1 | 0.0 | 0.00 | -1.086 | 0.723 | -1.09 | -1.1 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BULL__1h` |
| IDX:ARKO | PT Arkora Hydro Tbk | 2866 | 1 | 0.0 | 0.00 | -0.547 | 2.155 | -0.54 | -1.6 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ARKO__1h` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 3073 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SAME__1h` |
| IDX:LPPF | PT MDS Retailing Tbk | 3126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LPPF__1h` |
| IDX:BIRD | PT Blue Bird Tbk | 3125 | 0 |  |  |  | 2.672 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BIRD__1h` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 2603 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MKAP__1h` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 3120 | 1 | 0.0 | 0.00 | -1.130 | 1.695 | -0.84 | -0.9 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMIL__1h` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 3124 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ARNA__1h` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 3111 | 0 |  |  |  | -0.946 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MSTI__1h` |
| IDX:ARGO | PT Argo Pantes Tbk | 2355 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ARGO__1h` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1043 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MASB__1h` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 3125 | 3 | 33.3 | 0.09 | -0.696 |  | -1.60 | -2.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MARK__1h` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PALM__1h` |
| IDX:PSGO | PT Palma Serasih Tbk | 3029 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PSGO__1h` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 3059 | 1 | 0.0 | 0.00 | -1.093 | -1.082 | -1.09 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BEEF__1h` |
| IDX:ASGR | PT Astra Graphia Tbk | 3111 | 0 |  |  |  | -1.752 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASGR__1h` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 3029 | 0 |  |  |  | 0.664 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JTPE__1h` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 3075 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AMAR__1h` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 3116 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DAAZ__1h` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 2536 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CBUT__1h` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 3121 | 0 |  |  |  | -1.109 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TBLA__1h` |
| IDX:LPLI | PT Star Pacific Tbk | 2662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LPLI__1h` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 2999 | 0 |  |  |  | -0.888 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KEJU__1h` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 3059 | 0 |  |  |  | -0.695 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KRAS__1h` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 3129 | 0 |  |  |  | -0.046 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WIIM__1h` |
| IDX:FILM | PT.MD Entertainment Tbk | 2896 | 0 |  |  |  | 0.780 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FILM__1h` |
| IDX:JECX | PT Nitrasanata Dharma | 680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JECX__1h` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 3128 | 1 | 0.0 | 0.00 | -0.714 | 2.694 | -0.71 | -2.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KPIG__1h` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ABDA__1h` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 3129 | 0 |  |  |  | 0.278 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LPKR__1h` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 3111 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NOBU__1h` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 3124 | 0 |  |  |  | -1.130 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KEEN__1h` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 3107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PRDA__1h` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2516 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JSPT__1h` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 3121 | 0 |  |  |  | -0.140 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TOBA__1h` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ROCK__1h` |
| IDX:NIRO | PT City Retail Developments Tbk | 2340 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NIRO__1h` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DAYA__1h` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 3106 | 0 |  |  |  | -0.658 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ISSP__1h` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 3128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AGRO__1h` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 3067 | 0 |  |  |  | -0.689 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IMAS__1h` |
| IDX:SOCI | PT Soechi Lines Tbk | 3060 | 3 | 66.7 | 1.11 | 0.043 |  | 0.12 | -1.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SOCI__1h` |
| IDX:MDLA | PT Medela Potentia Tbk | 2588 | 0 |  |  |  | 1.408 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MDLA__1h` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 2896 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SAMF__1h` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 2600 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SFAN__1h` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 2195 | 0 |  |  |  | 0.572 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PNGO__1h` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 3119 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HEXA__1h` |
| IDX:ARII | PT Atlas Resources Tbk | 2902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ARII__1h` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 3108 | 0 |  |  |  | -1.061 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AGRS__1h` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 3040 | 1 | 0.0 | 0.00 | -1.058 | -1.074 | -1.06 | -1.5 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BWPT__1h` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 3099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TOTO__1h` |
| IDX:UANG | PT Pakuan Tbk | 2784 | 1 | 0.0 | 0.00 | -1.037 | -1.057 | -1.02 | -2.6 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UANG__1h` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2507 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PORT__1h` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2678 | 1 | 100.0 |  | 5.822 | 0.484 | 5.82 | -0.9 | 5/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IATA__1h` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2301 | 1 | 100.0 |  | 2.224 |  | 2.22 | -1.7 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MDIA__1h` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2993 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BNBA__1h` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2582 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PSKT__1h` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 1452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MAPB__1h` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 3116 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ROTI__1h` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 3075 | 1 | 0.0 | 0.00 | -0.396 |  | -0.40 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INPC__1h` |
| IDX:PNIN | PT Paninvest Tbk | 3077 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PNIN__1h` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 3134 | 1 | 0.0 | 0.00 | -0.851 | -0.155 | -0.85 | -0.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBYB__1h` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2941 | 1 | 0.0 | 0.00 | -0.785 | -1.055 | -0.78 | -0.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CENT__1h` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SDRA__1h` |
| IDX:MGRO | PT Mahkota Group Tbk | 2881 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MGRO__1h` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 3102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GOLF__1h` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 3120 | 0 |  |  |  | -0.013 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BANK__1h` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 3014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MBAP__1h` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BESS__1h` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 3122 | 0 |  |  |  | -0.144 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RALS__1h` |
| IDX:NICL | PT PAM Mineral Tbk | 3068 | 1 | 0.0 | 0.00 | -1.078 | -1.085 | -1.08 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NICL__1h` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 3121 | 1 | 0.0 | 0.00 | -1.070 | -0.982 | -1.07 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WINS__1h` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 3130 | 0 |  |  |  | -0.672 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KIJA__1h` |
| IDX:LINK | PT Link Net Tbk | 2356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LINK__1h` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FISH__1h` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 357 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BLTZ__1h` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 3024 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SKRN__1h` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 3113 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MCOR__1h` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2548 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ALKA__1h` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-OMRE__1h` |
| IDX:MYOH | PT Samindo Resources Tbk | 2567 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MYOH__1h` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 1961 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BCIC__1h` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 3050 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LPCK__1h` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2991 | 1 | 0.0 | 0.00 | -0.016 |  | -0.02 | -0.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FPNI__1h` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2556 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BUKK__1h` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2690 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SCCO__1h` |
| IDX:VICO | PT Victoria Investama Tbk | 2882 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VICO__1h` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 3122 | 0 |  |  |  | -0.939 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MAHA__1h` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 3049 | 4 | 50.0 | 1.49 | 0.221 | 0.496 | 0.55 | -1.5 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AYAM__1h` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1456 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BRAM__1h` |
| IDX:EURO | PT Estee Gold Feet Tbk | 2827 | 0 |  |  |  | -1.068 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-EURO__1h` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 3097 | 0 |  |  |  | -0.735 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CPRO__1h` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 2912 | 0 |  |  |  | 0.426 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MSJA__1h` |
| IDX:BGTG | PT Bank Ganesha Tbk | 3126 | 0 |  |  |  | 0.101 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BGTG__1h` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 3126 | 0 |  |  |  | 0.566 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-APLN__1h` |
| IDX:KAEF | PT Kimia Farma Tbk | 3055 | 0 |  |  |  | 0.121 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KAEF__1h` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2832 | 0 |  |  |  | -1.021 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMDM__1h` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2664 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AMAG__1h` |
| IDX:KINO | PT Kino Indonesia Tbk | 2376 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KINO__1h` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 3125 | 0 |  |  |  | -1.059 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASRI__1h` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 3125 | 0 |  |  |  | -0.234 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IPCC__1h` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 3126 | 1 | 0.0 | 0.00 | -0.682 | 0.287 | -0.68 | -0.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASSA__1h` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2462 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BOLT__1h` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 3053 | 0 |  |  |  | -0.849 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PBSA__1h` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 2933 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IFII__1h` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DVLA__1h` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KMTR__1h` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 3061 | 0 |  |  |  | 0.399 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BACA__1h` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 2976 | 2 | 0.0 | 0.00 | -1.132 | -0.383 | -1.67 | -1.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DGWG__1h` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 3028 | 4 | 25.0 | 0.60 | -0.293 | -0.188 | -1.20 | -3.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TEBE__1h` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LPGI__1h` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 3101 | 1 | 100.0 |  | 0.631 | -0.546 | 0.63 | -1.8 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JAWA__1h` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 2658 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CBRE__1h` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 3107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DNAR__1h` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 3031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MMLP__1h` |
| IDX:BMHS | PT Bundamedik Tbk | 3081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BMHS__1h` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PSSI__1h` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 2938 | 1 | 100.0 |  | 2.402 | 2.068 | 2.40 | -1.0 | 5/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DOOH__1h` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 3112 | 2 | 50.0 | 0.06 | -0.387 |  | -0.77 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BLES__1h` |
| IDX:BISI | PT BISI International Tbk | 3049 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BISI__1h` |
| IDX:VISI | PT Satu Visi Putra Tbk | 3000 | 1 | 0.0 | 0.00 | -1.065 | 1.654 | -1.06 | -1.4 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VISI__1h` |
| IDX:MTMH | PT Murni Sadar Tbk | 2443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MTMH__1h` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CTBN__1h` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 3107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SPTO__1h` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2614 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INDR__1h` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PMJS__1h` |
| IDX:NICK | PT Charnic Capital Tbk | 1941 | 0 |  |  |  | -1.052 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NICK__1h` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 3070 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UCID__1h` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 3012 | 1 | 100.0 |  | 1.688 | -0.611 | 1.11 | -0.5 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MMIX__1h` |
| IDX:IFSH | PT Ifishdeco Tbk | 2301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IFSH__1h` |
| IDX:MERK | PT Merck Tbk | 2593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MERK__1h` |
| IDX:VOKS | PT Voksel Electric Tbk | 2866 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VOKS__1h` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 3113 | 0 |  |  |  | 0.115 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IMJS__1h` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 3124 | 1 | 0.0 | 0.00 | -1.101 | -0.479 | -1.05 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ERAL__1h` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 2987 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SUNI__1h` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 3127 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KKGI__1h` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 3089 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BKSW__1h` |
| IDX:KETR | PT Ketrosden Triasmitra | 3057 | 2 | 0.0 | 0.00 | -1.069 | 3.859 | -2.12 | -2.6 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KETR__1h` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 3025 | 2 | 0.0 | 0.00 | -0.890 | -0.457 | -1.77 | -2.2 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HUMI__1h` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 3098 | 1 | 0.0 | 0.00 | -0.850 | -1.061 | -0.85 | -0.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NICE__1h` |
| IDX:PYFA | PT Pyridam Farma Tbk | 3048 | 0 |  |  |  | -0.907 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PYFA__1h` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2808 | 1 | 0.0 | 0.00 | -1.077 | 0.806 | -1.08 | -1.1 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MINA__1h` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2719 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SONA__1h` |
| IDX:INDS | PT Indospring Tbk | 2955 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INDS__1h` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FMII__1h` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CSAP__1h` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2298 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BHIT__1h` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AMFG__1h` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2299 | 0 |  |  |  | -1.599 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BEKS__1h` |
| IDX:TRST | PT Trias Sentosa Tbk | 1904 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TRST__1h` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 3008 | 0 |  |  |  | -0.678 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PNBS__1h` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2959 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DWGL__1h` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2749 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DLTA__1h` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 2644 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AGAR__1h` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 2949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MKTR__1h` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2975 | 1 | 100.0 |  | 1.047 | -0.881 | 1.04 | -1.0 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FAST__1h` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 2981 | 0 |  |  |  | -1.048 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CSRA__1h` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 2868 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DEPO__1h` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RONY__1h` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 3122 | 0 |  |  |  | 0.925 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CFIN__1h` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 3104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IPCM__1h` |
| IDX:BVIC | PT Bank Victoria International Tbk | 3109 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BVIC__1h` |
| IDX:ACST | PT Acset Indonusa Tbk | 2649 | 0 |  |  |  | -0.406 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ACST__1h` |
| IDX:NEST | PT Esta Indonesia Tbk | 3108 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NEST__1h` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KBLI__1h` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-POLI__1h` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 3067 | 0 |  |  |  | -0.458 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CARS__1h` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2639 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CEKA__1h` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2214 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-STAR__1h` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2717 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HERO__1h` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 3123 | 1 | 0.0 | 0.00 | -0.644 |  | -0.64 | -0.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JKON__1h` |
| IDX:LTLS | PT Lautan Luas Tbk | 2655 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LTLS__1h` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 3126 | 0 |  |  |  | -0.992 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MAIN__1h` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 3127 | 0 |  |  |  | -0.278 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMBR__1h` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 3084 | 1 | 0.0 | 0.00 | -1.045 | 0.650 | -1.04 | -1.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PTSN__1h` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 2566 | 1 | 100.0 |  | 1.776 |  | 1.77 | -0.9 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASLI__1h` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 2484 | 1 | 100.0 |  | 0.187 |  | 0.19 | -1.5 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IRSX__1h` |
| IDX:DATA | PT Remala Abadi Tbk | 2995 | 0 |  |  |  | 1.399 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DATA__1h` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 2665 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TRGU__1h` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SIPD__1h` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 2960 | 1 | 0.0 | 0.00 | -1.070 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NETV__1h` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2615 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NFCX__1h` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2873 | 0 |  |  |  | 0.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GSMF__1h` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ATIC__1h` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MLIA__1h` |
| IDX:PANS | PT Panin Sekuritas Tbk | 3055 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PANS__1h` |
| IDX:DILD | PT Intiland Development Tbk | 3126 | 0 |  |  |  | -0.923 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DILD__1h` |
| IDX:GTSI | PT GTS Internasional Tbk | 2731 | 2 | 50.0 | 0.88 | -0.058 | 0.030 | -0.13 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GTSI__1h` |
| IDX:RANS | PT Rans Entertainmen Indonesia Tbk | 659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RANS__1h` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 1927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BKDP__1h` |
| IDX:SKLT | PT Sekar Laut Tbk | 2883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SKLT__1h` |
| IDX:BMTR | PT Global Mediacom Tbk | 3129 | 0 |  |  |  | 2.623 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BMTR__1h` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 2217 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BLOG__1h` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 3094 | 1 | 0.0 | 0.00 | -1.074 | -0.229 | -1.07 | -2.2 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-OASA__1h` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 2774 | 1 | 0.0 | 0.00 | -0.665 | -1.219 | -0.66 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-COCO__1h` |
| IDX:ARTA | PT Arthavest Tbk | 1883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ARTA__1h` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 2192 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PSAT__1h` |
| IDX:EKAD | PT Ekadharma International Tbk | 2977 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-EKAD__1h` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2957 | 2 | 50.0 | 0.27 | -0.388 | 3.257 | -0.78 | -1.7 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NRCA__1h` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 3058 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BABP__1h` |
| IDX:TPMA | PT Trans Power Marine Tbk | 3125 | 0 |  |  |  | -2.164 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TPMA__1h` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2870 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GWSA__1h` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TIFA__1h` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SQMI__1h` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1862 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TCID__1h` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2989 | 0 |  |  |  | 0.309 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ITMA__1h` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 3128 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MNCN__1h` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 3130 | 1 | 0.0 | 0.00 | -1.071 | -0.455 | -1.07 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BEST__1h` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 930 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RSGK__1h` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 3116 | 0 |  |  |  | -0.690 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WOOD__1h` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2845 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WOMF__1h` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 2711 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MINE__1h` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 3031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PDPP__1h` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 2832 | 1 | 0.0 | 0.00 | -0.661 | 0.991 | -0.66 | -0.8 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-STRK__1h` |
| IDX:BBLD | PT Buana Finance Tbk | 1889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBLD__1h` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2720 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BUDI__1h` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 2918 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BUAH__1h` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 3128 | 0 |  |  |  | -1.085 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DOID__1h` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 2965 | 2 | 0.0 | 0.00 | -0.941 |  | -1.87 | -2.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TRIN__1h` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 3006 | 1 | 100.0 |  | 0.321 | -0.881 | 0.32 | -0.4 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GRIA__1h` |
| IDX:PTPW | PT Pratama Widya Tbk | 1446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PTPW__1h` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LFLO__1h` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 3098 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DMMX__1h` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 3095 | 0 |  |  |  | 1.804 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BSBK__1h` |
| IDX:TALF | PT Tunas Alfin Tbk | 2575 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TALF__1h` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 960 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PPRO__1h` |
| IDX:MLPL | PT Multipolar Tbk | 3122 | 1 | 0.0 | 0.00 | -1.056 | 0.120 | -1.06 | -1.5 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MLPL__1h` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 3090 | 0 |  |  |  | 0.759 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RAAM__1h` |
| IDX:HGII | PT Hero Global Investment Tbk | 2965 | 0 |  |  |  | -1.083 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HGII__1h` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 3074 | 0 |  |  |  | 1.736 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DGIK__1h` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2441 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GHON__1h` |
| IDX:BACH | PT Bach Multi Global Tbk. | 673 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BACH__1h` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1865 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RELI__1h` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2796 | 0 |  |  |  | 0.101 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MPPA__1h` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 3110 | 0 |  |  |  | -0.857 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AXIO__1h` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2294 | 3 | 33.3 | 1.02 | -0.280 |  | 0.05 | -4.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ELTY__1h` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2287 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TAMU__1h` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 2841 | 0 |  |  |  | 0.900 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BLUE__1h` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2320 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MGNA__1h` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 2993 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BOLA__1h` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 3037 | 0 |  |  |  | -0.875 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BCAP__1h` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2841 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SKBM__1h` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GDST__1h` |
| IDX:GULA | PT Aman Agrindo Tbk | 3102 | 2 | 0.0 | 0.00 | -0.988 | -0.026 | -1.69 | -2.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GULA__1h` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2540 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TBMS__1h` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 3113 | 1 | 0.0 | 0.00 | -1.055 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CAMP__1h` |
| IDX:SPMA | PT Suparma Tbk | 3009 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SPMA__1h` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 2252 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PGJO__1h` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2453 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RANC__1h` |
| IDX:MITI | PT Mitra Investindo Tbk | 3076 | 1 | 100.0 |  | 3.075 |  | 3.07 | -1.6 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MITI__1h` |
| IDX:FUTR | PT Futura Energi Global Tbk | 2949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FUTR__1h` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 2794 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KSIX__1h` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 3095 | 0 |  |  |  | -1.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JIHD__1h` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2238 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BLTA__1h` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2117 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GMTD__1h` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2988 | 2 | 50.0 | 1.51 | 0.210 |  | 0.51 | -1.0 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MOLI__1h` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2969 | 0 |  |  |  | 1.308 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ADMG__1h` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 2906 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AMOR__1h` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 2292 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IPTV__1h` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 2997 | 0 |  |  |  | -0.440 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AMAN__1h` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KDSI__1h` |
| IDX:EMMI | PT Esa Medika Mandiri Tbk | 673 | 0 |  |  |  | -1.047 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-EMMI__1h` |
| IDX:PPRE | PT PP Presisi Tbk | 3101 | 2 | 0.0 | 0.00 | -0.842 | -1.044 | -1.68 | -1.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PPRE__1h` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MTWI__1h` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 2587 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-URBN__1h` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2457 | 2 | 50.0 | 1.50 | 0.242 | 5.140 | 0.47 | -2.1 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JGLE__1h` |
| IDX:BRNA | PT Berlina Tbk | 1992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BRNA__1h` |
| IDX:GZCO | PT Gozco Plantations Tbk | 3129 | 1 | 0.0 | 0.00 | -1.052 | -1.088 | -1.05 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GZCO__1h` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2675 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IPOL__1h` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2838 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PJAA__1h` |
| IDX:KOTA | PT DMS Propertindo Tbk | 2558 | 2 | 100.0 |  | 1.126 | -1.161 | 2.26 | -2.1 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KOTA__1h` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 924 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WMPP__1h` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 2473 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SOTS__1h` |
| IDX:CITY | PT Natura City Developments Tbk | 3040 | 0 |  |  |  | 1.575 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CITY__1h` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 3060 | 2 | 50.0 | 3.71 | 1.407 | 4.257 | 2.13 | -1.6 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RSCH__1h` |
| IDX:MPXL | PT MPX Logistics International Tbk | 3101 | 0 |  |  |  | 0.740 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MPXL__1h` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2438 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SHID__1h` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1813 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SOSS__1h` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2366 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BPFI__1h` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 3119 | 0 |  |  |  | 0.162 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INDO__1h` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2647 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IKBI__1h` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 2633 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KING__1h` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 3119 | 0 |  |  |  | -0.555 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASLC__1h` |
| IDX:ASPR | PT Asia Pramulia Tbk | 2177 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASPR__1h` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 2834 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CBPE__1h` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 3007 | 0 |  |  |  | 0.867 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IBOS__1h` |
| IDX:ZONE | PT Mega Perintis Tbk | 2379 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ZONE__1h` |
| IDX:PEVE | PT. Penta Valent Tbk | 2945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PEVE__1h` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 3073 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IRRA__1h` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2918 | 0 |  |  |  | 16.373 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BELL__1h` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 3121 | 0 |  |  |  | -0.082 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WTON__1h` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 3099 | 1 | 100.0 |  | 0.832 | -1.052 | 0.83 | -1.2 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VERN__1h` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 2397 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ATAP__1h` |
| IDX:SAFE | PT Steady Safe Tbk | 2877 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SAFE__1h` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HDFA__1h` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 2990 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GUNA__1h` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 3123 | 1 | 0.0 | 0.00 | -0.748 | 0.302 | -0.75 | -0.7 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMGA__1h` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 2143 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WMUU__1h` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 3118 | 2 | 50.0 | 0.68 | -0.018 | -0.885 | -0.04 | -1.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-APEX__1h` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 3014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AREA__1h` |
| IDX:PBRX | PT Pan Brothers Tbk | 1836 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PBRX__1h` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2431 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KONI__1h` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 3113 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LABS__1h` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2452 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PTSP__1h` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2811 | 0 |  |  |  | -0.270 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SRSN__1h` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2296 | 0 |  |  |  | -1.787 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BTEK__1h` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 3131 | 1 | 0.0 | 0.00 | -1.090 | -1.082 | -1.09 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BDKR__1h` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 3130 | 2 | 100.0 |  | 1.146 | -1.035 | 2.02 | -1.4 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DEWI__1h` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 2807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASPI__1h` |
| IDX:AWAN | PT Era Digital Media Tbk | 3076 | 1 | 0.0 | 0.00 | -1.117 | -0.481 | -0.92 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AWAN__1h` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2720 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JECC__1h` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 3012 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CLPI__1h` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 2972 | 1 | 0.0 | 0.00 | -1.035 | -0.959 | -1.03 | -1.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SWID__1h` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 3031 | 0 |  |  |  | -0.726 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BAJA__1h` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 3049 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GTRA__1h` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 3124 | 0 |  |  |  | -1.099 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UNIQ__1h` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 3084 | 0 |  |  |  | 1.414 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PZZA__1h` |
| IDX:BABY | PT Multitrend Indo Tbk | 3038 | 1 | 0.0 | 0.00 | -0.506 | 0.156 | -0.51 | -0.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BABY__1h` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2553 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GTBO__1h` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1709 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-YPAS__1h` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 2225 | 1 | 0.0 | 0.00 | -0.483 | 0.866 | -0.48 | -0.5 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PMUI__1h` |
| IDX:WIRG | PT WIR ASIA Tbk | 3132 | 1 | 100.0 |  | 0.109 | 4.833 | 0.11 | -0.7 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WIRG__1h` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 2780 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMKL__1h` |
| IDX:SEMA | PT Semacom Integrated Tbk | 3025 | 1 | 100.0 |  | 9.952 |  | 9.94 | -0.6 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SEMA__1h` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 3068 | 0 |  |  |  | 0.112 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LIVE__1h` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MDKI__1h` |
| IDX:RODA | PT Pikko Land Development Tbk | 2318 | 1 | 0.0 | 0.00 | -0.184 | -1.046 | -0.18 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RODA__1h` |
| IDX:TRIS | PT Trisula International Tbk | 2872 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TRIS__1h` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2233 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BIPP__1h` |
| IDX:PRIM | PT Royal Prima Tbk | 3104 | 0 |  |  |  | 1.547 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PRIM__1h` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2166 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VIVA__1h` |
| IDX:GLVA | PT Galva Technologies Tbk | 2447 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GLVA__1h` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 2685 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FOLK__1h` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 3076 | 2 | 50.0 | 0.58 | -0.217 | 1.408 | -0.44 | -1.4 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PEGE__1h` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 3124 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CHIP__1h` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2071 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GDYR__1h` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 2220 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CHEK__1h` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 2920 | 0 |  |  |  | 1.437 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IDEA__1h` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2443 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IDPR__1h` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2579 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PADI__1h` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 1199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AKKU__1h` |
| IDX:MDLN | PT Modernland Realty Tbk | 2992 | 0 |  |  |  | 0.340 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MDLN__1h` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 2831 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KMDS__1h` |
| IDX:BAYU | PT Bayu Buana Tbk | 2876 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BAYU__1h` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 3102 | 0 |  |  |  | -0.935 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HAIS__1h` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 3025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HYGN__1h` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 3120 | 1 | 0.0 | 0.00 | -0.750 | -1.443 | -0.75 | -0.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UNTD__1h` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 3042 | 0 |  |  |  | 0.394 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LEAD__1h` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 2634 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CRAB__1h` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2979 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PANR__1h` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 3054 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NELY__1h` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 3033 | 0 |  |  |  | -0.331 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DGNS__1h` |
| IDX:SULI | PT SLJ Global Tbk | 3052 | 0 |  |  |  | -0.572 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SULI__1h` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 3127 | 0 |  |  |  | -0.995 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ELIT__1h` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 3029 | 0 |  |  |  | 0.221 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SURI__1h` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2719 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SSTM__1h` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 2885 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CASH__1h` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2643 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VRNA__1h` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2805 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KBLM__1h` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 3101 | 0 |  |  |  | 0.560 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GPRA__1h` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 2678 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SCNP__1h` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2203 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TARA__1h` |
| IDX:EAST | PT Eastparc Hotel Tbk | 3092 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-EAST__1h` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DART__1h` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 3082 | 0 |  |  |  | -0.055 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MUTU__1h` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 3101 | 0 |  |  |  | 1.000 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AISA__1h` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 2778 | 1 | 0.0 | 0.00 | -0.656 | -0.257 | -0.66 | -0.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FUJI__1h` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 3091 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NIKL__1h` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 2639 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FITT__1h` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 2744 | 1 | 100.0 |  | 0.425 | 3.463 | 0.43 | -2.1 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KOCI__1h` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 2844 | 0 |  |  |  | -0.267 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBSS__1h` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2563 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RIGS__1h` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 2778 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TYRE__1h` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2416 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AKPI__1h` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 2573 | 1 | 0.0 | 0.00 | -0.511 |  | -0.51 | -0.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ZATA__1h` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 2126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HRME__1h` |
| IDX:BOAT | PT Newport Marine Services TBK | 3100 | 0 |  |  |  | -0.018 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BOAT__1h` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 3094 | 0 |  |  |  | -0.674 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MHKI__1h` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 2901 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HBAT__1h` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2626 | 1 | 100.0 |  | 3.185 | 1.740 | 3.18 | -1.1 | 5/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DPUM__1h` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TGUK__1h` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2216 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-APLI__1h` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 2638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UDNG__1h` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 3091 | 0 |  |  |  | 1.072 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BSML__1h` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 2980 | 1 | 0.0 | 0.00 | -1.028 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CCSI__1h` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 2712 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ENAK__1h` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 3028 | 1 | 0.0 | 0.00 | -1.090 | -1.039 | -1.09 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AHAP__1h` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 2575 | 0 |  |  |  | 3.898 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HOPE__1h` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 3078 | 1 | 0.0 | 0.00 | -1.069 | 2.066 | -1.07 | -1.5 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UVCR__1h` |
| IDX:KOKA | PT Koka Indonesia Tbk | 2899 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KOKA__1h` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2997 | 0 |  |  |  | 1.189 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BBRM__1h` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 3070 | 1 | 0.0 | 0.00 | -1.154 | -1.238 | -1.15 | -1.2 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KOBX__1h` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 2920 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-UFOE__1h` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 2839 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ESTA__1h` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 2032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TRUE__1h` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2689 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GOLD__1h` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2205 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NASA__1h` |
| IDX:HALO | PT Haloni Jane Tbk | 3003 | 0 |  |  |  | 0.898 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HALO__1h` |
| IDX:POLA | PT Pool Advista Finance Tbk | 2384 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-POLA__1h` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BMSR__1h` |
| IDX:CRSN | PT Carsurin Tbk | 2980 | 0 |  |  |  | -0.191 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CRSN__1h` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 3104 | 0 |  |  |  | -1.084 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HOKI__1h` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 3093 | 1 | 0.0 | 0.00 | -1.059 | 0.127 | -1.06 | -2.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MSKY__1h` |
| IDX:DYAN | PT Dyandra Media International Tbk | 3075 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DYAN__1h` |
| IDX:VAST | PT Vastland Indonesia Tbk | 3026 | 0 |  |  |  | 4.023 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VAST__1h` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 2981 | 2 | 50.0 | 3.53 | 1.356 |  | 2.67 | -2.0 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMLE__1h` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 2967 | 0 |  |  |  | -1.030 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INOV__1h` |
| IDX:WINE | PT HATTEN BALI Tbk | 2982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WINE__1h` |
| IDX:PADA | PT Personel Alih Daya Tbk | 2577 | 1 | 0.0 | 0.00 | -1.055 |  | -1.05 | -1.5 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PADA__1h` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 3073 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WEGE__1h` |
| IDX:PIPA | PT Oxala Energy International Tbk | 2667 | 0 |  |  |  | -0.701 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PIPA__1h` |
| IDX:BATR | PT Benteng Api Technic Tbk | 3054 | 0 |  |  |  | -0.852 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BATR__1h` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 2946 | 1 | 100.0 |  | 1.178 |  | 1.17 | -0.8 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RMKO__1h` |
| IDX:MICE | PT Multi Indocitra Tbk | 2090 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MICE__1h` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 3099 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KLAS__1h` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 2978 | 1 | 100.0 |  | 0.231 | -0.609 | 0.23 | -0.8 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TOSK__1h` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 2980 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SOFA__1h` |
| IDX:ANDI | PT Andira Agro, Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ANDI__1h` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TRUS__1h` |
| IDX:SATU | PT Kota Satu Properti Tbk | 2891 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SATU__1h` |
| IDX:JELI | PT Niramas Utama Tbk. | 660 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JELI__1h` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 2540 | 1 | 100.0 |  | 0.579 | 6.517 | 0.58 | -0.5 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KDTN__1h` |
| IDX:PTPS | PT Pulau Subur Tbk | 3098 | 0 |  |  |  | -0.425 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PTPS__1h` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2296 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASRM__1h` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 3097 | 1 | 100.0 |  | 4.501 | -1.024 | 4.50 | -0.8 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MPIX__1h` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 2949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NAYZ__1h` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 3005 | 1 | 0.0 | 0.00 | -1.026 | -1.040 | -1.02 | -1.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TMPO__1h` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2932 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CSIS__1h` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SDPC__1h` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 2969 | 1 | 100.0 |  | 1.442 | -0.913 | 1.44 | -1.9 | 3/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NZIA__1h` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 2543 | 2 | 100.0 |  | 0.430 | 1.055 | 0.86 | -2.0 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MEJA__1h` |
| IDX:HOMI | PT Grand House Mulia Tbk | 2818 | 0 |  |  |  | 0.946 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HOMI__1h` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 3095 | 1 | 0.0 | 0.00 | -1.057 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-OKAS__1h` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2383 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PNSE__1h` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 1873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BTON__1h` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2270 | 0 |  |  |  | 3.362 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IKAI__1h` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2400 | 2 | 0.0 | 0.00 | -1.032 |  | -2.05 | -2.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ESTI__1h` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KREN__1h` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 3066 | 2 | 0.0 | 0.00 | -0.922 | -0.601 | -1.83 | -1.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DOSS__1h` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 2875 | 1 | 100.0 |  | 1.936 |  | 1.48 | -0.4 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JATI__1h` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 2284 | 1 | 100.0 |  | 4.391 | -1.035 | 4.39 | -2.7 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CSMI__1h` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 3040 | 1 | 0.0 | 0.00 | -1.034 |  | -1.03 | -1.4 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TRON__1h` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AMIN__1h` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 2940 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-YOII__1h` |
| IDX:BINO | PT Perma Plasindo Tbk | 2961 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BINO__1h` |
| IDX:PEHA | PT Phapros Tbk | 2817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PEHA__1h` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 3101 | 1 | 0.0 | 0.00 | -1.178 | -0.754 | -1.18 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PART__1h` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 2925 | 0 |  |  |  | 2.445 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SOLA__1h` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 2376 | 0 |  |  |  | 0.291 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DKHH__1h` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 1693 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PJHB__1h` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 3092 | 0 |  |  |  | -0.520 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NAIK__1h` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 3084 | 0 |  |  |  | 1.653 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HAJJ__1h` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 2973 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TFAS__1h` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 3099 | 1 | 100.0 |  | 0.814 |  | 0.81 | -1.6 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VTNY__1h` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 3071 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RELF__1h` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 3102 | 1 | 0.0 | 0.00 | -1.035 | -0.239 | -1.03 | -1.3 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IOTF__1h` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 3101 | 0 |  |  |  | -0.241 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CGAS__1h` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BPTR__1h` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KBAG__1h` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 2501 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IKPM__1h` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2425 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASJT__1h` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 2737 | 1 | 0.0 | 0.00 | -1.058 | 1.365 | -1.06 | -1.1 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-REAL__1h` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 2959 | 1 | 0.0 | 0.00 | -0.941 | 0.808 | -0.94 | -1.8 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BAIK__1h` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 846 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SAPX__1h` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2919 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LPIN__1h` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 3027 | 0 |  |  |  | -0.794 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WAPO__1h` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1905 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PDES__1h` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2193 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-APII__1h` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 2938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BOBA__1h` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 3012 | 0 |  |  |  | 2.738 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BEER__1h` |
| IDX:MANG | PT Manggung Polahraya Tbk | 3090 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MANG__1h` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASMI__1h` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2685 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AIMS__1h` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 2931 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WGSH__1h` |
| IDX:PRDL | PT Prodia Diagnostic Line Tbk | 646 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PRDL__1h` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 3031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AKSI__1h` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2309 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASDM__1h` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CAKK__1h` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 3061 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-EMDE__1h` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 2273 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PURA__1h` |
| IDX:CINT | PT Chitose Internasional Tbk | 2956 | 0 |  |  |  | -1.120 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CINT__1h` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 2652 | 0 |  |  |  | -1.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASHA__1h` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 2818 | 0 |  |  |  | -1.050 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MAXI__1h` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RDTX__1h` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 2146 | 2 | 50.0 | 0.13 | -0.457 |  | -0.91 | -1.6 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TAMA__1h` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 2359 | 0 |  |  |  | -0.649 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NTBK__1h` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 3027 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MCAS__1h` |
| IDX:VINS | PT Victoria Insurance Tbk | 2694 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-VINS__1h` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 2920 | 0 |  |  |  | -0.921 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-OBAT__1h` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2952 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HELI__1h` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2604 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INCI__1h` |
| IDX:ERTX | PT Eratex Djaja Tbk | 3075 | 0 |  |  |  | -0.767 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ERTX__1h` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 3102 | 0 |  |  |  | -1.051 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ACRO__1h` |
| IDX:LAPD | PT Leyand International Tbk | 2551 | 3 | 33.3 | 0.31 | -0.339 |  | -1.02 | -1.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LAPD__1h` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 3047 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ECII__1h` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2900 | 0 |  |  |  | -1.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MRAT__1h` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 3027 | 0 |  |  |  | -1.045 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ZYRX__1h` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 2985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ITIC__1h` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 2271 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SAGE__1h` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 2700 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NPGF__1h` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 2767 | 1 | 0.0 | 0.00 | -1.032 | 1.621 | -1.03 | -1.2 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AYLS__1h` |
| IDX:KBLV | PT First Media Tbk | 2674 | 1 | 0.0 | 0.00 | -0.748 | 0.891 | -0.75 | -0.7 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KBLV__1h` |
| IDX:TRJA | PT Transkon Jaya Tbk | 2927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TRJA__1h` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 3011 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LPPS__1h` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 2417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-EPAC__1h` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 2927 | 0 |  |  |  | 0.195 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SLIS__1h` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2130 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ASBI__1h` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 884 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FWCT__1h` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 2966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GRPM__1h` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 2670 | 0 |  |  |  | -1.059 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DADA__1h` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 3014 | 1 | 0.0 | 0.00 | -1.052 | -0.911 | -1.05 | -1.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PSDN__1h` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2993 | 0 |  |  |  | -1.040 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RUIS__1h` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 3103 | 0 |  |  |  | 0.147 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DIVA__1h` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 884 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DSFI__1h` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 2988 | 0 |  |  |  | 0.476 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GPSO__1h` |
| IDX:INTD | PT Inter Delta Tbk | 2696 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INTD__1h` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 3088 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WEHA__1h` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 3023 | 0 |  |  |  | -0.584 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ATLA__1h` |
| IDX:LION | PT Lion Metal Works Tbk | 2790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LION__1h` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2883 | 0 |  |  |  | 0.044 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LMPI__1h` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 2343 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NINE__1h` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2530 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PUDP__1h` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 2663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LUCY__1h` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 3027 | 1 | 0.0 | 0.00 | -1.060 | -0.243 | -1.06 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FIRE__1h` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 2819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KLIN__1h` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 3062 | 0 |  |  |  | -0.748 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PAMG__1h` |
| IDX:TIRA | PT Tira Austenite Tbk | 2674 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TIRA__1h` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 2674 | 1 | 0.0 | 0.00 | -0.095 | -1.046 | -0.09 | -0.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KAQI__1h` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2489 | 2 | 0.0 | 0.00 | -1.052 | -1.030 | -2.09 | -2.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SDMU__1h` |
| IDX:PTMP | PT Mitra Pack Tbk | 3103 | 0 |  |  |  | -1.071 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PTMP__1h` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2918 | 0 |  |  |  | -1.063 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KOPI__1h` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 2272 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BAUT__1h` |
| IDX:OBMD | PT OBM Drilchem Tbk | 2994 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-OBMD__1h` |
| IDX:PTIS | PT Indo Straits Tbk | 769 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PTIS__1h` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 3092 | 0 |  |  |  | -0.664 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NASI__1h` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2518 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LAND__1h` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 2513 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-YELO__1h` |
| IDX:MBTO | PT Martina Berto Tbk | 2941 | 2 | 0.0 | 0.00 | -1.070 | 0.168 | -2.13 | -3.8 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MBTO__1h` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2454 | 2 | 0.0 | 0.00 | -1.050 | -0.749 | -2.09 | -2.2 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DFAM__1h` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2189 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RBMS__1h` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 2748 | 0 |  |  |  | 0.051 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WOWS__1h` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MSIE__1h` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 2701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-FLMC__1h` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 3062 | 2 | 50.0 | 0.72 | -0.141 |  | -0.29 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-OILS__1h` |
| IDX:PURI | PT Puri Global Sukses Tbk | 2957 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PURI__1h` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 2787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AMMS__1h` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 3100 | 1 | 0.0 | 0.00 | -1.035 | 2.109 | -1.04 | -1.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-NANO__1h` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2944 | 0 |  |  |  | 0.356 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GEMA__1h` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PGLI__1h` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2280 | 0 |  |  |  | -1.217 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TAXI__1h` |
| IDX:LABA | PT Green Power Group Tbk | 2664 | 1 | 0.0 | 0.00 | -1.056 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LABA__1h` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 2555 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ESIP__1h` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 2318 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ENZO__1h` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 3061 | 0 |  |  |  | -0.634 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JAYA__1h` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 3033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SBMA__1h` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 3079 | 1 | 0.0 | 0.00 | -1.074 |  | -1.07 | -1.1 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ISEA__1h` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 2539 | 1 | 0.0 | 0.00 | -0.682 | -0.558 | -0.68 | -0.7 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MEDS__1h` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 2278 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BAPI__1h` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 2840 | 0 |  |  |  | -0.409 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LAJU__1h` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 3021 | 0 |  |  |  | -1.118 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RGAS__1h` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 2550 | 1 | 100.0 |  | 1.500 |  | 1.50 | -0.8 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-GRPH__1h` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 2971 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SMKM__1h` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2499 | 4 | 25.0 | 0.24 | -0.600 | -1.039 | -2.39 | -2.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ICON__1h` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 2996 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-OLIV__1h` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 2202 | 1 | 0.0 | 0.00 | -0.952 | -1.043 | -0.95 | -1.4 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MERI__1h` |
| IDX:CTTH | PT Citatah Tbk | 2150 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CTTH__1h` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 3087 | 0 |  |  |  | 0.402 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PPRI__1h` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 3090 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SICO__1h` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 2988 | 1 | 0.0 | 0.00 | -1.044 | -1.047 | -1.04 | -1.6 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TOOL__1h` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 2278 | 0 |  |  |  | -1.342 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WINR__1h` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 3086 | 1 | 0.0 | 0.00 | -0.622 | 0.347 | -0.62 | -0.8 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CHEM__1h` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 2245 | 1 | 0.0 | 0.00 | -1.029 |  | -1.03 | -1.9 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KKES__1h` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 3099 | 0 |  |  |  | -0.205 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-JAST__1h` |
| IDX:KUAS | PT Ace Oldfields Tbk | 889 | 0 |  |  |  | -0.878 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KUAS__1h` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 1951 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PCAR__1h` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 3017 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SNLK__1h` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 2817 | 1 | 100.0 |  | 1.180 | 1.355 | 1.18 | -1.5 | 5/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-OPMS__1h` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 3103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-ISAP__1h` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 3009 | 0 |  |  |  | -0.331 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BCIP__1h` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2756 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LRNA__1h` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2956 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-INAI__1h` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2633 | 2 | 0.0 | 0.00 | -1.070 | -1.070 | -2.13 | -2.2 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KIOS__1h` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 2996 | 0 |  |  |  | -2.974 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KRYA__1h` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 3037 | 1 | 0.0 | 0.00 | -1.061 | 1.531 | -1.06 | -1.1 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PICO__1h` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2268 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MIRA__1h` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 2927 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RUNS__1h` |
| IDX:MPOW | PT Megapower Makmur Tbk | 3099 | 1 | 0.0 | 0.00 | -1.062 | -0.799 | -1.06 | -1.6 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-MPOW__1h` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 3077 | 0 |  |  |  | -0.761 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LUCK__1h` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 2951 | 2 | 0.0 | 0.00 | -0.995 | -1.035 | -1.98 | -2.5 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KJEN__1h` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 3042 | 0 |  |  |  | -0.644 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-TNCA__1h` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2580 | 0 |  |  |  | 1.002 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BAPA__1h` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 2820 | 2 | 0.0 | 0.00 | -0.910 | 3.282 | -1.81 | -1.9 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-IKAN__1h` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 3020 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RCCC__1h` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2988 | 1 | 100.0 |  | 3.345 |  | 3.34 | -0.7 | 4/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-KICI__1h` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-DEFI__1h` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 2609 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HDIT__1h` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 2999 | 0 |  |  |  | -1.076 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-SPRE__1h` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 2985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LMAX__1h` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 2933 | 0 |  |  |  | 3.642 | 0.00 | 0.0 | 2/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BRRC__1h` |
| IDX:LOPI | PT Logisticsplus International Tbk | 3057 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-LOPI__1h` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2276 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-HADE__1h` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 2959 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-PLAN__1h` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 3045 | 0 |  |  |  | -1.045 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-AEGS__1h` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2410 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-RICY__1h` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 3087 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-WIDI__1h` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 3056 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-BMBL__1h` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 3105 | 0 |  |  |  | -0.916 | 0.00 | 0.0 | 1/6 | iterate | `batch.b7ef34665e2e.idx-intraday-prior-day-high-break-v2__IDX-CLEO__1h` |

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

- Demo account -35.1% → -0.5% (drawdown 35.4% → 8.0%); out-of-sample expectancy -0.187R → -0.169R on 1809 → 303 trades; grade F → F.
- Failed gates now: min_profit_factor, max_drawdown_pct, min_expectancy_r, min_oos_to_is_ratio, must_survive_2x_costs. By entry year: 2026 -0.17R (303).
- Still F: positive in-sample with the new design, at or below zero in the April to November 2026 test window, which had more than half of stocks above their 200-day average on 2% of sessions. The losses are far smaller than v1's; it is not an edge.
- Held for days, not hours: after one session no hourly signal on IDX clears the 0.6% round trip.
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.
